"""/method explains the five loops on one screen (FR-011). No pytest.

Capture, inspect, resolve, implement and recover each get a headed part that
names the loop's command, and one part says how they feed each other. Every
page's footer links /method.

Run from the dashboard dir:
    .venv/bin/python tests/test_method.py
"""
import os
import re
import sys
import tempfile
from pathlib import Path

_tmp = Path(tempfile.mkdtemp())
_wiki = _tmp / "wiki"
for _f in ("issues", "goals", "domain-terms"):
    (_wiki / _f).mkdir(parents=True)
os.environ["WIKI_DIR"] = str(_wiki)
os.environ["WIKI_CONFIG"] = str(_tmp / "wiki.yaml")
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # import app.py

import app  # noqa: E402
import wiki  # noqa: E402


LOOPS = ("Capture", "Inspect", "Resolve", "Implement", "Recover")


def _method():
    wiki._PARSE_CACHE.clear()
    r = app.app.test_client().get("/method")
    assert r.status_code == 200, r.status_code
    body = r.get_data(as_text=True)
    return body[body.index('<article class="help-prose method-loops">'):body.index("</article>")]


def test_five_loops_on_one_screen():
    text = _method()
    assert "<h1>Five loops</h1>" in text, text
    heads = [re.sub(r"<[^>]+>", "", h) for h in re.findall(r"<h2>(.*?)</h2>", text)]
    assert heads == [f"{loop} /sys42-{loop.lower()}" for loop in LOOPS] + ["How they feed each other"], heads
    plain = " ".join(re.sub(r"<[^>]+>", " ", text).split())
    feed = plain[plain.index("How they feed each other"):]
    for loop in LOOPS:
        assert loop in feed, f"{loop} missing from: {feed}"
    assert "three" not in plain.lower() and "clarif" not in plain.lower(), plain
    words = len(plain.split())
    assert words <= 250, f"{words} words do not fit one screen"


def test_every_named_command_is_a_shipped_skill():
    skills = Path(__file__).resolve().parents[2] / ".agents" / "skills"
    for name in re.findall(r"<code>/(sys42-[a-z]+)</code>", _method()):
        assert (skills / name / "SKILL.md").is_file(), name


def test_every_footer_links_method_next_to_metamodel_and_help():
    c = app.app.test_client()
    for route in ("/", "/req42", "/commons", "/issues", "/help", "/metamodel", "/method"):
        body = c.get(route).get_data(as_text=True)
        foot = body[body.index('<footer class="foot">'):body.index("</footer>")]
        assert '<a href="/method">Method</a> · <a href="/metamodel">Metamodel</a> · <a href="/help">Help</a>' \
            in foot, route


if __name__ == "__main__":
    test_five_loops_on_one_screen()
    test_every_named_command_is_a_shipped_skill()
    test_every_footer_links_method_next_to_metamodel_and_help()
    print("OK: /method explains the five loops and every footer links it")
