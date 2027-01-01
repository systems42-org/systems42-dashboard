#!/usr/bin/env python3
"""The checks a further demo adds to the site build (site/build.py).

A further demo shows another repository's wiki on the site's own address, and a
static host sends none of the headers that keep a wiki's files inert in the
dashboard (QR-006). So such a wiki brings no file that could run script. A link
with ".." must not slip past the check that a demo page stays in its demo."""
import sys
import tempfile
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
if not (_REPO / "site" / "build.py").is_file():
    print("skip: no site/build.py beside this dashboard")
    sys.exit(77)
sys.path.insert(0, str(_REPO / "site"))
import build  # noqa: E402

assert build.link_path("/demo-shop/../demo/goals/") == "/demo/goals/"
assert build.link_path("/demo-shop/%2e%2e/demo/") == "/demo/"
assert build.link_path("/demo-shop/a/?x=1#y") == "/demo-shop/a/"
assert build.link_path("/") == "/"
assert build.link_path("../../demo/goals/", "/demo-shop/about/") == "/demo/goals/"
assert build.link_path("x.png", "/demo-shop/about/") == "/demo-shop/about/x.png"

SVG = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">%s</svg>'
BAD = {
    "custom/brand/intro.html": "<div></div>",
    "custom/brand/mark-dark.svg": SVG % "<script>alert(1)</script>",
    "custom/brand/favicon.svg": SVG % '<a xlink:href="java&#115;cript:alert(1)"><rect/></a>',
    "custom/about/x.svg": SVG % '<rect onload="alert(1)"/>',
    "custom/about/page.html": "<p></p>",
    "custom/about/broken.svg": "<svg",
    # pulls in something from outside, or changes where "#..." leads
    "custom/about/style.svg": '<?xml-stylesheet href="https://example.org/x.css"?>' + SVG % "",
    "custom/about/dtd.svg": '<!DOCTYPE svg [<!ATTLIST svg onload CDATA "alert(1)">]>' + SVG % "",
    "custom/about/base.svg": SVG % '<g xml:base="https://example.org/a.svg"><use href="#p"/></g>',
    # not on the list of harmless types, whatever a browser would make of them
    "custom/about/page.xhtml": "<p/>",
    "custom/about/code.js": "alert(1)",
    "custom/about/data.bin": "x",
}
GOOD = {
    "custom/brand/mark-light.svg": SVG % '<defs><path id="p" d="M0 0"/></defs><use xlink:href="#p"/>',
    "custom/about/declared.svg": '<?xml version="1.0" encoding="UTF-8"?>' + SVG % "<rect/>",
    "custom/about/README.md": "# About",
    "custom/about/photo.PNG": "x",
    "custom/about/notes.yaml": "a: 1",
    "custom/about/.gitkeep": "",
}

for name, text in {**BAD, **GOOD}.items():
    with tempfile.TemporaryDirectory() as temp:
        file = Path(temp) / "sys42" / name
        file.parent.mkdir(parents=True)
        file.write_text(text, encoding="utf-8")
        try:
            build.check_inert(Path(temp))
        except RuntimeError:
            assert name in BAD, f"refused {name}"
        else:
            assert name in GOOD, f"accepted {name}"

# a brand folder may lie anywhere under sys42/
with tempfile.TemporaryDirectory() as temp:
    brand = Path(temp) / "sys42" / "look"
    brand.mkdir(parents=True)
    (brand / "intro.html").write_text("<div></div>", encoding="utf-8")
    try:
        build.check_inert(Path(temp), brand)
    except RuntimeError:
        pass
    else:
        raise AssertionError("accepted an intro outside sys42/custom/")

# the drop-down keeps the page where the other demo has it, else it leads to the start page
with tempfile.TemporaryDirectory() as temp:
    out = Path(temp)
    demos = [build.Demo("/demo", "A"), build.Demo("/demo-x", "B")]
    pages = {"demo": ("", "goals/", "page/goals/GOAL-001-a/"), "demo-x": ("", "goals/")}
    for demo in demos:
        for page in pages[demo.prefix.lstrip("/")]:
            file = out / demo.prefix.lstrip("/") / page / "index.html"
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(build.transform_demo_html(
                '<html><head></head><body><a href="/">Home</a></body></html>', "X", demo, demos), encoding="utf-8")
    build.link_same_pages(out, demos)
    for page, target in (("", "/demo-x/"), ("goals/", "/demo-x/goals/"), ("page/goals/GOAL-001-a/", "/demo-x/")):
        text = (out / "demo" / page / "index.html").read_text(encoding="utf-8")
        assert f'<li><a href="{target}">B</a></li>' in text, page
        assert '<a href="/demo/">Home</a>' in text, "only the drop-down changes"

# a former address leads to the same page of the demo
LIST = "demo-new | a/b | main | New | Note\n"
with tempfile.TemporaryDirectory() as temp:
    out, listed = Path(temp) / "out", Path(temp) / "demos.txt"
    for page in ("", "issues/"):
        file = out / "demo-new" / page / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("<p></p>", encoding="utf-8")
    listed.write_text(LIST + "demo-old -> demo-new\n", encoding="utf-8")
    assert [d.prefix for d in build.read_demos(listed)] == ["/demo-new"]
    build.write_redirects(out, build.read_redirects(listed))
    for page in ("", "issues/"):
        text = (out / "demo-old" / page / "index.html").read_text(encoding="utf-8")
        assert f'location.replace("/demo-new/{page}" + location.search + location.hash)' in text, page
        assert f'content="0; url=/demo-new/{page}"' in text, page
    for wrong in ("demo-new -> demo-new", "demo-old -> demo-gone", "demo-old -> demo", "docs -> demo-new",
                  "../demo-old -> demo-new", "demo-old -> demo-new\ndemo-old -> demo-new"):
        listed.write_text(LIST + wrong + "\n", encoding="utf-8")
        try:
            build.read_redirects(listed)
        except RuntimeError:
            pass
        else:
            raise AssertionError(f"accepted {wrong}")

print("ok")
