"""The detail diagram of a requirement (FR-090). No pytest.

Its own temporary vault: an epic with a feature and a story, a requirement
outside the hierarchy, building blocks that some of them name in
`implemented-by:`, use cases and a big epic. The diagram on a requirement's page draws what is below
it and its own building blocks, and lists the same pages as text links
(QR-001). With more than 15 requirements below, it draws the direct children
and says how many more there are.

Run from the dashboard dir:
    .venv/bin/python tests/test_fr_detail_diagram.py
"""
import contextlib
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

_tmp = Path(tempfile.mkdtemp())
_wiki = _tmp / "wiki"
for _f in ("functional-requirements", "building-blocks", "decisions"):
    (_wiki / _f).mkdir(parents=True)
os.environ["WIKI_DIR"] = str(_wiki)
os.environ["WIKI_CONFIG"] = str(_tmp / "wiki.yaml")
os.environ["RAW_SOURCES_DIR"] = str(_tmp / "sources")
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

HEAD = ("---\nid: {id}\ntype: {type}\ntitle: {title}\nstatus: draft\ncreated: 2026-11-21\n"
        "updated: 2026-11-21\nsources: []\nrelated: []\ntags: []\n{extra}---\n\n# {title}\n")


def _fr(stem, title, level, *parents, stereotype="agile", blocks=(), status="draft"):
    extra = f"stereotype: {stereotype}\nlevel: {level}\npriority: Should\n"
    extra += "parent: [" + ", ".join(f'"[[{p}]]"' for p in parents) + "]\n"
    if blocks:
        extra += "implemented-by: [" + ", ".join(f'"[[{b}]]"' for b in blocks) + "]\n"
    (_wiki / "functional-requirements" / f"{stem}.md").write_text(
        HEAD.format(id=stem[:6], type="functional-requirement", title=title, extra=extra)
        .replace("status: draft", f"status: {status}"), encoding="utf-8")


def _driven(folder, type_, stem, title, drivers):
    links = ", ".join(f'"[[{d}]]"' for d in drivers)
    (_wiki / folder / f"{stem}.md").write_text(
        HEAD.format(id=stem[:6], type=type_, title=title, extra=f"drivers: [{links}]\n"), encoding="utf-8")


_fr("FR-001-lend-books", "Lend books", "epic", blocks=["BB-001-desk", "BB-002-scanner"])
_fr("FR-002-check-out", "Check out", "feature", "FR-001-lend-books")
_fr("FR-003-scan-a-book", "Scan a book", "story", "FR-002-check-out", blocks=["BB-002-scanner"])
_fr("FR-004-remind-readers", "Remind readers", "feature", "FR-001-lend-books")
# no parent: outside the hierarchy
_fr("FR-005-print-a-label", "Print a label", "story", blocks=["BB-003-printer"])

_driven("building-blocks", "building-block", "BB-001-desk", "Desk", [])
_driven("building-blocks", "building-block", "BB-002-scanner", "Scanner", [])
_driven("building-blocks", "building-block", "BB-003-printer", "Printer", [])
# only wikis before metamodel 11 link a block this way
_driven("building-blocks", "building-block", "BB-004-archive", "Archive", ["FR-003-scan-a-book"])
# a decision driven by the epic is no building block: it stays out of the diagram
_driven("decisions", "decision-record", "DR-001-one-desk", "One desk", ["FR-001-lend-books"])

# use cases: a summary with two use cases below it, one of them refined by a story
_fr("FR-010-buy-a-book", "Buy a book", "kite", stereotype="use-case")
_fr("FR-011-order-a-book", "Order a book", "sea", "FR-010-buy-a-book", stereotype="use-case")
_fr("FR-012-view-an-order", "View an order", "sea", "FR-010-buy-a-book", stereotype="use-case")
_fr("FR-013-pay", "Pay", "story", "FR-011-order-a-book")
_fr("FR-014-old-way", "Old way", "sea", "FR-010-buy-a-book", stereotype="use-case", status="deprecated")

# a big epic: two features, 15 requirements below it, one of them below both features
_fr("FR-020-run-the-shop", "Run the shop", "epic")
_fr("FR-021-stock", "Stock", "feature", "FR-020-run-the-shop")
_fr("FR-022-sales", "Sales", "feature", "FR-020-run-the-shop")
_fr("FR-023-both", "Both", "story", "FR-021-stock", "FR-022-sales")
for _n in range(24, 36):
    _fr(f"FR-0{_n}-story", f"Story {_n}", "story", "FR-021-stock")

