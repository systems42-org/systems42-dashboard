#!/usr/bin/env python3
"""Build the static dashboard.systems42.org website and /demo/ showcase.

Outputs a ready-to-publish GitHub Pages directory containing:
  - /               Landing page (arc42-inspired header & footer)
  - /downloads/     Downloadable dashboard.sh + SHA-256, Docker/GHCR, uv wheel, changelog
  - /docs/          Configuration, branding, workshops, Install guide, Getting Started & brand prompt
  - /imprint/       Imprint (Impressum) & Privacy (Datenschutz)
  - /demo/          Static interactive export of a Systems42 wiki using the real dashboard
  - /demo-*/        One more export for each wiki listed in site/demos.txt, and redirects
                    from the former addresses listed there
  - /CNAME          dashboard.systems42.org
  - /.nojekyll      Disables Jekyll processing on GitHub Pages

With --wiki-only it holds one exported wiki at its root and nothing of the
website, for a project that publishes its own specification.

Nothing in the source repository or demo wiki is modified.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import html as html_lib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
from collections import deque
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit
from xml.etree import ElementTree
from xml.parsers import expat

import jinja2
import markdown as md
import yaml

DEMO_PREFIX = "/demo"

# The path of a further demo: beside /demo/, never inside it.
DEMO_PATH_RE = re.compile(r"demo-[a-z0-9]+(?:-[a-z0-9]+)*")

# A former address of a further demo, in the same list: "old path -> path".
REDIRECT_RE = re.compile(r"(\S+)\s*->\s*(\S+)")

# What a former address answers. A static host sends no redirect of its own. The
# script keeps what follows the path, such as the filters of the issue list.
REDIRECT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>This page has moved</title>
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex">
<script>location.replace({script_url} + location.search + location.hash)</script>
<noscript><meta http-equiv="refresh" content="0; url={url}"></noscript>
</head>
<body><p>This page has moved: <a href="{url}">{url}</a></p></body>
</html>
"""

# The only pages outside its own folder that a demo page may link to, besides
# the other demos.
SITE_LINKS = {"/", "/docs/", "/downloads/"}

# The drop-down between the demos, in the bar above every demo page.
DEMO_SWITCH_RE = re.compile(r'<details class="s42-demo-switch">.*?</details>', re.S)

# The only files a further demo's wiki may bring, besides SVG without script
# (see check_inert). A list of what is harmless: a list of what is not would
# miss a type some browser runs.
INERT_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".md", ".txt", ".yaml", ".yml"}


class Demo(NamedTuple):
    prefix: str
    label: str
    note: str = ""


MAIN_DEMO = Demo(DEMO_PREFIX, "Dashboard")

# A project's own wiki at the root of the output, no demo (--wiki-only). The
# empty prefix is what tells it apart.
WIKI_ONLY = Demo("", "")


def read_demos(path: Path | None) -> list[Demo]:
    """The further demos, one per line of site/demos.txt."""
    demos: list[Demo] = []
    if path is None:
        return demos
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#") or REDIRECT_RE.fullmatch(line.strip()):
            continue
        fields = [f.strip() for f in line.split("|")]
        if len(fields) != 5 or not DEMO_PATH_RE.fullmatch(fields[0]):
            raise RuntimeError(f"Not a demo line (path | repository | ref | label | note): {line}")
        demos.append(Demo(f"/{fields[0]}", fields[3], fields[4]))
    return demos


def read_redirects(path: Path | None) -> dict[str, str]:
    """The former addresses of further demos: former path -> path today.

    Each leads to a demo in the same list, and is not the address of a demo."""
    redirects: dict[str, str] = {}
    if path is None:
        return redirects
    paths = {d.prefix.lstrip("/") for d in read_demos(path)}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = REDIRECT_RE.fullmatch(line.strip())
        if not m:
            continue
        old, new = m.groups()
        if not DEMO_PATH_RE.fullmatch(old) or old in paths or old in redirects:
            raise RuntimeError(f"Not a former demo path, or one in use: {line}")
        if new not in paths:
            raise RuntimeError(f"A former demo path leads to no demo in the list: {line}")
        redirects[old] = new
    return redirects


# Server-only routes that do not exist in a static snapshot.
SKIP_PREFIXES = (
    "/ping",
    "/leaving",
    "/presence",
    "/who",
    "/join",
    "/reload",
    "/settings",
    "/disconnect-all",
)

# File extensions served directly (not wrapped in <path>/index.html).
ASSET_EXTS = {
    ".css", ".js", ".json", ".svg", ".png", ".jpg", ".jpeg", ".gif",
    ".webp", ".ico", ".woff", ".woff2", ".ttf", ".html", ".pdf", ".txt", ".xml", ".sh",
}

SEED_ROUTES = [
    "/",
    "/method",
    "/changes",
    "/domain-terms",
    "/graph/domain-terms",
    "/entity-diagram",
    "/issues",
    "/stakeholders",
    "/decisions",
    "/goals",
    "/req42",
    "/arc42",
    "/commons",
    "/req42/functional-requirements",
    "/req42/story-map-by-release",
    "/arc42/building-blocks",
    "/arc42/concepts",
    "/arc42/runtime",
    "/arc42/deployment",
    "/search",
    "/search.json",
    "/metamodel",
    "/help",
    "/about",
    "/brand/intro.html",
    "/brand/favicon.svg",
    "/brand/mark-dark.svg",
    "/brand/mark-light.svg",
]


