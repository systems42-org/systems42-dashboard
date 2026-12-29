"""Metamodel 10 to 11: one link connects a requirement and a building block.

    building-blocks: on a requirement           ->  implemented-by:
    a requirement in drivers: of a block        ->  that block in implemented-by: of the requirement
    a goal in drivers: of a block               ->  removed, if a requirement of the block names it
    [[relation.concerns]]                       ->  [[relation.implemented-by]]
    [[projection.story-map]]                    ->  [[projection.requirements-map]]

`plan` and `rewrite` compute the same new texts. A link leaves drivers: only
when it stands on the requirement. A page that is not clear stays unchanged,
and so does what other pages say about it.

`plan` names two things more than README.md asks for: `pending`, true while
`rewrite` would change a file, and `repair`, the entries of `decide` a human
must fix because links would get lost otherwise. `install.py migrate` and
`new-project.sh sync` read them.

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
# One entry of a list: in double quotes, in single quotes, or plain.
ITEM = r"""(?:"[^"\\]*"|'[^']*'|[A-Za-z0-9][\w.-]*)"""
FLOW = rf"\[[ \t]*(?:{ITEM}(?:[ \t]*,[ \t]*{ITEM})*[ \t]*,?)?[ \t]*\]"
EMPTY = r"(?:null|~|\"\"|'')?"
VALUE = re.compile(rf"({FLOW}|{EMPTY}|{ITEM})(?:[ \t]*(?<![^ \t])(#.*))?[ \t]*")
ENTRY = re.compile(rf"([ \t]*-[ \t]+)({ITEM})[ \t]*(?:(?<=[ \t])#.*)?")
LINK = re.compile(r"\[\[([^\]\[|#]+)(?:#[^\]\[|]*)?(?:\|[^\]\[]*)?\]\]")
RENAMED = {"relation.concerns": "relation.implemented-by",
           "projection.story-map": "projection.requirements-map"}
# [[relation.concerns|text]], also with a folder before the name.
WIKILINK = re.compile(r"(\[\[(?:[^\]\[|#\n]*/)?)(relation\.concerns|projection\.story-map)(?=(?:\.md)?[\]|#])")
# [text](../../../method/metamodel/relations/relation.concerns.md), but no URL.
MD_LINK = re.compile(r"(\]\(<?(?:\.{1,2}/)+(?:[\w.-]+/)*metamodel/(?:relations|projections)/)"
                     r"(relation\.concerns|projection\.story-map)(?=\.md[)>#\s])")
NAMED = re.compile(r"(?<![\w/-])building-blocks:|relation\.concerns|projection\.story-map")
NOW = ("building-blocks:, relation.concerns or projection.story-map; they are now implemented-by:, "
       "relation.implemented-by and projection.requirements-map")
DELIVERY = re.compile(r"^delivery:[ \t]*[\"']?(implemented|partial)\b", re.M)


def has(frontmatter, key, value):
    return re.search(rf"^[\"']?{key}[\"']?[ \t]*:[ \t]*[\"']?{value}[\"']?[ \t]*(#.*)?\r?$", frontmatter, re.M)


class Field:
    """One top-level field of a frontmatter: its lines, and its entries as written.
    `entries` is None when the value is written in a way this step does not read."""

    def __init__(self, lines, start, end):
        self.start, self.end = start, end
        self.eol = "\r" if lines[start].endswith("\r") else ""
        first, *self.rows = [line.rstrip("\r") for line in lines[start:end]]
        head = re.match(r"([\"']?[\w-]+[\"']?[ \t]*:)[ \t]*(.*)", first)
        self.key = head[1]
        value = VALUE.fullmatch(head[2])
        self.comment = f"  {value[2]}" if value and value[2] else ""
        content = [row for row in self.rows if row.strip() and not row.lstrip().startswith("#")]
        found = [ENTRY.fullmatch(row) for row in content]
        # A list with one entry per line: every entry with the same indentation.
        self.block = bool(content and value and not value[1] and all(found) and len({m[1] for m in found}) == 1)
        if self.block:
            self.lead = found[0][1]
            self.entries = [m[2] for m in found]
        elif content or not value:
            self.entries = None
        elif value[1].startswith("["):
            self.entries = re.findall(ITEM, value[1])
        else:
            self.entries = [] if re.fullmatch(EMPTY, value[1]) else [value[1]]

    def without(self, dropped):
        """The field's lines without the entries at these positions."""
        kept = [e for i, e in enumerate(self.entries) if i not in dropped]
        if not (self.block and kept):
            return self.flow(kept)
        rows, number = [], -1
        for row in self.rows:
            entry = ENTRY.fullmatch(row)
            number += bool(entry)
            if not (entry and number in dropped):
                rows.append(row + self.eol)
        return [f"{self.key}{self.comment}{self.eol}", *rows]

    def plus(self, added):
        """The field's lines with these entries at the end."""
        if not self.block:
            return self.flow(self.entries + added)
        last = max(i for i, row in enumerate(self.rows) if ENTRY.fullmatch(row)) + 1
        rows = self.rows[:last] + [self.lead + e for e in added] + self.rows[last:]
        return [f"{self.key}{self.comment}{self.eol}", *(row + self.eol for row in rows)]

    def flow(self, entries):
        """One line; comment lines that stood below the field stay there."""
        rows = [row + self.eol for row in self.rows if not ENTRY.fullmatch(row)]
        return [f"{self.key} [{', '.join(entries)}]{self.comment}{self.eol}", *rows]


