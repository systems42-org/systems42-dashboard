"""Sections keep their views when a framework renumbers its blocks (#235).
The dashboard finds a section's page, colours, tile and special cases by
what the section holds (its role), not by its ID. On a repository whose
metamodel uses the numbering of meta#114 (R2 Functional Requirements, C1
Scope & Context, C6 Decisions, C7 Risks & Assumptions), every section opens
its own view, the header names the right sections, and the issue filter
leaves out the issue section. No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_renumbered_sections.py
"""
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = Path(__file__).resolve().parents[4]

REQ42 = """\
  - {id: R1, number: "01", title: "Vision & Goals", types: [goal], scope: in}
  - {id: R2, number: "04", title: "Functional Requirements", types: [functional-requirement], scope: in}
  - {id: R3, number: "05", title: "Supporting Models", types: [activity-model], projections: [entity-diagram], scope: in}
  - {id: R4, number: "09", title: "Resources & Team(s)", types: [], scope: out, note: "includes req42 block 10, Team Structure"}
  - {id: R5, number: "11", title: "Roadmap", types: [], scope: out}
"""
COMMONS = """\
  - {id: C1, number: "03", title: "Scope & Context", types: [context, external-interface], scope: in}
  - {id: C2, number: "06", title: "Quality Requirements", types: [quality-requirement], scope: in}
  - {id: C3, number: "07", title: "Constraints", types: [constraint], scope: in}
  - {id: C4, number: "02", title: "Stakeholders", types: [stakeholder], scope: in}
  - {id: C5, number: "08", title: "Domain Terms", types: [domain-term], scope: in}
  - {id: C6, title: "Decisions", types: [decision-record], scope: in}
  - {id: C7, number: "12", title: "Risks & Assumptions", types: [issue], scope: in}
"""

_repo = Path(tempfile.mkdtemp())
for _f in ("issues", "functional-requirements", "context", "external-interfaces", "decisions"):
    (_repo / "wiki" / _f).mkdir(parents=True)
(_repo / "raw" / "sources").mkdir(parents=True)
(_repo / "_system").mkdir()
(_repo / "_system" / "wiki.yaml").write_text('system_name: "Demo"\n', encoding="utf-8")
_mm = _repo / "_system" / "metamodel"
shutil.copytree(REPO / "_system" / "metamodel", _mm)
for _name, _blocks in (("fw-req42.md", REQ42), ("fw-commons.md", COMMONS)):
    _fw = _mm / "frameworks" / _name
    _text = _fw.read_text(encoding="utf-8")
    _fw.write_text(re.sub(r"^blocks:\n(?:  - .*\n)+", "blocks:\n" + _blocks, _text, count=1, flags=re.MULTILINE),
                   encoding="utf-8")

(_repo / "wiki" / "functional-requirements" / "FR-001-order.md").write_text(
    "---\nid: FR-001\ntype: functional-requirement\ntitle: Order\nstatus: draft\n---\n\n# Order\n",
    encoding="utf-8")
(_repo / "wiki" / "external-interfaces" / "EIF-001-pay.md").write_text(
    "---\nid: EIF-001\ntype: external-interface\ntitle: Pay\nstatus: draft\n---\n\n# Pay\n",
    encoding="utf-8")
(_repo / "wiki" / "issues" / "ISS-001-who-pays.md").write_text(
    "---\nid: ISS-001\ntype: issue\ntitle: Who pays\nstatus: open\nseverity: major\n"
    'related: ["[[FR-001-order]]"]\n---\n\n# Who pays\n', encoding="utf-8")

for _var in ("WIKI_DIR", "RAW_SOURCES_DIR", "WIKI_CONFIG", "DOCS_DIR", "METAMODEL_DIR",
             "NOTATIONS_DIR", "ANCHORS_DIR"):
    os.environ.pop(_var, None)
os.environ["REPO_DIR"] = str(_repo)
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"