def issue_filters_file(prefix: str) -> str:
    """The name site/demo/issue-filters.js gets in the export's static folder."""
    return "demo-issue-filters.js" if prefix else "issue-filters.js"


def issue_filters_tag(prefix: str) -> str:
    """Added to the exported issue list, which holds every issue (see site/demo/issue-filters.js)."""
    return f'<script src="{prefix}/static/{issue_filters_file(prefix)}"></script>'


# A script that sends the browser to a path from the site root: a string
# literal in location.assign(), location.replace() or an assignment to location.
ROOT_NAVIGATION_RE = re.compile(
    r"""location\s*\.\s*(?:assign|replace)\(\s*["'`](/[^"'`]*)|location(?:\s*\.\s*href)?\s*=\s*["'`](/[^"'`]*)"""
)
# The target of a Mermaid click directive. The template escapes the diagram's
# source, so its quotes reach the page as entities.
MERMAID_CLICK_RE = re.compile(r"""(\bclick\s+[A-Za-z0-9_.-]+\s+)("|&#34;|&quot;)(/.*?)\2""")
ISSUE_ROW_VALUES = ("status", "open", "category", "severity", "sections", "owner")

DEMO_BANNER_CSS = """
<style id="s42-site-demo-style">
.s42-demo-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem 1rem;
  padding: 0.45rem 1rem;
  background: #0f172a;
  color: #e2e8f0;
  border-bottom: 1px solid #1e293b;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 0.84rem;
  line-height: 1.4;
}
.s42-demo-bar a {
  color: #93c5fd;
  text-decoration: none;
  font-weight: 600;
}
.s42-demo-bar a:hover { color: #ffffff; text-decoration: underline; }
.s42-demo-bar-links {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.9rem;
}
.s42-demo-switch { position: relative; }
.s42-demo-switch summary {
  cursor: pointer;
  padding: 0.14rem 0.6rem;
  border: 1px solid #334155;
  border-radius: 6px;
  white-space: nowrap;
}
.s42-demo-switch ul {
  position: absolute;
  left: 0;
  top: calc(100% + 0.3rem);
  z-index: 1000;
  min-width: 100%;
  margin: 0;
  padding: 0.3rem 0;
  list-style: none;
  background: #0f172a;
  border: 1px solid #334155;
  border-radius: 6px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
}
.s42-demo-switch li { margin: 0; }
.s42-demo-switch li a { display: block; padding: 0.4rem 0.8rem; white-space: nowrap; }
.s42-demo-switch a[aria-current="true"] { color: #ffffff; background: #1e293b; }
.s42-demo-note {
  padding: 0.5rem 1rem;
  background: #1e293b;
  color: #e2e8f0;
  border-bottom: 1px solid #334155;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 0.86rem;
  line-height: 1.45;
  text-align: center;
}
.s42-demo-bar-tag {
  font-size: 0.78rem;
  color: #cbd5e1;
  background: #1e293b;
  padding: 0.14rem 0.55rem;
  border-radius: 999px;
}
</style>
"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def render_markdown(text: str) -> str:
    return md.markdown(
        text,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
    )


def extract_recent_changelog(changelog_path: Path, max_releases: int = 5) -> str:
    """Return HTML for the Unreleased + latest N release sections of CHANGELOG.md."""
    if not changelog_path.is_file():
        return "<p>See GitHub Releases for the full changelog.</p>"
    lines = changelog_path.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    sections = 0
    started = False
    for line in lines:
        if line.startswith("## "):
            if started and sections >= max_releases:
                break
            started = True
            sections += 1
        if started:
            out.append(line)
    return render_markdown("\n".join(out))


def is_asset_path(path: str) -> bool:
    if path.startswith("/static/"):
        return True
    suffix = Path(path).suffix.lower()
    return suffix in ASSET_EXTS


def demo_url(raw: str, prefix: str = DEMO_PREFIX) -> str:
    """Rewrite a dashboard root-absolute URL to live under the demo's folder."""
    if not raw.startswith("/") or raw.startswith("//"):
        return raw
    # With an empty prefix every path starts with "/" and still needs its slash below.
    if prefix and (raw == prefix or raw.startswith(prefix + "/")):
        return raw
    parts = urlsplit(raw)
    path = parts.path or "/"
    if any(path == p or path.startswith(p + "/") for p in SKIP_PREFIXES):
        return raw
    if path == "/":
        new_path = prefix + "/"
    elif is_asset_path(path):
        new_path = prefix + path
    else:
        new_path = prefix + path.rstrip("/") + "/"
    return urlunsplit((parts.scheme, parts.netloc, new_path, parts.query, parts.fragment))


