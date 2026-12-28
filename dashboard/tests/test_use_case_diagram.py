"""The use case diagrams, criterion by criterion (FR-083, FR-084). No pytest.

Each test writes its own small wiki on metamodel 10 (use_case_fixture.py) and
reads the pages the dashboard serves. What needs a browser is in
test_use_case_diagram_browser.py.

Run from the dashboard dir:
    .venv/bin/python tests/test_use_case_diagram.py
"""
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import use_case_fixture as fixture  # noqa: E402
from use_case_fixture import BLOCKS, BOOKSHOP, PEOPLE, page, use_case  # noqa: E402

REPO = fixture.make_repo(BOOKSHOP)
for _name in ("WIKI_DIR", "RAW_SOURCES_DIR", "CUSTOM_DIR", "METAMODEL_DIR", "ANCHORS_DIR", "WIKI_CONFIG"):
    os.environ.pop(_name, None)
os.environ.update(REPO_DIR=str(REPO), DASH_STARTUP_GRACE="3600", DASH_HEARTBEAT_GRACE="3600")

import app  # noqa: E402
import project.use_cases as use_cases  # noqa: E402

FR_PAGE = "/req42/functional-requirements"
CONTEXT_PAGES = ("/req42/scope", "/page/context/CTX-001-bookshop-context")


def get(path: str) -> str:
    resp = app.app.test_client().get(path)
    assert resp.status_code == 200, (path, resp.status_code)
    return resp.get_data(as_text=True)


def scopes(accepted: bool = False) -> list[dict]:
    """The diagrams of one filter view as the page shows them."""
    body = get(FR_PAGE)
    if 'class="uc-diagrams"' not in body:
        return []
    section = body.split('class="uc-diagrams"', 1)[1].split("</section>", 1)[0]
    views = dict(re.findall(r'<div data-view="(all|accepted)"[^>]*>(.*?)(?=<div data-view=|\Z)', section, re.S))
    return [read(part) for part in re.split(r'(?=<details class="uc-scope")', views["accepted" if accepted else "all"])[1:]]


def read(html: str) -> dict:
    """One diagram, read from its markup."""
    svg = re.search(r"<svg.*?</svg>", html, re.S).group(0)
    summary = re.search(r"<summary><strong>(.*?)</strong> · (.*?)</summary>", html)
    actors = re.findall(r'<a class="uc-actor uc-(\w+)" data-side="(\w+)" href="([^"]+)" aria-label="([^"]*)">(.*?)</a>', svg, re.S)
    cases = re.findall(r'<a class="uc-case" href="([^"]+)" aria-label="([^"]*)"><ellipse', svg)
    return {"open": bool(re.match(r'<details class="uc-scope" open>', html)),
            "summary": f"{summary[1]} · {summary[2]}" if summary else "",
            "frames": svg.count('class="uc-frame"'),
            "name": " ".join(re.findall(r"<text[^>]*>(.*?)</text>", re.search(r'uc-scope-name">(.*?)</g>', svg, re.S)[1])),
            "cases": sorted(t for _, t in cases),
            "left": sorted(a[3] for a in actors if a[1] == "left"),
            "right": sorted(a[3] for a in actors if a[1] == "right"),
            "kind": {a[3]: a[0] for a in actors}, "actor_html": {a[3]: a[4] for a in actors},
            "lines": svg.count("<polyline"),
            "hrefs": [h for h, _ in cases] + [a[2] for a in actors],
            "text_links": re.findall(r'<li><a class="wl" href="([^"]+)">', html)}


def test_083_1_one_diagram_of_the_whole_system():
    fixture.write(REPO, BOOKSHOP)
    [d] = scopes()
    assert d["open"] and d["frames"] == 1 and d["name"] == "Bookshop", d
    assert d["cases"] == ["Answer a question", "Order a book", "Track an order"], d["cases"]   # no kite
    assert d["left"] == ["Bookseller", "Shopper"] and d["right"] == ["Payment provider"], d
    assert d["lines"] == 4, d["lines"]


