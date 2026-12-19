"""Acceptance checks for the roadmap fixture (metamodel 0.7 brought the roadmap) using Flask."""
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from datetime import date
from types import SimpleNamespace

import yaml

HERE = Path(__file__).resolve().parents[1]
FIXTURE = HERE / "tests/fixtures/roadmap-07"
os.environ.update(REPO_DIR=str(FIXTURE), DASH_STARTUP_GRACE="3600", DASH_HEARTBEAT_GRACE="3600")
sys.path.insert(0, str(HERE))

import app  # noqa: E402
import metamodel  # noqa: E402
from project import roadmap  # noqa: E402

client = app.app.test_client()


def get(path):
    response = client.get(path)
    assert response.status_code == 200, (path, response.status_code)
    return response.get_data(as_text=True)


def test_navigation_and_roadmap_order():
    area = get("/req42")
    assert 'href="/section/R4"' in area
    roadmap_tile = area.split('id="tile-r5"', 1)[1].split("</section>", 1)[0]
    assert 'href="/section/R5"' in roadmap_tile
    requirements = get("/req42/functional-requirements")
    listing = get("/section/R5")
    for path in ("/req42/story-map-by-release", "/req42/backlog-ranking"):
        assert f'class="tile-cta" href="{path}"' in roadmap_tile
        assert path not in requirements
        assert f'href="{path}"' in listing.split('<div class="table-card">', 1)[0]
        assert '<a href="/section/R5">Roadmap</a>' in get(path)
    resources = get("/section/R4")
    assert '/page/resources/RES-001-team-alpha' in resources and "Team Alpha" in resources
    team = get("/page/resources/RES-001-team-alpha")
    for marker in ('id="resource-fields"', ">team</span>", ">0 FTE</dd>",
                   ">Until 2027-06-30</dd>", "/page/stakeholders/STK-001-product-owner",
                   "This team delivers the checkout."):
        assert marker in team, marker
    markers = ('class="detail-head"', 'class="provenance"', '<h1 class="page-h1">',
               'class="detail-meta"', 'id="resource-fields"', '<article class="detail-pane">')
    positions = [team.index(marker) for marker in markers]
    assert positions == sorted(positions) and team.count('class="provenance"') == 1
    assert 'id="resource-fields"' not in get("/page/stakeholders/STK-001-product-owner")
    assert "metamodel-mismatch" not in listing
    assert re.findall(r'<td class="c-id"><code>(RDM-[0-9]+)</code>', listing) == [
        "RDM-007", "RDM-006", "RDM-005", "RDM-004", "RDM-002", "RDM-001", "RDM-003", "RDM-008"]
    for period in (">2027<", ">2027-Q1<", ">2027-01<", ">2027-01-01<", ">Open<"):
        assert period in listing, period
    detail = get("/page/roadmap/RDM-002-june")
    for marker in ("First checkout and order receipts.", "/functional-requirements/FR-001-checkout",
                   "/page/stakeholders/STK-001-product-owner", "/page/resources/RES-001-team-alpha"):
        assert marker in detail, marker
    assert "/page/building-blocks/BB-001-catalog" in get("/page/roadmap/RDM-004-day")


def test_release_labels_and_numeric_order():
    requirements = get("/req42/functional-requirements")
    assert 'data-sort="numeric" data-key="release"' in requirements
    assert '<span class="badge">June (main), July (1a)</span>' in requirements
    assert 'data-sort-value="5">June (main), July (1a)<' in requirements
    assert 'data-sort-value="5">June<' in requirements
    unplanned = next(row for row in requirements.split("</tr>") if "<code>FR-003</code>" in row)
    assert 'data-sort-value=""></td>' in unplanned
    assert "obsolete" not in requirements
    assert '<span class="badge">June (main), July (1a)</span>' in get("/functional-requirements/FR-001-checkout")
    assert '<span class="badge">June</span>' in get("/functional-requirements/FR-004-receipt")
    assert '<span class="badge">June</span>' not in get("/functional-requirements/FR-003-sales")