def transform_demo_html(
    html: str, demo_name: str, demo: Demo, demos: list[Demo], home: bool = False
) -> str:
    """Convert a live dashboard HTML response into a self-contained static demo page."""
    # 1. Remove LAN QR join widget on the home page.
    html = re.sub(
        r'\s*<a class="hero-join"[^>]*>.*?</a>',
        "",
        html,
        flags=re.S,
    )

    # 2. Remove settings.js script tag (server-only View dialog).
    html = re.sub(
        r'\s*<script src="[^"]*settings\.js[^"]*"[^>]*></script>',
        "",
        html,
    )

    # 3. Remove live-server-only menu items (View, Who's here, Reload, Disconnect all).
    html = re.sub(
        r'\s*<li><button[^>]*id="open-settings"[^>]*>.*?</button></li>',
        "",
        html,
    )
    html = re.sub(
        r'\s*<li><a[^>]*href="/who"[^>]*>.*?</a></li>',
        "",
        html,
    )
    html = re.sub(
        r'\s*<li><button[^>]*id="reload-data"[^>]*>.*?</button></li>',
        "",
        html,
    )
    html = re.sub(
        r'\s*<li><button[^>]*id="disconnect-all"[^>]*>.*?</button></li>',
        "",
        html,
    )

    # 4. Replace live presence badge with a static snapshot label.
    label = "Static demo · read-only" if demo.prefix else "Static · read-only"
    html = re.sub(
        r'<span class="presence" id="presence" hidden>.*?</span>\s*</span>',
        f'<span class="presence" id="presence"><span class="presence-unit">{label}</span></span>',
        html,
        flags=re.S,
    )

    # 5. Strip heartbeat/presence/reload IIFEs while keeping Cmd-K and Theme switch.
    cmd_k_snippet = """  (function () {
    var isMac = /Mac|iPhone|iPad/.test(navigator.platform || "");
    var box = document.getElementById("nav-search");
    if (box) box.placeholder = "Search  " + (isMac ? "\\u2318K" : "Ctrl K");
    document.addEventListener("keydown", function (e) {
      if ((e.key === "k" || e.key === "K") && (isMac ? e.metaKey : e.ctrlKey) && !e.altKey && !e.shiftKey) {
        if (box) { e.preventDefault(); box.focus(); box.select(); }
      }
    });
  })();
"""
    html = re.sub(
        r"// Lifecycle: a lightweight per-tab heartbeat.*?// Theme switch\.",
        lambda _: cmd_k_snippet + "\n  // Theme switch.",
        html,
        flags=re.S,
    )

    # 6. Rewrite HTML href/src/action root-absolute URLs to the demo's folder
    def _attr_repl(m: re.Match) -> str:
        attr, quote, val = m.group(1), m.group(2), m.group(3)
        return f"{attr}={quote}{demo_url(val, demo.prefix)}{quote}"

    html = re.sub(r'\b(href|src|action)=(["\'])(/[^"\']*)\2', _attr_repl, html)

    # 7. Rewrite embedded JSON "url": "/..." values (search index, Cytoscape graphs).
    def _json_url_repl(m: re.Match) -> str:
        prefix, val = m.group(1), m.group(2)
        return f'{prefix}"{demo_url(val, demo.prefix)}"'

    html = re.sub(r'("url"\s*:\s*)"(/[^"]*)"', _json_url_repl, html)

    # 8. Rewrite brand intro JS string on the home page (with or without ?v=).
    html = html.replace('"/brand/intro.html', f'"{demo.prefix}/brand/intro.html')

    # 9. Rewrite Mermaid click directives: click ID "/path"
    html = MERMAID_CLICK_RE.sub(
        lambda m: f"{m.group(1)}{m.group(2)}{demo_url(m.group(3), demo.prefix)}{m.group(2)}", html
    )

    if not demo.prefix:
        return html  # a project's own wiki: no website to go back to

    # 10. Inject top navigation bar back to dashboard.systems42.org (AFTER URL rewrite!).
    switcher = ""
    if len(demos) > 1:
        # <details> opens without a script, and its entries stay ordinary links.
        links = "".join(
            f'<li><a href="{d.prefix}/"{' aria-current="true"' if d.prefix == demo.prefix else ""}>'
            f"{html_lib.escape(d.label)}</a></li>"
            for d in demos
        )
        switcher = (
            '<details class="s42-demo-switch">'
            f"<summary>Demo: {html_lib.escape(demo.label)}</summary>"
            f"<ul>{links}</ul></details>"
        )
    demo_bar = (
        '<div class="s42-demo-bar" role="region" aria-label="Public showcase navigation">'
        '<div class="s42-demo-bar-links">'
        '<a href="/">← dashboard.systems42.org</a>'
        '<a href="/docs/">Docs</a>'
        '<a href="/downloads/">Downloads</a>'
        '</div>'
        f'{switcher}'
        f'<span class="s42-demo-bar-tag">Interactive static demo · {html_lib.escape(demo_name)}</span>'
        '</div>'
    )
    # The start page of a further demo says what the demo shows (its note in demos.txt).
    if home and demo.note:
        demo_bar += f'<div class="s42-demo-note">{html_lib.escape(demo.note)}</div>'
    if "</head>" in html:
        html = html.replace("</head>", DEMO_BANNER_CSS + "</head>", 1)
    if "<body>" in html:
        html = html.replace("<body>", "<body>\n" + demo_bar, 1)

    return html