def test_083_2_an_actor_with_both_roles_stands_once_on_the_left():
    fixture.write(REPO, [p for p in BOOKSHOP if p[0] != "FR-003"] + [
        use_case("FR-003", "Track an order", primary="STK-001", supporting=("STK-002",), parent=("FR-001",))])
    [d] = scopes()
    assert d["left"] == ["Bookseller", "Shopper"] and d["right"] == ["Payment provider"], d
    assert d["lines"] == 5, d["lines"]
    # named in both fields of the same use case: one line
    fixture.write(REPO, PEOPLE + [use_case("FR-002", "Order", primary="STK-001", supporting=("STK-001",))])
    [d] = scopes()
    assert (d["left"], d["right"], d["lines"]) == (["Shopper"], [], 1), d


def test_083_3_which_use_cases_appear():
    fixture.write(REPO, PEOPLE + [
        use_case("FR-001", "No primary actor", supporting=("EIF-001",)),
        use_case("FR-002", "Deprecated", primary="STK-001", status="deprecated"),
        use_case("FR-003", "A story", level="story", stereotype="agile", primary="STK-001"),
        use_case("FR-004", "Kite alone", level="kite", primary="STK-002"),
        use_case("FR-005", "Kite above a deprecated one", level="kite", primary="STK-002"),
        use_case("FR-006", "Also deprecated", parent=("FR-005",), status="deprecated"),
        use_case("FR-007", "A fish", level="fish")])
    [d] = scopes()
    assert d["cases"] == ["A fish", "Kite above a deprecated one", "Kite alone", "No primary actor"], d["cases"]
    assert (d["left"], d["right"], d["lines"]) == (["Bookseller"], ["Payment provider"], 3), d


def test_083_4_how_actors_look_in_either_role():
    look = {"Shopper": "person", "Bookseller": "person", "Publisher": "box", "Payment provider": "box", "Warehouse": "block"}
    actors = ("STK-001", "STK-002", "STK-003", "EIF-001", "BB-002")
    for side, cases in (("left", [use_case(f"FR-00{i}", f"Case {i}", scope="BB-001", primary=a) for i, a in enumerate(actors, 1)]),
                        ("right", [use_case("FR-001", "Case", scope="BB-001", supporting=actors)])):
        fixture.write(REPO, PEOPLE + cases)
        [d] = scopes()
        assert d["kind"] == look and len(d[side]) == 5, (side, d)
        for name, html in d["actor_html"].items():
            assert ("<circle" in html) == (look[name] == "person"), (name, html)
            assert ("«building block»" in html) == (look[name] == "block"), (name, html)


def test_083_4_the_short_title_of_an_external_system_wins():
    fixture.write(REPO, PEOPLE[:4] + [page("EIF-001", "Payment provider for cards", **{"short-title": "Cards"}),
                                      use_case("FR-001", "Pay", primary="EIF-001")])
    [d] = scopes()
    assert ">Cards</text>" in d["actor_html"]["Payment provider for cards"], d["actor_html"]


def test_083_5_order_and_folding_of_the_scopes():
    fixture.write(REPO, BLOCKS + [use_case("FR-009", "Run the shop", primary="STK-002")])
    assert [(d["summary"], d["open"]) for d in scopes()] == [
        ("Bookshop · 1 use case", True), ("Shop · 2 use cases", False), ("Warehouse · 1 use case", False)]
    fixture.write(REPO, BLOCKS)
    assert [(d["summary"], d["open"]) for d in scopes()] == [("Shop · 2 use cases", True), ("Warehouse · 1 use case", False)]


def test_083_6_every_node_is_a_link_also_as_text():
    fixture.write(REPO, BOOKSHOP)
    [d] = scopes()
    assert len(d["hrefs"]) == 6 and sorted(d["hrefs"]) == sorted(d["text_links"]), d
    for href in d["hrefs"]:
        get(href)


