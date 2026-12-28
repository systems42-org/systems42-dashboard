"""The requirements map in a real browser (FR-085 to FR-087, QR-001). No pytest.

test_requirements_map.py checks what the map contains. This one checks what only
a browser shows: names that stay while scrolling, columns that open and close
without losing the focus, the filters and the address, and the list on a phone.

It needs Playwright for Python and a Chromium for it (requirements-dev.txt).
Without them it prints SKIP and exits 77.

Run from the dashboard dir:
    .venv/bin/python tests/test_requirements_map_browser.py
"""
import os
import shutil
import sys
import threading
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP test_requirements_map_browser: playwright not installed "
          "(pip install -r requirements-dev.txt)")
    sys.exit(77)

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import requirements_map_fixture as library  # noqa: E402

REPO = library.make_repo()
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
PAGE = "/req42/requirements-map"

_pw = sync_playwright().start()
try:
    _browser = _pw.chromium.launch()
except Exception as exc:  # playwright present, but its Chromium was never installed
    _pw.stop()
    print(f"SKIP test_requirements_map_browser: no Chromium for Playwright "
          f"(python -m playwright install chromium): {str(exc).splitlines()[0]}")
    sys.exit(77)
_desktop = _browser.new_context(viewport={"width": 1000, "height": 620})
_phone = _browser.new_context(viewport={"width": 320, "height": 640}, device_scale_factor=2,
                              is_mobile=True, has_touch=True)


def _open(query="", context=None, path=PAGE):
    page = (context or _desktop).new_page()
    page.set_default_timeout(5000)
    page.js_errors = []
    page.on("console", lambda m: m.type == "error" and page.js_errors.append(m.text))
    page.on("pageerror", lambda e: page.js_errors.append(str(e)))
    resp = page.goto(BASE + path + query, wait_until="load")
    assert resp and resp.status == 200, path
    page.evaluate("() => document.fonts.ready")
    return page


def _close(page):
    assert not page.js_errors, page.js_errors
    page.close()


def _cards(page):
    return page.evaluate("""() => [...document.querySelectorAll('.rm-card')].filter(c => c.checkVisibility())
      .map(c => c.querySelector('code').textContent)""")


def _focus(page):
    return page.evaluate("document.activeElement.getAttribute('aria-label')")


def _query(page):
    return page.url.split("?", 1)[1] if "?" in page.url else ""


def test_the_ways_to_the_map():
    page = _open(path="/req42/functional-requirements")
    page.get_by_role("link", name="Requirements Map").click()
    page.wait_for_url(BASE + PAGE)
    assert page.locator(".rm").is_visible()
    _close(page)
    # the former address
    page = _open(path="/req42/story-map-by-release")
    assert page.url == BASE + PAGE and page.locator("[data-map=rows]").input_value() == "release"
    _close(page)


def test_a_card_opens_its_page():
    page = _open()
    page.get_by_role("link", name="Print a receipt").click()
    page.wait_for_url(BASE + "/functional-requirements/FR-004-print-a-receipt")
    _close(page)


def test_columns_open_close_and_fan_out_and_keep_the_focus():
    page = _open()
    toggle = page.get_by_role("button", name="Collapse: Lend books")
    toggle.focus()
    page.keyboard.press("Enter")
    assert _focus(page) == "Expand: Lend books", _focus(page)
    closed = page.locator("th.min", has_text="Lend books")
    assert closed.bounding_box()["width"] < 125
    assert closed.locator("small svg").is_visible(), "an icon shows that it can be opened"
    # a collapsed column still counts its cards, row by row
    assert page.locator("tbody").first.locator("td.count").first.inner_text().split() == ["1", "1", "done"]
    page.keyboard.press("Enter")
    assert _focus(page) == "Collapse: Lend books", _focus(page)
    page.get_by_role("button", name="Children side by side: Lend books").press("Enter")
    assert _focus(page) == "Stack the children: Lend books", _focus(page)
    page.get_by_role("button", name="Children side by side: Run the library").click()
    assert page.locator("th.sub").count() == 5
    assert _query(page) == "cols=FR-001.fan~FR-006.fan", _query(page)
    # other rows, another width, the address: the columns stay
    page.get_by_label("Rows").select_option("priority")
    page.set_viewport_size({"width": 1300, "height": 620})
    page.reload()
    assert page.locator("th.sub").count() == 5
    _close(page)


