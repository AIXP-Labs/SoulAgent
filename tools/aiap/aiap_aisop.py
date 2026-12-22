"""Fixed AISOP input and structure checks with restricted AIAP module discovery."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

try:
    from . import _aisop_reference as reference
except ImportError:
    import _aisop_reference as reference

AIAP_ENTRY = "RUN aisop.main"
# The name of a nested folder: the name of the nested program, in the form of specification 3.1, followed by _aiap.
NESTED_NAME = re.compile(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*_aiap\Z")
MAX_NESTED_NAME = 64 + len("_aiap")


def strict_json_loads(text):
    """Decode fresh JSON without imposing a program envelope or executing a graph."""
    try:
        value = json.loads(text, object_pairs_hook=reference._unique_json_object,
                           parse_constant=lambda _: reference._reject("AISOP_E_JSON_INPUT"))
        reference._fresh_json_tree(value)
        return value
    except (UnicodeError, ValueError, OverflowError, RecursionError):
        reference._reject("AISOP_E_JSON_INPUT")


def _read(path, boundary):
    path = Path(path)
    boundary = Path(boundary)
    if not path.resolve().is_relative_to(boundary.resolve()):
        raise ValueError("Module escapes the selected program")
    current = path
    while current != boundary:
        info = current.lstat()
        if current.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("Module path contains an alias")
        current = current.parent
    if not path.is_file():
        raise ValueError("Module must be a regular file")
    try:
        return strict_json_loads(path.read_bytes().decode("utf-8-sig"))
    except UnicodeError:
        reference._reject("AISOP_E_JSON_INPUT")


def _entry(document):
    if any(item["severity"] == "ERROR" for item in reference.check(document)):
        return False
    user = document[1]["content"]
    return user["instruction"] == AIAP_ENTRY and "main" in user["aisop"]


def present(path):
    """Whether something of exactly this name lies in its folder. Names are compared exactly, including letter case:
    a file system that takes Record.aisop.json for record.aisop.json is not asked (specification 3.8, 10.1). Every
    tool that asks whether a folder holds a member of a package asks this."""
    try:
        path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return False
    return path.name in os.listdir(path.parent)


def nested_folder(folder, entry):
    """Return the folder a sub_aiaps entry names, or None when the entry does not have the specified shape.

    The name is the nested folder's name: the name of the nested program followed by _aiap. Such a name is one
    segment of a path, so the folder lies in the program folder and nowhere else. The path is exactly ./<name>/ or
    ./aiap_tools/<name>/ (specification 9, the table of sub_aiaps). The folder is named, not looked up: whoever
    reads it looks aiap_tools/, the folder and its AIAP.md up under exactly their names (specification 3.8).
    """
    if not isinstance(entry, dict):
        return None
    name, path = entry.get("name"), entry.get("path")
    if not isinstance(name, str) or not isinstance(path, str) or not NESTED_NAME.match(name) or len(name) > MAX_NESTED_NAME:
        return None
    if path == "./" + name + "/":
        return Path(folder) / name
    if path == "./aiap_tools/" + name + "/":
        return Path(folder) / "aiap_tools" / name
    return None


def iterator_calls(document):
    """(location, target) for every call that a step of the iterator function of a map writes, to a target that is
    no graph of the file.

    Such a step is a call like any other (specification 10.1; AISOP 5.2.3), but the frozen reference does not look it
    up: it warns that it does not expand the calls of a map. AIAP looks the target up as it looks up the target of
    every other call. A call to a graph of the file is left to AISOP. The iterators are those that the map of any
    function names, an iterator's own map included; the graphs are not parsed once more to leave out the map of a
    function that no node names."""
    try:
        user = document[1]["content"]
        functions, graphs = user.get("functions"), user.get("aisop")
    except (TypeError, KeyError, IndexError, AttributeError):
        return []
    if not isinstance(functions, dict) or not isinstance(graphs, dict):
        return []
    iterators = [body["map"].get("iterator") for body in functions.values()
                 if isinstance(body, dict) and isinstance(body.get("map"), dict)]
    calls = []
    for name in dict.fromkeys(iterator for iterator in iterators if isinstance(iterator, str)):
        body = functions.get(name)
        for key, step in (body.items() if isinstance(body, dict) else ()):
            call = reference.parse_call(step) if isinstance(key, str) and reference.STEP_KEY.fullmatch(key) else None
            if call and call["target"] not in graphs:
                calls.append((f"/user/content/functions/{name}/{key}", call["target"]))
    return calls


def module_calls(folder, document):
    """The module files of the same folder that a program file calls (specification 10.1, place 2).

    AISOP checks the calls between the graphs of one file and leaves the calls between files to the protocol
    that packages them (AISOP 4.4, rule 10). The frozen reference asks its resolver about every call target
    that is not a graph of the file itself, except the calls of the iterator of a map, which are added here; the
    targets for which a module file exists are recorded here.
    """
    folder, found = Path(folder), set()

    def resolve(target):
        if present(folder / (target + ".aisop.json")):
            found.add(target)
        return True

    reference.check(document, resolver=resolve)
    for _, target in iterator_calls(document):
        resolve(target)
    return found


def check_document(folder, path, document, metadata_reader):
    """Return inherited diagnostics and separate cross-program static warnings."""
    folder, path = Path(folder), Path(path)
    nested, asked = set(), set()
    declared = None

    def listed(target):
        """The folder of the nested program the caller's sub_aiaps lists under this name, or None."""
        nonlocal declared
        if declared is None:
            try:
                rows = metadata_reader(folder).get("sub_aiaps")
            except (OSError, ValueError, TypeError, AttributeError):
                rows = None
            declared = {}
            for row in rows if isinstance(rows, list) else ():
                child = nested_folder(folder, row)
                if child is not None:
                    declared.setdefault(row["name"], child)
        return declared.get(target)

    def resolve(target):
        asked.add(target)
        module = folder / (target + ".aisop.json")
        if present(module):
            return _entry(_read(module, folder))
        child = listed(target)
        if child is None:
            return False
        marker = child / "AIAP.md"
        # aiap_tools/, the nested folder and AIAP.md, each under exactly its name (specification 3.8, 10.1)
        steps = marker.relative_to(folder).parts
        if not all(present(folder.joinpath(*steps[:count])) for count in range(1, len(steps) + 1)):
            return False
        # Establish the marker's physical boundary before parsing its YAML.
        if not marker.resolve().is_relative_to(folder.resolve()):
            return False
        current = marker
        while current != folder:
            info = current.lstat()
            if current.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
                return False
            current = current.parent
        metadata = metadata_reader(child)
        if (not isinstance(metadata, dict) or metadata.get("protocol") != "AIAP V1.0.0"
                or not isinstance(metadata.get("modules"), list)
                or not any(isinstance(row, dict) and row.get("file") == "main.aisop.json"
                           for row in metadata["modules"])):
            return False
        if not present(child / "main.aisop.json"):                 # under exactly that name (specification 3.8)
            return False
        entry = _read(child / "main.aisop.json", folder)
        if not _entry(entry):
            return False
        nested.add(target)
        return True

    inherited = reference.check(document, resolver=resolve)
    issues = []
    for item in inherited:
        warning = item["severity"] == "WARNING"
        prefix = "AISOP_W_SUBGRAPH_" if warning else "AISOP_E_SUBGRAPH_"
        suffix = item["code"][len(prefix):] if item["code"].startswith(prefix) else item["code"]
        code = ("AIAP_W_MF40_MODULE_CALL_" if warning else "AIAP_E_MF40_MODULE_CALL_") + suffix
        if item["code"] == "AISOP_E_SYS_CALL_UNKNOWN":
            code = "AIAP_E_SYSTEM_CALL"
        issues.append({
            "severity": "WARN" if warning else "FAIL",
            "code": code,
            "location": path.name + ":" + item["location"], "message": item["message"],
            "aisop_code": item["code"], "aisop_location": item["location"],
            "aisop_severity": item["severity"],
        })
    # The calls of the iterator of a map, which the reference does not look up (see iterator_calls), are looked up
    # here and reported as the reference reports the same call in the steps of a node: nothing found is TARGET, a
    # lookup that raises is RESOLVER (specification 10.1, Appendix J). A target that the reference has looked up for
    # another call is reported there already. The fields of an AISOP diagnostic are left out: AISOP did not raise it.
    looked_up, answers = set(asked), {}
    for location, target in iterator_calls(document):
        if target in looked_up:
            continue
        if target not in answers:
            try:
                answers[target] = None if resolve(target) else ("TARGET", "Consumer reports target missing")
            except Exception:                                    # as the reference takes an exception of its resolver
                answers[target] = ("RESOLVER", "Consumer resolver raised an exception")
        if answers[target]:
            issues.append({"severity": "FAIL", "code": "AIAP_E_MF40_MODULE_CALL_" + answers[target][0],
                           "location": path.name + ":" + location, "message": answers[target][1]})
    for target in sorted(nested):
        issues.append({"severity": "WARN", "code": "AIAP_W_MF40_CROSS_PROGRAM",
                       "location": path.name + ":/resolver/" + target,
                       "message": "Valid nested entry; cross-program runtime execution is not certified."})
    return issues
