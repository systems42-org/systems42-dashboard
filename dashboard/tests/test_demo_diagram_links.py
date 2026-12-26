#!/usr/bin/env python3
"""A click on a diagram node stays inside its static demo (site/build.py).

The template escapes a Mermaid diagram's source, so the quotes around a click
target reach the page as entities."""
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
if not (_REPO / "site" / "build.py").is_file():
    print("skip: no site/build.py beside this dashboard")
    sys.exit(77)
sys.path.insert(0, str(_REPO / "site"))
import build  # noqa: E402

PAGE = """<pre class="mermaid">graph TD
  click GOAL002 &#34;/goals#GOAL-002&#34;
  click FR001 "/functional-requirements/FR-001-a"
</pre>"""

for demo in (build.MAIN_DEMO, build.Demo("/demo-x", "X"), build.WIKI_ONLY):
    html = build.transform_demo_html(PAGE, "X", demo, [demo])
    assert f"click GOAL002 &#34;{demo.prefix}/goals/#GOAL-002&#34;" in html, html
    assert f'click FR001 "{demo.prefix}/functional-requirements/FR-001-a/"' in html, html

print("ok")
