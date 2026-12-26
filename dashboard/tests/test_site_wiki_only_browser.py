"""A wiki exported to the root works in a real browser (dashboard#334). No pytest.

Search popup and results page, issue filters and the brand intro, on the output of `--wiki-only` behind Python's plain file server.
Nothing may be missing and no page may log an error. Needs Playwright and its
Chromium, like test_demo_issue_filters_browser.py; exits 77 without them.

Run from the dashboard dir:
    .venv/bin/python tests/test_site_wiki_only_browser.py
"""
import functools
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP test_site_wiki_only_browser: playwright not installed (pip install -r requirements-dev.txt)")
    sys.exit(77)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demo_fixture  # noqa: E402

OUT, _client = demo_fixture.build(wiki_only=True)
MISSING, ASKED, ERRORS = [], [], []


class _Files(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_response(self, code, message=None):
        ASKED.append(self.path)
        if code >= 400:
            MISSING.append((self.path, code))
        super().send_response(code, message)


class _Server(ThreadingHTTPServer):
    request_queue_size = 64  # the default of 5 drops connections on a busy machine


_server = _Server(("127.0.0.1", 0), functools.partial(_Files, directory=str(OUT)))
threading.Thread(target=_server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{_server.server_port}"

_pw = sync_playwright().start()
try:
    _browser = _pw.chromium.launch()
except Exception as exc:  # playwright present, but its Chromium was never installed
    _pw.stop()
    print(f"SKIP test_site_wiki_only_browser: no Chromium for Playwright: {str(exc).splitlines()[0]}")
    sys.exit(77)


def _open(path):
    page = _browser.new_page()
    page.on("console", lambda m: m.type == "error" and ERRORS.append(m.text))
    page.on("pageerror", lambda e: ERRORS.append(str(e)))
    assert page.goto(BASE + path, wait_until="load").status == 200, path
    return page


def _path(page):
    url = urlsplit(page.url)
    return url.path + ("?" + url.query if url.query else "")


def test_the_brand_intro_loads():
    page = _open("/")
    page.wait_for_timeout(500)
    assert any(a.startswith("/brand/intro.html") for a in ASKED), ASKED
    page.close()


def test_the_search_popup_and_the_results_page_find_a_page():
    page = _open("/")
    page.fill("#nav-search", "QR-001")
    page.wait_for_function("document.body.innerText.includes('Schnell')")
    with page.expect_navigation(wait_until="load"):
        page.press("#nav-search", "ArrowDown")
        page.press("#nav-search", "Enter")
    assert "QR-001" in _path(page) or _path(page).startswith("/search/?q="), _path(page)
    page.close()
    page = _open("/search/?q=QR-001")
    page.wait_for_selector('a[href*="QR-001"]:visible')
    with page.expect_navigation(wait_until="load"):
        page.locator('a[href*="QR-001"]:visible').first.click()
    assert "QR-001" in page.url and "Schnell" in page.inner_text("h1"), page.url
    page.close()


def test_the_issue_filters_stay_on_the_list():
    page = _open("/issues/")
    with page.expect_navigation(wait_until="load"):
        page.select_option('.issue-filters select[name="status"]', "open")
    assert _path(page) == "/issues/?status=open", _path(page)
    shown = page.eval_on_selector_all(
        "#issues-table tbody tr", "rows => rows.filter(r => r.getClientRects().length).map(r => r.dataset.id)")
    assert shown and len(shown) < 7 and "ISS-003" not in shown, shown
    page.close()


if __name__ == "__main__":
    try:
        for name, fn in list(globals().items()):
            if name.startswith("test_") and callable(fn):
                fn()
        assert not MISSING, MISSING
        assert not ERRORS, ERRORS
    finally:
        _browser.close()
        _pw.stop()
    print("OK: a wiki at the root works in the browser")