def test_a_choice_says_how_many_requirements_it_leaves():
    page = _open("?stereotype=use-case")
    page.locator("[data-map=more]").click()
    options = page.evaluate("""() => [...document.querySelectorAll('[data-filter=priority] option')].slice(1)
      .map(o => [Number(/\\((\\d+)\\)$/.exec(o.textContent)[1]), o.disabled])""")
    assert {n > 0 for n, _ in options} == {True, False}, options
    assert all(off == (n == 0) for n, off in options), "a choice that leaves nothing cannot be chosen"
    assert page.locator("[data-filter=stereotype] option").first.inner_text() == "All (16)"
    page.locator("[data-filter=priority]").select_option(index=1)
    assert page.locator(".rm-summary").inner_text().split()[0] == str(options[0][0]), options
    _close(page)


def test_rows_without_a_card_share_one_line():
    page = _open("?rows=delivery")
    bands, bare = page.locator("tbody:not(.bare) .band"), page.locator(".bare")
    assert bare.count() == 1 and bare.inner_text().startswith("No cards: "), bare.inner_text()
    assert all("0 cards" not in t for t in bands.all_inner_texts()), bands.all_inner_texts()
    assert bands.count() + len(bare.inner_text().split(", ")) == 5
    _close(page)
    page = _open("?rows=release&q=receipt")          # a release keeps its own line and its date
    assert page.locator(".bare").count() == 0 and page.locator(".band").count() >= 3
    _close(page)


def test_all_columns_open_collapse_and_go_back_at_once():
    page = _open()
    start = page.locator("th.min").count()
    picker = page.locator("[data-map=cols]")
    assert picker.input_value() == ""
    picker.select_option("min")
    assert page.locator("th.min").count() == 5 and page.locator(".rm .rm-card").count() == 0
    page.reload()
    assert picker.input_value() == "min", "the address keeps it"
    # the number in a collapsed column opens it, like its head
    page.locator("tbody").first.locator("td.count").first.click()
    assert page.locator("th.min").count() == 4 and picker.input_value() == "own" and "FR-001.open" in _query(page)
    picker.select_option("open")
    assert page.locator("th.min").count() == 0
    picker.select_option("")
    assert page.locator("th.min").count() == start and _query(page) == ""
    _close(page)


def test_the_focus_stays_in_sight():
    # clearing the filters takes their buttons away
    for query, button in (("?q=book&stereotype=use-case", ".rm-chips .rm-clear"), ("?q=xyz", ".rm-none button")):
        page = _open(query)
        page.locator(button).focus()
        page.keyboard.press("Enter")
        assert page.evaluate("document.activeElement.dataset.map") == "more", button
        _close(page)
    # a column at the right edge opens beyond it
    page = _open("?cols=FR-001.open~FR-006.open~FR-030.open~FR-032.min~shared.min")
    page.set_viewport_size({"width": 1070, "height": 620})
    page.locator("th.min button").last.focus()
    page.keyboard.press("Enter")
    place = page.evaluate("""() => { const a = document.activeElement;
      return [a.dataset.to, a.getBoundingClientRect().right, document.querySelector('.rm-box').getBoundingClientRect().right] }""")
    assert place[0] == "min" and place[1] <= place[2], place
    _close(page)


def test_columns_out_of_sight_are_announced():
    page = _open("?cols=FR-001.open~FR-006.open~FR-030.open~FR-032.open~shared.open")
    further = page.locator("[data-map=further]")
    assert further.inner_text() == "2 more columns on the right", further.inner_text()
    further.focus()
    page.keyboard.press("Enter")
    further.wait_for(state="hidden")
    assert not further.is_visible() and page.evaluate("document.activeElement.dataset.map") == "box"
    page.locator("[data-map=cols]").select_option("min")
    assert not further.is_visible(), "everything fits"
    _close(page)


def test_children_side_by_side_show_their_titles():
    page = _open("?cols=FR-001.fan")
    titles = page.locator("th.sub .rm-link").all_inner_texts()
    assert len(titles) == page.locator("th.sub").count() and "Check out" in titles, titles
    _close(page)


