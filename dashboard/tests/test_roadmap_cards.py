"""The cards on the Roadmap page: each entry with the delivery state of its
targets (systems42#257). Runs on a copy of the roadmap fixture with delivery
records added."""
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parents[1]
WORK = tempfile.TemporaryDirectory()
REPO = Path(WORK.name) / "repo"
shutil.copytree(HERE / "tests/fixtures/roadmap-07", REPO)
WIKI = REPO / "sys42/spec/wiki"
os.environ.update(REPO_DIR=str(REPO), DASH_STARTUP_GRACE="3600", DASH_HEARTBEAT_GRACE="3600")
sys.path.insert(0, str(HERE))

import app  # noqa: E402

client = app.app.test_client()


def page():
    response = client.get("/section/R5")
    assert response.status_code == 200, response.status_code
    return response.get_data(as_text=True)


def cards(body):
    found = re.findall(r'<section class="fr-card roadmap-card" id="card-(.*?)">(.*?)</section>', body, re.S)
    return {stem.split("-")[0].upper() + "-" + stem.split("-")[1]: html for stem, html in found}


def deliver(fr_id, value):
    path = next((WIKI / "functional-requirements").glob(f"{fr_id}*.md"))
    text = re.sub(r"^delivery:.*\n", "", path.read_text(), flags=re.M)
    path.write_text(text.replace("\n---\n", f"\ndelivery: {value}\n---\n", 1))


def add_entry(number, title, extra):
    (WIKI / "roadmap" / f"RDM-{number}-{title.lower()}.md").write_text(
        f"---\nid: RDM-{number}\ntype: roadmap-entry\ntitle: {title}\n{extra}\n---\n\n# {title}\n")


def test_no_progress_in_a_wiki_without_delivery_records():
    body = page()
    assert list(cards(body)) == [
        "RDM-007", "RDM-006", "RDM-005", "RDM-004", "RDM-002", "RDM-001", "RDM-003", "RDM-008"]
    assert "roadmap-progress" not in body and "No delivery record" not in body
    assert body.index("roadmap-card") < body.index('class="table-card"'), "the table stays, below the cards"


def test_progress_and_open_targets():
    deliver("FR-004", "implemented")
    deliver("FR-006", "implemented")
    deliver("FR-008", "outdated")
    deliver("FR-001", "partial")
    june = cards(page())["RDM-002"]
    assert "2 of 5 requirements implemented" in june
    assert '<progress max="5" value="2"' in june
    assert "Target date: 2027-06-01" in june and ">release<" in june
    # open work first, in the order of the entry; what is implemented last
    order = [june.index(t) for t in ("Checkout</a>", "Cancel checkout</a>", "Manage checkout</a>",
                                     "Issue receipt</a>", "Order summary</a>")]
    assert order == sorted(order), order
    assert "delivery-partial" in june and "delivery-outdated" in june
    assert "No delivery record" in june.split("Manage checkout</a>", 1)[1].split("</li>", 1)[0]
    assert ">main</span>" in june
    # partial does not say which slice is built, so no slice counts as implemented
    assert "0 of 1 requirement implemented" in cards(page())["RDM-001"]
    assert "Target date: Open" in cards(page())["RDM-003"]


def test_building_blocks_carry_no_progress():
    block = cards(page())["RDM-004"]
    assert "/page/building-blocks/BB-001-catalog" in block
    assert "roadmap-progress" not in block and "No delivery record" not in block


def test_targets_that_cannot_be_counted():
    add_entry("009", "Mixed", "kind: deliverable\ntargets:\n"
              '  - {to: "[[FR-002-product]]"}\n  - {to: "[[FR-004]]"}\n  - {to: "[[FR-004]]"}\n'
              '  - {to: "[[FR-999-<gone>]]"}\n  - nonsense')
    add_entry("010", "Empty", "kind: deliverable\ntargets:")
    add_entry("011", "Old", "status: deprecated\nkind: release\ntargets: []")
    found = cards(page())
    mixed = found["RDM-009"]
    assert "1 of 1 requirement implemented" in mixed, "an epic carries no delivery state; a repeated target counts once"
    assert "Product</a>" in mixed and "No delivery record" not in mixed
    assert "FR-999-&lt;gone&gt;" in mixed and "page not found" in mixed
    assert "No targets yet" in found["RDM-010"]
    assert "RDM-011" not in found and "RDM-011" in page(), "a deprecated entry is only in the table"


if __name__ == "__main__":
    test_no_progress_in_a_wiki_without_delivery_records()
    test_progress_and_open_targets()
    test_building_blocks_carry_no_progress()
    test_targets_that_cannot_be_counted()
    print("OK: roadmap cards")