def link_same_pages(out_dir: Path, demos: list[Demo]) -> None:
    """Point the demo switcher of every page at the same page of the other demos.

    A demo without that page keeps the link to its start page: a wiki page
    exists only in its own wiki, unless both have one with the same ID and
    title. This needs every demo, so it runs after the last export."""
    for demo in demos:
        root = out_dir / demo.prefix.lstrip("/")
        for file in sorted(root.rglob("index.html")):
            page = file.parent.relative_to(root).as_posix()
            if page == ".":
                continue  # the start page: the links are right already
            same = {
                f'href="{d.prefix}/"': f'href="{d.prefix}/{html_lib.escape(page)}/"'
                for d in demos
                if (out_dir / d.prefix.lstrip("/") / page / "index.html").is_file()
            }

            def _switch_repl(m: re.Match) -> str:
                return re.sub(r'href="[^"]*"', lambda link: same.get(link.group(0), link.group(0)), m.group(0))

            html = file.read_text(encoding="utf-8")
            linked = DEMO_SWITCH_RE.sub(_switch_repl, html, count=1)
            if linked != html:
                file.write_text(linked, encoding="utf-8")


def write_redirects(out_dir: Path, redirects: dict[str, str]) -> None:
    """Make every page of a demo answer under the demo's former address too."""
    for old, new in redirects.items():
        root = out_dir / new
        for file in sorted(root.rglob("index.html")):
            page = file.parent.relative_to(root).as_posix()
            path = f"/{new}/" if page == "." else f"/{new}/{page}/"
            # "<" could end the script element early.
            script_url = json.dumps(path).replace("<", "\\u003c")
            dest = out_dir / old / file.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(REDIRECT_HTML.format(url=html_lib.escape(path), script_url=script_url), encoding="utf-8")


def version_mismatches(dash_app) -> list[str]:
    """What the dashboard's two footer notices report about the wiki it
    serves, one line each, and none when it reports nothing. The dashboard does
    not support the wiki's metamodel version, or it is not the release the
    wiki names. It reads both from where the footer reads them."""
    identity = dash_app.inject_identity()
    check = dash_app.inject_metamodel_version()["metamodel_check"]
    own = identity["dashboard_version_own"]
    found = []
    if check["state"] != "supported":
        declared = "declares no version" if check["state"] == "missing" else f"is version {check['version']}"
        found.append(f"the wiki's metamodel {declared}, "
                     f"{f'dashboard {own}' if own else 'this dashboard'} supports {', '.join(check['supported'])}")
    if identity["dashboard_version_differs"]:
        found.append(f"the wiki asks for dashboard {identity['dashboard_version']}, "
                     f"this is {own or 'an unnumbered build'}")
    return found