def test_083_7_agreed_only_works_the_diagrams_out_anew():
    fixture.write(REPO, PEOPLE + [
        use_case("FR-001", "Buy books", level="kite", primary="STK-001", status="accepted"),
        use_case("FR-002", "Order a book", primary="STK-002", parent=("FR-001",)),
        use_case("FR-003", "Return a book", primary="STK-001", supporting=("STK-002",), status="accepted"),
        use_case("FR-004", "Pack", scope="BB-002", primary="STK-002"),
        use_case("FR-005", "Search", scope="BB-001", primary="STK-001", status="accepted"),
        use_case("FR-006", "Browse", scope="BB-001", primary="STK-001")])
    everything, agreed = scopes(), scopes(accepted=True)
    assert everything[0]["cases"] == ["Order a book", "Return a book"] and everything[0]["left"] == ["Bookseller", "Shopper"]
    # the kite is back, and the bookseller only supports now. Both actors are drafts and stay
    assert agreed[0]["cases"] == ["Buy books", "Return a book"], agreed[0]
    assert (agreed[0]["left"], agreed[0]["right"]) == (["Shopper"], ["Bookseller"]), agreed[0]
    assert [d["summary"] for d in everything] == ["Bookshop · 2 use cases", "Shop · 2 use cases", "Warehouse · 1 use case"]
    assert [d["summary"] for d in agreed] == ["Bookshop · 2 use cases", "Shop · 1 use case"]
    # without the whole system, the first remaining diagram is open
    fixture.write(REPO, PEOPLE + [use_case("FR-001", "Run the shop", primary="STK-002"),
                                  use_case("FR-002", "Search", scope="BB-001", status="accepted"),
                                  use_case("FR-003", "Pack", scope="BB-002", status="accepted")])
    assert [(d["name"], d["open"]) for d in scopes(accepted=True)] == [("Shop", True), ("Warehouse", False)]
    # nothing agreed: a hint in place of the diagrams
    fixture.write(REPO, BOOKSHOP)
    assert scopes(accepted=True) == [] and "No agreed use cases yet." in get(FR_PAGE)


def test_083_9_no_trace_without_use_cases_or_on_an_older_metamodel():
    def nothing(path):
        body = get(path)
        assert "uc-" not in body and "use-case-diagrams.js" not in body and "Use case diagrams" not in body, path
    fixture.write(REPO, PEOPLE)
    for path in (FR_PAGE, *CONTEXT_PAGES):
        nothing(path)
    fixture.write(REPO, BOOKSHOP)
    try:
        for version in ("0.8", "0.9", "9", "12"):      # 12: not supported, its fields may differ
            fixture.set_version(REPO, version)
            for path in (FR_PAGE, *CONTEXT_PAGES):
                nothing(path)
        fixture.set_version(REPO, "11")
        assert len(scopes()) == 1
    finally:
        fixture.set_version(REPO, "10")
    assert len(scopes()) == 1


def test_083_10_kites_across_scopes_and_two_steps_down():
    fixture.write(REPO, PEOPLE + [
        use_case("FR-001", "Kite over a block", level="kite"),
        use_case("FR-002", "In the block", scope="BB-001", parent=("FR-001",)),
        use_case("FR-003", "Kite over two steps", level="kite"),
        # the step between belongs to another scope and is deprecated: parent: still leads through it
        use_case("FR-004", "Step between", level="kite", scope="BB-002", parent=("FR-003",), status="deprecated"),
        use_case("FR-005", "Two steps down", parent=("FR-004",))])
    assert {d["name"]: d["cases"] for d in scopes()} == {
        "Bookshop": ["Kite over a block", "Two steps down"], "Shop": ["In the block"]}


def test_kites_above_kites():
    # a kite with only a kite below it gives way to it. Two that name each other stay
    fixture.write(REPO, PEOPLE + [
        use_case("FR-001", "Upper", level="kite"), use_case("FR-002", "Lower", level="kite", parent=("FR-001",)),
        use_case("FR-003", "Ring one", level="kite", parent=("FR-004",)),
        use_case("FR-004", "Ring two", level="kite", parent=("FR-003",))])
    [d] = scopes()
    assert d["cases"] == ["Lower", "Ring one", "Ring two"], d["cases"]


def test_a_use_case_without_one_valid_scope_is_in_no_diagram():
    both = use_case("FR-002", "Two scopes")
    both[3]["use-case-scope"] = ["[[CTX-001]]", "[[BB-001]]"]
    fixture.write(REPO, PEOPLE + [use_case("FR-001", "No scope", scope=""), both,
                                  use_case("FR-003", "Not a scope", scope="STK-001"),
                                  use_case("FR-004", "Unknown scope", scope="BB-404"),
                                  use_case("FR-005", "Fine", primary="STK-404", supporting=("CTX-001",))])
    [d] = scopes()
    assert (d["cases"], d["left"], d["right"], d["lines"]) == (["Fine"], [], [], 0), d


