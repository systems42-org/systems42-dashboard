"""A framework block without `title:` shows its ID wherever a block's name
shows: in the section navigation and on `/metamodel` (issue 205). With a
title both show the title. A block without an ID and a block entry that is
plain text are left out, and no route fails. No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_block_without_title.py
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
(_repo / "sys42" / "spec" / "wiki" / "diagrams").mkdir(parents=True)
(_repo / "sys42" / "spec" / "raw" / "sources").mkdir(parents=True)
(_repo / "sys42" / "method").mkdir(parents=True)
(_repo / "sys42" / "sys42.yaml").write_text('system_name: "Demo"\n', encoding="utf-8")
_mm = _repo / "sys42" / "method" / "metamodel"
shutil.copytree(REPO / "sys42" / "method" / "metamodel", _mm)
shutil.copytree(REPO / "sys42" / "method" / "anchors", _repo / "sys42" / "method" / "anchors")
(_repo / "sys42" / "spec" / "wiki" / "diagrams" / "ACT-001-order.md").write_text(
    "---\nid: ACT-001\ntype: diagram\ntitle: Order\nstatus: draft\nrelated: []\n---\n\n# Order\n",
    encoding="utf-8")

# R3 is the section whose `types` lists the type diagram.
_FW = _mm / "frameworks" / "framework.req42.md"
_R3 = re.compile(r"^  - \{id: R3,.*\}\n", re.MULTILINE)
_ORIGINAL = _FW.read_text(encoding="utf-8")
assert _R3.search(_ORIGINAL), "framework.req42.md declares no block R3"
assert "types: [diagram]" in _R3.search(_ORIGINAL).group(0)


def _declare(r3: str) -> None:
    """Write the framework with `r3` as its block R3, followed by a block
    without an ID and a block entry that is plain text."""
    _FW.write_text(_R3.sub(lambda m: f"  - {r3}\n"
                           '  - {number: "98", title: "Block without an ID", types: [diagram]}\n'
                           "  - a block that is plain text\n", _ORIGINAL, count=1), encoding="utf-8")


_declare("{id: R3, types: [diagram]}")

os.environ["REPO_DIR"] = str(_repo)
for _k in ("WIKI_DIR", "WIKI_CONFIG", "RAW_SOURCES_DIR", "CUSTOM_DIR", "METAMODEL_DIR", "ANCHORS_DIR",
           "STEREOTYPES_DIR"):
    os.environ.pop(_k, None)
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"
sys.path.insert(0, str(HERE))

import app  # noqa: E402
import catalog  # noqa: E402
import metamodel  # noqa: E402

client = app.app.test_client()


def _get(route: str) -> str:
    r = client.get(route)
    assert r.status_code == 200, (route, r.status_code)
    return r.get_data(as_text=True)


def _tile_title(html: str) -> str:
    """The name on the tile of section R3, the entry in the section navigation."""
    m = re.search(r'<a id="tile-r3".*?<h2 class="tile-title">(.*?)</h2>', html, re.DOTALL)
    assert m, "no tile for section R3"
    return m.group(1).strip()


def _graph_labels(html: str) -> dict[str, str]:
    """Block node id -> label, from the graph data `/metamodel` embeds."""
    m = re.search(r'<script[^>]*id="mm-graph-data"[^>]*>(.*?)</script>', html, re.DOTALL)
    assert m, "no graph data on /metamodel"
    return {n["data"]["id"]: n["data"]["label"] for n in json.loads(m.group(1))["nodes"]
            if n["data"].get("is_block")}


def _shown(name: str) -> None:
    """`name` is what every view shows for block R3."""
    assert metamodel.block_title({"id": "R3", "title": name if name != "R3" else None}) == name
    section = next(s for s in catalog.build(metamodel.blocks()) if s["id"] == "R3")
    assert section["title"] == name, section
    loaded = next(b for b in metamodel.load()["blocks"] if b["id"] == "R3")
    assert loaded["title"] == name, loaded

    assert _tile_title(_get("/req42")) == name, _tile_title(_get("/req42"))
    assert f"<h1 class=\"page-h1\"><span class=\"req42-num\">R3</span> {name} " in _get("/req42/models")

    page = _get("/metamodel")
    assert ('<span class="mm-block-chip">R3</span> '
            f'<span class="mm-block-title">{name}</span>') in page, name
    assert _graph_labels(page)["block:R3"] == f"R3 · {name}", _graph_labels(page)


def test_a_block_without_a_title_shows_its_id():
    _shown("R3")


def test_blocks_without_an_id_or_as_plain_text_are_left_out():
    loaded = metamodel.load()["blocks"]
    assert all(isinstance(b, dict) and b["id"] for b in loaded), loaded
    assert sorted(b["id"] for b in loaded) == sorted(b["id"] for b in metamodel.blocks())
    for route in ("/", "/req42", "/arc42", "/commons", "/metamodel", "/req42/models",
                  "/page/diagrams/ACT-001-order"):
        assert "Block without an ID" not in _get(route), route
    # the count on /metamodel is of the blocks that are shown
    n_in = sum(1 for b in loaded if b.get("scope") == "in")
    assert f"{n_in} of {len(loaded)} sections are captured" in _get("/metamodel")


def test_a_title_shows_in_both_views():
    _declare('{id: R3, title: "Helper Models", types: [diagram]}')
    _shown("Helper Models")


if __name__ == "__main__":
    test_a_block_without_a_title_shows_its_id()
    test_blocks_without_an_id_or_as_plain_text_are_left_out()
    test_a_title_shows_in_both_views()
    print("ok: a block without a title shows its ID in the navigation and on /metamodel")
