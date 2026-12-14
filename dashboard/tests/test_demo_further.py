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

print("ok")