def test_the_whole_system_has_the_configured_name_else_its_page_title():
    fixture.write(REPO, BOOKSHOP)
    config = REPO / "sys42/sys42.yaml"
    try:
        config.write_text("language: en\n", encoding="utf-8")
        assert scopes()[0]["name"] == "Bookshop context"
    finally:
        config.write_text("system_name: Bookshop\n", encoding="utf-8")
    assert scopes()[0]["name"] == "Bookshop"


def test_084_the_context_page():
    fixture.write(REPO, BOOKSHOP)
    for path in CONTEXT_PAGES:
        for query in ("", "?status=accepted"):            # 1 and 2: every use case, whatever the filter
            body = get(path + query)
            assert body.count("<svg class=\"uc-svg\"") == 1, path
            d = read(body.split('class="ctx-diagram uc-whole"', 1)[1])
            assert d["cases"] == ["Answer a question", "Order a book", "Track an order"], (path, query, d)
            assert (d["name"], d["lines"]) == ("Bookshop", 4), d
    fixture.write(REPO, BLOCKS)                           # 3: only building blocks have use cases
    for path in CONTEXT_PAGES:
        assert "uc-" not in get(path), path


def test_metamodel_page_says_where_the_diagram_is_shown():
    # metamodel 10 declares the projection. This repository's own files are older
    path = REPO / "sys42/method/metamodel/projections/projection.use-case-diagram.md"
    path.write_text("---\ntype: metamodel\nconstruct: projection\nname: use-case-diagram\n"
                    "reads:\n  - {type: functional-requirement, fields: [use-case-scope]}\noutput: diagram\n---\n\n"
                    "# Projection: use case diagram\n\nWho uses a system, and for what.\n", encoding="utf-8")
    try:
        row = re.search(r'<tr id="proj-use-case-diagram".*?</tr>', get("/metamodel"), re.S).group(0)
        assert f'href="{FR_PAGE}"' in row and 'href="/req42/scope"' in row, row
    finally:
        path.unlink()


def test_layout_keeps_its_parts_apart():
    # 12 use cases with long titles, one shared actor, long names
    title = "Prepare the seasonal catalogue for every branch and publisher"
    fixture.write(REPO, [page("CTX-001", "Context")] + [page(f"STK-00{i}", f"Requirements engineer number {i}") for i in range(1, 8)] + [
        use_case(f"FR-0{i:02}", f"{title} {i}", primary=f"STK-00{1 + i % 4}",
                 supporting=("STK-007", f"STK-00{5 + i % 2}")) for i in range(1, 13)])
    [scope] = use_cases.project_scopes("Bookshop")
    d = use_cases.layout(scope)
    frame = d["frame"]
    bottom = frame["y"]
    for e in d["ellipses"]:
        assert e["cy"] - e["ry"] > bottom, e
        bottom = e["cy"] + e["ry"]
        assert frame["x"] < e["cx"] - e["rx"] and e["cx"] + e["rx"] < frame["x"] + frame["w"], e
    assert bottom < frame["y"] + frame["h"] <= d["height"], (bottom, d["height"])
    for side in ("left", "right"):
        column = sorted((a for a in d["actors"] if a["side"] == side), key=lambda a: a["top"])
        assert len(column) >= 3, side
        for a, b in zip(column, column[1:]):
            assert a["top"] + a["h"] < b["top"], (a["title"], b["title"])
        for a in column:
            assert 0 <= a["top"] and a["top"] + a["h"] <= d["height"], a
            assert a["left"] + a["w"] < frame["x"] or a["left"] > frame["x"] + frame["w"], a
    # a line ends at the outer edge of its ellipse, so it crosses none
    edges = {d["ellipses"][0]["cx"] - use_cases.RX, d["ellipses"][0]["cx"] + use_cases.RX}
    assert len(d["lines"]) == 36 and {int(l.split()[-1].split(",")[0]) for l in d["lines"]} == edges


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
    print(f"OK: {len(tests)} checks of the use case diagrams")
