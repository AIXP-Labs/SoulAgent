#!/usr/bin/env python3
"""Read restricted AIAP metadata; compute, check and write the `integrity` field (specification 18)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import tempfile
import time
import unicodedata
from pathlib import Path
from typing import Any

import yaml

try:
    from .aiap_aisop import present, strict_json_loads
except ImportError:
    from aiap_aisop import present, strict_json_loads


INTEGER = re.compile(r"-?(0|[1-9][0-9]*)\Z")
DECIMAL = re.compile(r"-?(0|[1-9][0-9]*)\.[0-9]+\Z")
# The plain scalars that are none of the typed forms and are still quoted (specification 3.7): a closed list, which the
# specification states in these words and patterns, each matched against the whole scalar. A reader of YAML 1.1 or
# YAML 1.2 may read any of them as something other than a string. A test holds the list against the specification,
# and holds what the YAML reader of the tools types otherwise than as a string against the list.
MUST_QUOTE_WORDS = ("y", "n", "yes", "no", "on", "off", "true", "false", "null")      # in any letter case
MUST_QUOTE_PATTERNS = (
    r"[-+]?0[bBoOxX][0-9a-fA-F_]+",
    r"[-+]?([0-9][0-9_]*([.][0-9_]*)?|[.][0-9_]+)([eE][-+]?[0-9]+)?",
    r"[-+]?[.]([iI][nN][fF]|[nN][aA][nN])",
    r"[-+]?[0-9][0-9_]*(:[0-5]?[0-9])+([.][0-9_]*)?",
    r"[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}",
    r"[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}([Tt]|[ \t]+)[0-9]{1,2}:[0-9]{2}:[0-9]{2}([.][0-9]*)?([ \t]*(Z|[-+][0-9]{1,2}(:[0-9]{2})?))?",
    r"[.]",
)
MERGE_AND_VALUE = ("<<", "=")            # the merge key and the value key of YAML 1.1
# The second run of digits is entered only after a dot or a colon: two runs of the same characters side by side would
# make a match that fails, such as twenty thousand digits and a letter, take a time that grows with the square of its length.
AMBIGUOUS = re.compile("(?:" + "|".join(MUST_QUOTE_PATTERNS) + r")\Z")
HASH_RE = re.compile(r"[0-9a-f]{64}\Z")
PLAIN_KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_./-]*\Z")
MAX_NUMBER = 9007199254740991            # 2**53 - 1: the bound of AISOP 1 for parsed numbers (specification 3.7)
MAX_DEPTH = 32                           # collections of the frontmatter inside each other, the mapping of fields being the first
TOO_DEEP = f"collections are nested more than {MAX_DEPTH} deep"
# The explicit directional formatting characters of UAX #9, which begin or end an embedding, override or isolate of
# text direction. A name that has one can be shown otherwise than it is written, so no name in a package or in an
# archive has one (specification 3.8, Appendix K.2).
DIRECTIONAL_FORMATTING = frozenset(chr(code) for code in (*range(0x202A, 0x202F), *range(0x2066, 0x206A)))

# The zero width non-joiner and the zero width joiner: the writing of some languages, and emoji, need them.
JOINERS = frozenset((chr(0x200C), chr(0x200D)))
# The format characters (specification 3.8): those of general category Cf in version 15.0.0 of the Unicode Character
# Database, which the specification lists, so that the set does not change with the edition of Unicode of an
# interpreter; a test holds this list against the text and, where the interpreter has that edition, its database.
FORMAT_RANGES = ((0x00AD, 0x00AD), (0x0600, 0x0605), (0x061C, 0x061C), (0x06DD, 0x06DD), (0x070F, 0x070F), (0x0890, 0x0891), (0x08E2, 0x08E2), (0x180E, 0x180E), (0x200B, 0x200F), (0x202A, 0x202E), (0x2060, 0x2064), (0x2066, 0x206F), (0xFEFF, 0xFEFF), (0xFFF9, 0xFFFB), (0x110BD, 0x110BD), (0x110CD, 0x110CD), (0x13430, 0x1343F), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A), (0xE0001, 0xE0001), (0xE0020, 0xE007F))
FORMAT_CHARACTERS = frozenset(chr(code) for low, high in FORMAT_RANGES for code in range(low, high + 1))


def unseen(character: str) -> bool:
    """A character that cannot be seen (specification 3.8): a control character other than line feed, carriage
    return and tab, a line or paragraph separator, or a format character other than the two joiners. The format
    characters include the tag characters, which carry text that no editor shows, and the directional formatting
    characters."""
    kind = unicodedata.category(character)
    return (kind == "Cc" and character not in "\n\r\t") or kind in ("Zl", "Zp") or (character in FORMAT_CHARACTERS and character not in JOINERS)


# White space (specification 3.1): tab, line feed, carriage return and the seventeen space characters of Unicode
# (general category Zs). The specification lists them, so that the set does not change with an edition of Unicode;
# a test holds this list against the database of the running interpreter.
WHITE_SPACE = frozenset("\t\n\r" + "".join(chr(code) for code in (0x20, 0xA0, 0x1680, *range(0x2000, 0x200B), 0x202F, 0x205F, 0x3000)))


def trimmed(text: str) -> str:
    """A string without the white space at its two ends (specification 3.1). What str.strip removes is a property
    of Python: the vertical tab, other control characters and the line and paragraph separators as well."""
    start, end = 0, len(text)
    while start < end and text[start] in WHITE_SPACE:
        start += 1
    while end > start and text[end - 1] in WHITE_SPACE:
        end -= 1
    return text[start:end]


def filled(value: object) -> bool:
    """Whether a value is a string that is not empty; a string that holds only white space is empty (specification 3.1)."""
    return isinstance(value, str) and bool(trimmed(value))


def surrogate(character: str) -> bool:
    """Half of a surrogate pair (U+D800 to U+DFFF). It is no character of Unicode text, and no output stream can
    write it as UTF-8. It reaches a name through the file system; the escape of one in a double-quoted scalar of
    AIAP.md is refused where the head is read (specification 3.7), and that in a string of a program file where the
    file is read (AISOP 1). `shown` and `as_json` write it out like a character that cannot be seen, so that no value
    or name of a package can end a report."""
    return 0xD800 <= ord(character) <= 0xDFFF


def shown(text: str) -> str:
    """A text as it is written: a character that cannot be seen, a line break and half of a surrogate pair are
    written out, as <U+202E>.

    What a tool prints about a package is read by a person, and part of it comes from the package: a name, a value
    of AIAP.md, a line of a program file. A terminal obeys some of these characters, which can hide or replace what
    was printed before, and a line break in a value begins a line that the tool did not write (specification 27)."""
    return "".join(f"<U+{ord(char):04X}>" if unseen(char) or char in "\n\r" or surrogate(char) else char for char in text)


def prepare_output() -> None:
    """Make standard output and standard error write UTF-8, and write as an escape what they still cannot encode.

    A report quotes names and values of a package. Before Python 3.15, or with UTF-8 mode turned off, a redirected
    stream, and outside Windows also a console, writes in the locale encoding, an ANSI code page on Windows, which
    may lack most characters, and one of them would end the tool with a trace in place of its findings and its
    verdict. Every tool calls this first in its main. A stream that cannot be reconfigured, such as the io.StringIO
    of a test, is left as it is."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def say(*parts: object, file=None) -> None:
    """Print one line of a report, as `shown` writes it."""
    print(*(shown(str(part)) for part in parts), file=file)


