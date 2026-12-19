"""The type `diagram` (meta#102, #250). On a repository whose metamodel
replaces activity models with diagrams, R3 Supporting Models still opens its
own view with the entity diagram, its tile counts model pages, a migrated
activity model keeps its ID (ACT) as a diagram, and the trace panels follow
the relation pages, not a list in the code. No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_diagram_type.py
"""
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = Path(__file__).resolve().parents[2]

# meta#102: R3 holds diagrams and keeps the entity-diagram projection
R3 = ('  - {id: R3, number: "05", title: "Supporting Models", types: [diagram], '
      'projections: [entity-diagram]}\n')
TYPE_DIAGRAM = """---
type: metamodel
construct: type
name: diagram
prefix: DIA
old-prefixes: [ACT]
folder: wiki/diagrams
label: Diagram
lifecycle: content
fields:
  - {name: diagram-type, kind: enum, values: [activity, state, sequence, class, component, flowchart, mindmap, other]}
  - {name: syntax, kind: enum, values: [plantuml, mermaid]}
  - {name: shows, kind: link-list, relation: shows}
---

# Type: diagram
"""
REL_SHOWS = """---
type: metamodel
construct: relation
name: shows
field: shows
direction: directed
edges:
  - {from: diagram, to: functional-requirement, cardinality: "0..*"}
---
"""
# without the edge to activity-model
REL_REALIZES = """---
type: metamodel
construct: relation
name: realizes
field: realizes
direction: directed
edges:
  - {from: runtime-scenario, to: functional-requirement, cardinality: "0..*"}
---
"""

_repo = Path(tempfile.mkdtemp())
for _f in ("functional-requirements", "diagrams", "domain-terms", "runtime-scenarios", "constraints"):
    (_repo / "sys42" / "spec" / "wiki" / _f).mkdir(parents=True)
(_repo / "sys42" / "spec" / "raw" / "sources").mkdir(parents=True)
(_repo / "sys42" / "method").mkdir(parents=True)
(_repo / "sys42" / "sys42.yaml").write_text('system_name: "Demo"\n', encoding="utf-8")
_mm = _repo / "sys42" / "method" / "metamodel"
shutil.copytree(REPO / "sys42" / "method" / "metamodel", _mm)
(_mm / "types" / "type.activity-model.md").unlink(missing_ok=True)
(_mm / "relations" / "relation.actors.md").unlink(missing_ok=True)
(_mm / "types" / "type.diagram.md").write_text(TYPE_DIAGRAM, encoding="utf-8")
(_mm / "relations" / "relation.shows.md").write_text(REL_SHOWS, encoding="utf-8")
(_mm / "relations" / "relation.realizes.md").write_text(REL_REALIZES, encoding="utf-8")
_fw = _mm / "frameworks" / "framework.req42.md"
_text = _fw.read_text(encoding="utf-8")
_new = re.sub(r"^  - \{id: R3,.*\n", R3, _text, count=1, flags=re.MULTILINE)
assert _new != _text, "framework.req42.md: no R3 block replaced"
_fw.write_text(_new, encoding="utf-8")


def _page(folder, stem, front, body=""):
    (_repo / "sys42" / "spec" / "wiki" / folder / f"{stem}.md").write_text(f"---\n{front}---\n\n{body}", encoding="utf-8")


_page("functional-requirements", "FR-001-order",
      "id: FR-001\ntype: functional-requirement\ntitle: Order\nstatus: draft\n",
      "# Order\n\n```plantuml\n@startuml\nA -> B\n@enduml\n```\n")
_page("diagrams", "ACT-001-capture",
      'id: ACT-001\ntype: diagram\ntitle: Capture\nstatus: draft\ndiagram-type: activity\n'
      'syntax: plantuml\nshows: ["[[FR-001-order]]"]\n',
      "# Capture\n\n```plantuml\n@startuml\nstart\n:capture;\nstop\n@enduml\n```\n")
_page("diagrams", "DIA-001-order-states",
      'id: DIA-001\ntype: diagram\ntitle: Order states\nstatus: draft\ndiagram-type: state\n'
      'syntax: mermaid\nshows: ["[[FR-001-order]]", "[[CON-001-one-currency]]"]\n',
      "# Order states\n\n```mermaid\nstateDiagram-v2\n  [*] --> open\n  open --> paid\n```\n")
_page("constraints", "CON-001-one-currency",
      "id: CON-001\ntype: constraint\ntitle: One currency\nstatus: draft\n", "# One currency\n")
