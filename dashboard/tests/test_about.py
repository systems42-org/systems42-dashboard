"""The /about page: `about:` in sys42.yaml names a page in sys42/custom/; the hero
mark and a text link lead there, the files it links to in sys42/custom/ are served.
No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_about.py
"""
import os
import sys
import tempfile
from pathlib import Path

_tmp = Path(tempfile.mkdtemp())
(_tmp / "wiki").mkdir(); (_tmp / "sources").mkdir()
_docs = _tmp / "docs"
(_docs / "brand" / "svg").mkdir(parents=True)
(_docs / "brand" / "README.md").write_text(
    "# Brand\n\n![mark](svg/mark.svg) ![shared](../shared.svg) ![out](../../secret.md)\n\n"
    "[site](https://example.org) [top](#brand)\n\n"
    "[the svg folder](svg/) [no slash](svg) [outside](../../secret.md) [typo](svg/missing.svg)\n",
    encoding="utf-8")
(_docs / "brand" / "svg" / "mark.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
(_docs / "shared.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
(_tmp / "secret.md").write_text("# outside docs\n", encoding="utf-8")
# a symlink inside sys42/custom/ that points out of it
(_docs / "brand" / "leak.md").symlink_to(_tmp / "secret.md")
_cfg = _tmp / "wiki.yaml"
os.environ["WIKI_DIR"] = str(_tmp / "wiki")
os.environ["RAW_SOURCES_DIR"] = str(_tmp / "sources")
os.environ["CUSTOM_DIR"] = str(_docs)
os.environ["WIKI_CONFIG"] = str(_cfg)
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app  # noqa: E402

client = app.app.test_client()


def configure(extra: str) -> None:
    _cfg.write_text('system_name: "Demo"\n' + extra, encoding="utf-8")


def test_no_about_key_means_no_link_and_404():
    configure("")
    home = client.get("/").get_data(as_text=True)
    assert 'href="/about"' not in home and "hero-mark-link" not in home
    assert client.get("/about").status_code == 404


def test_about_renders_page_with_rewritten_relative_urls():
    configure("about: custom/brand/README.md\n")
    home = client.get("/").get_data(as_text=True)
    assert 'class="hero-mark-link" href="/about"' in home
    assert "About Demo →" in home
    r = client.get("/about")
    body = r.get_data(as_text=True)
    assert r.status_code == 200 and "<h1" in body and "Brand" in body
    assert 'src="/about/files/brand/svg/mark.svg"' in body
    assert 'href="https://example.org"' in body and 'href="#brand"' in body
    assert client.get("/about/files/brand/svg/mark.svg").status_code == 200


def test_parent_relative_urls_are_resolved_against_the_page():
    """`../shared.svg` left to the browser would become /about/shared.svg (404);
    it is resolved here instead. A URL leading out of sys42/custom/ is not rewritten."""
    configure("about: custom/brand/README.md\n")
    body = client.get("/about").get_data(as_text=True)
    assert 'src="/about/files/shared.svg"' in body, body
    assert client.get("/about/files/shared.svg").status_code == 200
    assert 'src="../../secret.md"' in body, body


def test_a_link_to_a_folder_gets_no_dead_address():
    """/about/files/ serves files only. A relative link to a folder in
    sys42/custom/ must not become an address there: it would answer 404 and
    stop the static build (dashboard#285). The link is shown without a target."""
    configure("about: custom/brand/README.md\n")
    body = client.get("/about").get_data(as_text=True)
    assert 'href="/about/files/brand/svg/"' not in body, body
    assert 'href="/about/files/brand/svg"' not in body, body
    assert "<a>the svg folder</a>" in body and "<a>no slash</a>" in body, body


def test_a_link_out_of_custom_is_shown_without_a_target():
    """The dashboard reads nothing outside sys42/custom/, so it cannot serve
    such a link. Left as written, the browser would resolve it against /about
    and land nowhere. An image keeps its URL: there is nothing to show instead."""
    configure("about: custom/brand/README.md\n")
    body = client.get("/about").get_data(as_text=True)
    assert 'href="../../secret.md"' not in body, body
    assert "<a>outside</a>" in body, body
    assert 'src="../../secret.md"' in body, body


def test_a_mistyped_file_name_still_shows_as_a_broken_link():
    """A file that is missing keeps its /about/files/ address and answers 404
    there, so the static build reports the mistake. Shown as plain text, nobody
    would notice it."""
    configure("about: custom/brand/README.md\n")
    body = client.get("/about").get_data(as_text=True)
    assert 'href="/about/files/brand/svg/missing.svg"' in body, body
    assert client.get("/about/files/brand/svg/missing.svg").status_code == 404


def test_label_override():
    configure('about: custom/brand/README.md\nabout_label: "About the mark"\n')
    assert "About the mark →" in client.get("/").get_data(as_text=True)


def test_paths_outside_docs_are_refused():
    for bad in ("../secret.md", "custom/../secret.md", "custom/brand/svg/mark.svg", "custom/missing.md"):
        configure(f"about: {bad}\n")
        assert client.get("/about").status_code == 404, bad
        assert 'href="/about"' not in client.get("/").get_data(as_text=True), bad
    configure("about: custom/brand/README.md\n")
    assert client.get("/about/files/../../secret.md").status_code == 404
    assert client.get("/about/files/../secret.md").status_code == 404


def test_symlinks_out_of_docs_are_refused():
    """send_from_directory stops `..` but follows symlinks; the resolved path
    must still lie inside sys42/custom/."""
    configure("about: custom/brand/README.md\n")
    assert client.get("/about/files/brand/leak.md").status_code == 404
    configure("about: custom/brand/leak.md\n")
    assert client.get("/about").status_code == 404


def test_about_page_carries_no_brand_animation():
    """/about shows the project's own page as written; the intro animation, if
    a brand ships one, belongs to the home page only (brands/README.md)."""
    for brand, marker in (("systems42", 'id="brand-intro"'),):
        configure(f"about: custom/brand/README.md\nbrand: {brand}\n")
        assert marker in client.get("/brand/intro.html").get_data(as_text=True), brand   # the marker is real
        assert "brand-intro-frame" in client.get("/").get_data(as_text=True), brand
        about = client.get("/about").get_data(as_text=True)
        assert marker not in about and "brand-intro-frame" not in about, brand


if __name__ == "__main__":
    test_no_about_key_means_no_link_and_404()
    test_about_renders_page_with_rewritten_relative_urls()
    test_parent_relative_urls_are_resolved_against_the_page()
    test_a_link_to_a_folder_gets_no_dead_address()
    test_a_link_out_of_custom_is_shown_without_a_target()
    test_a_mistyped_file_name_still_shows_as_a_broken_link()
    test_label_override()
    test_paths_outside_docs_are_refused()
    test_symlinks_out_of_docs_are_refused()
    test_about_page_carries_no_brand_animation()
    print("ok")