def export_demo(
    repo_dir: Path,
    demo_wiki: Path,
    out_dir: Path,
    demo: Demo = MAIN_DEMO,
    demos: list[Demo] | None = None,
    fail_on_version_mismatch: bool = False,
) -> dict:
    """Crawl and export the real dashboard app for demo_wiki into the demo's folder.

    The dashboard reads its wiki when it is imported, so a process exports one demo.
    The dashboard only notes a version mismatch in its footer and shows every
    page (FR-043), so the export carries that notice on every page. With
    `fail_on_version_mismatch` the export stops instead, before it writes a page."""
    dashboard_dir = repo_dir / "dashboard"
    os.environ["REPO_DIR"] = str(demo_wiki.resolve())
    sys.path.insert(0, str(dashboard_dir))

    import app as dash_app  # type: ignore  # imported after setting REPO_DIR
    import settings as dash_settings  # type: ignore

    if fail_on_version_mismatch:
        mismatches = version_mismatches(dash_app)
        if mismatches:
            raise RuntimeError("Version mismatch between the demo wiki and this dashboard:\n"
                               + "\n".join(f"  {line}" for line in mismatches))

    cfg = dash_settings.wiki_config()
    demo_name = cfg.get("system_name") or ("Systems42 Demo" if demo.prefix else "Systems42 wiki")
    demo_tagline = cfg.get("tagline") or "Interactive Systems42 requirements and architecture wiki"
    # Two demos of one system carry the same name; their label tells them apart.
    further = demo.prefix not in (DEMO_PREFIX, WIKI_ONLY.prefix)
    bar_name = demo.label if further else demo_name
    demos = demos or [demo]
    prefix = demo.prefix
    if further:
        check_inert(demo_wiki, dash_settings.brand_dir(cfg["brand"]))

    demo_out = out_dir / prefix.lstrip("/")
    demo_out.mkdir(parents=True, exist_ok=True)

    # Copy dashboard static assets and patch search-popup.js for /demo prefix.
    static_src = dashboard_dir / "static"
    static_dst = demo_out / "static"
    shutil.copytree(static_src, static_dst, dirs_exist_ok=True)

    popup_js = static_dst / "search-popup.js"
    if popup_js.is_file():
        js_text = popup_js.read_text(encoding="utf-8")
        js_text = js_text.replace('fetch("/search.json")', f'fetch("{prefix}/search.json")')
        js_text = js_text.replace('"/search?q=', f'"{prefix}/search/?q=')
        js_text = js_text.replace("'/search?q=", f"'{prefix}/search/?q=")
        popup_js.write_text(js_text, encoding="utf-8")

    # The demo's own script: it filters the issue list in the browser, because
    # no server answers /issues?status=... here.
    shutil.copy2(repo_dir / "site" / "demo" / "issue-filters.js", static_dst / issue_filters_file(prefix))

    client = dash_app.app.test_client()
    queue: deque[str] = deque(SEED_ROUTES)
    seen: set[str] = set()
    exported_routes = 0
    wiki_page_count = 0

    def enqueue(raw_href: str) -> None:
        if not raw_href.startswith("/") or raw_href.startswith("//"):
            return
        if "&lt;" in raw_href or "<" in raw_href or "{" in raw_href:
            return
        parts = urlsplit(raw_href)
        path = parts.path or "/"
        if path.startswith("/static/"):
            return
        if any(path == p or path.startswith(p + "/") for p in SKIP_PREFIXES):
            return
        if path not in seen:
            queue.append(path)

    while queue:
        route = queue.popleft()
        if route in seen:
            continue
        seen.add(route)

        resp = client.get(route)
        if resp.status_code in (301, 302, 303, 307, 308):
            loc = resp.headers.get("Location", "")
            enqueue(loc)
            # Also emit a tiny HTML meta-refresh redirect at this route so links still work.
            parts = urlsplit(loc)
            target = demo_url(urlunsplit(("", "", parts.path or "/", parts.query, "")), prefix)
            redir_html = (
                '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                f'<meta http-equiv="refresh" content="0; url={target}">'
                f'<link rel="canonical" href="{target}">'
                f'<title>Redirecting…</title></head><body><a href="{target}">Continue</a></body></html>\n'
            )
            dest = demo_out / route.lstrip("/") / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(redir_html, encoding="utf-8")
            continue

        if resp.status_code != 200:
            continue

        ctype = (resp.content_type or "").split(";")[0].strip().lower()
        data = resp.get_data()

        if route == "/search.json" or ctype == "application/json":
            payload = json.loads(data.decode("utf-8"))
            if isinstance(payload, dict) and isinstance(payload.get("records"), list):
                wiki_page_count = len(payload["records"])
                for rec in payload["records"]:
                    if isinstance(rec, dict) and isinstance(rec.get("url"), str):
                        enqueue(rec["url"])
                        rec["url"] = demo_url(rec["url"], prefix)
            dest = demo_out / route.lstrip("/")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            continue

        if ctype == "text/html" and route != "/brand/intro.html":
            raw_html = data.decode("utf-8")
            # Discover additional links before rewriting.
            for m in re.finditer(r'(?:href|src)=["\'](/[^"\']*)["\']', raw_html):
                enqueue(m.group(1))
            for m in re.finditer(r'"url"\s*:\s*"(/[^"]*)"', raw_html):
                enqueue(m.group(1))

            fixed_html = transform_demo_html(raw_html, bar_name, demo, demos, home=route == "/")
            # The tab title ends with the system's name; two demos of one system need their labels there.
            if further:
                fixed_html = fixed_html.replace(
                    f"· {html_lib.escape(demo_name)}</title>", f"· {html_lib.escape(demo.label)}</title>", 1
                )
            if route == "/issues":
                fixed_html = fixed_html.replace("</body>", issue_filters_tag(prefix) + "\n</body>", 1)
            if route == "/":
                dest = demo_out / "index.html"
            else:
                dest = demo_out / route.lstrip("/") / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(fixed_html, encoding="utf-8")
            exported_routes += 1
        else:
            dest = demo_out / route.lstrip("/")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)

    return {
        "name": demo_name,
        "tagline": demo_tagline,
        "pages": wiki_page_count,
        "routes": exported_routes,
    }


def check_inert(wiki: Path, brand: Path | None = None) -> None:
    """Fail when a further demo's wiki brings a file that is not known to be harmless.

    The dashboard serves a wiki's own files with a Content-Security-Policy that
    keeps them inert (web/brand.py). A static host sends none, and the file
    would run on the site's own address (QR-006). The export takes a wiki's
    files from sys42/custom/ and from its brand folder, which may lie anywhere
    under sys42/."""
    wiki = wiki.resolve()
    files = set((wiki / "sys42" / "custom").rglob("*"))
    if brand is not None and wiki in brand.resolve().parents:
        files |= set(brand.resolve().iterdir())
    refused: list[str] = []
    for f in sorted(files):
        if not f.is_file() or f.name == ".gitkeep":
            continue
        suffix = f.suffix.lower()
        if not (inert_svg(f) if suffix == ".svg" else suffix in INERT_SUFFIXES):
            refused.append(f.relative_to(wiki).as_posix())
    if refused:
        raise RuntimeError(f"A further demo takes only images, text and SVG without script, not: {', '.join(refused)}")


