"""Metamodel 9 to 10: a use case names its scope in use-case-scope:.

    scope-building-block:  ->  use-case-scope:   (the value stays as it is)

`rewrite` renames the field in the frontmatter of every use case and changes
nothing else. A use case is recognized by its `type:` and `stereotype:`, not by
its ID, because migrated use cases keep UC-NNN. The other changes of
metamodel 10, `supporting-actors:` and the wider `primary-actor:`, need no
rewrite. Decision records and captured sources stay as written; everything
else that still names the old field is reported.

Frozen: after its release, this file normally stays unchanged; README.md names
the exceptions. Standard library only; it imports nothing from
sys42/method/scripts/.
"""
import json
import re
import sys
from pathlib import Path

SPEC = "sys42/spec"
FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n.*?^---[ \t]*\r?$", re.S | re.M)
# A YAML key may stand in quotes.
OLD = re.compile(r"^([\"']?)scope-building-block(?=\1[ \t]*:)", re.M)
NEW = re.compile(r"^([\"']?)use-case-scope\1[ \t]*:", re.M)
# The field's name, but not a page name that ends in it (DT-010-scope-building-block).
NAMED = re.compile(r"(?<![\w-])scope-building-block(?![\w-])")


def has(frontmatter, key, value):
    return re.search(rf"^[\"']?{key}[\"']?[ \t]*:[ \t]*[\"']?{value}[\"']?[ \t]*(#.*)?\r?$", frontmatter, re.M)


def rewrite_text(text):
    """The text with the field renamed, or unchanged when that is not clear."""
    match = FRONTMATTER.match(text)
    if not match:
        return text
    frontmatter = match[0]
    if not (has(frontmatter, "type", "functional-requirement") and has(frontmatter, "stereotype", "use-case")):
        return text
    if len(OLD.findall(frontmatter)) != 1 or NEW.search(frontmatter):
        return text
    return OLD.sub(r"\1use-case-scope", frontmatter) + text[match.end():]


def linked_folder(root):
    """The wiki folder or the first folder above it that is a link, else None: its files may lie
    outside the repository, where Git cannot restore them after a failure."""
    folders = ("sys42", SPEC, f"{SPEC}/wiki")
    return next((f for f in folders if (root / f).is_symlink()), None)


def pages(root):
    """Every wiki page but the decision records, which stay as written."""
    wiki = root / SPEC / "wiki"
    if linked_folder(root):
        return []
    return [p for p in sorted(wiki.rglob("*.md")) if p.is_file() and not p.is_symlink()
            and p.relative_to(wiki).parts[0] != "decisions"] if wiki.is_dir() else []


def read(path):
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None


def plan(root):
    if link := linked_folder(root):
        return {"moves": [], "decide": [], "blocked": [
            f"{link} is a link; put the folder itself into the repository first"]}
    decide = []
    for path in pages(root):
        name = path.relative_to(root).as_posix()
        text = read(path)
        if text is None:
            decide.append(f"{name}: not UTF-8, not checked for scope-building-block:")
            continue
        new = rewrite_text(text)
        frontmatter = FRONTMATTER.match(new)
        if frontmatter and OLD.search(frontmatter[0]):
            decide.append(f"{name}: scope-building-block: was not renamed, because the page is no use case "
                          "or has the field twice or use-case-scope: too; keep one use-case-scope:")
        elif NAMED.search(new):
            decide.append(f"{name}: still names scope-building-block; the field is now use-case-scope")
    custom = root / "sys42/custom"
    if custom.is_dir():
        for path in sorted(custom.rglob("*")):
            if path.is_file() and path.suffix in (".md", ".yaml", ".yml", ".txt") and NAMED.search(read(path) or ""):
                decide.append(f"{path.relative_to(root).as_posix()}: names scope-building-block; "
                              "the field is now use-case-scope")
    return {"moves": [], "decide": decide, "blocked": []}


def rewrite(root):
    for path in pages(root):
        text = read(path)
        if text is not None and (new := rewrite_text(text)) != text:
            path.write_bytes(new.encode("utf-8"))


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
