"""The area colour bar under the topbar: present on area and section pages,
absent on home, ADRs and help; hidden areas lose it. Colour is never the only
cue: wherever an area colour shows, text names the same area (FR-069, #242).
No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_area_chrome.py
"""
import os
import re
import sys
import tempfile
from pathlib import Path

WIKI_FOLDERS = [
    "domain-terms", "goals", "stakeholders", "context", "external-interfaces",
    "activity-models", "functional-requirements",
    "quality-requirements", "constraints", "issues",
]
_tmp = Path(tempfile.mkdtemp())
_wiki = _tmp / "wiki"
for _f in WIKI_FOLDERS:
    (_wiki / _f).mkdir(parents=True)
(_tmp / "sources").mkdir()
os.environ["WIKI_DIR"] = str(_wiki)
os.environ["RAW_SOURCES_DIR"] = str(_tmp / "sources")
os.environ["WIKI_CONFIG"] = str(_tmp / "wiki.yaml")
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app  # noqa: E402
import wiki  # noqa: E402
import session  # noqa: E402


def _get(path):
    wiki._PARSE_CACHE.clear()
    return app.app.test_client().get(path).get_data(as_text=True)


def test_bar_on_section_and_area_pages_only():
    session.set_view([])
    assert 'class="area-bar area-bar-req"' in _get("/goals")
    assert 'class="area-bar area-bar-req"' in _get("/req42/functional-requirements")
    assert 'class="area-bar area-bar-fuse"' in _get("/stakeholders")
    assert 'class="area-bar area-bar-fuse"' in _get("/commons")
    assert "area-bar-2" not in _get("/commons")                          # no two-colour bar any more (#232)
    for path in ("/", "/search", "/join"):
        assert 'class="area-bar' not in _get(path), path


def test_hidden_area_has_no_bar_but_still_renders():
    session.set_view(["commons"])
    body = _get("/stakeholders")
    assert 'class="area-bar' not in body
    assert 'class="mainnav"' in body
    session.set_view([])


def test_colour_is_never_the_only_cue():
    """Under tritanopia req green and fuse teal look alike (#242), so every
    colour use needs a text label for the same area."""
    import catalog
    session.set_view([])
    letter = {"requirements": "R", "architecture": "A", "commons": "C"}
    pages = [(a["href"], a) for a in catalog.AREAS]
    pages += [(s["href"], catalog.AREA_BY_KEY[s["area"]]) for s in catalog.SECTIONS
              if s["scope"] == "in" and not s["href"].startswith("/section/")]
    for href, area in pages:
        body = _get(href)
        bar = re.search(r'class="area-bar area-bar-(\w+)"', body)
        assert bar and [bar.group(1)] == area["colors"], href
        crumbs = re.search(r'<nav class="crumbs">(.*?)</nav>', body, re.S)
        assert crumbs and area["label"] in crumbs.group(1), href     # the bar's area, in words
    home = _get("/")
    for a in catalog.AREAS:                                          # home tiles: colour + area name
        assert f'eyebrow-{a["colors"][0]}">{a["key"]}</span>' in home, a["key"]
    for s in catalog.SECTIONS:                                       # view dialog chips show the ID
        assert s["id"][0] == letter[s["area"]], s["id"]


if __name__ == "__main__":
    test_bar_on_section_and_area_pages_only()
    test_hidden_area_has_no_bar_but_still_renders()
    test_colour_is_never_the_only_cue()
    print("OK: area chrome")