def inert_svg(path: Path) -> bool:
    """An SVG without script, event handlers or links out of itself."""
    data = path.read_bytes()

    def refuse(*_args):
        raise ValueError("processing instruction or document type")

    # ElementTree drops both without a word: a processing instruction can pull
    # in a stylesheet, a document type can add attributes.
    parser = expat.ParserCreate()
    parser.ProcessingInstructionHandler = parser.StartDoctypeDeclHandler = refuse
    try:
        parser.Parse(data, True)
        root = ElementTree.fromstring(data)
    except (ValueError, expat.ExpatError, ElementTree.ParseError):
        return False
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1].lower() in {"script", "foreignobject"}:
            return False
        for name, value in element.attrib.items():
            name = name.rsplit("}", 1)[-1].lower()
            value = "".join(value.split()).lower()
            # xml:base would move where "#..." points
            if name.startswith("on") or name == "base" or "javascript:" in value:
                return False
            if name == "href" and not value.startswith(("#", "data:image/png")):
                return False
    return True


def link_path(raw: str, page: str = "/") -> str:
    """The path a browser asks for when it follows this link on that page."""
    path = unquote(urlsplit(urljoin(page, raw)).path) or "/"
    clean = posixpath.normpath(path)
    return clean + "/" if path.endswith("/") and clean != "/" else clean


def root_navigation(text: str, prefix: str = DEMO_PREFIX) -> list[str]:
    """The paths outside the demo's folder that a script in this text navigates to.
    With an empty prefix: every path it navigates to."""
    paths = [m.group(1) or m.group(2) for m in ROOT_NAVIGATION_RE.finditer(text)]
    return [p for p in paths if not prefix or (p != prefix and not p.startswith(prefix + "/"))]


def page_exists(out_dir: Path, path: str) -> bool:
    """Whether the output answers this path (see link_path) with a file."""
    target = out_dir / path.lstrip("/")
    return target.is_file() or (target / "index.html").is_file()


def verify_demo_filters(out_dir: Path, prefix: str = DEMO_PREFIX) -> None:
    """Fail when a demo script leaves /demo/, or when the exported issue list
    cannot filter in the browser: no filter script, or rows without the values
    it reads. The export holds one response per path, so nothing else filters."""
    demo = out_dir / prefix.lstrip("/")
    scripts = sorted((demo / "static").glob("*.js"))
    leaving: list[tuple[str, str]] = []
    # Nothing is outside a wiki at the root. There, the page has to exist.
    nowhere = "outside " + prefix + "/" if prefix else "to a page that does not exist"
    for f in sorted(demo.rglob("*.html")) + scripts:
        for path in root_navigation(f.read_text(encoding="utf-8", errors="ignore"), prefix):
            if prefix or not page_exists(out_dir, link_path(path)):
                leaving.append((f.relative_to(out_dir).as_posix(), path))
    if leaving:
        sample = "\n".join(f"  {src} -> {dst}" for src, dst in leaving[:20])
        raise RuntimeError(f"Found {len(leaving)} {'demo ' if prefix else ''}scripts that navigate {nowhere}:\n{sample}")

    issues = demo / "issues" / "index.html"
    text = issues.read_text(encoding="utf-8") if issues.is_file() else ""
    if 'class="issue-filters"' not in text:
        return  # a wiki without issues has no filters
    if issue_filters_tag(prefix) not in text or not (demo / "static" / issue_filters_file(prefix)).is_file():
        raise RuntimeError("The demo's issue list does not load its filter script")
    if f'action="{prefix}/issues/"' not in text:
        raise RuntimeError("The demo's issue filters do not submit to the demo's issue list")
    for row in re.findall(r'<tr class="issue-row"[^>]*>', text):
        missing = [v for v in ISSUE_ROW_VALUES if f' data-{v}="' not in row]
        if missing:
            raise RuntimeError(f"An issue row of the demo lacks the filter values {missing}: {row}")


