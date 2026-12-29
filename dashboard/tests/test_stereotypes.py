"""Stereotypes (meta DR-044): a stereotype extends one type with its own
fields, rules and template. The dashboard reads the shipped ones from
`sys42/method/metamodel/stereotypes/` and a project's own from
`custom/stereotypes/`, takes the level-marked sections of a functional
requirement's stereotype from its template in `sys42/method/templates/<language>/`
or `custom/templates/<language>/`, and shows them on /metamodel. No pytest
dependency.

The test builds a repository of its own: a copy of the real metamodel and
templates, plus one project stereotype with its template.

Run from the dashboard dir:
    .venv/bin/python tests/test_stereotypes.py
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
_tmp = Path(tempfile.mkdtemp())
_mm = _tmp / "sys42" / "method" / "metamodel"
shutil.copytree(REPO / "sys42" / "method" / "metamodel", _mm)
shutil.copytree(REPO / "sys42" / "method" / "templates", _tmp / "sys42" / "method" / "templates")

_own = _tmp / "sys42" / "custom" / "stereotypes"
_own.mkdir(parents=True)
(_own / "README.md").write_text("# Project stereotypes\n\nNo frontmatter: not a stereotype.\n",
                                encoding="utf-8")
_BRIEF = """---
type: metamodel
construct: stereotype
name: ReportBrief
title: Report brief
summary: "An information need: who asks, which decision it serves."
extends: functional-requirement
levels: [brief, metric]
fields:
  - {name: audience, kind: link, required: true, doc: "who reads the report"}
anchors: []
---

# Stereotype: Report brief
"""
(_own / "stereotype.functional-requirement.reportbrief.md").write_text(_BRIEF, encoding="utf-8")
_own_templates = _tmp / "sys42" / "custom" / "templates" / "en"
_own_templates.mkdir(parents=True)
(_own_templates / "template.functional-requirement.ReportBrief.md").write_text("""---
audience:
---

# {{title}}

<!-- super -->

<!-- levels: brief, metric -->
## Information need