def as_json(value: Any) -> str:
    """The JSON of a report. A character that cannot be seen and half of a surrogate pair are written as their
    escape: the program that reads the report gets the same value, and the person who reads it sees the character."""
    def escape(char: str) -> str:
        code = ord(char)
        if code < 0x10000:
            return "%su%04x" % (chr(92), code)
        code -= 0x10000
        return "%su%04x%su%04x" % (chr(92), 0xD800 + (code >> 10), chr(92), 0xDC00 + (code & 0x3FF))
    return "".join(escape(char) if unseen(char) or surrogate(char) else char for char in json.dumps(value, ensure_ascii=False, indent=2))


def regular(path: Path) -> None:
    info = path.lstat()
    if path.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400 or not path.is_file():
        raise ValueError(f"Expected a regular non-alias file: {path.name}")


REPLACE_PAUSES = (0.02, 0.05, 0.1, 0.2, 0.3, 0.4)


def move_into_place(temporary: Path, path: Path) -> None:
    """Replace `path` by the finished file `temporary`.

    Windows refuses the replacement for a moment while another process, such as a virus scanner or an indexer,
    has the target open. The replacement is therefore tried again for about a second before the refusal is reported.
    """
    for pause in REPLACE_PAUSES:
        try:
            temporary.replace(path)
            return
        except PermissionError:
            time.sleep(pause)
    temporary.replace(path)


