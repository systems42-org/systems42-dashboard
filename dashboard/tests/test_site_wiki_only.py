"""A project's own wiki at the root of the static export (dashboard#334). No pytest.

`--wiki-only` (`SITE_WIKI_ONLY=1` for site/build.sh) exports one wiki to the
root of the output, without the website, the further demos and the demo bar.
The checks of the build must still find what is wrong there. How the pages work
in a browser: test_site_wiki_only_browser.py. Skips where the repository's
site/ folder is not present.

Run from the dashboard dir:
    .venv/bin/python tests/test_site_wiki_only.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
if not (_REPO / "site" / "build.py").is_file():
    print("skip: no site/build.py beside this dashboard")
    sys.exit(77)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import demo_fixture  # noqa: E402

OUT, _client = demo_fixture.build(wiki_only=True)
import build  # noqa: E402  (demo_fixture put site/ on the path)

WIKI = OUT.parent


def refusal(out):
    """The message the checks stop with, or "" when they pass."""
    try:
        build.verify_output(out, [build.WIKI_ONLY])
    except RuntimeError as stopped:
        return str(stopped)
    return ""


def broken_copy(name, change):
    """The message for a copy of the output in which `change` edits one file."""
    out = Path(tempfile.mkdtemp()) / "site"
    shutil.copytree(OUT, out)
    file = out / name
    before = file.read_text(encoding="utf-8")
    after = change(before)
    assert after != before, f"the test changed nothing in {name}"
    file.write_text(after, encoding="utf-8")
    return refusal(out)


def test_urls_at_the_root_keep_their_path_and_get_their_slash():
    for raw, want in {"/": "/", "/issues": "/issues/", "/issues/": "/issues/", "/issues?status=open": "/issues/?status=open",
                      "/goals#GOAL-001": "/goals/#GOAL-001", "/static/style.css?v=1": "/static/style.css?v=1",
                      "/search.json": "/search.json", "//x.org/a": "//x.org/a", "https://x.org/": "https://x.org/"}.items():
        assert build.demo_url(raw, "") == want, (raw, build.demo_url(raw, ""))


def test_the_output_is_the_wiki_and_passes_the_checks():
    assert refusal(OUT) == ""
    for name in ("index.html", "search/index.html", "search.json", "issues/index.html", "static/style.css"):
        assert (OUT / name).is_file(), name
    for name in ("demo", "docs", "downloads", "imprint", "assets", "CNAME"):
        assert not (OUT / name).exists(), name


def test_nothing_of_the_demo_is_left():
    home = (OUT / "index.html").read_text(encoding="utf-8")
    assert "Static · read-only" in home, "the label is missing"
    for file in OUT.rglob("*"):
        if file.suffix in (".html", ".json") or file.name in ("search-popup.js", "list-view.js"):
            text = file.read_text(encoding="utf-8")
            assert "/demo" not in text and "s42-demo" not in text, file
            assert not re.search(r"\bdemo\b", text, re.I) or file.suffix == ".js", file


def test_the_checks_still_fail_when_they_should():
    link = lambda s: s.replace("</body>", '<a href="/nowhere/">x</a></body>')
    assert "broken internal links" in broken_copy("index.html", link)
    assert "broken internal links" in broken_copy("help/index.html", link)
    click = lambda s: s.replace("</body>", 'click A "/nowhere/"</body>')
    assert "broken internal links" in broken_copy("issues/index.html", click)
    live = lambda s: s.replace("</body>", '<script>fetch("/ping")</script></body>')
    assert "Live heartbeat" in broken_copy("index.html", live)
    assert "Live heartbeat" in broken_copy("issues/index.html", live)
    away = lambda s: s + '\nlocation.assign("/nowhere?x=1");\n'
    assert "page that does not exist" in broken_copy("static/list-view.js", away)
    tag = build.issue_filters_tag("")
    assert "filter script" in broken_copy("issues/index.html", lambda s: s.replace(tag, ""))
    assert "do not submit" in broken_copy("issues/index.html", lambda s: s.replace('action="/issues/"', 'action="/x"'))
    assert "lacks the filter values" in broken_copy("issues/index.html", lambda s: s.replace(" data-severity=", " data-x=", 1))
    out = Path(tempfile.mkdtemp()) / "site"
    shutil.copytree(OUT, out)
    (out / "search.json").unlink()
    assert "Missing expected site outputs" in refusal(out)


def _build_sh(**env):
    out = Path(tempfile.mkdtemp())
    (out / "old.html").write_text("from an earlier build", encoding="utf-8")
    path = f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"
    # a demos file that cannot be cloned: the switch must not touch it
    demos = Path(tempfile.mkdtemp()) / "demos.txt"
    demos.write_text("demo-x | /no/such/repository | main | X | \n", encoding="utf-8")
    done = subprocess.run([str(_REPO / "site" / "build.sh")], capture_output=True, text=True, timeout=300,
                          env={**os.environ, "PATH": path, "SITE_NO_DOCKER": "1", "DEMO_WIKI": str(WIKI),
                               "SITE_OUT": str(out), "SITE_DEMOS": str(demos), "SITE_WIKI_ONLY": "1", **env})
    return done, out


def test_build_sh_takes_the_switch_and_clones_no_further_demo():
    done, out = _build_sh(SITE_FAIL_ON_VERSION_MISMATCH="1")
    assert done.returncode == 0, done.stderr
    # the fixture's own output folder lies in the wiki folder, not in sys42/
    names = {p.name for p in out.iterdir()}
    assert {"index.html", "search.json", ".nojekyll", "static"} <= names, names
    assert not names & {"demo", "demo-x", "docs", "downloads", "imprint", "assets", "CNAME", "old.html"}, names


def test_a_version_mismatch_stops_the_build_with_both_switches():
    config = WIKI / "sys42" / "sys42.yaml"
    before = config.read_text(encoding="utf-8")
    config.write_text(before + 'dashboard_version: "0.0.1"\n', encoding="utf-8")
    try:
        done, out = _build_sh(SITE_FAIL_ON_VERSION_MISMATCH="1")
    finally:
        config.write_text(before, encoding="utf-8")
    assert done.returncode != 0 and "asks for dashboard 0.0.1" in done.stderr, done.stderr
    assert not (out / "index.html").exists()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("OK: a wiki at the root of the static export")
