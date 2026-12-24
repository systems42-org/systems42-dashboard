"""The use case diagrams in a real browser (FR-083 criteria 6 to 8, QR-001).
No pytest.

test_use_case_diagram.py checks what the server sends. This one checks what
only a browser shows: that a click on an ellipse or an actor opens its page,
that "Agreed only" switches the diagrams, also from the address, that labels
fit their shapes, and that a diagram fits a phone, also one that was folded.

It needs Playwright for Python and a Chromium for it (requirements-dev.txt).
Without them it prints SKIP and exits 77.

Run from the dashboard dir:
    .venv/bin/python tests/test_use_case_diagram_browser.py
"""
import os
import sys
import threading
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP test_use_case_diagram_browser: playwright not installed "
          "(pip install -r requirements-dev.txt)")
    sys.exit(77)

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import use_case_fixture as fixture  # noqa: E402
from use_case_fixture import PEOPLE, page as wiki_page, use_case  # noqa: E402

LONG = "Prepare the seasonal catalogue for every branch and publisher"
PAGES = PEOPLE + [
    wiki_page("STK-004", "Requirements engineer for the whole book trade"),
    wiki_page("STK-005", "Geschäftsprozessverantwortliche"),
    use_case("FR-001", "Buy books", level="kite", primary="STK-001", status="accepted"),
    use_case("FR-002", "Order a book", primary="STK-001", supporting=("EIF-001",), parent=("FR-001",)),
    use_case("FR-003", LONG, primary="STK-004", supporting=("STK-003", "STK-001")),
    use_case("FR-004", "Lieferantenrahmenvertragsverwaltung abschließen", primary="STK-005"),
    use_case("FR-005", "Search the shop", scope="BB-001", primary="STK-001", supporting=("BB-002",)),
    use_case("FR-006", "Pack a parcel", scope="BB-002", primary="BB-001", supporting=("STK-003",), status="accepted")]
REPO = fixture.make_repo(PAGES)
for _name in ("WIKI_DIR", "RAW_SOURCES_DIR", "CUSTOM_DIR", "METAMODEL_DIR", "ANCHORS_DIR", "WIKI_CONFIG"):
    os.environ.pop(_name, None)
os.environ.update(REPO_DIR=str(REPO), DASH_STARTUP_GRACE="3600", DASH_HEARTBEAT_GRACE="3600", DASH_LEAVE_GRACE="3600")

import app  # noqa: E402
from werkzeug.serving import WSGIRequestHandler, make_server  # noqa: E402


class _Quiet(WSGIRequestHandler):
    def log_request(self, *args, **kwargs):
        pass


