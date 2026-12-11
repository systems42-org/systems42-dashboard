"""FR-075: metamodel titles follow the project language. A type's label and a
framework section's title show in the language `language:` in sys42.yaml names,
else in English; `<html lang>` names that language. No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_project_language.py
"""
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = Path(__file__).resolve().parents[2]

_repo = Path(tempfile.mkdtemp())
(_repo / "sys42" / "spec" / "wiki" / "constraints").mkdir(parents=True)
(_repo / "sys42" / "spec" / "raw" / "sources").mkdir(parents=True)
_mm = _repo / "sys42" / "method" / "metamodel"
shutil.copytree(REPO / "sys42" / "method" / "metamodel", _mm)
shutil.copytree(REPO / "sys42" / "method" / "anchors", _repo / "sys42" / "method" / "anchors")
(_repo / "sys42" / "spec" / "wiki" / "constraints" / "CON-001-budget.md").write_text(
    "---\nid: CON-001\ntype: constraint\ntitle: Budget\nstatus: draft\nrelated: []\n---\n\n# Budget\n",
    encoding="utf-8")
(_repo / "sys42" / "spec" / "wiki" / "domain-terms").mkdir()
(_repo / "sys42" / "spec" / "wiki" / "domain-terms" / "DT-001-budget.md").write_text(
    "---\nid: DT-001\ntype: domain-term\ntitle: Budget\nstatus: draft\n"
    "related: [\"[[BB-001-ledger]]\", \"[[STK-001-buyer]]\"]\n---\n\n# Budget\n",
    encoding="utf-8")
# a block and a stakeholder the term links: its network offers them as layers
for folder, stem, kind in (("building-blocks", "BB-001-ledger", "building-block"),
                           ("stakeholders", "STK-001-buyer", "stakeholder")):
    (_repo / "sys42" / "spec" / "wiki" / folder).mkdir()
    (_repo / "sys42" / "spec" / "wiki" / folder / f"{stem}.md").write_text(
        f"---\nid: {'-'.join(stem.split('-')[:2])}\ntype: {kind}\ntitle: {stem}\nstatus: draft\n"
        "related: []\n---\n\n# X\n", encoding="utf-8")
# an objective: its card carries the type's badge
(_repo / "sys42" / "spec" / "wiki" / "goals").mkdir()
(_repo / "sys42" / "spec" / "wiki" / "goals" / "GOAL-002-save.md").write_text(
    "---\nid: GOAL-002\ntype: goal\ntitle: Save\nstatus: draft\nstereotype: objective\nparent: []\n---\n\n# Save\n",
    encoding="utf-8")
(_repo / "sys42" / "spec" / "raw" / "sources" / "SRC-001-notes.md").write_text(
    "---\nid: SRC-001\ntype: source\ntitle: Notes\nstatus: captured\n---\n\n# Notes\n", encoding="utf-8")


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new), encoding="utf-8")


# Without a German translation: the type Resource and the section R1.
_edit(_mm / "types" / "type.resource.md", "translations: {de: Ressource}\n", "")
_edit(_mm / "frameworks" / "framework.req42.md", 'translations: {de: "Visionen und Ziele"}, ', "")
# A translation is text, not markup.
_edit(_mm / "types" / "type.context.md", "translations: {de: Kontext}", 'translations: {de: "Kontext <b>x</b>"}')

_CONFIG = _repo / "sys42" / "sys42.yaml"

os.environ["REPO_DIR"] = str(_repo)
for _k in ("WIKI_DIR", "WIKI_CONFIG", "RAW_SOURCES_DIR", "CUSTOM_DIR", "METAMODEL_DIR", "ANCHORS_DIR",
           "STEREOTYPES_DIR"):
    os.environ.pop(_k, None)
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"
sys.path.insert(0, str(HERE))

import app  # noqa: E402

client = app.app.test_client()

# home, the three areas, the section pages, a page, a source, the help and the metamodel
ROUTES = ("/", "/req42", "/arc42", "/commons", "/metamodel", "/help", "/page/constraints/CON-001-budget",
          "/goals", "/req42/functional-requirements", "/stakeholders", "/domain-terms", "/decisions",
          "/graph/domain-terms", "/source/SRC-001-notes", "/page/domain-terms/DT-001-budget")


def _head(html: str) -> tuple[str, str, str]:
    """The page's <title>, breadcrumb and first heading."""
    title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
    crumbs = re.search(r'<nav class="crumbs">(.*?)</nav>', html, re.S).group(1)
    h1 = re.search(r'<h1 class="page-h1">(.*?)</h1>', html, re.S)
    return title, crumbs, h1.group(1) if h1 else ""


def _language(line: str) -> None:
    _CONFIG.write_text('system_name: "Demo"\n' + line, encoding="utf-8")


def _get(route: str) -> str:
    r = client.get(route)
    assert r.status_code == 200, (route, r.status_code)
    return r.get_data(as_text=True)


