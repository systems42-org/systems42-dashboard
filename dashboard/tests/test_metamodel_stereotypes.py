"""Since metamodel 0.3 a type page has no `stereotypes:` key: the values of
its `stereotype` field are the list (meta#106). metamodel.load() fills the key
from them, so the /metamodel page still names the stereotypes, and keeps a
declared list as it is. No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_metamodel_stereotypes.py
"""
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent
os.environ["WIKI_DIR"] = str(_HERE / "fixtures" / "wiki")
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"
sys.path.insert(0, str(_HERE.parent))

import app  # noqa: E402
import metamodel  # noqa: E402

_REAL = metamodel.METAMODEL_DIR


def _without_stereotypes_key() -> None:
    tmp = Path(tempfile.mkdtemp()) / "metamodel"
    shutil.copytree(_REAL, tmp)
    for page in (tmp / "types").glob("*.md"):
        text = page.read_text(encoding="utf-8")
        page.write_text(re.sub(r"^stereotypes:.*\n", "", text, flags=re.MULTILINE), encoding="utf-8")
    metamodel.METAMODEL_DIR = tmp
    metamodel.clear_caches()


def _stereotypes() -> dict:
    return {t["name"]: t["stereotypes"] for t in metamodel.load()["types"]}


def test_the_field_values_fill_the_list():
    before = _stereotypes()
    _without_stereotypes_key()
    try:
        after = _stereotypes()
        assert after["goal"] == ["vision", "objective"], after["goal"]
        assert after["deployment-node"] == ["environment", "host", "container", "service"], after
        assert after["issue"] == [], after["issue"]
        assert after == before, (before, after)
        page = app.app.test_client().get("/metamodel").get_data(as_text=True)
        assert "vision, objective" in page or ("vision" in page and "objective" in page), "stereotypes missing"
    finally:
        metamodel.METAMODEL_DIR = _REAL
        metamodel.clear_caches()


if __name__ == "__main__":
    test_the_field_values_fill_the_list()
    print("OK: metamodel stereotypes")