sys.path.insert(0, str(HERE))
import app  # noqa: E402
import web.pages  # noqa: E402

client = app.app.test_client()
BY_ID = app.catalog.SECTION_BY_ID


def _get(url):
    r = client.get(url)
    assert r.status_code == 200, (url, r.status_code)
    return r.get_data(as_text=True)


def test_every_section_opens_its_own_view():
    expected = {
        "R1": ("goal", "/goals"),
        "R2": ("functional-requirement", "/req42/functional-requirements"),
        "R3": ("activity-model", "/req42/models"),
        "R4": ("req42-09", None),
        "R5": ("req42-11", None),
        "C1": ("context", "/req42/scope"),
        "C2": ("quality-requirement", "/req42/quality"),
        "C3": ("constraint", "/req42/constraints"),
        "C4": ("stakeholder", "/stakeholders"),
        "C5": ("domain-term", "/domain-terms"),
        "C6": ("decision-record", "/decisions"),
        "C7": ("issue", "/issues"),
    }
    got = {sid: (BY_ID[sid]["role"], BY_ID[sid]["href"]) for sid in expected}
    assert got == expected, got
    assert [s["id"] for s in app.catalog.sections_of("requirements")] == ["R1", "R2", "R3", "R4", "R5"]
    assert BY_ID["R4"]["note"].startswith("Project resources"), BY_ID["R4"]
    assert BY_ID["R5"]["note"].startswith("Release planning"), BY_ID["R5"]
    assert BY_ID["C7"]["colors"] == ["org", "arc"] and BY_ID["C6"]["colors"] == ["req", "arc"]


def test_routes_belong_to_the_right_section():
    for path, sid in (("/functional-requirements/FR-001-order", "R2"), ("/entity-diagram", "R3"),
                      ("/graph/domain-terms", "C5"), ("/req42/scope", "C1"), ("/decisions", "C6"),
                      ("/issues?status=open", "C7"), ("/page/issues/ISS-001-who-pays", "C7")):
        assert app.catalog.section_for_path(path)["id"] == sid, path


def test_header_names_terms_decisions_and_risks():
    with app.app.test_request_context("/"):
        assert app._nav_entries()[2:] == [("C5", "/domain-terms", "Domain Terms"),
                                          ("C6", "/decisions", "Decisions"),
                                          ("C7", "/issues", "Risks & Assumptions")]


def test_tiles_count_what_their_unit_says():
    with app.app.test_request_context("/"):
        tile = {sid: web.pages.build_section_tile(BY_ID[sid]) for sid in ("R2", "C1", "C7")}
    assert (tile["R2"]["unit"], tile["R2"]["count"]) == ("requirement", 1), tile["R2"]
    assert (tile["C1"]["unit"], tile["C1"]["count"]) == ("external interface", 1), tile["C1"]
    assert (tile["C7"]["unit"], tile["C7"]["open_issues_href"]) == ("issue", "/issues?status=open"), tile["C7"]


def test_issue_filter_leaves_out_the_issue_section():
    body = _get("/issues")
    form = re.search(r'<select[^>]*name="section"[^>]*>(.*?)</select>', body, re.S)
    assert form, body
    assert ">Risks &amp; Assumptions</option>" not in form.group(1), form.group(1)
    assert ">Functional Requirements</option>" in form.group(1), form.group(1)
    # the issue points at FR-001, so it belongs to R2
    assert "ISS-001" in _get("/issues?section=R2")


def test_pages_render():
    for url in ("/", "/req42", "/commons", "/req42/functional-requirements", "/req42/scope",
                "/req42/models", "/decisions", "/issues"):
        _get(url)


if __name__ == "__main__":
    test_every_section_opens_its_own_view()
    test_routes_belong_to_the_right_section()
    test_header_names_terms_decisions_and_risks()
    test_tiles_count_what_their_unit_says()
    test_issue_filter_leaves_out_the_issue_section()
    test_pages_render()
    print("OK: renumbered sections")