<!-- levels: metric -->
**Metric definition.** {formula}
""", encoding="utf-8")
# a page without a name, and one that extends no type, define nothing
(_own / "stereotype.functional-requirement.nameless.md").write_text(
    "---\ntype: metamodel\nconstruct: stereotype\nextends: functional-requirement\nlevels: [a]\n---\n\n# x\n",
    encoding="utf-8")
(_own / "stereotype.orphan.md").write_text(
    "---\ntype: metamodel\nconstruct: stereotype\nname: orphan\n---\n\n# x\n", encoding="utf-8")

_cfg = _tmp / "sys42" / "sys42.yaml"
_cfg.write_text("system_name: Stereotypes\n", encoding="utf-8")

os.environ["METAMODEL_DIR"] = str(_mm)
os.environ.pop("STEREOTYPES_DIR", None)
os.environ["WIKI_DIR"] = str(HERE / "fixtures" / "wiki")
os.environ["WIKI_CONFIG"] = str(_cfg)
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"
sys.path.insert(0, str(HERE.parent))

import app  # noqa: E402
import settings  # noqa: E402
import metamodel  # noqa: E402

FR = "functional-requirement"


def _row(body: str, anchor: str) -> str:
    start = body.index(f'id="{anchor}"')
    return body[start:body.index("</tr>", start)]


def _metamodel_page() -> str:
    r = app.app.test_client().get("/metamodel")
    assert r.status_code == 200
    return r.get_data(as_text=True)


def test_shipped_and_project_stereotypes_are_read():
    found = [(n["extends"], n["name"], n["_own"]) for n in metamodel.load()["stereotypes"]]
    # the README has no frontmatter; the nameless page and the one that extends
    # no type define nothing
    assert found == [
        ("domain-term", "entity", False), ("domain-term", "sum-type", False),
        ("domain-term", "value-object", False),
        (FR, "agile", False), (FR, "ears", False), (FR, "prose", False),
        (FR, "ReportBrief", True), (FR, "use-case", False),
        ("goal", "objective", False), ("goal", "vision", False)], found
    uc = next(n for n in metamodel.type_stereotypes(FR) if n["name"] == "use-case")
    assert uc["levels"] == ["kite", "sea", "fish"]
    assert [f["name"] for f in uc["fields"]] == ["primary-actor", "supporting-actors", "use-case-scope"]
    # a stereotype without levels has an empty list
    assert next(n for n in metamodel.type_stereotypes("goal") if n["name"] == "vision")["levels"] == []


def test_an_open_type_lists_the_projects_stereotypes():
    types = {t["name"]: t for t in metamodel.load()["types"]}
    assert types[FR]["stereotypes"] == ["agile", "use-case", "ears", "prose", "ReportBrief"], types[FR]["stereotypes"]
    # a closed type lists its field's values only, a plain classification included
    assert types["deployment-node"]["stereotypes"] == ["environment", "host", "container", "service"]


def test_sections_come_from_the_templates_level_markers():
    agile = next(n for n in metamodel.type_stereotypes(FR) if n["name"] == "agile")
    sections = {s["heading"]: s["levels"] for s in agile["_sections"]}
    assert sections["Story"] == ["epic", "feature", "story"], sections
    assert sections["Acceptance criteria"] == ["story"], sections   # a **Label.** block
    assert sections["PROBLEM / GOAL"] == ["epic", "feature"], sections
    own = next(n for n in metamodel.type_stereotypes(FR) if n["name"] == "ReportBrief")
    assert [(s["heading"], s["levels"]) for s in own["_sections"]] == [
        ("Information need", ["brief", "metric"]), ("Metric definition", ["metric"])]
    # text before the first marker is no section
    assert metamodel.template_sections("# {{title}}\n\n<!-- super -->\n") == []


def test_template_language_falls_back_to_english():
    de = _tmp / "sys42" / "method" / "templates" / "de"
    try:
        # no German folder: the English templates
        assert metamodel.template_path(FR, "agile", "de") == _tmp / "sys42" / "method" / "templates" / "en" / "template.functional-requirement.agile.md"
        de.mkdir()
        (de / "template.functional-requirement.agile.md").write_text(
            "# {{title}}\n\n<!-- levels: epic, feature, story -->\n## Geschichte\n", encoding="utf-8")
        _cfg.write_text("system_name: Stereotypes\nlanguage: de\n", encoding="utf-8")
        assert settings.wiki_config()["language"] == "de"
        assert "<code>Geschichte</code>" in _row(_metamodel_page(), f"stereotype-{FR}-agile")
        # a stereotype German lacks still has its English sections
        assert "<code>Preconditions</code>" in _row(_metamodel_page(), f"stereotype-{FR}-use-case")
    finally:
        shutil.rmtree(de, ignore_errors=True)
        _cfg.write_text("system_name: Stereotypes\n", encoding="utf-8")


def test_template_names_and_symlinks_stay_in_the_template_folder():
    """The names come from the wiki: a separator names no template, and a
    template symlinked out of its folder is not read."""
    assert metamodel.template_path(FR, "../../../etc/x") is None
    assert metamodel.template_path("x/..", "agile") is None
    outside = Path(tempfile.mkdtemp()) / "secret.md"
    outside.write_text("<!-- levels: brief -->\n## Secret heading\n", encoding="utf-8")
    link = _own_templates / "template.functional-requirement.ReportBrief.md"
    saved = link.read_text(encoding="utf-8")
    try:
        link.unlink()
        link.symlink_to(outside)
        assert metamodel.template_path(FR, "ReportBrief") is None
        own = next(n for n in metamodel.type_stereotypes(FR) if n["name"] == "ReportBrief")
        assert own["_sections"] == [], own["_sections"]
    finally:
        link.unlink()
        link.write_text(saved, encoding="utf-8")
    # a language folder symlinked out of the templates folder is not read either
    away = Path(tempfile.mkdtemp())
    (away / "template.functional-requirement.ReportBrief.md").write_text(
        "<!-- levels: brief -->\n## Secret heading\n", encoding="utf-8")
    xx = _own_templates.parent / "xx"
    try:
        xx.symlink_to(away, target_is_directory=True)
        assert metamodel.template_path(FR, "ReportBrief", "xx") == link
    finally:
        xx.unlink()



def test_anchors_name_stereotypes_by_name_alias_and_file():
    anchors = metamodel.anchors(metamodel.load())
    assert anchors["agile"] == f"stereotype-{FR}-agile"
    assert anchors["Cockburn"] == anchors["use-case"] == f"stereotype-{FR}-use-case"
    assert anchors["stereotype.goal.vision"] == "stereotype-goal-vision"
    assert anchors["relation.parent"] == "rel-parent" and anchors["type.goal"] == "type-goal"
    assert anchors["framework.req42"] == "fw-req42"
    assert anchors["FR"] == "type-functional-requirement"   # types still win their names


def test_default_comes_from_the_type_unless_wiki_yaml_names_one():
    assert settings.wiki_config()["default_stereotypes"] == {}
    body = _metamodel_page()
    assert body.index(f'id="stereotype-{FR}-agile"') < body.index(f'id="stereotype-{FR}-ears"')
    assert "<span class=\"badge\">default</span>" in _row(body, f"stereotype-{FR}-agile")      # default-stereotype: agile
    assert "<span class=\"badge\">default</span>" not in _row(body, f"stereotype-{FR}-ears")
    _cfg.write_text("system_name: Stereotypes\ndefault_stereotypes: {functional-requirement: EARS}\n",
                    encoding="utf-8")
    try:
        assert settings.wiki_config()["default_stereotypes"] == {FR: "ears"}
        body = _metamodel_page()
        # within the type the default comes first, then the others by name
        order = [body.index(f'id="stereotype-{FR}-{n}"') for n in ("ears", "agile", "prose", "ReportBrief", "use-case")]
        assert order == sorted(order), order
        assert "<span class=\"badge\">default</span>" in _row(body, f"stereotype-{FR}-ears") and "<span class=\"badge\">default</span>" not in _row(body, f"stereotype-{FR}-agile")
        # a project stereotype whose name has capitals is the default all the same
        _cfg.write_text("system_name: Stereotypes\ndefault_stereotypes: {functional-requirement: ReportBrief}\n",
                        encoding="utf-8")
        body = _metamodel_page()
        assert body.index(f'id="stereotype-{FR}-ReportBrief"') < body.index(f'id="stereotype-{FR}-agile"')
        assert "<span class=\"badge\">default</span>" in _row(body, f"stereotype-{FR}-ReportBrief")
        # anything but a mapping is ignored
        _cfg.write_text("system_name: Stereotypes\ndefault_stereotypes: agile\n", encoding="utf-8")
        assert settings.wiki_config()["default_stereotypes"] == {}
    finally:
        _cfg.write_text("system_name: Stereotypes\n", encoding="utf-8")


def test_metamodel_page_shows_levels_fields_and_sections():
    body = _metamodel_page()
    assert 'href="#stereotypes"' in body
    uc = _row(body, f"stereotype-{FR}-use-case")
    assert "kite → sea → fish" in uc
    assert "<code>use-case-scope</code> *" in uc
    assert "<code>Preconditions</code> <span class=\"aliases\">sea, fish</span>" in uc
    own = _row(body, f"stereotype-{FR}-ReportBrief")
    assert "brief → metric" in own and "<code>audience</code> *" in own and ">project<" in own
    vision = _row(body, "stereotype-goal-vision")
    # the vision declares no own fields since metamodel 0.6 (meta#140)
    assert 'href="#type-goal"' in vision and "tile_claim" not in vision, vision
    # the type row links its stereotypes, marks the default, and says it is open
    fr_type = _row(body, "type-functional-requirement")
    assert f'href="#stereotype-{FR}-agile" title="default stereotype"' in fr_type, fr_type
    assert "open: a project may add its own" in fr_type
    # a value without a page is no link
    node = _row(body, "type-deployment-node")
    assert '<span class="badge mm-stereo">host</span>' in node, node
    # a rule narrowed by stereotype and level says so
    rule = _row(body, "rule-fr-traces-to-goal")
    assert "stereotype agile; level epic, feature" in rule, rule


def test_a_field_names_the_stereotypes_it_applies_to():
    body = _metamodel_page()
    term = _row(body, "type-domain-term")
    assert "only entity, value-object, sum-type" in term, term


def test_no_stereotypes_folder_says_so():
    saved = metamodel.STEREOTYPES_DIR
    stash = _tmp / "stash"
    try:
        metamodel.STEREOTYPES_DIR = _tmp / "absent"
        shutil.move(str(_mm / "stereotypes"), str(stash))
        assert metamodel.load()["stereotypes"] == []
        assert "No stereotypes declared" in _metamodel_page()
    finally:
        shutil.move(str(stash), str(_mm / "stereotypes"))
        metamodel.STEREOTYPES_DIR = saved


def test_own_stereotypes_folder():
    """sys42/custom/stereotypes/ next to sys42/method/, or STEREOTYPES_DIR; a removed page
    leaves no stale cache entry."""
    saved = metamodel.METAMODEL_DIR, metamodel.STEREOTYPES_DIR
    root = Path(tempfile.mkdtemp())
    try:
        metamodel.METAMODEL_DIR, metamodel.STEREOTYPES_DIR = root / "sys42" / "method" / "metamodel", None
        new = root / "sys42" / "custom" / "stereotypes"
        assert metamodel.own_stereotypes_dir() == new
        new.mkdir(parents=True)
        (new / "stereotype.functional-requirement.newbrief.md").write_text(
            _BRIEF.replace("ReportBrief", "NewBrief"), encoding="utf-8")
        assert {n["name"] for n in metamodel.stereotypes()} == {"NewBrief"}
        (new / "stereotype.functional-requirement.newbrief.md").unlink()
        assert metamodel.stereotypes() == []
        metamodel.STEREOTYPES_DIR = root / "elsewhere"
        assert metamodel.own_stereotypes_dir() == root / "elsewhere"   # STEREOTYPES_DIR wins
    finally:
        metamodel.METAMODEL_DIR, metamodel.STEREOTYPES_DIR = saved
        shutil.rmtree(root)


if __name__ == "__main__":
    test_shipped_and_project_stereotypes_are_read()
    test_an_open_type_lists_the_projects_stereotypes()
    test_sections_come_from_the_templates_level_markers()
    test_template_language_falls_back_to_english()
    test_template_names_and_symlinks_stay_in_the_template_folder()
    test_anchors_name_stereotypes_by_name_alias_and_file()
    test_default_comes_from_the_type_unless_wiki_yaml_names_one()
    test_metamodel_page_shows_levels_fields_and_sections()
    test_a_field_names_the_stereotypes_it_applies_to()
    test_no_stereotypes_folder_says_so()
    test_own_stereotypes_folder()
    print("ALL PASSED")