# two features that name each other as parent, below no epic
_fr("FR-040-chicken", "Chicken", "feature", "FR-041-egg")
_fr("FR-041-egg", "Egg", "feature", "FR-040-chicken")

import app  # noqa: E402
import metamodel  # noqa: E402
import project.requirements  # noqa: E402

_REAL = metamodel.METAMODEL_DIR


@contextlib.contextmanager
def _version(number):
    """The real metamodel, declared as version `number`."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "metamodel"
        shutil.copytree(_REAL, copy)
        (copy / "metamodel-version.md").write_text(f'---\nversion: "{number}"\n---\n', encoding="utf-8")
        metamodel.METAMODEL_DIR = copy
        try:
            yield
        finally:
            metamodel.METAMODEL_DIR = _REAL

client = app.app.test_client()


def _page(stem):
    resp = client.get(f"/functional-requirements/{stem}")
    assert resp.status_code == 200, stem
    return resp.get_data(as_text=True)


def _diagram(body):
    m = re.search(r'<figure class="goals-diagram">\s*<pre class="mermaid">(.*?)</pre>', body, re.S)
    return m.group(1) if m else None


def _nodes(diagram):
    """The ids of every node the diagram links to a page."""
    return sorted(re.findall(r'click \w+ &#34;/[^&]*/((?:FR|BB|DR)-\d+)', diagram))


def _text_links(body):
    m = re.search(r'<details class="diagram-links">(.*?)</details>', body, re.S)
    return sorted(re.findall(r"<code>(.*?)</code>", m.group(1))) if m else []


def test_an_epic_shows_its_children_and_its_own_blocks():
    body = _page("FR-001-lend-books")
    dia = _diagram(body)
    # children and grandchildren, plus the two blocks the epic itself names
    assert _nodes(dia) == ["BB-001", "BB-002", "FR-002", "FR-003", "FR-004"], _nodes(dia)
    assert "DR-001" not in dia and "BB-004" not in dia
    assert "/page/building-blocks/BB-001-desk" in dia


def test_a_block_hangs_on_the_requirement_with_a_dashed_edge():
    dia = _diagram(_page("FR-001-lend-books"))
    assert re.search(r"FR001 -\.-&gt; BB001\[\[", dia), dia
    assert "FR001 --&gt; FR002\n" in dia, dia
    assert "classDef block" in dia


def test_a_feature_does_not_show_the_blocks_of_its_parent_or_its_children():
    body = _page("FR-002-check-out")
    assert _nodes(_diagram(body)) == ["FR-003"]


def test_a_story_without_children_shows_its_blocks():
    body = _page("FR-003-scan-a-book")
    assert _nodes(_diagram(body)) == ["BB-002"]


def test_the_page_names_its_facts_and_the_path_up():
    for stem, facts, above in (
            ("FR-003-scan-a-book", "agile · Story", ["FR-001", "FR-002"]),
            ("FR-011-order-a-book", "use-case · Sea", ["FR-010"]),
            ("FR-005-print-a-label", "agile · Story", [])):
        body = _page(stem)
        assert facts in body and ">draft</span>" in body and ">Should</span>" in body, stem
        path = re.search(r'<nav class="crumbs">(.*?)</nav>', body, re.S).group(1)
        assert re.findall(r'href="/functional-requirements/(FR-\d+)', path) == above, (stem, path)


def test_a_requirement_with_neither_children_nor_blocks_has_no_diagram():
    body = _page("FR-004-remind-readers")
    assert _diagram(body) is None
    assert 'class="diagram-links"' not in body


def test_a_requirement_outside_the_hierarchy_shows_its_blocks():
    body = _page("FR-005-print-a-label")
    assert _nodes(_diagram(body)) == ["BB-003"]


def test_the_text_links_name_the_same_pages_as_the_diagram():
    for stem in ("FR-001-lend-books", "FR-002-check-out", "FR-003-scan-a-book", "FR-005-print-a-label"):
        body = _page(stem)
        assert _text_links(body) == _nodes(_diagram(body)), stem
    assert 'href="/page/building-blocks/BB-002-scanner"' in _page("FR-003-scan-a-book")


def test_the_blocks_come_from_implemented_by_only():
    # the old `building-blocks:` field is no second source
    path = _wiki / "functional-requirements" / "FR-004-remind-readers.md"
    old = path.read_text(encoding="utf-8")
    try:
        path.write_text(old.replace("priority: Should\n",
                                    'priority: Should\nbuilding-blocks: ["[[BB-004-archive]]"]\n'), encoding="utf-8")
        assert [b.id for b in project.requirements.fr_building_blocks("FR-004-remind-readers")] == []
    finally:
        path.write_text(old, encoding="utf-8")
    assert [b.id for b in project.requirements.fr_building_blocks("FR-001-lend-books")] == ["BB-001", "BB-002"]


def test_use_cases_show_the_use_cases_and_stories_below_them():
    dia = _diagram(_page("FR-010-buy-a-book"))
    # the deprecated one is no part of the live hierarchy
    assert _nodes(dia) == ["FR-011", "FR-012", "FR-013"], dia
    assert "FR010 --&gt; FR011\n" in dia and "FR011 --&gt; FR013\n" in dia, dia
    assert "more below" not in dia


def test_up_to_15_requirements_the_whole_branch_shows():
    dia = _diagram(_page("FR-020-run-the-shop"))
    assert len(_nodes(dia)) == 15 and "more below" not in dia, dia
    # two parents: one box, two edges
    assert dia.count('FR023[') == 1 and "FR021 --&gt; FR023\n" in dia and "FR022 --&gt; FR023\n" in dia, dia


def test_above_15_only_the_children_show_and_name_what_is_below():
    path = _wiki / "functional-requirements" / "FR-036-story.md"
    _fr("FR-036-story", "Story 36", "story", "FR-022-sales")
    try:
        body = _page("FR-020-run-the-shop")
        dia = _diagram(body)
        assert _nodes(dia) == ["FR-021", "FR-022"], dia
        assert "Stock&lt;br/&gt;+13 more below" in dia and "Sales&lt;br/&gt;+2 more below" in dia, dia
        assert _text_links(body) == ["FR-021", "FR-022"]
        # a child's own page shows its branch
        assert len(_nodes(_diagram(_page("FR-021-stock")))) == 13
    finally:
        path.unlink()


def test_two_requirements_that_name_each_other_as_parent_still_show():
    dia = _diagram(_page("FR-040-chicken"))
    assert _nodes(dia) == ["FR-041"], dia
    assert dia.count("--&gt;") == 1, dia


def test_a_count_does_not_lead_back_through_the_root():
    # the root and its first child name each other as parent, above the limit
    folder = _wiki / "functional-requirements"
    _fr("FR-050-root", "Root", "feature", "FR-051-child")
    _fr("FR-051-child", "Child", "feature", "FR-050-root")
    _fr("FR-052-below", "Below", "story", "FR-051-child")
    for n in range(53, 68):
        _fr(f"FR-0{n}-story", f"Story {n}", "story", "FR-050-root")
    try:
        dia = _diagram(_page("FR-050-root"))
        assert "Child&lt;br/&gt;+1 more below" in dia and dia.count("more below") == 1, dia
    finally:
        for n in range(50, 68):
            next(folder.glob(f"FR-0{n}-*.md")).unlink()


def test_from_metamodel_11_on_the_requirement_names_its_blocks():
    for number, story, epic in (("10", ["BB-004"], []), ("11", ["BB-002"], ["BB-001", "BB-002"])):
        with _version(number):
            assert [n for n in _nodes(_diagram(_page("FR-003-scan-a-book"))) if n[:2] == "BB"] == story, number
            # a parent does not get the blocks of its children
            assert [n for n in _nodes(_diagram(_page("FR-001-lend-books"))) if n[:2] == "BB"] == epic, number


def test_a_block_lists_the_requirements_that_name_it_from_11_on():
    def implements(stem):
        page = client.get(f"/page/building-blocks/{stem}").get_data(as_text=True)
        m = re.search(r'<h2 class="rel-h">Implements</h2>(.*?)</section>', page, re.S)
        return re.findall(r"<code>(.*?)</code>", m.group(1)) if m else []
    with _version("10"):
        assert implements("BB-002-scanner") == []
    with _version("11"):
        assert implements("BB-002-scanner") == ["FR-001", "FR-003"]
        assert implements("BB-004-archive") == []


if __name__ == "__main__":
    for _name, _test in list(globals().items()):
        if _name.startswith("test_"):
            _test()
    print("OK fr detail diagram")
