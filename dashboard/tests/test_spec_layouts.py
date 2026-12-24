"""One release reads a wiki on metamodel 0.8 and on 0.9 to 10 (FR-079, FR-043).

0.8 keeps sources in sys42/spec/raw/ (records in raw/sources/), 0.9 and later in
sys42/spec/inbox/ and sys42/spec/archive/ (records in archive/sources/,
meta DR-054). Each case builds a small repository from this repository's
metamodel and starts the app in its own process with only REPO_DIR set, as
the image and the launcher do. No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_spec_layouts.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent

SOURCE = """---
id: {id}
type: source
title: {title}
status: captured
created: 2026-12-19
updated: 2026-12-19
tags: [source]
source-type: ticket
origin: {origin}
captured: 2026-12-19
sha256: n/a
captured-pages: ["[[DT-001-tour]]"]
---

# {title}

One line about the source.
"""

TERM = """---
id: DT-001
type: domain-term
title: Tour
status: draft
created: 2026-12-19
updated: 2026-12-19
sources: ["{source_link}", "[[SRC-404-ghost]]"]
related: []
tags: [domain-term]
---

# Tour

**Definition.** A travelling exhibition, see [[SRC-001-brief]],
[[raw/sources/SRC-001-brief|the brief]], [[archive/sources/SRC-001-brief|the brief again]]
and [[sys42/spec/raw/sources/SRC-001-brief|once more]].
"""


def make_repo(version: str, folders: dict[str, list[str]]) -> Path:
    """A repository on metamodel `version`. `folders` maps a folder below
    sys42/spec/ to the source records it holds."""
    root = Path(tempfile.mkdtemp())
    sys42 = root / "sys42"
    shutil.copytree(ROOT / "sys42" / "method" / "metamodel", sys42 / "method" / "metamodel")
    shutil.copytree(ROOT / "sys42" / "method" / "anchors", sys42 / "method" / "anchors")
    shutil.copy(ROOT / "sys42" / "sys42.yaml", sys42 / "sys42.yaml")
    mm = sys42 / "method" / "metamodel"
    vfile = mm / "metamodel-version.md"
    vfile.write_text(re.sub(r'^version: .*$', f'version: "{version}"', vfile.read_text(encoding="utf-8"),
                            count=1, flags=re.M), encoding="utf-8")
    if version != "0.8":                       # the Source type moved with the layout
        tfile = mm / "types" / "type.source.md"
        tfile.write_text(tfile.read_text(encoding="utf-8").replace("folder: raw/sources", "folder: archive/sources"),
                         encoding="utf-8")
    spec = sys42 / "spec"
    (spec / "wiki" / "domain-terms").mkdir(parents=True)
    newest = "archive/sources" if "archive/sources" in folders else "raw/sources"
    (spec / "wiki" / "domain-terms" / "DT-001-tour.md").write_text(
        TERM.format(source_link=f"[[{newest}/SRC-001-brief]]"), encoding="utf-8")
    (spec / "wiki" / "domain-terms" / "DT-002-show.md").write_text(
        TERM.replace('sources: ["{source_link}", "[[SRC-404-ghost]]"]', "sources: []")
            .replace("DT-001", "DT-002").replace("Tour", "Show"), encoding="utf-8")
    for folder, stems in folders.items():
        (spec / folder).mkdir(parents=True)
        for stem in stems:
            sid = "-".join(stem.split("-")[:2])
            (spec / folder / f"{stem}.md").write_text(
                SOURCE.format(id=sid, title=f"Record {sid}", origin=f"{folder.split('/')[0]}/captured/{stem}.md"),
                encoding="utf-8")
    return root


# Runs inside the child process: everything the reader sees of the sources.
PROBE = r"""
import json, preflight, metamodel, wiki, search, links
from pathlib import Path
import app
c = app.app.test_client()
out = {}
out["missing"] = preflight.missing(Path(wiki.REPO_DIR))
out["version"] = metamodel.version_check()
out["sources_dir"] = str(wiki.sources_dir().relative_to(wiki.SYS42_DIR))
out["sources"] = sorted(p.stem for p in wiki.load_sources())
term = c.get("/page/domain-terms/DT-001-tour").get_data(as_text=True)
out["term"] = term
out["unsourced"] = c.get("/page/domain-terms/DT-002-show").get_data(as_text=True)
out["home"] = c.get("/").get_data(as_text=True)
out["source_page"] = c.get("/source/SRC-001-brief").get_data(as_text=True)
out["source_9"] = c.get("/source/SRC-009-older").status_code
out["metamodel"] = c.get("/metamodel").get_data(as_text=True)
out["issues"] = c.get("/issues").get_data(as_text=True)
page = links.page_index()["DT-001-tour"]
out["link_targets"] = sorted(page.link_targets())
out["search_text"] = search.search_plain(page, links.title_index())
print("PROBE" + json.dumps(out))
"""


def probe(repo: Path) -> dict:
    env = {k: v for k, v in os.environ.items()
           if k not in ("WIKI_DIR", "RAW_SOURCES_DIR", "CUSTOM_DIR", "METAMODEL_DIR", "ANCHORS_DIR", "WIKI_CONFIG")}
    env.update(REPO_DIR=str(repo), DASH_STARTUP_GRACE="3600", DASH_HEARTBEAT_GRACE="3600")
    run = subprocess.run([sys.executable, "-c", PROBE], cwd=HERE, env=env, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    line = next(x for x in run.stdout.splitlines() if x.startswith("PROBE"))
    return json.loads(line[len("PROBE"):])


def check_reader_view(r: dict, inbox: str) -> None:
    """The criteria of FR-079 as the reader sees them, the same in each layout."""
    # the start check needs no source folder (CON-005), and the version is supported
    assert r["missing"] == [], r["missing"]
    assert r["version"]["state"] == "supported", r["version"]
    assert "metamodel-mismatch" not in r["home"]
    # 1. the Sources row: ID and title, leading to the source page
    assert 'href="/source/SRC-001-brief"' in r["term"] and "Record SRC-001" in r["term"]
    # 2. a source without a record: its name in a dashed chip, marked as not found
    assert 'chip-unresolved" title="No source record found"><code>SRC-404-ghost</code>' in r["term"], r["term"]
    # 3. a page that names no source
    assert "chip-unsourced" in r["unsourced"] and "unsourced" in r["unsourced"]
    # 4. the source page: kind, where the original lies, captured date, pages it fed, text
    sp = r["source_page"]
    for want in ("ticket", "/captured/SRC-001-brief.md", "2026-12-19", "/page/domain-terms/DT-001-tour",
                 "One line about the source."):
        assert want in sp, want
    # 5. every spelling of a text link leads to the source page, none is a link to a wiki page
    # the Sources row links it once, the text four times
    assert r["term"].count('href="/source/SRC-001-brief"') == 5, r["term"].count('href="/source/SRC-001-brief"')
    assert not any("SRC-" in t for t in r["link_targets"]), r["link_targets"]
    assert "SRC-001" in r["search_text"] and "the brief" in r["search_text"], r["search_text"]
    assert "sources/" not in r["search_text"], r["search_text"]
    # 6. the home page counts the sources
    assert "<strong>1</strong> source captured" in r["home"], re.findall(r"<strong>\d+</strong> sources? captured", r["home"])
    # 7. the metamodel page: the Source type's example and count
    row = re.search(r'<tr id="type-source" class="mm-row">.*?</tr>', r["metamodel"], re.S)
    assert row and 'href="/source/SRC-001-brief"' in row.group(0) and "1 page<" in row.group(0), row
    # the hint where a new source goes names the layout's inbox
    assert f"drop a source into <code>{inbox}</code>" in r["issues"], re.findall(r"drop a source into <code>[^<]*</code>", r["issues"])


def test_a_wiki_on_0_8_with_raw():
    r = probe(make_repo("0.8", {"raw/sources": ["SRC-001-brief"]}))
    assert r["sources_dir"] == "spec/raw/sources" and r["sources"] == ["SRC-001-brief"], r["sources"]
    check_reader_view(r, "sys42/spec/raw/")


def test_a_wiki_from_0_9_on_with_archive_and_no_inbox():
    """Git keeps no empty inbox, so a checkout from 0.9 on may have none."""
    for version in ("0.9", "9", "10"):
        r = probe(make_repo(version, {"archive/sources": ["SRC-001-brief"]}))
        assert r["version"]["version"] == version, r["version"]
        assert r["sources_dir"] == "spec/archive/sources" and r["sources"] == ["SRC-001-brief"], (version, r["sources"])
        check_reader_view(r, "sys42/spec/inbox/")


def test_the_archive_wins_over_raw():
    r = probe(make_repo("0.9", {"archive/sources": ["SRC-001-brief"], "raw/sources": ["SRC-009-older"]}))
    assert r["sources"] == ["SRC-001-brief"], r["sources"]
    assert r["source_9"] == 404
    check_reader_view(r, "sys42/spec/inbox/")


def test_a_source_folder_linked_out_of_the_repository_is_not_read():
    """A committed `archive/sources -> /elsewhere` must not make the dashboard
    serve records from outside the repository, as for wiki pages."""
    outside = Path(tempfile.mkdtemp())
    (outside / "SRC-001-brief.md").write_text(
        SOURCE.format(id="SRC-001", title="Record SRC-001", origin="elsewhere.md"), encoding="utf-8")
    for folder in ("archive/sources", "raw/sources"):
        repo = make_repo("0.9" if folder.startswith("archive") else "0.8", {})
        link = repo / "sys42" / "spec" / folder
        link.parent.mkdir(parents=True)
        link.symlink_to(outside, target_is_directory=True)
        r = probe(repo)
        assert r["sources"] == [], (folder, r["sources"])
        assert r["source_page"].count("Record SRC-001") == 0, folder


if __name__ == "__main__":
    test_a_wiki_on_0_8_with_raw()
    test_a_wiki_from_0_9_on_with_archive_and_no_inbox()
    test_the_archive_wins_over_raw()
    test_a_source_folder_linked_out_of_the_repository_is_not_read()
    print("test_spec_layouts: OK")