_server = make_server("127.0.0.1", 0, app.app, threaded=True, request_handler=_Quiet)
threading.Thread(target=_server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{_server.server_port}"
FR_PAGE = "/req42/functional-requirements"

_pw = sync_playwright().start()
try:
    _browser = _pw.chromium.launch()
except Exception as exc:  # playwright present, but its Chromium was never installed
    _pw.stop()
    print(f"SKIP test_use_case_diagram_browser: no Chromium for Playwright "
          f"(python -m playwright install chromium): {str(exc).splitlines()[0]}")
    sys.exit(77)
_desktop = _browser.new_context(viewport={"width": 1280, "height": 900})
_phone = _browser.new_context(viewport={"width": 320, "height": 640}, device_scale_factor=2,
                              is_mobile=True, has_touch=True)


def _open(path, context=None):
    page = (context or _desktop).new_page()
    page.set_default_timeout(5000)
    page.js_errors = []
    page.on("console", lambda m: m.type == "error" and page.js_errors.append(m.text))
    page.on("pageerror", lambda e: page.js_errors.append(str(e)))
    resp = page.goto(BASE + path, wait_until="load")
    assert resp and resp.status == 200, path
    return page


def _shown(page):
    """The visible scopes: [(summary, open)]."""
    return page.evaluate("""() => [...document.querySelectorAll('.uc-scope')].filter(d => d.checkVisibility())
      .map(d => [d.querySelector('summary').textContent, d.open])""")


def test_a_click_on_a_node_opens_its_page():
    for selector, path in ((".uc-case[aria-label='Order a book'] ellipse", "/functional-requirements/FR-002-order-a-book"),
                           (".uc-actor[aria-label='Shopper'] circle", "/page/stakeholders/STK-001-shopper"),
                           (".uc-actor[aria-label='Payment provider'] rect", "/page/external-interfaces/EIF-001-payment-provider")):
        page = _open(FR_PAGE)
        # a label may lie over the middle of a shape: click what is there, as a reader does
        page.locator(".uc-scope").first.locator(selector).first.click(force=True)
        page.wait_for_url(BASE + path)
        assert not page.js_errors, page.js_errors
        page.close()


def test_agreed_only_switches_the_diagrams_and_back():
    everything = [["Bookshop · 3 use cases", True], ["Shop · 1 use case", False], ["Warehouse · 1 use case", False]]
    agreed = [["Bookshop · 1 use case", True], ["Warehouse · 1 use case", False]]
    page = _open(FR_PAGE)
    assert _shown(page) == everything, _shown(page)
    controls = page.locator(".uc-diagrams .list-controls")
    controls.get_by_text("Agreed only").click()
    assert _shown(page) == agreed, _shown(page)
    assert page.url.endswith("?status=accepted"), page.url
    # the switch beside the list is the same one
    assert page.locator("[data-list-status=accepted][aria-pressed=true]").count() == 2
    controls.get_by_text("All", exact=True).click()
    assert _shown(page) == everything, _shown(page)
    page.close()
    page = _open(FR_PAGE + "?status=accepted")
    assert _shown(page) == agreed, _shown(page)
    assert not page.js_errors, page.js_errors
    page.close()


def _labels_outside_their_shapes():
    page = _open(FR_PAGE)
    page.evaluate("() => document.fonts.ready")
    page.evaluate("() => document.querySelectorAll('.uc-scope').forEach(d => { d.open = true; })")
    problems = page.evaluate("""() => {
      const out = [];
      document.querySelectorAll('.uc-svg').forEach(svg => {
        if (!svg.checkVisibility()) return;
        svg.querySelectorAll('.uc-case').forEach(a => {
          const e = a.querySelector('ellipse');
          const [cx, cy, rx, ry] = ['cx', 'cy', 'rx', 'ry'].map(k => +e.getAttribute(k));
          a.querySelectorAll('text').forEach(t => {
            const w = t.getBBox().width / 2, dy = Math.abs(+t.getAttribute('y') - cy) + 5;   // x-height
            if ((w / rx) ** 2 + (dy / ry) ** 2 > 1) out.push('ellipse: ' + t.textContent);
          });
        });
        const f = svg.querySelector('.uc-frame').getBBox();
        svg.querySelectorAll('.uc-scope-name text').forEach(t => {
          if (t.getBBox().width > f.width) out.push('frame: ' + t.textContent);
        });
        svg.querySelectorAll('.uc-actor').forEach(a => {
          const r = a.querySelector('rect').getBBox();
          a.querySelectorAll('text').forEach(t => {
            const b = t.getBBox();
            if (b.x < r.x || b.x + b.width > r.x + r.width || b.y < r.y - 1 || b.y + b.height > r.y + r.height + 1)
              out.push('actor: ' + t.textContent);
          });
        });
      });
      return out; }""")
    page.close()
    return problems


def test_labels_fit_their_shapes():
    assert not _labels_outside_their_shapes(), _labels_outside_their_shapes()


def test_wide_letters_fit_their_shapes_too():
    chinese, capitals = "需求工程師與產品負責人以及整個圖書貿易的書店經理", "WWWWWWWWWWWWWWWW MMMM COMMUNICATION MANAGEMENT SYSTEM"
    fixture.write(REPO, [wiki_page("BB-001", chinese), wiki_page("BB-002", capitals),
                         wiki_page("STK-001", chinese), wiki_page("STK-002", capitals, nature="organization"),
                         use_case("FR-001", chinese, scope="BB-001", primary="STK-001", supporting=("BB-002",)),
                         use_case("FR-002", capitals, scope="BB-002", primary="STK-002", supporting=("BB-001",))])
    try:
        assert not _labels_outside_their_shapes(), _labels_outside_their_shapes()
    finally:
        fixture.write(REPO, PAGES)


def test_a_diagram_fits_a_phone_also_one_that_was_folded():
    page = _open(FR_PAGE, _phone)
    for i in (1, 2):
        page.locator("[data-view=all] .uc-scope > summary").nth(i).tap()
    assert [is_open for _, is_open in _shown(page)] == [True, True, True], _shown(page)
    assert page.evaluate("document.documentElement.scrollWidth") <= 320
    boxes = page.evaluate("""() => [...document.querySelectorAll('.uc-svg')].filter(s => s.checkVisibility()).map(s => {
      const box = s.parentElement, r = s.getBoundingClientRect();
      return {scroll: box.scrollWidth, client: box.clientWidth, right: r.right, h: r.height,
              touch: getComputedStyle(box).touchAction}; })""")
    assert len(boxes) == 3, boxes
    for b in boxes:
        assert b["scroll"] <= b["client"] + 1 and b["right"] <= 320 and b["h"] > 40, b
        assert b["touch"] in ("pan-x pan-y pinch-zoom", "manipulation"), b     # zoom by touch
    page.close()


def test_the_context_page_fits_a_phone_too():
    page = _open("/req42/scope", _phone)
    assert page.locator(".uc-whole .uc-svg").is_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= 320
    assert page.locator(".uc-svg").bounding_box()["width"] <= 320
    assert not page.js_errors, page.js_errors
    page.close()


def test_the_text_links_and_folded_lines_are_big_enough_to_tap():
    page = _open(FR_PAGE, _phone)
    page.locator(".uc-scope").first.locator(".diagram-links > summary").tap()
    small = page.evaluate("""() => [...document.querySelectorAll('.uc-scope > summary, .uc-diagrams .diagram-links summary, .uc-diagrams .diagram-links a')]
      .filter(e => e.checkVisibility()).map(e => [e.textContent, e.getBoundingClientRect()])
      .filter(([, r]) => r.width < 23.5 || r.height < 23.5).map(([t, r]) => `${t} ${r.width}x${r.height}`)""")
    assert not small, small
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
    print(f"ok: {len(fns)} checks in headless Chromium")
