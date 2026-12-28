"""Test wikis for the use case diagrams (FR-083, FR-084) and the requirements
map (test_requirements_map.py). Not a test itself.

`make_repo(pages)` builds a small repository on metamodel 10 from this
repository's metamodel and the given pages. `BOOKSHOP` and `BLOCKS` are the two
wikis that FR-082's success metric describes.
"""
import re
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDERS = {"FR": ("functional-requirements", "functional-requirement"), "STK": ("stakeholders", "stakeholder"),
           "EIF": ("external-interfaces", "external-interface"), "BB": ("building-blocks", "building-block"),
           "CTX": ("context", "context"), "GOAL": ("goals", "goal"), "RDM": ("roadmap", "roadmap-entry")}


def page(id_: str, title: str, status: str = "draft", **fields) -> tuple[str, str, str, dict]:
    return id_, title, status, fields


def use_case(id_: str, title: str, level: str = "sea", scope: str = "CTX-001", primary: str = "",
             supporting: tuple = (), parent: tuple = (), status: str = "draft", stereotype: str = "use-case"):
    return page(id_, title, status, stereotype=stereotype, level=level,
                parent=[f"[[{p}]]" for p in parent],
                **{"primary-actor": f"[[{primary}]]" if primary else None,
                   "supporting-actors": [f"[[{s}]]" for s in supporting],
                   "use-case-scope": f"[[{scope}]]" if scope else None})


PEOPLE = [page("CTX-001", "Bookshop context"), page("STK-001", "Shopper", nature="person"),
          page("STK-002", "Bookseller"), page("STK-003", "Publisher", nature="organization"),
          page("EIF-001", "Payment provider"), page("BB-001", "Shop"), page("BB-002", "Warehouse")]

# one kite with three use cases below it, all for the whole system
BOOKSHOP = PEOPLE + [
    use_case("FR-001", "Buy books", level="kite", primary="STK-001"),
    use_case("FR-002", "Order a book", primary="STK-001", supporting=("EIF-001",), parent=("FR-001",)),
    use_case("FR-003", "Track an order", primary="STK-001", parent=("FR-001",)),
    use_case("FR-004", "Answer a question", primary="STK-002", parent=("FR-001",))]

# every use case belongs to one of two building blocks
BLOCKS = PEOPLE + [
    use_case("FR-001", "Pack a parcel", scope="BB-002", primary="BB-001", supporting=("STK-003",)),
    use_case("FR-002", "Search the shop", scope="BB-001", primary="STK-001"),
    use_case("FR-003", "Fill the basket", scope="BB-001", primary="STK-001", supporting=("BB-002", "EIF-001"))]


def write(repo: Path, pages: list) -> None:
    """Replace the wiki of `repo` with `pages`."""
    wiki = repo / "sys42" / "spec" / "wiki"
    shutil.rmtree(wiki, ignore_errors=True)
    for id_, title, status, fields in pages:
        folder, type_ = FOLDERS[id_.split("-")[0]]
        (wiki / folder).mkdir(parents=True, exist_ok=True)
        lines = [f"id: {id_}", f"type: {type_}", f"title: {title!r}", f"status: {status}",
                 "created: 2026-12-24", "updated: 2026-12-24", "sources: []", "related: []", "tags: []"]
        lines += [f"{k}: {'' if v is None else repr(v)}" for k, v in fields.items()]
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40]
        (wiki / folder / f"{id_}-{slug}.md").write_text(
            "---\n" + "\n".join(lines) + f"\n---\n\n# {title}\n", encoding="utf-8")


def set_version(repo: Path, version: str) -> None:
    (repo / "sys42/method/metamodel/metamodel-version.md").write_text(
        f'---\nversion: "{version}"\n---\n\n# Metamodel version\n', encoding="utf-8")


def make_repo(pages: list, version: str = "10", system_name: str = "Bookshop") -> Path:
    repo = Path(tempfile.mkdtemp())
    shutil.copytree(ROOT / "sys42/method/metamodel", repo / "sys42/method/metamodel")
    shutil.copytree(ROOT / "sys42/method/anchors", repo / "sys42/method/anchors")
    (repo / "sys42/sys42.yaml").write_text(f"system_name: {system_name}\n", encoding="utf-8")
    set_version(repo, version)
    write(repo, pages)
    return repo
