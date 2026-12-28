"""The requirements map (FR-047, FR-073, FR-085, FR-086, FR-087): what the
server sends and what static/requirements-map.js makes of it. No pytest.

The script's model runs under node. What only a browser shows is in
test_requirements_map_browser.py.

Run from the dashboard dir:
    .venv/bin/python tests/test_requirements_map.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import requirements_map_fixture as library  # noqa: E402
import use_case_fixture as fixture  # noqa: E402

REPO = library.make_repo()
for _name in ("WIKI_DIR", "RAW_SOURCES_DIR", "CUSTOM_DIR", "METAMODEL_DIR", "ANCHORS_DIR", "WIKI_CONFIG"):
    os.environ.pop(_name, None)
os.environ.update(REPO_DIR=str(REPO), DASH_STARTUP_GRACE="3600", DASH_HEARTBEAT_GRACE="3600")

import app  # noqa: E402

PAGE = "/req42/requirements-map"
SCRIPT = (HERE.parent / "static" / "requirements-map.js").read_text(encoding="utf-8")
WIDE = 3000

# One view of the map: what each row and column holds, by ID
VIEW = """
var window = {}; %s
const {data, views} = JSON.parse(require("fs").readFileSync(0, "utf8"));
const map = window.S42Map.createMap(data), ids = rs => [...rs].map(r => r.id).sort();
const outline = nodes => nodes.map(n => {
  const name = (n.card ? "" : "~") + n.item.id;
  return n.children.length ? [name, outline(n.children)] : name;
});
console.log(JSON.stringify(views.map(([query, width]) => {
  const state = map.read(new URLSearchParams(query)), sel = map.select(state), cols = map.columns(state, sel, width);
  const rows = map.rows(cols, state, sel);
  return {
    hits: ids(sel.hits), shown: ids(map.all.filter(sel.shows)), counts: map.counts(map.all), filtered: sel.filtered,
    cols: cols.map(c => [c.key, c.mode, c.hits]), colCards: Object.fromEntries(cols.map(c => [c.key, ids(c.cards)])),
    parts: cols.flatMap(map.parts).map(p => p.part ? p.part.id : p.self ? "self " + p.self.id : p.col.key),
    rows: Object.fromEntries(rows.map(r => [r.title, ids(r.cards)])), order: rows.map(r => r.title),
    dates: rows.map(r => r.date || ""), rowHits: Object.fromEntries(rows.map(r => [r.title, ids(r.hits)])),
    outline: Object.fromEntries(rows.map(r => [r.title, r.cells.map(c => outline(c.tree))])),
    query: decodeURIComponent(map.write(state, new URLSearchParams(query)).toString())};
})));""" % SCRIPT


def data():
    resp = app.app.test_client().get(PAGE)
    assert resp.status_code == 200, resp.status_code
    return json.loads(re.search(r'id="req-map-data">(.*?)</script>', resp.get_data(as_text=True), re.S).group(1))


def views(*queries, width=WIDE):
    out = subprocess.run(["node", "-e", VIEW], input=json.dumps({"data": data(), "views": [[q, width] for q in queries]}),
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def view(query="", width=WIDE):
    return views(query, width=width)[0]


# --- what the map contains (the metamodel's projection) -----------------------

def test_kinds_columns_and_counts():
    d = data()
    kinds = {k: sorted(r["id"] for r in d["requirements"] if r["kind"] == k) for k in ("card", "heading", "todo")}
    assert kinds == {"heading": ["FR-001", "FR-002", "FR-006", "FR-030"], "todo": ["FR-005"],
                     "card": ["FR-003", "FR-004", "FR-007", "FR-008", "FR-009", "FR-010", "FR-017", "FR-021", "FR-031",
                              "FR-032", "FR-033"]}, kinds
    v = view()
    assert v["counts"] == {"total": 16, "cards": 11, "todo": 1, "headings": 4}
    # a column per requirement without a parent, by `order`. Those without children share the last one
    assert [c[0] for c in v["cols"]] == ["FR-001", "FR-006", "FR-030", "FR-032", "shared"]
    assert v["colCards"]["shared"] == ["FR-009", "FR-017", "FR-021"]
    # two parents: once in each column, once in the row
    assert "FR-008" in v["colCards"]["FR-001"] and "FR-008" in v["colCards"]["FR-006"]
    assert v["rows"]["Without a release"].count("FR-008") == 1


def test_an_epic_is_a_card_where_the_metamodel_says_so():
    agile = REPO / "sys42/method/metamodel/stereotypes/stereotype.functional-requirement.agile.md"
    was = agile.read_text(encoding="utf-8")
    agile.write_text(was.replace("implementable-levels: [story]", "implementable-levels: [story, epic]"), encoding="utf-8")
    try:
        assert {r["id"] for r in data()["requirements"] if r["kind"] == "heading"} == {"FR-002", "FR-006"}
    finally:
        agile.write_text(was, encoding="utf-8")


def test_two_pages_with_one_id_stay_apart():
    fixture.write(REPO, library.LIBRARY + [library.fr("FR-003", "The same number again", "story", ["FR-030"])])
    try:
        keys = [r["key"] for r in data()["requirements"]]
        assert len(keys) == len(set(keys)) == 17 and "FR-003" in keys, keys
    finally:
        fixture.write(REPO, library.LIBRARY)


def test_a_wiki_before_metamodel_11_has_the_map_without_building_blocks():
    for version in ("0.7", "9", "10"):
        fixture.set_version(REPO, version)
        try:
            d = data()
            assert len(d["requirements"]) == 16 and "block" not in [f["name"] for f in d["filters"]], version
            assert view()["counts"]["cards"] == 11, version
        finally:
            fixture.set_version(REPO, "11")
    assert [o["label"] for f in data()["filters"] if f["name"] == "block" for o in f["options"]] == ["BB-001 Desk"]


# --- rows (FR-073, FR-085) ----------------------------------------------------

def test_release_rows_follow_the_roadmap():
    v = view()
    assert v["order"] == ["Spring", "Autumn", "Later", "Without a release"], v["order"]
    assert v["dates"] == ["2027-Q2", "2027-10", "Open", ""], v["dates"]
    # a use case in slices stands in both. The epic above and the feature stay without a release
    assert v["rows"] == {"Spring": ["FR-003", "FR-007"], "Autumn": ["FR-004", "FR-007"], "Later": [],
                         "Without a release": ["FR-005", "FR-008", "FR-009", "FR-010", "FR-017", "FR-021", "FR-031",
                                               "FR-032", "FR-033"]}, v["rows"]
    # the heading between leads to its cards. The top of the column is in its head
    assert v["outline"]["Spring"][0] == [["~FR-002", ["FR-003"]]], v["outline"]["Spring"]
    slices = next(r for r in data()["requirements"] if r["id"] == "FR-007")["slices"]
    assert sorted(slices.values()) == [["1a"], ["main"]], slices


def test_delivery_rows_priority_rows_and_one_row():
    delivery, priority, one = views("rows=delivery", "rows=priority", "rows=all")
    assert delivery["order"] == ["Partly implemented", "Implemented", "Implementation outdated",
                                 "Implementation removed", "No delivery status"]
    assert delivery["rows"]["Implemented"] == ["FR-003", "FR-010", "FR-031", "FR-032"], delivery["rows"]
    assert delivery["rows"]["Partly implemented"] == ["FR-007"]
    assert priority["order"] == ["Must", "Should", "Could", "Won't", "Without a priority"]
    assert priority["rows"]["Must"] == ["FR-003", "FR-005", "FR-007", "FR-008"], priority["rows"]
    assert len(one["rows"]["All requirements"]) == 12 and one["order"] == ["All requirements"]


def test_the_row_without_a_delivery_status_stays_when_it_is_empty():
    fixture.write(REPO, library.OTHERS + [library.fr("FR-001", "Scan a book", "story", delivery="implemented")])
    try:
        v = view("rows=delivery")
        assert v["order"][-1] == "No delivery status" and v["rows"]["No delivery status"] == [], v["rows"]
        # the other rows for what has no value show only when they hold something
        assert view("rows=priority")["order"][-1] == "Without a priority"
    finally:
        fixture.write(REPO, library.LIBRARY)
    assert "Without a release" not in view("status=review")["order"]


def test_the_rows_a_wiki_starts_with():
    assert view()["order"][0] == "Spring"
    fixture.write(REPO, library.OTHERS + library.REQUIREMENTS)
    try:
        v, forced = views("", "rows=release")
        assert v["order"][0] == "Partly implemented" and forced["order"] == v["order"], v["order"]
        assert "release" not in [f["name"] for f in data()["filters"]]
    finally:
        fixture.write(REPO, library.LIBRARY)


def test_cards_follow_priority_or_order():
    by_priority, by_order = views("rows=all", "rows=all&order=order")
    def top(v):
        return [n[0] if isinstance(n, list) else n for n in v["outline"]["All requirements"][0]]
    assert top(by_priority) == ["FR-005", "~FR-002", "FR-010"], top(by_priority)
    assert top(by_order) == ["~FR-002", "FR-005", "FR-010"], top(by_order)
    # without a priority or an `order` last
    assert by_priority["outline"]["All requirements"][-1] == ["FR-009", "FR-021", "FR-017"]


# --- columns (FR-085) ---------------------------------------------------------

def test_columns_open_with_a_release_then_from_the_left():
    def modes(width, query=""):
        return {c[0]: c[1] for c in view(query, width)["cols"]}
    tight = 2 * 250 + 3 * 112
    assert modes(300) == modes(tight) == {"FR-001": "open", "FR-006": "open", "FR-030": "min", "FR-032": "min",
                                          "shared": "min"}
    assert modes(tight + 138)["FR-030"] == "open" and modes(tight + 138)["FR-032"] == "min"
    assert set(modes(WIDE).values()) == {"open"}
    # what the reader changed stays, whatever the width, the rows and the filters
    for query in ("", "rows=priority&", "order=order&", "priority=Must&"):
        for width in (300, WIDE):
            m = modes(width, query + "cols=FR-001.min~shared.open")
            assert m["FR-001"] == "min" and m.get("shared", "open") == "open", (query, width, m)


def test_fanned_out_columns():
    v = view("cols=FR-001.fan~FR-006.fan")
    # side by side in the order the reader chose, like the cards
    assert v["parts"][:5] == ["FR-005", "FR-002", "FR-010", "FR-007", "FR-008"], v["parts"]
    assert view("cols=FR-001.fan&order=order")["parts"][:3] == ["FR-002", "FR-005", "FR-010"]
    assert v["outline"]["Spring"][1] == ["FR-003"], v["outline"]["Spring"]
    # one child: nothing to fan out
    assert ["FR-030", "open", 2] in view("cols=FR-030.fan")["cols"]


# --- filters (FR-086) ---------------------------------------------------------

def test_every_filter_compares_the_page_itself():
    names = {o["label"]: o["value"] for f in data()["filters"] for o in f["options"]}
    for query, want in (("goal=" + names["GOAL-002 Shorter queues"], ["FR-001", "FR-004"]),
                        ("stereotype=use-case", ["FR-006", "FR-007", "FR-032"]),
                        ("block=" + names["BB-001 Desk"], ["FR-003"]),
                        ("priority=Won't", ["FR-021"]), ("priority=Should", ["FR-002", "FR-004", "FR-006"]),
                        ("lane=backbone", ["FR-001"]), ("status=accepted", ["FR-004"]), ("status=review", ["FR-007"]),
                        ("delivery=partial", ["FR-007"]),
                        # a heading has no delivery status and no release of its own
                        ("delivery=none", ["FR-004", "FR-005", "FR-008", "FR-009", "FR-017", "FR-021", "FR-033"]),
                        ("release=" + names["Autumn"], ["FR-004", "FR-007"]),
                        ("priority=Should&status=accepted", ["FR-004"]), ("priority=Must&status=accepted", [])):
        assert view(query)["hits"] == want, (query, view(query)["hits"])


def test_a_heading_matches_no_delivery_filter_even_with_a_value():
    # the metamodel's lint reports such a field, the map must not count it
    fixture.write(REPO, library.OTHERS + [library.fr("FR-001", "Lend books", "epic", delivery="implemented"),
                                          library.fr("FR-002", "Scan a book", "story", ["FR-001"], delivery="implemented")])
    try:
        assert view("delivery=implemented")["hits"] == ["FR-002"], view("delivery=implemented")["hits"]
    finally:
        fixture.write(REPO, library.LIBRARY)


def test_a_circle_of_parents_is_named_and_not_counted():
    """A requirement no column leads to is no match either (FR-086). Its child
    with another parent stays under that one."""
    fixture.write(REPO, library.OTHERS + [
        library.fr("FR-001", "Lend books", "epic"), library.fr("FR-002", "Round", "feature", ["FR-003"]),
        library.fr("FR-003", "And round", "feature", ["FR-002"]),
        library.fr("FR-004", "Scan a book", "story", ["FR-002", "FR-001"])])
    try:
        assert view("q=round")["hits"] == [] and view("")["hits"] == ["FR-001", "FR-004"], view("")["hits"]
        html = app.app.test_client().get(PAGE).get_data(as_text=True)
        assert "<code>FR-002</code>, <code>FR-003</code>" in html
    finally:
        fixture.write(REPO, library.LIBRARY)


def test_search():
    for q in ("FR-017", "FR 017", "fr17", "fr-17", "keep a LOG"):
        assert view("q=" + q)["hits"] == ["FR-017"], q
    assert view("q=book")["hits"] == ["FR-001", "FR-003", "FR-007", "FR-032"]
    assert view("q=%20")["filtered"] is False


def test_context_above_a_match_and_below_a_matching_heading():
    v = view("q=receipt")
    assert v["hits"] == ["FR-004"] and v["shown"] == ["FR-001", "FR-002", "FR-004"], v["shown"]
    assert [c[0] for c in v["cols"]] == ["FR-001"], "a column without a match or context is hidden"
    v = view("q=check out")
    # all below the heading is context, and context is no match
    assert v["hits"] == ["FR-002"] and v["shown"] == ["FR-001", "FR-002", "FR-003", "FR-004", "FR-008"], v["shown"]
    assert v["cols"] == [["FR-001", "open", 1]] and v["rowHits"]["Spring"] == [] and v["rows"]["Spring"] == ["FR-003"]
    # a card that matches brings nothing below it along
    assert view("q=FR-032")["shown"] == ["FR-032"]
    # a match below a matching heading counts as a match
    assert view("goal=GOAL-002-shorter-queues")["cols"] == [["FR-001", "open", 2]]
    # a heading never becomes a card
    assert not set(view("q=lend books&rows=all")["rows"]["All requirements"]) & {"FR-001", "FR-002"}


def test_the_release_filter_shows_one_row():
    v, none = views("release=RDM-002-autumn", "release=none")
    assert v["order"] == ["Autumn"] and v["rows"]["Autumn"] == ["FR-004", "FR-007"], v["rows"]
    assert [c[0] for c in v["cols"]] == ["FR-001", "FR-006"]
    assert none["order"] == ["Without a release"]
    # with other rows it filters the cards alone
    assert len(view("release=RDM-002-autumn&rows=priority")["order"]) >= 4


def test_implemented_requirements_can_be_hidden():
    v = view("implemented=hide")
    assert not {"FR-003", "FR-010", "FR-030", "FR-031"} & set(v["shown"]), v["shown"]
    # nothing open is left below FR-030. FR-032 is implemented, but the story below it is not
    assert [c[0] for c in v["cols"]] == ["FR-001", "FR-006", "FR-032", "shared"], v["cols"]
    assert "FR-032" in v["shown"] and v["filtered"] is False
    assert view("implemented=hide&q=scan")["hits"] == []


# --- the address (FR-087) -----------------------------------------------------

def test_the_address_holds_the_view():
    full = ("rows=priority&order=order&q=a b&implemented=hide&goal=GOAL-002-shorter-queues&priority=Must"
            "&status=draft&cols=FR-001.fan~shared.min")
    v = view(full)
    assert dict(p.split("=", 1) for p in v["query"].replace("+", " ").split("&")) == dict(p.split("=", 1) for p in full.split("&")), v["query"]
    # defaults and unknown values leave it, keys of others stay
    assert view("rows=release&order=priority&q=&status=old&goal=x&cols=FR-999.open~FR-001.wide&sort=id:desc")["query"] == "sort=id:desc"


def test_the_map_has_its_own_page():
    client = app.app.test_client()
    page = client.get("/req42/functional-requirements").get_data(as_text=True)
    assert f'<a href="{PAGE}">Requirements Map</a>' in page and "req-map-data" not in page
    html = client.get(PAGE).get_data(as_text=True)
    assert "<h1 class=\"page-h1\">Requirements Map</h1>" in html and 'href="/req42/functional-requirements"' in html


if __name__ == "__main__":
    if not shutil.which("node"):
        print("SKIP test_requirements_map: node not installed")
        sys.exit(77)
    fns = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for name, fn in fns:
        try:
            fn()
        except AssertionError as exc:
            failed += 1
            print(f"FAIL {name}: {exc}")
    shutil.rmtree(REPO, ignore_errors=True)
    if failed:
        sys.exit(1)
    print(f"ok: {len(fns)} checks")