def write_generated_text(path: Path, text: str) -> None:
    if path.exists() or path.is_symlink():
        regular(path)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent,
                                         prefix=f".{path.name}.", suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
        move_into_place(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class FrontmatterError(ValueError):
    """A source-line-specific restricted YAML error."""


BYTE_ORDER_MARK = chr(0xFEFF)
# What the frontmatter may hold written out (specification 3.7): tab and the characters of these ranges; the line ends
# are taken off before. These are the characters that YAML 1.1 and YAML 1.2 both allow everywhere, without NEL, the line
# and paragraph separators, which only YAML 1.1 takes for line breaks, and U+FEFF, which readers drop at other places.
WRITTEN_OUT = ((0x09, 0x09), (0x20, 0x7E), (0xA0, 0x2027), (0x202A, 0xD7FF), (0xE000, 0xFEFE), (0xFF00, 0xFFFD), (0x10000, 0x10FFFF))
NOT_WRITTEN_OUT = re.compile("[^" + "".join(re.escape(chr(low)) + ("-" + re.escape(chr(high)) if high != low else "")
                                            for low, high in WRITTEN_OUT) + "]")
MAX_KEY = 1024                           # characters of a key up to its colon, a character beyond U+FFFF counting as two


def frontmatter_lines(text: str) -> tuple[list[str], str]:
    """The source lines of the frontmatter of AIAP.md, and the text after its closing line (specification 3.7).

    The frontmatter is the text between the first line, which is exactly ---, and the next line that is exactly ---;
    one byte order mark before the first line is not content. Lines end at a line feed, and a carriage return stands
    only directly before one, the two being one line end; no other character ends a line. The frontmatter reader and
    the checker of the body (aiap_validate.missing_sections) both cut lines here, so that the body begins after the
    same closing line for both. The text after the closing line is returned as it stands: it is Markdown, whose own
    line ends it keeps."""
    if text.startswith(BYTE_ORDER_MARK):
        text = text[1:]
    pieces = text.split("\n")
    # a carriage return directly before a line feed belongs to the line end; the last piece is followed by none
    lines = [piece[:-1] if piece.endswith("\r") and index < len(pieces) - 1 else piece for index, piece in enumerate(pieces)]
    if lines[0] != "---":
        raise FrontmatterError("line 1: expected opening frontmatter delimiter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise FrontmatterError("line 1: missing closing frontmatter delimiter") from exc
    for number, line in enumerate(lines[1:end], 2):
        if "\r" in line:
            raise FrontmatterError(f"line {number}: a carriage return stands only directly before a line feed")
    return lines[1:end], "\n".join(pieces[end + 1:])


def must_quote(value: str) -> bool:
    """Whether a plain scalar that is none of the typed forms of specification 3.7 must be quoted: one of the words, in
    any letter case, or a match of one of the patterns over the whole scalar, or << or =."""
    return (value.isascii() and value.lower() in MUST_QUOTE_WORDS) or value in MERGE_AND_VALUE or AMBIGUOUS.fullmatch(value) is not None


def parse_frontmatter(text: str) -> dict[str, Any]:
    lines, _ = frontmatter_lines(text)
    for number, line in enumerate(lines, 2):
        unlisted = NOT_WRITTEN_OUT.search(line)
        if unlisted:
            raise FrontmatterError(f"line {number}: U+{ord(unlisted.group()):04X} stands in the frontmatter only as an escape "
                                   "in a double-quoted scalar")
        # document markers and directives: a reader that looks for the end of the frontmatter, or for a document, by
        # the beginning of a line would take such a line for one
        if line.startswith(("---", "%")) or (line.startswith("...") and line[3:4] in ("", " ", "\t")):
            raise FrontmatterError(f"line {number}: no line of the frontmatter begins with ---, % or a ... that stands alone")
    source = "\n".join(lines)

    def fail(node, message):
        raise FrontmatterError(f"line {node.start_mark.line + 2}: {message}")

    class Loader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            result = {}
            for key_node, value_node in node.value:
                if not isinstance(key_node, yaml.ScalarNode):
                    fail(key_node, "mapping keys must be scalars")
                key = self.construct_object(key_node, deep=True)
                # every key is a string: two keys are the same when they are the same string (specification 3.7)
                if not isinstance(key, str):
                    fail(key_node, "mapping keys must be strings")
                if key in result:
                    fail(key_node, "duplicate mapping key")
                result[key] = self.construct_object(value_node, deep=True)
            return result

    try:
        flows, open_collections, previous, key_start = [], 0, None, None
        scanner = yaml.SafeLoader(source)

        def scanned(step):
            # an escape of eight digits from 110000 up names no character: chr() refuses it, with an error that is no
            # YAMLError, OverflowError from 80000000 up, and the line is where the scanner stands
            try:
                return step()
            except (OverflowError, ValueError) as exc:
                raise FrontmatterError(f"line {scanner.get_mark().line + 2}: an escape names no Unicode character") from exc

        try:
            while scanned(scanner.check_token):
                token = scanned(scanner.get_token)
                if isinstance(token, (yaml.tokens.AnchorToken, yaml.tokens.AliasToken, yaml.tokens.TagToken,
                                      yaml.tokens.DocumentStartToken, yaml.tokens.DocumentEndToken)):
                    fail(token, "anchors, aliases, tags and multiple documents are not allowed")
                # Stopped here, before the collections are composed: a reader that goes on into a head of a hundred
                # thousand opening brackets takes a minute over it and then runs out of stack.
                if isinstance(token, (yaml.tokens.BlockMappingStartToken, yaml.tokens.BlockSequenceStartToken,
                                      yaml.tokens.FlowSequenceStartToken, yaml.tokens.FlowMappingStartToken)):
                    open_collections += 1
                    if open_collections > MAX_DEPTH:
                        fail(token, TOO_DEEP)
                if isinstance(token, (yaml.tokens.BlockEndToken, yaml.tokens.FlowSequenceEndToken, yaml.tokens.FlowMappingEndToken)):
                    open_collections -= 1
                if isinstance(token, (yaml.tokens.FlowSequenceStartToken, yaml.tokens.FlowMappingStartToken)):
                    flows.append(token)
                if isinstance(token, (yaml.tokens.FlowSequenceEndToken, yaml.tokens.FlowMappingEndToken)):
                    if not flows:
                        fail(token, "unexpected flow collection end")
                    start = flows.pop()
                    if start.start_mark.line != token.end_mark.line:
                        fail(start, "flow collections must occupy one source line")
                    if source[token.end_mark.index:token.end_mark.index + 1] == "#":
                        fail(token, "a # directly after a flow collection begins no comment")
                if isinstance(token, yaml.tokens.KeyToken):
                    # an implicit key has a key token of no width where it begins; the ? of an explicit key has one
                    if token.end_mark.index > token.start_mark.index:
                        fail(token, "a key is not written with the ? of an explicit key")
                    key_start = token.start_mark.index
                if isinstance(token, yaml.tokens.ValueToken):
                    if key_start is not None and len(source[key_start:token.start_mark.index].encode("utf-16-le")) // 2 > MAX_KEY:
                        fail(token, f"a key holds at most {MAX_KEY} characters up to its colon, a character beyond U+FFFF counting as two")
                    key_start = None
                    if (flows and isinstance(previous, yaml.tokens.ScalarToken) and previous.plain
                            and source[token.end_mark.index:token.end_mark.index + 1] in ("[", "{")):
                        fail(token, "after a plain key in a flow collection the value does not follow the colon directly")
                if isinstance(token, yaml.tokens.ScalarToken):
                    if token.style in ("|", ">") or token.start_mark.line != token.end_mark.line:
                        fail(token, "scalars must occupy one source line; block scalars are not allowed")
                    # Only an escape in double quotes brings one in: written out, the reader refuses it. Two escapes that
                    # would form a pair are read as two halves, and a reader in another language cannot hold either.
                    halves = sorted({f"U+{ord(character):04X}" for character in token.value if surrogate(character)})
                    if halves:
                        fail(token, "an escape names half of a surrogate pair (" + ", ".join(halves) + "), which is no Unicode text; "
                                    "a character beyond U+FFFF is written as itself or with an eight-digit escape")
                    if token.style == '"':
                        written, at = source[token.start_mark.index:token.end_mark.index], 1
                        while at < len(written) - 1:
                            if written[at] == chr(92):
                                if written[at + 1] == "/":         # YAML 1.2 has it, YAML 1.1 does not
                                    fail(token, "the escape of a slash is not one that YAML 1.1 and YAML 1.2 share; write the slash itself")
                                at += 2
                            else:
                                at += 1
                    if token.style in ("'", '"') and source[token.end_mark.index:token.end_mark.index + 1] == "#":
                        fail(token, "a # directly after a quoted scalar begins no comment")
                    if token.plain and token.value == "-" and flows and not isinstance(scanned(scanner.peek_token), yaml.tokens.ValueToken):
                        fail(token, "a lone - is no entry of a flow list and no value in a flow mapping")
                previous = token
        finally:
            scanner.dispose()
        node = yaml.compose(source, Loader=yaml.SafeLoader)
        if not isinstance(node, yaml.MappingNode):
            raise FrontmatterError("line 2: frontmatter must be a field mapping")
        if node.flow_style:
            fail(node, "the mapping of fields is a block mapping, not a flow mapping")

        def inspect(current, level=1):
            # The scan above counts a list that stands under its key without indentation as no level of its own,
            # so the levels are counted here once more, on the collections themselves.
            if not isinstance(current, yaml.ScalarNode) and level > MAX_DEPTH:
                fail(current, TOO_DEEP)
            if isinstance(current, yaml.MappingNode):
                for key, value in current.value:
                    inspect(key, level + 1)
                    inspect(value, level + 1)
            elif isinstance(current, yaml.SequenceNode):
                for child in current.value:
                    inspect(child, level + 1)
            elif current.style is None:
                value = current.value
                # an integer of more than sixteen digits exceeds the bound; it is refused before it is built
                if INTEGER.fullmatch(value) and len(value) - value.startswith("-") > 16:
                    fail(current, f"frontmatter numbers must not exceed {MAX_NUMBER} in absolute value")
                if value in ("true", "false", "null", "~", "") or INTEGER.fullmatch(value) or DECIMAL.fullmatch(value):
                    return
                # the closed list of specification 3.7; what the YAML 1.1 reader of the tools types is in it, and a
                # value that it types otherwise than as a string is refused all the same
                if must_quote(value) or current.tag != "tag:yaml.org,2002:str":
                    fail(current, "ambiguous plain scalar must be quoted")
        inspect(node)
        result = yaml.load(source, Loader=Loader)

        def finite(value):
            if type(value) is float and not math.isfinite(value):
                raise FrontmatterError("frontmatter numbers must be finite")
            if type(value) in (int, float) and abs(value) > MAX_NUMBER:
                raise FrontmatterError(f"frontmatter numbers must not exceed {MAX_NUMBER} in absolute value")
            if isinstance(value, dict):
                for key, child in value.items():
                    finite(key)
                    finite(child)
            if isinstance(value, list):
                for child in value:
                    finite(child)
        finite(result)
        return result
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        line = mark.line + 2 if mark else 2
        raise FrontmatterError(f"line {line}: invalid YAML frontmatter") from exc


def holds(folder: Path, relative: str) -> bool:
    """Whether a package holds a file at `relative`, a path whose segments are joined by slashes, under exactly these
    names. Each segment is looked up among the names that its folder lists, letter case included: a file system that
    takes aiap.md for AIAP.md is not asked whether the file is there (specification 3.8)."""
    current = folder
    for part in relative.split("/"):
        current = current / part
        if not present(current):
            return False
    return current.is_file()


def load_metadata(folder: Path) -> dict[str, Any]:
    path = folder / "AIAP.md"
    if not present(path):                                    # a file named aiap.md is no AIAP.md (specification 3.8)
        raise FileNotFoundError("AIAP.md is missing: " + folder.name)
    regular(path)
    if path.resolve().parent != folder.resolve():
        raise ValueError("AIAP.md resolves outside its program")
    with path.open(encoding="utf-8", newline="") as stream:           # preserve source line endings for the parser
        return parse_frontmatter(stream.read())


def load_skill(target: Path) -> tuple[Path, list[Any]]:
    folder = target if target.is_dir() else target.parent
    path = folder / "main.aisop.json" if target.is_dir() else target
    # main.aisop.json under exactly that name (specification 3.8): Main.aisop.json is no program file, whatever the
    # file system takes it for
    if target.is_dir() and not holds(folder, "main.aisop.json"):
        raise FileNotFoundError("main.aisop.json is missing: " + folder.name)
    regular(path)
    if path.name != "main.aisop.json" or path.resolve().parent != folder.resolve():
        raise ValueError("Expected the same-folder main.aisop.json")
    doc = strict_json_loads(path.read_text(encoding="utf-8-sig"))
    if (not isinstance(doc, list) or len(doc) != 2 or any(not isinstance(x, dict) for x in doc)
            or [x.get("role") for x in doc] != ["system", "user"]
            or any(not isinstance(x.get("content"), dict) for x in doc)):
        raise ValueError("Expected exactly two system/user messages with object content")
    return folder.resolve(), doc


def is_nested(folder: Path, boundary: Path | None = None) -> bool:
    """Whether a program lies in the package of another program, which makes it a nested program (specification
    3.8, 10.1, 28). The folder of a program is named <name>_aiap and holds an AIAP.md; a folder of another name above
    it is no program, whatever it holds, so a program is the same program wherever its folder is kept. In a search,
    nothing above `boundary` is asked.

    A copy kept in a record folder, a folder whose name begins with a dot, is neither a module nor a nested program
    (specification 3.8): given to a tool on its own, it is a top-level program, and no folder above the record folder
    is asked. A file named aiap.md is no AIAP.md: the name is looked up as the folder lists it."""
    for parent in folder.resolve().parents:
        if parent.name.startswith("."):
            return False
        if parent.name.endswith("_aiap") and holds(parent, "AIAP.md"):
            return True
        if boundary is not None and parent == boundary.resolve():
            break
    return False


def is_alias(path: Path) -> bool:
    """A symbolic link, or on Windows any other reparse point such as a junction."""
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)


def nested_program_dirs(folder: Path) -> list[Path]:
    """The nested programs of a program, however deep: the folders <name>_aiap with an AIAP.md that lie directly in a
    program folder or under its aiap_tools/ (specification 10.1). Record folders hold copies, not programs,
    and a link is not followed. The folders are walked with a loop: a thousand of them inside each other are an
    input like any other and do not use up the stack."""
    found, pending = [], [folder]
    while pending:
        current = pending.pop()
        for base in (current, current / "aiap_tools"):
            # aiap_tools/ under exactly that name (specification 3.8): a folder AIAP_TOOLS is data of the package
            if (base != current and not present(base)) or not base.is_dir() or is_alias(base):
                continue
            for child in sorted(base.iterdir()):
                if child.is_dir() and child.name.endswith("_aiap") and not child.name.startswith(".") and not is_alias(child) and holds(child, "AIAP.md"):
                    found.append(child)
                    pending.append(child)
    return found


def iter_program_dirs(target: Path) -> list[Path]:
    """The programs at a place. A program folder is that program and no other. In a folder of programs, every
    folder that holds an AIAP.md or a main.aisop.json is a program, together with its nested programs; what
    else lies inside a program folder is its data, also when it resembles a program (specification 3.8). The two
    names are looked up as a folder lists them: a folder that holds aiap.md holds no AIAP.md."""
    if target.is_file():
        return [target.parent.resolve()] if target.name == "main.aisop.json" else []
    if not target.is_dir():
        return []
    if present(target / "main.aisop.json") or present(target / "AIAP.md"):
        return [target.resolve()]
    result = set()
    base = target.resolve()
    # The refusal names the folder, relative to the target: the report of a refused target says which one it is.
    refused = lambda folder: ValueError("Discovered program resolves outside selected root: " + folder.relative_to(target).as_posix())
    pending = [target]                                         # a loop, not recursion: no depth of folders ends the tool
    while pending:
        folder = pending.pop()
        marks = [folder / name for name in ("AIAP.md", "main.aisop.json") if present(folder / name)]
        if marks:
            if any(mark.is_symlink() for mark in marks) or not folder.resolve().is_relative_to(base):
                raise refused(folder)
            result.add(folder.resolve())
            result.update(nested.resolve() for nested in nested_program_dirs(folder))
            continue
        for child in sorted(folder.iterdir()):
            if not child.is_dir() or child.name.startswith("."):
                continue
            if is_alias(child):                                # not followed; a linked program is refused, not skipped
                if present(child / "AIAP.md") or present(child / "main.aisop.json"):
                    raise refused(child)
                continue
            pending.append(child)
    return sorted(result)


def package_programs(folder: Path) -> list[Path]:
    """A program and the programs nested in its folder, however deep, the program itself first.

    A package is the program folder and everything in it (specification 3.8), and a nested program carries its
    own integrity (18.1): what is checked or written for a program is checked or written for its nested programs
    too. Record folders hold copies, not programs."""
    base = folder.resolve()
    return [base, *sorted(nested.resolve() for nested in nested_program_dirs(base))]


def package_program_dirs(target: Path) -> list[Path]:
    """The programs at a place, each followed by the programs nested in it; no folder twice."""
    folders: list[Path] = []
    for program in iter_program_dirs(target):
        for folder in package_programs(program):
            if folder not in folders:
                folders.append(folder)
    return folders


TOOL_DIR = re.compile(r"[a-z0-9]+_tools\Z")


def is_pattern_g(metadata: dict[str, Any], folder: Path | None = None) -> bool:
    """Whether a program is a Pattern G program (specification 9): its `pattern` names G, or its folder holds a tool
    directory, a folder directly in it named <type>_tools under exactly that name that is not a link. Every rule for a
    Pattern G program holds for both; the checker also fails the second when its `pattern` does not name G."""
    pattern = metadata.get("pattern")
    if isinstance(pattern, str) and "G" in pattern.split("+"):
        return True
    if folder is None or not folder.is_dir():
        return False
    return any(TOOL_DIR.match(entry.name) and entry.is_dir() and not is_alias(entry) for entry in folder.iterdir())


def required_paths(metadata: dict[str, Any], folder: Path | None = None) -> list[str]:
    """The files `integrity` must list when present: main, every declared module, the MCP manifest of Pattern G."""
    paths = ["main.aisop.json"]
    modules = metadata.get("modules")
    for row in modules if isinstance(modules, list) else ():
        if isinstance(row, dict) and isinstance(row.get("file"), str) and row["file"] not in paths:
            paths.append(row["file"])
    if is_pattern_g(metadata, folder):
        paths.append("mcp_tools/mcp_server.json")
    return paths


NOT_LISTED = ("AIAP.md", "SKILL.md", "identity.jws", "insights.json")


def path_problem(folder: Path, name: Any, reserved: tuple[str, ...] = NOT_LISTED) -> str | None:
    """Why a path may not be listed in `integrity` (or, with reserved=(), in a file-hash list), or None when it may."""
    if not isinstance(name, str) or not name:
        return "path must be a non-empty string"
    parts = name.split("/")
    # A colon names a drive or a data stream on Windows, in any segment (specification 18.1, 9)
    if "\\" in name or name.startswith("/") or any(":" in part or part in ("", ".", "..") for part in parts):
        return "path must be relative, use forward slashes and have no empty segment and no . or .. segment"
    if name in reserved:
        return "AIAP.md, SKILL.md, identity.jws and insights.json are not listed in integrity"
    current, record = folder, False
    for index, part in enumerate(parts):
        try:
            # A segment is looked up among the names that its folder lists, which are compared exactly: a file system
            # that takes two spellings for one name is not asked whether the path exists (specification 3.8).
            if part not in {entry.name for entry in current.iterdir()}:
                return "listed file is missing"
            current = current / part
            info = current.lstat()
        except OSError:
            return "listed file is missing"
        if current.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
            return "path leads through a symbolic link"
        record = record or part.startswith(".")                # a record folder holds copies, not programs (specification 3.8)
        if index < len(parts) - 1 and not record and part.endswith("_aiap") and holds(current, "AIAP.md"):
            return "file belongs to a nested program, which carries its own integrity"
    return None if current.is_file() else "listed path is not a regular file"


def integrity_report(target: Path, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
    """Compute the SHA-256 of each file `integrity` must or does list, and compare with the declaration."""
    folder = target if target.is_dir() else target.parent
    metadata = load_metadata(folder) if metadata is None else metadata
    declared = metadata.get("integrity")
    present = "integrity" in metadata
    required = required_paths(metadata, folder)
    problems, computed = [], {}
    if present and not isinstance(declared, dict):
        problems.append("integrity must be a mapping from file path to SHA-256")
    listed = list(declared) if isinstance(declared, dict) else []
    for name in required + [x for x in listed if x not in required]:
        problem = path_problem(folder, name)
        if problem is None:
            computed[name] = hashlib.sha256((folder / name).read_bytes()).hexdigest()
        elif name in listed:                                   # a required path that is not listed is reported once, below
            problems.append(f"{name}: {problem}")
    for name in listed:
        value = declared[name]
        if not isinstance(value, str) or not HASH_RE.fullmatch(value):
            problems.append(f"{name}: value must be 64 lowercase hexadecimal characters")
        elif name in computed and computed[name] != value:
            problems.append(f"{name}: file differs from its declared SHA-256")
    if isinstance(declared, dict):
        problems.extend(f"{name}: required entry is absent" for name in required if name not in declared)
    return {"integrity": computed, "required": required, "declared": declared, "declaration_present": present,
            "matches": None if not present else not problems, "problems": problems,
            "scope": "Listed files only. AIAP.md is never covered; integrity is not trust."}


def integrity_block(values: dict[str, str]) -> list[str]:
    """The field as frontmatter lines. Values are quoted so that none can be read as a number (specification 3.7)."""
    lines = ["integrity:"]
    for name, digest in values.items():
        plain = PLAIN_KEY.match(name) and name.lower() not in ("true", "false", "null", "yes", "no", "on", "off", "y", "n")
        lines.append(f'  {name if plain else json.dumps(name, ensure_ascii=False)}: "{digest}"')
    return lines


UNCHANGED = ("AIAP.md is not changed: the tool replaces integrity and governance_hash line by line, "
             "which in this head would change what the head says")


def integrity_text(folder: Path, values: dict[str, str]) -> str:
    """The text of AIAP.md with `values` as its `integrity` and without governance_hash, which the field replaced.

    The head is changed by lines. Before anything is written, the new head is read as every reader reads it, and it
    must hold the values of the old one with only these two fields changed. A head that 3.7 allows but that cannot
    be changed so by lines, such as one in which the field is a quoted key or that is indented as a whole, is
    refused, and AIAP.md is left as it was (specification 18.3)."""
    lines = (folder / "AIAP.md").read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if "---" not in lines[1:]:
        raise ValueError(UNCHANGED)
    end = lines.index("---", 1)
    kept, skipping = [], False
    for line in lines[1:end]:
        if line.startswith(("integrity:", "governance_hash:")):
            skipping = line.startswith("integrity:")
            continue
        if skipping and (line.startswith((" ", "\t")) or not line.strip()):
            continue
        skipping = False
        kept.append(line)
    text = "\n".join(lines[:1] + kept + integrity_block(values) + lines[end:])
    wanted = {key: value for key, value in load_metadata(folder).items() if key not in ("integrity", "governance_hash")}
    try:
        same = parse_frontmatter(text) == {**wanted, "integrity": values}
    except FrontmatterError:
        same = False
    if not same:
        raise ValueError(UNCHANGED)
    return text


def integrity_to_write(target: Path) -> dict[str, Any]:
    """The report of a program whose `integrity` can be written, with the new text of AIAP.md as "text"; refused
    with the reasons when it cannot, before anything is written."""
    folder = target if target.is_dir() else target.parent
    report = integrity_report(folder)
    stale = ("differs from its declared SHA-256", "required entry is absent", "value must be 64 lowercase hexadecimal characters",
             "integrity must be a mapping from file path to SHA-256")
    failures = [p for p in report["problems"] if not p.endswith(stale)]
    failures += [f"{name}: required file is missing or may not be listed" for name in report["required"]
                 if name not in report["integrity"] and not any(p.startswith(name + ": ") for p in failures)]
    if failures:
        raise ValueError("; ".join(failures))
    return {**report, "text": integrity_text(folder, report["integrity"])}


def write_integrity(target: Path) -> dict[str, str]:
    """Write the `integrity` field of AIAP.md: the required files and any other file already listed."""
    folder = target if target.is_dir() else target.parent
    report = integrity_to_write(folder)
    write_generated_text(folder / "AIAP.md", report["text"])
    check = integrity_report(folder)
    if check["matches"] is not True:                    # the field that was written is found, and it verifies
        raise ValueError("written integrity does not verify: " + ("; ".join(check["problems"]) or "AIAP.md declares no integrity"))
    return report["integrity"]


def main(argv=None) -> int:
    prepare_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="a program folder, which is taken with the programs nested in it, or a folder that contains program folders")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="print the report as JSON")
    mode.add_argument("--check", action="store_true", help="fail when a declared integrity does not verify, or a nested program "
                                                           "or a Pattern G program declares none")
    mode.add_argument("--write", action="store_true", help="write the integrity field into AIAP.md")
    args = parser.parse_args(argv)
    try:
        target = Path(args.target)
        folders = package_program_dirs(target)                 # a program is taken with the programs nested in it
        if not folders:
            raise ValueError("No AIAP programs found")
        if args.write:
            for folder in folders:                             # refused before anything is written, in any program
                try:
                    integrity_to_write(folder)
                except ValueError as exc:
                    raise ValueError(f"{folder}: {exc}") from None
            for folder in folders:
                values = write_integrity(folder)
                say(f"wrote integrity for {len(values)} file(s): {folder}")
            return 0
        status, reports = 0, []
        for folder in folders:
            metadata = load_metadata(folder)
            report = integrity_report(folder, metadata)
            reports.append({"program": str(folder), **report})
            if args.check:
                # a nested program and a Pattern G program declare integrity (specification 18.2), and the checker fails
                # one that does not (AIAP_E_SUB_AIAP_INTEGRITY, AIAP_E_PATTERN_G)
                needs = None if report["matches"] is not None else "a nested program" if is_nested(folder) \
                    else "a Pattern G program" if is_pattern_g(metadata, folder) else None
                required = needs is not None
                for problem in report["problems"] + ([f"integrity is not declared, and {needs} requires it (specification 18.2)"] if required else []):
                    say(f"FAIL {folder} {problem}")
                say(("PASS" if report["matches"] else "FAIL" if report["matches"] is False or required else "not declared") + f" {folder}")
                status |= report["matches"] is False or required
            elif not args.json:
                if len(folders) > 1:
                    say(f"# {folder}")
                for line in integrity_block(report["integrity"]):
                    say(line)
        if args.json:
            print(as_json(reports[0] if len(reports) == 1 else reports))
        return status
    except (OSError, ValueError, TypeError) as exc:
        say(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
