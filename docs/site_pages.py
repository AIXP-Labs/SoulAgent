"""MkDocs hook: shows this repository's own documents as the pages of the site, so no text is kept twice.

mkdocs.yml lists each page and its document under extra.repo_pages. The documents keep links that work on GitHub:
here a link to a document that is also a page goes to that page, and a link to any other file or folder of the
repository goes to GitHub. A link to something that does not exist is left alone, and the strict build stops at it.
"""
import posixpath
import re
from pathlib import Path

from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parent.parent
CODE_BLOCK = re.compile(r" {0,3}```")
# [text](target#anchor), but not a web address, an absolute path or an anchor of the same page
LINK = re.compile(r"\]\((?![a-z][a-z0-9+.-]*:|[/#])([^)\s#]+)(#[^)\s]*)?\)", re.I)


def on_config(config):
    config.watch.extend(str(ROOT / document) for document in config.extra["repo_pages"].values())
    return config


def on_files(files, config):
    for page, document in config.extra["repo_pages"].items():
        files.append(File.generated(config, page, abs_src_path=str(ROOT / document)))
    return files


def on_page_markdown(markdown, page, config, files):
    documents = config.extra["repo_pages"]
    pages = {document: uri for uri, document in documents.items()}
    here = page.file.src_uri
    folder = posixpath.dirname(documents[here])

    def rewrite(match):
        target = posixpath.normpath(posixpath.join(folder, match[1]))
        anchor = match[2] or ""
        if target in pages:
            return f"]({posixpath.relpath(pages[target], posixpath.dirname(here) or '.')}{anchor})"
        if target.startswith("..") or not (ROOT / target).exists():
            return match[0]
        kind = "tree" if (ROOT / target).is_dir() else "blob"
        return f"]({config.repo_url}/{kind}/main/{target}{anchor})"

    lines, in_code = [], False
    for line in markdown.split("\n"):
        if CODE_BLOCK.match(line):
            in_code = not in_code
        lines.append(line if in_code else LINK.sub(rewrite, line))
    return "\n".join(lines)