def _terms(html: str) -> set[str]:
    """The type labels in the rows of /metamodel."""
    return set(re.findall(r'<span class="term">(.*?)</span>', html))


def _graph_labels(html: str) -> list[str]:
    m = re.search(r'<script[^>]*id="mm-graph-data"[^>]*>(.*?)</script>', html, re.DOTALL)
    assert m, "no graph data on /metamodel"
    return [n["data"]["label"] for n in json.loads(m.group(1))["nodes"]]


def _no_stray_separator(pages: dict[str, str]) -> None:
    for route, html in pages.items():
        assert not re.search(r'class="aliases">\s*·', html), route
        assert not re.search(r'·\s*</span>', html), route
    for label in _graph_labels(pages["/metamodel"]):
        assert not label.startswith("·") and not label.rstrip().endswith("·"), label


def test_english_without_a_setting_and_with_en():
    for line in ("", "language: en\n"):
        _language(line)
        pages = {r: _get(r) for r in ROUTES}
        for route, html in pages.items():
            assert '<html lang="en"' in html, (line, route)
            for german in ("Randbedingung", "Domänenterminologie", "Funktionale Anforderung", "Kontext"):
                assert german not in html, (line, route, german)
        terms = _terms(pages["/metamodel"])
        assert {"Constraint", "Goal", "Context", "Functional requirement"} <= terms, terms
        assert "Constraints" in pages["/commons"]
        _no_stray_separator(pages)


def test_german_titles_with_english_fallback():
    _language("language: de\n")
    pages = {r: _get(r) for r in ROUTES}
    for route, html in pages.items():
        assert '<html lang="de"' in html, route
    mm = pages["/metamodel"]
    terms = _terms(mm)
    # translated: only German
    assert {"Randbedingung", "Funktionale Anforderung", "Baustein"} <= terms, terms
    assert not {"Constraint", "Functional requirement", "Building block"} & terms, terms
    # no German translation: English
    assert "Resource" in terms, terms
    assert '<span class="mm-block-title">Vision &amp; Goals</span>' in mm
    # section titles in the navigation, on the tiles and on /metamodel
    assert "Randbedingungen" in pages["/commons"] and "Domänenterminologie" in pages["/commons"]
    assert "Randbedingungen" in pages["/"]
    assert "Vision &amp; Goals" in pages["/req42"]
    assert '<span class="mm-block-title">Randbedingungen</span>' in mm
    assert "C3 · Randbedingungen" in _graph_labels(mm)
    # the type of a page, on the page itself
    assert "Randbedingung" in pages["/page/constraints/CON-001-budget"]
    # the section pages name their section in title, breadcrumb and heading
    for route, german, english in (
            ("/req42/functional-requirements", "Funktionale Anforderungen", "Functional Requirements"),
            ("/stakeholders", "Stakeholder", "Stakeholders"),
            ("/domain-terms", "Domänenterminologie", "Domain Terms"),
            ("/decisions", "Entscheidungen", "Decisions")):
        for part in _head(pages[route]):
            assert german in part and english not in part, (route, part)
    assert "Domänenterminologie" in _head(pages["/graph/domain-terms"])[1]
    legend = re.search(r'<div class="graph-legend">.*?</div>', pages["/graph/domain-terms"], re.S).group(0)
    for german in ("Domänenbegriff", "Stakeholder", "Externe Schnittstelle", "Baustein"):
        assert german in legend, (german, legend)
    assert "Building block" not in legend and ">Term<" not in legend, legend
    # R1 has no German translation: English
    assert all("Vision &amp; Goals" in part or "Vision & Goals" in part for part in _head(pages["/goals"])[1:])
    # the term's own network: its layer buttons
    term = pages["/page/domain-terms/DT-001-budget"]
    layers = re.search(r'<div class="graph-toolbar" id="ego-layers">.*?</div>', term, re.S).group(0)
    assert ">Baustein <" in layers and "Building block" not in layers, layers
    # an objective's card badge
    assert '<span class="stereo">Ziel</span>' in pages["/goals"], "goal badge"
    # the type of a source
    assert '"Quelle"' in pages["/source/SRC-001-notes"] or ">Quelle<" in pages["/source/SRC-001-notes"]
    assert ">Source<" not in pages["/source/SRC-001-notes"]
    # a translation is escaped
    assert "Kontext &lt;b&gt;x&lt;/b&gt;" in mm and "Kontext <b>" not in mm
    _no_stray_separator(pages)


def test_the_intro_names_the_language():
    for line, code in (("", "en"), ("language: de\n", "de")):
        _language(line)
        r = client.get("/brand/intro.html")
        if r.status_code == 404:
            return  # the shipped brand has no intro
        assert f'<html lang="{code}"' in r.get_data(as_text=True), line


if __name__ == "__main__":
    test_english_without_a_setting_and_with_en()
    test_german_titles_with_english_fallback()
    test_the_intro_names_the_language()
    print("ok: metamodel titles follow the project language, else English")