_page("runtime-scenarios", "RS-001-place-order",
      'id: RS-001\ntype: runtime-scenario\ntitle: Place an order\nstatus: draft\n'
      'realizes: ["[[FR-001-order]]", "[[ACT-001-capture]]"]\n', "# Place an order\n")

for _var in ("WIKI_DIR", "RAW_SOURCES_DIR", "WIKI_CONFIG", "CUSTOM_DIR", "METAMODEL_DIR",
             "STEREOTYPES_DIR", "ANCHORS_DIR"):
    os.environ.pop(_var, None)
os.environ["REPO_DIR"] = str(_repo)
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"

sys.path.insert(0, str(HERE))
import app  # noqa: E402
import web.pages  # noqa: E402
import project.architecture  # noqa: E402
import project.terms  # noqa: E402

client = app.app.test_client()


def _get(url):
    r = client.get(url)
    assert r.status_code == 200, (url, r.status_code)
    return r.get_data(as_text=True)


def test_r3_holds_diagrams_and_keeps_its_view():
    _get("/")                      # one request reads the metamodel
    r3 = app.catalog.SECTION_BY_ID["R3"]
    assert (r3["role"], r3["href"], r3["folders"]) == ("diagram", "/req42/models", ["diagrams"]), r3
    assert r3["projections"] == ["entity-diagram"], r3
    assert app.catalog.section_for_path("/entity-diagram")["id"] == "R3"


def test_r3_shows_the_entity_diagram_and_lists_the_diagrams():
    body = _get("/req42/models")
    assert 'href="/entity-diagram"' in body, body
    assert "ACT-001" in body and "DIA-001" in body, body


def test_r3_tile_counts_model_pages():
    with app.app.test_request_context("/"):
        tile = web.pages.build_section_tile(app.catalog.SECTION_BY_ID["R3"])
        n = 2 + project.terms.data_model_count()
    assert (tile["unit"], tile["count"]) == ("model page", n), tile


def test_a_migrated_activity_model_keeps_its_id_as_a_diagram():
    _get("/")
    assert app.catalog.folder_for_prefix("ACT") == "diagrams"
    assert app.catalog.type_for_prefix("ACT") == "diagram"
    assert app.catalog.group_label("ACT") == "Activity diagrams"
    assert app.catalog.group_label("DIA") == "Diagrams"
    order = app.catalog.prefix_order()
    assert order.count("ACT") == 1 and order.index("DIA") < order.index("ACT"), order
    body = _get("/page/diagrams/ACT-001-capture")
    assert "language-plantuml" in body or "plantuml-diagram" in body, body


def test_a_mermaid_diagram_page_loads_mermaid():
    body = _get("/page/diagrams/DIA-001-order-states")
    assert "mermaid.min.js" in body and "language-mermaid" in body, body


def test_trace_panels_follow_the_relation_pages():
    """rel-realizes has no edge to activity models or diagrams any more, so
    the migrated ACT page shows no realized-by panel. The FR still does."""
    with app.app.test_request_context("/"):
        act = project.architecture.build_trace("ACT-001-capture", "diagrams")
        fr = project.architecture.build_trace("FR-001-order", "functional-requirements")
    assert act["realized_by"] == [], act["realized_by"]
    assert any("RS-001" in str(g) for g in fr["realized_by"]), fr["realized_by"]


def test_a_page_lists_the_diagrams_that_show_it():
    body = _get("/functional-requirements/FR-001-order")
    assert "DIA-001-order-states" in body and "ACT-001-capture" in body, body


def test_a_diagram_page_names_its_type_and_syntax():
    body = _get("/page/diagrams/DIA-001-order-states")
    head = body[body.index('id="diagram-fields"'):body.index("</dl>", body.index('id="diagram-fields"'))]
    assert "Diagram type" in head and ">state<" in head and "Syntax" in head and "mermaid" in head, head


def test_r3_lists_type_syntax_and_shows_with_a_type_filter():
    body = _get("/req42/models")
    for column in ("Diagram type", "Syntax", "Shows"):
        assert f">{column}</th>" in body, column
    assert '<tr data-status="draft" data-kind="activity">' in body, body
    assert '<tr data-status="draft" data-kind="state">' in body, body
    picker = body[body.index("data-list-kind"):body.index("</select>", body.index("data-list-kind"))]
    assert '<option value="activity">activity</option>' in picker and '<option value="state">state</option>' in picker, picker
    assert "Diagram type\n    <select data-list-kind>" in body, body