def test_names_stay_while_scrolling_and_the_page_does_not_scroll_sideways():
    page = _open("?cols=FR-001.open~FR-006.open~FR-030.open~FR-032.open~shared.open")
    box = page.locator(".rm-box")
    assert page.evaluate("document.documentElement.scrollWidth") <= 1000
    assert box.evaluate("b => b.scrollWidth > b.clientWidth && b.scrollHeight > b.clientHeight")
    box.evaluate("b => b.scrollTo(200, b.scrollHeight)")
    frame, head = box.bounding_box(), page.locator(".rm thead").bounding_box()
    assert abs(head["y"] - frame["y"]) < 3, (head, frame)
    row = page.locator(".rm-row", has_text="Without a release").bounding_box()
    assert abs(row["x"] - frame["x"]) < 3 and frame["y"] < row["y"] < frame["y"] + frame["height"], (row, frame)
    _close(page)


def test_filters_show_in_the_address_and_as_chips():
    page = _open("?rows=priority&cols=FR-006.min")
    page.get_by_label("Search title or ID").fill("book")
    page.locator("[data-map=more]").click()
    page.locator("#rm-panel").get_by_label("Stereotype").select_option("use-case")
    assert _query(page) == "rows=priority&cols=FR-006.min&q=book&stereotype=use-case", _query(page)
    chips = page.locator(".rm-chip")
    assert chips.all_inner_texts() == ["Search: book", "Stereotype: Use case"], chips.all_inner_texts()
    assert page.locator(".rm-summary").inner_text() == "2 matches among 16 requirements"
    assert page.locator("th.min small").first.inner_text() == "1 match"
    page.get_by_role("button", name="Remove filter Search: book").click()
    assert _query(page) == "rows=priority&cols=FR-006.min&stereotype=use-case"
    # nothing matches: the filters are named, and clearing them keeps rows and columns
    page.get_by_label("Search title or ID").fill("xyz")
    assert chips.all_inner_texts() == ["Search: xyz", "Stereotype: Use case"] and page.locator(".rm-chips .rm-clear").count() == 0
    assert not page.locator(".rm-box").is_visible()
    page.locator(".rm-none button").click()
    assert _query(page) == "rows=priority&cols=FR-006.min" and page.locator(".rm-box").is_visible()
    assert page.locator(".rm-chip").count() == 0
    _close(page)


def test_a_row_says_how_many_cards_are_not_broken_down():
    note = ".band:has-text('Without a release') small"
    page = _open()
    assert page.locator(".rm-summary").inner_text() == "16 requirements: 12 cards, 1 of them not broken down yet, 4 headings"
    assert page.locator(note).inner_text() == "9 cards · 1 of them not broken down yet · 3 implemented"
    _close(page)
    page = _open("?priority=Must")
    assert page.locator(note).inner_text() == "2 matches · 1 of them not broken down yet", page.locator(note).inner_text()
    _close(page)


def test_hide_implemented_and_the_colour_of_a_card():
    page = _open("?cols=FR-030.open~FR-032.open")
    done = page.locator(".rm-card", has_text="Register")
    open_ = page.locator(".rm-card", has_text="Print a receipt")
    colour = "e => getComputedStyle(e).backgroundColor"
    assert done.evaluate(colour) != open_.evaluate(colour) and "Implemented" in done.locator(".rm-state").inner_html()
    page.locator("[data-map=more]").click()
    page.get_by_label("Hide implemented").check()
    assert "implemented=hide" in _query(page) and "FR-031" not in _cards(page) and "FR-004" in _cards(page)
    assert page.locator("th", has_text="Open an account").count() == 0
    assert page.locator(".rm-chip").all_inner_texts() == ["Implemented hidden"]
    _close(page)


def test_the_explanation_opens_and_closes():
    page = _open()
    page.get_by_role("button", name="How to read the map").click()
    text = page.locator(".rm-help").inner_text()
    # the page stands under Requirements, in its path and in the menu
    assert page.locator(".crumbs").inner_text().split(" › ")[1:] == ["Requirements", "Functional Requirements", "Requirements Map"], page.locator(".crumbs").inner_text()
    for word in ("Columns", "Cards", "Headings", "Green", "Epic", "Kite"):
        assert word in text, word
    page.keyboard.press("Escape")
    assert not page.locator(".rm-help").is_visible()
    _close(page)


def _small(page, side):
    return page.evaluate("""side => [...document.querySelectorAll('.rm-page :is(button, a, select, input)')]
      .filter(e => e.checkVisibility() && !e.closest('dialog')).map(e => [e, e.getBoundingClientRect()])
      .filter(([e, r]) => e.type !== 'checkbox' && (r.height < side - .5 || r.width < 23.5))
      .map(([e, r]) => `${e.outerHTML.slice(0, 90)} ${r.width}x${r.height}`)""", side)