def fields(lines, key):
    """Every top-level field with this name; a valid page has one at most."""
    found = []
    for start, line in enumerate(lines):
        if re.match(rf"([\"']?){key}\1[ \t]*:(?:[ \t\r]|$)", line):
            end = start + 1
            while end < len(lines) - 1 and re.match(r"[ \t\r]|-[ \t]|#|$", lines[end]):
                end += 1
            while end > start + 1 and re.fullmatch(r"[ \t]*\r?|#.*", lines[end - 1]):
                end -= 1  # a blank line, or a comment at the margin, belongs to what follows
            found.append(Field(lines, start, end))
    return found


def target(entry):
    """The page an entry names: [[folder/FR-001-x|text]], FR-001-x or FR-001."""
    text = entry.strip("\"'").strip()
    link = LINK.fullmatch(text)
    return (link[1] if link else text).strip().rsplit("/", 1)[-1].removesuffix(".md")


class Page:
    def __init__(self, path, name, text):
        self.path, self.name, self.text = path, name, text
        match = FRONTMATTER.match(text)
        self.frontmatter = match[0] if match else ""
        self.lines = self.frontmatter.split("\n")
        self.changes = []  # (start, end, new lines)

    def is_a(self, type_name):
        return bool(has(self.frontmatter, "type", type_name))

    def result(self):
        lines = list(self.lines)
        for start, end, new in sorted(self.changes, reverse=True):
            lines[start:end] = new
        text = "\n".join(lines) + self.text[len(self.frontmatter):]
        for pattern in (WIKILINK, MD_LINK):
            text = pattern.sub(lambda m: m[1] + RENAMED[m[2]], text)
        return text


def linked_folder(root):
    """The wiki folder or the first folder above it that is a link, else None: its files may lie
    outside the repository, where Git cannot restore them after a failure."""
    folders = ("sys42", SPEC, f"{SPEC}/wiki")
    return next((f for f in folders if (root / f).is_symlink()), None)


def read(path):
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None


def load(root, repair, decide):
    """Every wiki page and the index; a page that is not UTF-8 is reported instead."""
    pages = []
    for path in [*sorted((root / SPEC / "wiki").rglob("*.md")), root / SPEC / "index.md"]:
        if not path.is_file() or path.is_symlink():
            continue
        name, text = path.relative_to(root).as_posix(), read(path)
        if text is not None:
            pages.append(Page(path, name, text))
            continue
        page = Page(path, name, path.read_bytes().decode("latin-1"))
        links = (page.is_a("functional-requirement") and fields(page.lines, "building-blocks")
                 or page.is_a("building-block") and fields(page.lines, "drivers"))
        (repair if links else decide).append(f"{name}: not UTF-8, not checked; save it as UTF-8")
    return pages


