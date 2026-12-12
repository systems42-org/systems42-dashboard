"""A PlantUML diagram shows in a real browser, in both themes (#250). No pytest.

The dashboard renders a ```plantuml block on the server into one image per
theme (plantuml.py, render.py). This test opens a page in headless Chromium
and asserts that

  * in the dark theme (the default) the dark image shows, loaded, and the
    light one is hidden, and the other way round in the light theme;
  * a diagram with an error shows the error, with its line, and the source;
  * a Mermaid diagram on the same page still renders;
  * no page logs a JavaScript error.

It needs Playwright with Chromium (requirements-dev.txt) and PlantUML (Java
and PLANTUML_JAR). Without them it prints SKIP and exits 77. In a container,
which has PlantUML, a missing PlantUML is a failure.

Run from the dashboard dir:
    PLANTUML_JAR=/path/to/plantuml.jar .venv/bin/python tests/test_plantuml_browser.py
"""
import os
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import plantuml  # noqa: E402

if not plantuml.enabled():
    if Path("/.dockerenv").exists():
        sys.exit(f"FAIL: PlantUML does not run in the container (jar: {plantuml.jar()})")
    print(f"SKIP test_plantuml_browser: PlantUML does not run here (jar: {plantuml.jar()})")
    sys.exit(77)
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP test_plantuml_browser: playwright not installed (pip install -r requirements-dev.txt)")
    sys.exit(77)

_tmp = Path(tempfile.mkdtemp())
_wiki = _tmp / "wiki"
(_wiki / "diagrams").mkdir(parents=True)
(_tmp / "wiki.yaml").write_text("system_name: System X\n", encoding="utf-8")
os.environ["WIKI_DIR"] = str(_wiki)
os.environ["WIKI_CONFIG"] = str(_tmp / "wiki.yaml")
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"


def _page(name, body):
    # only a diagram page draws its PlantUML block (#250)
    (_wiki / "diagrams" / f"{name}.md").write_text(
        f"---\nid: {name[:7]}\ntype: diagram\ntitle: {name}\nstatus: draft\ndiagram-type: sequence\n"
        f"syntax: plantuml\n---\n\n{body}",
        encoding="utf-8")


_page("DIA-001-diagrams", "# Diagrams\n\n```plantuml\n@startuml\nactor User\nUser -> API : order\n@enduml\n```\n\n"
      "```mermaid\nflowchart LR\n  Alpha --> Bravo\n```\n")
_page("DIA-002-broken", "# Broken\n\n```plantuml\n@startuml\nA -> B\nfoo bar ((\n@enduml\n```\n")

import app  # noqa: E402
from werkzeug.serving import WSGIRequestHandler, make_server  # noqa: E402


class _Quiet(WSGIRequestHandler):
    def log_request(self, *args, **kwargs):
        pass


_server = make_server("127.0.0.1", 0, app.app, threaded=True, request_handler=_Quiet)
threading.Thread(target=_server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{_server.server_port}"

_pw = sync_playwright().start()
try:
    _browser = _pw.chromium.launch()
except Exception as exc:
    _pw.stop()
    print(f"SKIP test_plantuml_browser: no Chromium for Playwright: {str(exc).splitlines()[0]}")
    sys.exit(77)


def _open(path):
    page = _browser.new_page()
    errors = []
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    page.on("pageerror", lambda e: errors.append(str(e)))
    resp = page.goto(BASE + path, wait_until="load")
    assert resp and resp.status == 200, f"{path} answered {resp and resp.status}"
    return page, errors


def _shown(page, theme):
    img = page.locator(f".plantuml-diagram img.plantuml-{theme}")
    return img.is_visible() and page.evaluate(
        f"() => document.querySelector('.plantuml-diagram img.plantuml-{theme}').naturalWidth") > 0


def test_one_image_per_theme_shows():
    page, errors = _open("/page/diagrams/DIA-001-diagrams")
    assert _shown(page, "dark") and not page.locator("img.plantuml-light").is_visible(), "dark theme"
    page.evaluate("document.documentElement.setAttribute('data-theme', 'light')")
    assert _shown(page, "light") and not page.locator("img.plantuml-dark").is_visible(), "light theme"
    page.wait_for_function("() => document.querySelector('pre.mermaid svg')", timeout=15000)
    assert not errors, f"JavaScript errors: {errors}"
    page.close()


def test_an_error_shows_with_its_line():
    page, errors = _open("/page/diagrams/DIA-002-broken")
    box = page.locator(".diagram-error")
    assert box.is_visible(), "no visible error box"
    text = box.inner_text()
    assert "line 3 of the diagram" in text and "foo bar ((" in text, text
    assert not errors, f"JavaScript errors: {errors}"
    page.close()


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    try:
        for fn in fns:
            try:
                fn()
            except AssertionError as exc:
                failed += 1
                print(f"FAIL {fn.__name__}: {exc}")
    finally:
        _browser.close()
        _pw.stop()
        _server.shutdown()
    if failed:
        sys.exit(1)
    print(f"ok — {len(fns)} checks in headless Chromium")