def test_targets_are_big_enough():
    page = _open("?cols=FR-001.fan~shared.min&q=o")
    page.locator("[data-map=more]").click()
    assert not _small(page, 24), _small(page, 24)
    _close(page)


def test_a_phone_shows_a_list_to_unfold():
    page = _open(context=_phone)
    columns = page.locator(".rm-col > button")
    assert columns.count() == 5 and page.locator(".rm").count() == 0 and _cards(page) == []
    columns.nth(0).tap()
    assert columns.nth(0).get_attribute("aria-expanded") == "true"
    assert page.evaluate("document.activeElement.dataset.col") == "FR-001"
    assert set(_cards(page)) == {"FR-003", "FR-004", "FR-005", "FR-008", "FR-010"}, _cards(page)
    # the unfolded column is in the address, also for another reader
    assert _query(page) == "cols=FR-001.open", _query(page)
    page.reload()
    assert "FR-003" in _cards(page) and "FR-007" not in _cards(page), _cards(page)
    assert not page.get_by_role("button", name="How to read the map").is_visible()
    page.locator("[data-map=more]").tap()
    assert page.get_by_role("button", name="How to read the map").is_visible(), "help and sorting open with the filters"
    assert page.evaluate("document.documentElement.scrollWidth") <= 320
    assert not _small(page, 44), _small(page, 44)
    page.locator("#rm-panel").get_by_label("Priority").select_option("Won't")
    assert _cards(page) == ["FR-021"], "a filter unfolds the columns with a match"
    columns.first.tap()
    assert _cards(page) == [] and "shared.min" in _query(page), "and the reader can fold them"
    _close(page)


def test_a_phone_marks_a_heading_that_matches():
    page = _open("?goal=GOAL-002-shorter-queues", _phone)
    assert page.locator(".rm-col > button .rm-tag").all_inner_texts() == ["Match"]
    _close(page)
    page = _open("?q=receipt", _phone)       # the heading above is context
    assert page.locator(".rm-col > button").count() == 1 and page.locator(".rm-tag").count() == 0
    _close(page)


def test_a_collapsed_column_marks_a_heading_that_matches():
    page = _open("?goal=GOAL-002-shorter-queues&cols=FR-001.min")
    assert page.locator("th.min .rm-tag").all_inner_texts() == ["Match"]
    _close(page)
    page = _open("?q=receipt&cols=FR-001.min")
    assert page.locator("th.min").count() == 1 and page.locator(".rm-tag").count() == 0
    _close(page)


def test_a_collapsed_column_counts_what_is_left_without_the_implemented():
    # FR-032 is implemented and stays, because FR-033 below it is not
    query = "?implemented=hide&cols=FR-032.min"
    page = _open(query)
    assert page.locator("th.min small", has_text="2 matches").count() == 1, page.locator("th.min small").all_inner_texts()
    _close(page)
    page = _open(query, _phone)
    assert "2 matches" in page.locator(".rm-col > button", has_text="Return a book").inner_text()
    _close(page)


def test_an_address_keeps_its_columns_on_a_phone_and_back():
    query = "cols=FR-001.fan~FR-006.min~FR-030.open"
    page = _open("?" + query, _phone)
    states = [b.get_attribute("aria-expanded") for b in page.locator(".rm-col > button").all()]
    assert states == ["true", "false", "true", "false", "false"], states
    page.locator(".rm-col > button").nth(4).tap()
    query += "~shared.open"
    assert _query(page) == query, _query(page)
    _close(page)
    page = _open("?" + query)
    assert page.locator("th.sub").count() == 3 and page.locator("th.min", has_text="Run the library").count() == 1
    _close(page)


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    try:
        for fn in fns:
            try:
                fn()
            except Exception as exc:  # a Playwright timeout is no AssertionError
                failed += 1
                print(f"FAIL {fn.__name__}: {type(exc).__name__}: {str(exc)[:700]}")
    finally:
        _browser.close()
        _pw.stop()
        _server.shutdown()
        shutil.rmtree(REPO, ignore_errors=True)
    if failed:
        sys.exit(1)
    print(f"ok: {len(fns)} checks in headless Chromium")