def verify_output(out_dir: Path, demos: list[Demo]) -> None:
    """Verify required outputs exist, internal links resolve inside out_dir and
    no demo links into another demo's pages, except to the same page there (see
    link_same_pages). With `demos` = [WIKI_ONLY] the whole
    output is the one wiki."""
    wiki_only = demos == [WIKI_ONLY]
    folders = [d.prefix.lstrip("/") for d in demos]
    allowed_outside = SITE_LINKS | {d.prefix + "/" for d in demos}
    required = [] if wiki_only else [
        "CNAME",
        ".nojekyll",
        "index.html",
        "downloads/index.html",
        "downloads/dashboard.sh",
        "docs/index.html",
        "docs/getting-started/index.html",
        "docs/install/index.html",
        "imprint/index.html",
    ]
    required += [f"{f}/{rel}".lstrip("/") for f in folders for rel in ("index.html", "search/index.html", "search.json")]
    missing = [rel for rel in required if not (out_dir / rel).is_file()]
    if missing:
        raise RuntimeError(f"Missing expected site outputs: {missing}")

    broken: list[tuple[str, str]] = []
    strays: list[tuple[str, str]] = []
    live_leaks: list[str] = []

    for html_file in sorted(out_dir.rglob("*.html")):
        rel = html_file.relative_to(out_dir).as_posix()
        text = html_file.read_text(encoding="utf-8", errors="ignore")
        folder = rel.split("/", 1)[0]
        # The folder of the wiki this page belongs to: "" is the root, None is the website.
        own = "" if wiki_only else folder if folder in folders else None
        inside = f"/{own}/" if own else "/"
        allowed = allowed_outside
        if own:
            same_page = rel.removeprefix(own + "/").removesuffix("index.html")
            allowed = allowed_outside | {f"{d.prefix}/{same_page}" for d in demos}
        if own is not None and "/" + rel != f"{inside}brand/intro.html":
            if 'fetch("/ping"' in text or 'fetch("/presence/count"' in text:
                live_leaks.append(rel)
        targets = [m.group(1) for m in re.finditer(r'\b(?:href|src)=["\'](/[^"\']*)["\']', text)]
        targets += [m.group(3) for m in MERMAID_CLICK_RE.finditer(text)]
        if own:
            # A relative link can climb out of its demo too.
            page = "/" + rel.removesuffix("index.html")
            for m in re.finditer(r"""\b(?:href|src)=["']([^"'/#?{<&][^"'{<]*)["']""", text):
                raw = m.group(1)
                if not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", raw):
                    path = link_path(raw, page)
                    if not path.startswith(inside) and path not in allowed_outside:
                        strays.append((rel, raw))
        for raw in targets:
            if raw.startswith("//") or "&lt;" in raw or "<" in raw or "{" in raw:
                continue
            path = link_path(raw)
            if own and not path.startswith(inside) and path not in allowed:
                strays.append((rel, raw))
            if not page_exists(out_dir, path):
                broken.append((rel, raw))

    for d in demos:
        verify_demo_filters(out_dir, d.prefix)
    if strays:
        sample = "\n".join(f"  {src} -> {dst}" for src, dst in strays[:20])
        raise RuntimeError(f"Found {len(strays)} demo links that leave their demo:\n{sample}")
    if live_leaks:
        raise RuntimeError(f"Live heartbeat script leaked into static demo pages: {live_leaks[:5]}")
    if broken:
        sample = "\n".join(f"  {src} -> {dst}" for src, dst in broken[:20])
        raise RuntimeError(f"Found {len(broken)} broken internal links:\n{sample}")


def export_further_demo(
    repo_dir: Path, wiki: Path, out_dir: Path, demos_file: Path, demo: Demo,
    fail_on_version_mismatch: bool = False,
) -> dict:
    """export_demo in a process of its own (see there)."""
    done = subprocess.run(
        [
            sys.executable, __file__,
            "--repo", str(repo_dir), "--demo-wiki", str(wiki), "--out", str(out_dir),
            "--demos", str(demos_file), "--export-only", demo.prefix.lstrip("/"),
            *(["--fail-on-version-mismatch"] if fail_on_version_mismatch else []),
        ],
        check=True, stdout=subprocess.PIPE, text=True,
    )
    return json.loads(done.stdout.splitlines()[-1])