def test_a_plantuml_block_without_plantuml_shows_its_source_and_a_note():
    os.environ["DASH_PLANTUML"] = "off"
    try:
        body = _get("/page/diagrams/ACT-001-capture")
    finally:
        del os.environ["DASH_PLANTUML"]
    assert '<pre><code class="language-plantuml">' in body and "PlantUML diagrams render when the dashboard runs with Docker or Podman" in body


def test_only_a_diagram_page_draws_plantuml():
    """A PlantUML block on a page of another type stays a code block: no
    image, no note, and check-diagrams leaves it alone (#250)."""
    body = _get("/functional-requirements/FR-001-order")
    text = body[body.index('<article class="detail-pane">'):body.index("</article>")]
    assert '<pre><code class="language-plantuml">' in text, text
    assert "plantuml-diagram" not in text and "PlantUML diagrams render" not in text, text
    import check_diagrams  # noqa: E402
    fr = (_repo / "sys42" / "spec" / "wiki" / "functional-requirements" / "FR-001-order.md").read_text(encoding="utf-8")
    act = (_repo / "sys42" / "spec" / "wiki" / "diagrams" / "ACT-001-capture.md").read_text(encoding="utf-8")
    assert not check_diagrams.is_diagram(fr) and check_diagrams.is_diagram(act)


def _shown_in(body):
    if 'class="shown-in"' not in body:
        return ""
    start = body.index('class="shown-in"')
    return body[start:body.index("</section>", start)]


def test_a_page_draws_the_diagrams_that_show_it():
    """Decision 13 of meta#102: the FR draws both diagrams whose `shows:`
    names it, in ID order, each under its linked title. PlantUML is drawn in
    the container image, else its source shows with the note. The relations
    panel no longer lists them."""
    import plantuml  # noqa: E402
    body = _get("/functional-requirements/FR-001-order")
    panel = _shown_in(body)
    assert ">Shown in</h2>" in panel, body
    act, dia = panel.index("/page/diagrams/ACT-001-capture"), panel.index("/page/diagrams/DIA-001-order-states")
    assert act < dia, panel
    assert '<code class="language-mermaid">' in panel and "mermaid.min.js" in body, panel
    if plantuml.enabled():
        assert "plantuml-diagram" in panel, panel
    else:
        assert '<code class="language-plantuml">' in panel and "PlantUML diagrams render" in panel, panel
    relations = body[body.index('class="detail-relations"'):] if 'class="detail-relations"' in body else ""
    assert "ACT-001-capture" not in relations and "DIA-001-order-states" not in relations, relations
    # the generic detail page of another type draws them the same way
    con = _get("/page/constraints/CON-001-one-currency")
    assert "/page/diagrams/DIA-001-order-states" in _shown_in(con) and "mermaid.min.js" in con, con


def test_no_shown_in_without_a_diagram_or_on_the_diagram_itself():
    assert 'class="shown-in"' not in _get("/page/runtime-scenarios/RS-001-place-order")
    assert 'class="shown-in"' not in _get("/page/diagrams/ACT-001-capture")


def test_search_finds_a_word_in_a_diagram():
    """The text of a diagram block is part of the page's searched text, so a
    label in a diagram finds its page."""
    import search  # noqa: E402
    with app.app.test_request_context("/"):
        records = {r["id"]: r for r in search.build_search_records()}
    assert "paid" in records["DIA-001"]["plain"], records["DIA-001"]["plain"]
    assert "capture" in records["ACT-001"]["plain"], records["ACT-001"]["plain"]


if __name__ == "__main__":
    test_r3_holds_diagrams_and_keeps_its_view()
    test_r3_shows_the_entity_diagram_and_lists_the_diagrams()
    test_r3_tile_counts_model_pages()
    test_a_migrated_activity_model_keeps_its_id_as_a_diagram()
    test_a_mermaid_diagram_page_loads_mermaid()
    test_trace_panels_follow_the_relation_pages()
    test_a_page_lists_the_diagrams_that_show_it()
    test_a_diagram_page_names_its_type_and_syntax()
    test_r3_lists_type_syntax_and_shows_with_a_type_filter()
    test_a_plantuml_block_without_plantuml_shows_its_source_and_a_note()
    test_only_a_diagram_page_draws_plantuml()
    test_a_page_draws_the_diagrams_that_show_it()
    test_no_shown_in_without_a_diagram_or_on_the_diagram_itself()
    test_search_finds_a_word_in_a_diagram()
    print("OK: diagram type")