def migrate(root):
    """Return (pages, repair, decide); nothing is written."""
    repair, decide = [], []
    if linked_folder(root):
        return [], repair, decide
    pages = load(root, repair, decide)
    stems = {page.path.stem: page for page in pages}
    by_id = {}
    for page in pages:
        if match := re.search(r"^[\"']?id[\"']?[ \t]*:[ \t]*[\"']?([\w-]+)", page.frontmatter, re.M):
            by_id.setdefault(match[1], []).append(page)

    def resolve(entry):
        name = target(entry)
        same_id = by_id.get(name, [])
        return stems.get(name) or (same_id[0] if len(same_id) == 1 else None)

    requirements = [page for page in pages if page.is_a("functional-requirement")]
    blocks = [page for page in pages if page.is_a("building-block")]
    for fr in requirements:
        old, new = fields(fr.lines, "building-blocks"), fields(fr.lines, "implemented-by")
        fr.clear = len(old) + len(new) <= 1
        fr.field = (old or new or [None])[0]
        fr.old = bool(old)
        fr.added = []
        fr.blocks = [resolve(e) for e in fr.field.entries or []] if fr.field and fr.clear else []
        if not fr.clear:
            repair.append(f"{fr.name}: has building-blocks: or implemented-by: more than once, or both; "
                          "keep one implemented-by: with every building block")

    # 1. A link that stands on the block only: the requirement gets it.
    for block in blocks:
        found = fields(block.lines, "drivers")
        block.field, block.dropped, block.goals = None, [], []
        if not found:
            continue
        if len(found) > 1 or found[0].entries is None:
            raw = "\n".join(line for f in found for line in block.lines[f.start:f.end])
            names = [resolve(m[0]) for m in LINK.finditer(raw)] + [resolve(w) for w in re.findall(r"[\w-]+", raw)]
            if any(p and (p.is_a("functional-requirement") or p.is_a("goal")) for p in names):
                repair.append(f"{block.name}: drivers: names a requirement or a goal, but stands there twice or is "
                              "written in a way this step does not read; write it as one list")
            continue
        block.field = found[0]
        for number, entry in enumerate(block.field.entries):
            page = resolve(entry)
            if page is None:
                if re.match(r"(FR|UC|GOAL)-", target(entry)):
                    decide.append(f"{block.name}: drivers: names {target(entry)}, which leads to no single page; "
                                  "correct or remove it")
            elif page.is_a("goal"):
                block.goals.append((number, page))
            elif page.is_a("functional-requirement"):
                if block in page.blocks:
                    block.dropped.append(number)
                elif page.clear and page.field and page.field.entries is None:
                    repair.append(f"{page.name}: {block.path.stem} names it in drivers:, but the field for its "
                                  "building blocks is written in a way this step does not read; write it as one list")
                elif page.clear:
                    page.added.append(f'"[[{block.path.stem}]]"')
                    page.blocks.append(block)
                    block.dropped.append(number)

    # 2. The requirements.
    for fr in requirements:
        if not fr.clear or not (fr.old or fr.added):
            continue
        if fr.field is None:
            parent = fields(fr.lines, "parent")
            at = parent[0].end if len(parent) == 1 else len(fr.lines) - 1
            eol = "\r" if fr.lines[0].endswith("\r") else ""
            fr.changes.append((at, at, [f"implemented-by: [{', '.join(fr.added)}]{eol}"]))
        else:
            start, end = fr.field.start, fr.field.end
            first, *rest = fr.field.plus(fr.added) if fr.added else fr.lines[start:end]
            first = re.sub(r"^([\"']?)building-blocks(?=\1[ \t]*:)", r"\1implemented-by", first)
            fr.changes.append((start, end, [first, *rest]))
        if fr.added and DELIVERY.search(fr.frontmatter):
            decide.append(f"{fr.name}: is delivered and now names {', '.join(target(e) for e in fr.added)} too; "
                          "run delivery.py and confirm the delivery once")

    # 3. The blocks: what stands on the requirements goes.
    for block in blocks:
        served = {resolve(e) for fr in requirements if block in fr.blocks
                  for goal in fields(fr.lines, "goal") for e in goal.entries or []}
        for number, goal in block.goals:
            if goal in served:
                block.dropped.append(number)
                decide.append(f"{block.name}: {goal.path.stem} was removed from drivers:; "
                              "a requirement of this building block names it")
            else:
                decide.append(f"{block.name}: drivers: still names {goal.path.stem}, which no requirement of this "
                              "building block names; add it to a requirement or remove it")
        if block.dropped:
            block.changes.append((block.field.start, block.field.end, block.field.without(block.dropped)))

    # 4. Old names left in running text. Decision records stay as written.
    for page in pages:
        if "/wiki/decisions/" not in page.name and getattr(page, "clear", True) and NAMED.search(page.result()):
            decide.append(f"{page.name}: still names {NOW}")
    custom = root / "sys42/custom"
    for path in sorted(custom.rglob("*")) if custom.is_dir() else []:
        if path.is_file() and path.suffix in (".md", ".yaml", ".yml", ".txt") and NAMED.search(read(path) or ""):
            decide.append(f"{path.relative_to(root).as_posix()}: names {NOW}")
    return pages, repair, decide


def plan(root):
    if link := linked_folder(root):
        return {"moves": [], "decide": [], "blocked": [
            f"{link} is a link; put the folder itself into the repository first"]}
    pages, repair, decide = migrate(root)
    return {"moves": [], "decide": repair + decide, "blocked": [], "repair": repair,
            "pending": any(page.result() != page.text for page in pages)}


def rewrite(root):
    for page in migrate(root)[0]:
        if (new := page.result()) != page.text:
            page.path.write_bytes(new.encode("utf-8"))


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