def test_legacy_and_unknown_version_keep_frontmatter():
    original = metamodel.METAMODEL_DIR
    try:
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "metamodel"
            shutil.copytree(original, folder)
            metamodel.METAMODEL_DIR = folder
            for version in ("0.6", "1.0"):           # older than the roadmap, and unknown
                (folder / "metamodel-version.md").write_text(f'---\nversion: "{version}"\n---\n')
                body = get("/req42/functional-requirements")
                assert 'data-sort="text" data-key="release"' in body
                assert ">obsolete<" in body and "June (main)" not in body
                assert 'class="metamodel-mismatch"' in body
                area = get("/req42")
                for path in ("/req42/story-map-by-release", "/req42/backlog-ranking"):
                    assert path not in area
                    assert client.get(path).status_code == 404
    finally:
        metamodel.METAMODEL_DIR = original


def test_every_supported_version_keeps_the_roadmap():
    original = metamodel.METAMODEL_DIR
    try:
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "metamodel"
            shutil.copytree(original, folder)
            metamodel.METAMODEL_DIR = folder
            for version in metamodel.SUPPORTED_VERSIONS:
                (folder / "metamodel-version.md").write_text(f'---\nversion: "{version}"\n---\n')
                area = get("/req42")
                for path in ("/req42/story-map-by-release", "/req42/backlog-ranking"):
                    assert path in area, (version, path)
                    assert client.get(path).status_code == 200, (version, path)
                assert "/req42/story-map-by-release" in get("/metamodel"), version
    finally:
        metamodel.METAMODEL_DIR = original


def test_yaml_timestamp_preserves_its_calendar_day():
    meta = yaml.safe_load("target-date: 2027-06-01T23:30:00-03:00")
    page = SimpleNamespace(meta=meta, id="RDM-009", stem="test")
    assert roadmap.target_date(page) == "2027-06-01"
    assert roadmap.order_key(page)[:3] == (False, date(2027, 6, 1), 3)


def test_grouped_views_preserve_slice_scope_and_backlog_rank():
    def sections(path):
        result = re.findall(r'<section class="fr-card release-group">(.*?)</section>', get(path), re.S)
        assert len(result) == 4, path
        for section, heading in zip(result, ("June</a>", "July</a>", "Open release</a>", "Unplanned</h2>")):
            assert heading in section, (path, heading)
        for section, date in zip(result[:3], ("2027-06-01", "2027-07", "Open")):
            assert f"Target date: {date}</span>" in section
        assert "Target date:" not in result[3]
        return result

    june, july, _, unplanned = sections("/req42/story-map-by-release")
    assert "main</span>" in june and "1a</span>" in july
    assert "1a</span>" not in june and "main</span>" not in july
    assert "Cancel checkout" in june, "standalone use case belongs in its release"
    assert june.count('href="/functional-requirements/FR-001-checkout"') == 1, june
    assert "Validate discount" not in june + july and "Validate discount" in unplanned
    assert ">Context</span>" in unplanned, "outline retains parent context without inheriting releases"

    june, july, _, unplanned = sections("/req42/backlog-ranking")
    assert "FR-001" in june and "FR-001" in july
    assert june.index("Order summary") < june.index("Issue receipt")
    assert "FR-002-product" not in june + unplanned and "FR-003-sales" not in june + unplanned
    assert "Validate discount" in unplanned and "Validate discount" not in june + july


if __name__ == "__main__":
    test_navigation_and_roadmap_order()
    test_release_labels_and_numeric_order()
    test_legacy_and_unknown_version_keep_frontmatter()
    test_every_supported_version_keeps_the_roadmap()
    test_yaml_timestamp_preserves_its_calendar_day()
    test_grouped_views_preserve_slice_scope_and_backlog_rank()
    print("OK: roadmap sections and release lookup")
