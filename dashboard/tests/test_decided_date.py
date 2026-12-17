"""An undecided record shows no decision date (issue #290).

`decided:` is when the decision was taken, not when the page was written
(type.decision-record). The projection used to fall back to `created:` when
`decided:` was empty, so a record still in review showed its creation date
in the Decided column and sorted as if decided on that day.

Run from the dashboard dir:
    .venv/bin/python tests/test_decided_date.py
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

_system = Path(__file__).resolve().parents[2] / "sys42" / "method"
_repo = Path(tempfile.mkdtemp()) / "repo"
_wiki = _repo / "wiki"
(_wiki / "decisions").mkdir(parents=True)
(_repo / "raw" / "sources").mkdir(parents=True)
(_repo / "docs").mkdir()
_metamodel = _repo / "sys42" / "method" / "metamodel"
shutil.copytree(_system / "metamodel", _metamodel)
shutil.copytree(_system / "anchors", _repo / "sys42" / "method" / "anchors")
(_repo / "sys42" / "sys42.yaml").write_text("system_name: Decided\n", encoding="utf-8")


def _record(stem, frontmatter):
    (_wiki / "decisions" / f"{stem}.md").write_text(
        f"---\ntype: decision-record\nkind: architecture\n{frontmatter}\n---\n# T\n", encoding="utf-8")


_record("DR-001-still-in-review", "id: DR-001\ntitle: Still in review\nstatus: review\n"
        "created: 2026-11-01\ndecided: null")
_record("DR-002-no-decided-field", "id: DR-002\ntitle: No decided field\nstatus: draft\n"
        "created: 2026-11-03")
_record("DR-003-decided-later", "id: DR-003\ntitle: Decided later\nstatus: accepted\n"
        "created: 2026-11-02\ndecided: 2026-11-09")

os.environ["REPO_DIR"] = str(_repo)
os.environ["WIKI_DIR"] = str(_wiki)
os.environ["WIKI_CONFIG"] = str(_repo / "sys42" / "sys42.yaml")
os.environ["RAW_SOURCES_DIR"] = str(_repo / "raw" / "sources")
os.environ["CUSTOM_DIR"] = str(_repo / "docs")
os.environ["METAMODEL_DIR"] = str(_metamodel)
for _name in ("STEREOTYPES_DIR", "ANCHORS_DIR"):
    os.environ.pop(_name, None)
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # import app.py

import app  # noqa: E402
import project.architecture  # noqa: E402


def _decided():
    with app.app.test_request_context():
        return {d["id"]: d["decided"] for d in project.architecture.load_decisions()}


def _row(body, rid):
    start = body.index(f">{rid}<")
    row = body[body.rindex("<tr", 0, start):body.index("</tr>", start)]
    return row


def test_an_undecided_record_has_no_decision_date():
    d = _decided()
    assert d["DR-001"] == "—", d
    assert d["DR-002"] == "—", d


def test_a_real_decision_date_is_kept():
    assert _decided()["DR-003"] == "2026-11-09"


def test_the_list_shows_no_creation_date_as_decided():
    body = app.app.test_client().get("/decisions").get_data(as_text=True)
    review = _row(body, "DR-001")
    assert "2026-11-01" not in review, review
    assert 'data-sort-value=""' in review, review
    assert "2026-11-09" in _row(body, "DR-003")


if __name__ == "__main__":
    test_an_undecided_record_has_no_decision_date()
    test_a_real_decision_date_is_kept()
    test_the_list_shows_no_creation_date_as_decided()
    print("OK: undecided records show no decision date; real decision dates are kept")
