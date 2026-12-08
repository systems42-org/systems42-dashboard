"""FR-075: metamodel titles follow the project language. A type's label and a
framework section's title show in the language `language:` in wiki.yaml names,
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
REPO = Path(__file__).resolve().parents[4]

_repo = Path(tempfile.mkdtemp())
(_repo / "wiki" / "constraints").mkdir(parents=True)
(_repo / "raw" / "sources").mkdir(parents=True)
_mm = _repo / "_system" / "metamodel"
shutil.copytree(REPO / "_system" / "metamodel", _mm)
shutil.copytree(REPO / "_system" / "anchors", _repo / "_system" / "anchors")
(_repo / "wiki" / "constraints" / "CON-001-budget.md").write_text(
    "---\nid: CON-001\ntype: constraint\ntitle: Budget\nstatus: draft\nrelated: []\n---\n\n# Budget\n",
    encoding="utf-8")


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new), encoding="utf-8")


# Without a German translation: the type Goal and the section R1.
_edit(_mm / "types" / "type.goal.md", "translations: {de: Ziel}\n", "")
_edit(_mm / "frameworks" / "framework.req42.md", 'translations: {de: "Visionen und Ziele"}, ', "")
# A translation is text, not markup.
_edit(_mm / "types" / "type.context.md", "translations: {de: Kontext}", 'translations: {de: "Kontext <b>x</b>"}')

_CONFIG = _repo / "_system" / "wiki.yaml"

os.environ["REPO_DIR"] = str(_repo)
for _k in ("WIKI_DIR", "WIKI_CONFIG", "RAW_SOURCES_DIR", "DOCS_DIR", "METAMODEL_DIR", "ANCHORS_DIR",
           "STEREOTYPES_DIR"):
    os.environ.pop(_k, None)
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"
sys.path.insert(0, str(HERE))

import app  # noqa: E402

client = app.app.test_client()

# home, the three areas, a section, a page, the help and the metamodel
ROUTES = ("/", "/req42", "/arc42", "/commons", "/metamodel", "/help", "/page/constraints/CON-001-budget")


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
    assert "Goal" in terms, terms
    assert '<span class="mm-block-title">Vision &amp; Goals</span>' in mm
    # section titles in the navigation, on the tiles and on /metamodel
    assert "Randbedingungen" in pages["/commons"] and "Domänenterminologie" in pages["/commons"]
    assert "Randbedingungen" in pages["/"]
    assert "Vision &amp; Goals" in pages["/req42"]
    assert '<span class="mm-block-title">Randbedingungen</span>' in mm
    assert "C3 · Randbedingungen" in _graph_labels(mm)
    # the type of a page, on the page itself
    assert "Randbedingung" in pages["/page/constraints/CON-001-budget"]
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