def build_site(
    repo_dir: Path,
    demo_wiki: Path,
    out_dir: Path,
    demos_file: Path | None = None,
    demos_dir: Path | None = None,
    fail_on_version_mismatch: bool = False,
    wiki_only: bool = False,
) -> None:
    site_dir = repo_dir / "site"
    version = (repo_dir / "dashboard" / "VERSION").read_text(encoding="utf-8").strip()
    built_date = datetime.date.today().isoformat()

    if out_dir.exists():
        for child in out_dir.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    out_dir.mkdir(parents=True, exist_ok=True)

    if wiki_only:
        info = export_demo(repo_dir, demo_wiki, out_dir, WIKI_ONLY,
                           fail_on_version_mismatch=fail_on_version_mismatch)
        (out_dir / ".nojekyll").write_text("", encoding="utf-8")
        verify_output(out_dir, [WIKI_ONLY])
        print(f"✓ Built the wiki '{info['name']}' into {out_dir} "
              f"(dashboard v{version}, {info['pages']} wiki pages, {info['routes']} HTML views)")
        return

    # 1. Export the interactive /demo/ showcase first so we have live stats & metadata.
    further = read_demos(demos_file)
    redirects = read_redirects(demos_file)
    demos = [MAIN_DEMO, *further]
    demo_info = export_demo(repo_dir, demo_wiki, out_dir, MAIN_DEMO, demos, fail_on_version_mismatch)
    for demo in further:
        wiki = demos_dir / demo.prefix.lstrip("/")
        if not (wiki / "sys42" / "sys42.yaml").is_file():
            raise RuntimeError(f"No Systems42 wiki for {demo.prefix}/ in {wiki}")
        info = export_further_demo(repo_dir, wiki, out_dir, demos_file, demo, fail_on_version_mismatch)
        print(f"✓ {demo.prefix}/ '{info['name']}': {info['pages']} wiki pages, {info['routes']} HTML views")

    link_same_pages(out_dir, demos)
    write_redirects(out_dir, redirects)

    # 2. Copy site static assets and brand marks.
    assets_dir = out_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    for static_file in sorted((site_dir / "static").iterdir()):
        if static_file.is_file():
            shutil.copy2(static_file, assets_dir / static_file.name)
    # The display face is the dashboard's own, so site and dashboard share it.
    fonts_dir = assets_dir / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        repo_dir / "dashboard" / "static" / "vendor" / "fonts"
        / "BricolageGrotesque-var.woff2",
        fonts_dir / "BricolageGrotesque-var.woff2",
    )
    brand_dir = repo_dir / "dashboard" / "brands" / "systems42"
    for name in ("favicon.svg", "mark-light.svg", "mark-dark.svg"):
        shutil.copy2(brand_dir / name, assets_dir / name)

    # 3. Copy downloadable launcher script and compute checksum.
    dl_dir = out_dir / "downloads"
    dl_dir.mkdir(parents=True, exist_ok=True)
    launcher_src = repo_dir / "sys42" / "dashboard.sh"
    shutil.copy2(launcher_src, dl_dir / "dashboard.sh")
    launcher_sha256 = sha256_file(launcher_src)

    # 4. Copy CNAME and write .nojekyll for GitHub Pages.
    shutil.copy2(site_dir / "CNAME", out_dir / "CNAME")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    # 5. Render site pages with Jinja2.
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(str(site_dir / "templates")),
        autoescape=jinja2.select_autoescape(["html"]),
    )
    common = {
        "version": version,
        "built_date": built_date,
        "further_demos": further,
        "demo_name": demo_info["name"],
        "demo_tagline": demo_info["tagline"],
        "demo_stats": {
            "pages": demo_info["pages"],
            "routes": demo_info["routes"],
        },
    }

    def write_page(template_name: str, dest_rel: str, **ctx) -> None:
        html = env.get_template(template_name).render(**common, **ctx)
        dest = out_dir / dest_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")

    write_page("index.html", "index.html", active_nav="home")
    write_page(
        "downloads.html",
        "downloads/index.html",
        active_nav="downloads",
        launcher_sha256=launcher_sha256,
        changelog_html=extract_recent_changelog(repo_dir / "CHANGELOG.md"),
    )
    write_page("docs.html", "docs/index.html", active_nav="docs")
    write_page("imprint.html", "imprint/index.html", active_nav="imprint")

    # Render repository documentation pages into /docs/...
    gs_path = repo_dir / "sys42" / "method" / "docs" / "GETTING-STARTED.md"
    if gs_path.is_file():
        write_page(
            "doc_page.html",
            "docs/getting-started/index.html",
            active_nav="docs",
            doc_title="Getting Started",
            doc_lead="Capturing, grilling and inspecting requirements in a Systems42 wiki.",
            body_html=render_markdown(gs_path.read_text(encoding="utf-8")),
        )

    install_path = repo_dir / "docs" / "INSTALL.md"
    if install_path.is_file():
        write_page(
            "doc_page.html",
            "docs/install/index.html",
            active_nav="docs",
            doc_title="Install, Start and Update",
            doc_lead="Step by step for Docker, uv and the app: install, start, stop, update and remove.",
            body_html=render_markdown(install_path.read_text(encoding="utf-8")),
        )

    prompt_path = repo_dir / "docs" / "prompts" / "brand-mark-and-intro.md"
    if prompt_path.is_file():
        write_page(
            "doc_page.html",
            "docs/brand-prompt/index.html",
            active_nav="docs",
            doc_title="Brand Prompt Template",
            doc_lead="Generate dark/light marks, a favicon and an intro animation for your Systems42 wiki.",
            body_html=render_markdown(prompt_path.read_text(encoding="utf-8")),
        )

    verify_output(out_dir, demos)
    print(
        f"✓ Built dashboard.systems42.org into {out_dir} "
        f"(v{version}, demo '{demo_info['name']}': {demo_info['pages']} wiki pages, {demo_info['routes']} HTML views)"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the static dashboard.systems42.org site.")
    parser.add_argument("--repo", type=Path, required=True, help="Path to systems42-dashboard repository")
    parser.add_argument("--demo-wiki", type=Path, required=True, help="Path to Systems42 wiki to export under /demo/")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for generated static site")
    parser.add_argument("--fail-on-version-mismatch", action="store_true",
                        help="Stop when the dashboard does not support the demo wiki's metamodel version, "
                             "or is not the release the wiki names. Without it the pages carry a notice.")
    parser.add_argument("--demos", type=Path, help="List of further demos (site/demos.txt)")
    parser.add_argument("--demos-dir", type=Path, help="Folder holding their wikis, one subfolder per demo path")
    parser.add_argument("--wiki-only", action="store_true",
                        help="Export the wiki to the root of the output, without the website, the further "
                             "demos and the demo bar.")
    parser.add_argument("--export-only", help=argparse.SUPPRESS)
    args = parser.parse_args()
    demos_file = args.demos.resolve() if args.demos else None
    if args.export_only:
        demos = [MAIN_DEMO, *read_demos(demos_file)]
        demo = next(d for d in demos if d.prefix == f"/{args.export_only}")
        info = export_demo(args.repo.resolve(), args.demo_wiki.resolve(), args.out.resolve(), demo, demos,
                           args.fail_on_version_mismatch)
        print(json.dumps(info))
        return 0
    if not args.wiki_only and demos_file and read_demos(demos_file) and not args.demos_dir:
        parser.error("--demos needs --demos-dir")
    build_site(
        args.repo.resolve(),
        args.demo_wiki.resolve(),
        args.out.resolve(),
        demos_file,
        args.demos_dir.resolve() if args.demos_dir else None,
        args.fail_on_version_mismatch,
        args.wiki_only,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
