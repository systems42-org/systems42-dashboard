"""Metamodel 0.8 to 0.9: the inbox and the archive replace raw/ (DR-054).

    sys42/spec/raw/            ->  sys42/spec/inbox/
    sys42/spec/raw/captured/   ->  sys42/spec/archive/captured/
    sys42/spec/raw/sources/    ->  sys42/spec/archive/sources/
    sys42/spec/raw/assets/     ->  removed when it holds only .gitkeep,
                                   else sys42/spec/archive/assets/ (reported)

`rewrite` repoints links and `origin:` fields. It never edits decision
records (they stay as written, DR-054 maps the paths), files in the inbox or
captured originals. Running text that still names raw/ is reported.

Frozen: never change this file after its release. Standard library only;
it imports nothing from sys42/method/scripts/ (DR-053, migrations/README.md).
"""
import json
import re
import sys
from pathlib import Path

SPEC = "sys42/spec"
OLD = {"captured": "raw/captured", "sources": "raw/sources", "assets": "raw/assets"}

# A link target or a wikilink that names a path through raw/.
WIKILINK_SOURCE = re.compile(r"\[\[(?:[^\]\[|#\n]*/)?raw/sources/(SRC-)")
WIKILINK_PATH = re.compile(r"(\[\[(?:[^\]\[|#\n]*/)?)raw/([^\]\[|#\n]*)")
MD_LINK = re.compile(r"(\]\()([^)\s]+)(\))")
SEGMENT = re.compile(r"(^|/)raw/(captured|sources|assets)/")
INBOX = re.compile(r"(^|/)raw/")
ORIGIN = re.compile(r"(?m)^(origin:[ \t]*[\"']?)((?:sys42/spec/)?)raw/captured/")
INDEX_ORIGIN = re.compile(r"(Origin: `)((?:sys42/spec/)?)raw/captured/")
LEFT = re.compile(r"(?<![\w.-])raw/")
DELIVERY = re.compile(r"(?m)^delivery:[ \t]*(implemented|partial)[ \t]*$")


def only_gitkeep(folder):
    return all(p.name == ".gitkeep" for p in folder.rglob("*") if p.is_file())


def has_files(folder):
    return folder.is_dir() and any(p.is_file() for p in folder.rglob("*"))


def relink(target):
    """A relative link target through raw/, pointed at the new place."""
    if re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", target):
        return target  # a URL: a human decides (blob/main links break, permalinks do not)
    target = SEGMENT.sub(lambda m: f"{m[1]}archive/{m[2]}/", target)
    return INBOX.sub(lambda m: f"{m[1]}inbox/", target)


def rewrite_text(text, index=False, record=False):
    text = WIKILINK_SOURCE.sub(r"[[\1", text)  # a source record is linked by its file name alone
    text = WIKILINK_PATH.sub(lambda m: m[1] + relink("raw/" + m[2]), text)
    text = MD_LINK.sub(lambda m: m[1] + relink(m[2]) + m[3], text)
    if record:
        text = ORIGIN.sub(r"\1\2archive/captured/", text)
    if index:
        text = INDEX_ORIGIN.sub(r"\1\2archive/captured/", text)
    return text


def pages(spec, sources):
    """(path, kind) of every file rewrite may edit: never decision records, inbox or originals."""
    found = []
    index = spec / "index.md"
    if index.is_file():
        found.append((index, "index"))
    wiki = spec / "wiki"
    if wiki.is_dir():
        found += [(p, "page") for p in sorted(wiki.rglob("*.md"))
                  if p.relative_to(wiki).parts[0] != "decisions"]
    if sources.is_dir():
        found += [(p, "record") for p in sorted(sources.glob("*.md"))]
    return [(p, kind) for p, kind in found if p.is_file() and not p.is_symlink()]


def read(path):
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None


def plan(root):
    spec = root / SPEC
    raw, inbox, archive = spec / "raw", spec / "inbox", spec / "archive"
    result = {"moves": [], "decide": [], "blocked": []}
    if not raw.exists():
        return result  # already moved, or no spec at all
    if inbox.exists() or archive.exists():
        result["blocked"].append(f"{SPEC} has raw/ and also inbox/ or archive/; "
                                 "merge them by hand into one layout first")
        return result
    for name in ("captured", "sources"):
        if (raw / name).exists():
            result["moves"].append([f"{SPEC}/raw/{name}", f"{SPEC}/archive/{name}"])
    assets = raw / "assets"
    if assets.exists() and not only_gitkeep(assets):
        result["moves"].append([f"{SPEC}/raw/assets", f"{SPEC}/archive/assets"])
        result["decide"].append(f"{SPEC}/raw/assets/ held files and moved to {SPEC}/archive/assets/: "
                                "capture them as sources or move them to sys42/custom/")
    moved = {"captured", "sources"} | ({"assets"} if not only_gitkeep(assets) else set())
    if any(has_files(p) or p.is_file() for p in raw.iterdir() if p.name not in moved):
        result["moves"].append([f"{SPEC}/raw", f"{SPEC}/inbox"])

    for path, kind in pages(spec, raw / "sources"):
        text = read(path)
        name = path.relative_to(root).as_posix().replace(f"{SPEC}/raw/sources/", f"{SPEC}/archive/sources/")
        if text is None:
            result["decide"].append(f"{name}: not UTF-8, links to raw/ not checked")
            continue
        new = rewrite_text(text, kind == "index", kind == "record")
        if kind == "record" and re.search(r"(?m)^origin:[ \t]*[\"']?(?:sys42/spec/)?raw/", new):
            result["decide"].append(f"{name}: origin: names a file in raw/ outside raw/captured/")
        elif LEFT.search(new):
            result["decide"].append(f"{name}: still names raw/ in its text")
        if new != text and DELIVERY.search(text):
            result["decide"].append(f"{name}: has an implementation claim and its links changed; "
                                    "run delivery.py and confirm the drift")
    custom = root / "sys42/custom"
    if custom.is_dir():
        for path in sorted(custom.rglob("*")):
            if path.is_file() and path.suffix in (".md", ".yaml", ".yml", ".txt") and LEFT.search(read(path) or ""):
                result["decide"].append(f"{path.relative_to(root).as_posix()}: names raw/; "
                                        "the inbox is sys42/spec/inbox/, the archive sys42/spec/archive/")
    return result


def rewrite(root):
    spec = root / SPEC
    for path, kind in pages(spec, spec / "archive/sources"):
        text = read(path)
        if text is None:
            continue
        new = rewrite_text(text, kind == "index", kind == "record")
        if new != text:
            path.write_bytes(new.encode("utf-8"))
    assets = spec / "inbox/assets"
    if assets.is_dir() and only_gitkeep(assets):
        for path in sorted(assets.rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
        assets.rmdir()
    for folder in ("inbox", "archive/captured", "archive/sources"):
        if not (spec / folder).is_dir():
            (spec / folder).mkdir(parents=True)
            (spec / folder / ".gitkeep").write_bytes(b"")


def main():
    command, root = sys.argv[1], Path(sys.argv[2])
    if command == "plan":
        print(json.dumps(plan(root), indent=2))
    elif command == "rewrite":
        rewrite(root)
    else:
        sys.exit(f"unknown command {command!r}: expected plan or rewrite")


if __name__ == "__main__":
    main()
