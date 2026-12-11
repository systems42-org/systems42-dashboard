"""PlantUML diagrams rendered on the server (#250, meta#102). No pytest.

Without PlantUML (no Java or no jar), a block stays as source with a note.
With it, a block becomes one image per theme, an error
shows its message and line, and a wiki page cannot read the container's
files, make the dashboard fetch from the network, run script in the page or
hold a render thread for long. check_diagrams.py reports errors with their
line in the page file.

The tests that render need Java and the PlantUML jar (PLANTUML_JAR). The
container image has both, so `make test` runs them. Outside a container,
without them, this script prints SKIP and exits 77. Inside one, a missing
PlantUML is a failure.

Run from the dashboard dir:
    PLANTUML_JAR=/path/to/plantuml.jar .venv/bin/python tests/test_plantuml.py
"""
import base64
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import check_diagrams  # noqa: E402
import plantuml  # noqa: E402
import render  # noqa: E402

ACTIVITY = "@startuml\n|Human|\nstart\n:Provide input;\n|AI|\nif (clean?) then (no)\n  :Transform;\nendif\nstop\n@enduml\n"
STATE = "@startuml\n[*] --> Open\nOpen --> Paid : pay\nPaid --> [*]\n@enduml\n"
SEQUENCE = "@startuml\nactor User\nUser -> API : order\nAPI --> User : 201\n@enduml\n"
CLASS = "@startuml\nclass Order {\n  id\n}\nclass Customer\nCustomer \"1\" -- \"*\" Order : places\n@enduml\n"


def _fragment(source: str) -> str:
    """A PlantUML block as render_markdown's sanitized Markdown writes it."""
    return render.sanitize_html(render.md.markdown(f"```plantuml\n{source}```\n", extensions=["extra"]))


def test_without_plantuml_the_source_stays_with_a_note():
    os.environ["DASH_PLANTUML"] = "off"
    try:
        out = render.render_plantuml(_fragment(SEQUENCE))
    finally:
        del os.environ["DASH_PLANTUML"]
    assert '<pre><code class="language-plantuml">' in out and "User -&gt; API" in out, out
    assert out.endswith(render.PLANTUML_NOTE), out
    assert "<img" not in out


def _svgs(out: str) -> dict[str, bytes]:
    found = {}
    for theme in ("light", "dark"):
        marker = f'<img class="plantuml-{theme}" alt="PlantUML diagram" src="data:image/svg+xml;base64,'
        assert marker in out, out[:300]
        data = out.split(marker, 1)[1].split('"', 1)[0]
        found[theme] = base64.b64decode(data)
    return found


def test_every_diagram_type_renders_in_both_themes():
    """Smetana lays out activity, state, sequence and class diagrams: no
    Graphviz in the image."""
    for name, source in (("activity", ACTIVITY), ("state", STATE), ("sequence", SEQUENCE), ("class", CLASS)):
        out = render.render_plantuml(_fragment(source))
        assert out.startswith('<div class="diagram-scroll plantuml-diagram">'), (name, out[:200])
        svgs = _svgs(out)
        assert svgs["light"].lstrip().startswith(b"<"), name
        assert svgs["light"] != svgs["dark"], name
        assert "language-plantuml" not in out and render.PLANTUML_NOTE not in out, name


def test_a_rendered_diagram_is_cached():
    plantuml.clear_cache()
    source = SEQUENCE.replace("order", "order " + str(time.time()))
    t = time.monotonic()
    plantuml.render(source)
    first = time.monotonic() - t
    t = time.monotonic()
    plantuml.render(source)
    cached = time.monotonic() - t
    print(f"    first render {first:.2f} s, cached {cached * 1000:.2f} ms")
    assert cached < 0.05 and cached < first, (first, cached)


def test_an_error_shows_its_message_and_line():
    out = render.render_plantuml(_fragment("@startuml\nA -> B\nfoo bar ((\n@enduml\n"))
    assert out.startswith('<div class="diagram-error" role="alert"><p><strong>PlantUML:</strong> '), out
    assert "line 3 of the diagram" in out, out
    assert '<pre><code class="language-plantuml">' in out, out


def test_a_page_cannot_read_files_or_the_network():
    out = render.render_plantuml(_fragment("@startuml\n!include /etc/passwd\nA -> B\n@enduml\n"))
    assert "diagram-error" in out and "root:" not in out, out
    out = render.render_plantuml(_fragment("@startuml\n!include https://example.com/x.puml\nA -> B\n@enduml\n"))
    assert "diagram-error" in out, out
    assert "line 2 of the diagram" in out, out


def test_markup_and_links_in_a_diagram_stay_inert():
    """The SVG is an image: its links and text never become page markup."""
    source = ("@startuml\nA -> B : </code></pre><script>alert(1)</script>\n"
              "B -> C : [[javascript:alert(2) click]]\n@enduml\n")
    out = render.render_plantuml(_fragment(source))
    assert "<script" not in out and "javascript:" not in out, out
    assert out.startswith('<div class="diagram-scroll plantuml-diagram">'), out[:200]


def test_too_large_and_too_slow_are_errors():
    big = "@startuml\n" + "A -> B : x\n" * 7000 + "@enduml\n"
    out = render.render_plantuml(_fragment(big))
    assert "larger than 64 KB" in out, out[:300]
    old = plantuml.TIMEOUT
    plantuml.TIMEOUT = 0.01
    try:
        plantuml.clear_cache()
        light, _ = plantuml.render(STATE.replace("Paid", "Paid" + str(time.time())))
    finally:
        plantuml.TIMEOUT = old
    assert light.svg is None and "longer than" in light.error, light


def test_check_diagrams_names_the_line_in_the_page():
    repo = Path(tempfile.mkdtemp())
    (repo / "sys42" / "spec" / "wiki" / "diagrams").mkdir(parents=True)
    (repo / "sys42" / "spec" / "wiki" / "diagrams" / "DIA-001-ok.md").write_text(
        "---\nid: DIA-001\ntype: diagram\n---\n\n# Ok\n\n```plantuml\n" + STATE + "```\n\n```mermaid\ngraph TD\n A-->B\n```\n",
        encoding="utf-8")
    (repo / "sys42" / "spec" / "wiki" / "diagrams" / "DIA-002-broken.md").write_text(
        "---\nid: DIA-002\ntype: diagram\n---\n\n# Broken\n\nText.\n\n```plantuml\n@startuml\nA -> B\nfoo bar ((\n@enduml\n```\n",
        encoding="utf-8")
    # a page of another type is no diagram: its PlantUML block is not checked
    (repo / "sys42" / "spec" / "wiki" / "decisions").mkdir()
    (repo / "sys42" / "spec" / "wiki" / "decisions" / "DR-001-sketch.md").write_text(
        "---\nid: DR-001\ntype: decision-record\n---\n\n```plantuml\n@startuml\nfoo bar ((\n@enduml\n```\n",
        encoding="utf-8")
    errors, n, mermaid = check_diagrams.check(repo)
    assert (n, mermaid) == (2, 1), (n, mermaid)
    # the fence is line 10 of DIA-002, the broken line the third of the block
    assert errors == ["sys42/spec/wiki/diagrams/DIA-002-broken.md:13: PlantUML: Syntax Error? (Assumed diagram type: sequence)"], errors
    assert check_diagrams.main([str(repo)]) == 1
    (repo / "sys42" / "spec" / "wiki" / "diagrams" / "DIA-002-broken.md").unlink()
    assert check_diagrams.main([str(repo)]) == 0


if __name__ == "__main__":
    test_without_plantuml_the_source_stays_with_a_note()
    if not plantuml.enabled():
        if Path("/.dockerenv").exists():
            sys.exit(f"FAIL: PlantUML does not run in the container (java: {plantuml.java()}, jar: {plantuml.jar()})")
        print(f"SKIP: PlantUML does not run here (java: {plantuml.java()}, jar: {plantuml.jar()}). "
              "Set PLANTUML_JAR, or run make test.")
        sys.exit(77)
    test_every_diagram_type_renders_in_both_themes()
    test_a_rendered_diagram_is_cached()
    test_an_error_shows_its_message_and_line()
    test_a_page_cannot_read_files_or_the_network()
    test_markup_and_links_in_a_diagram_stay_inert()
    test_too_large_and_too_slow_are_errors()
    test_check_diagrams_names_the_line_in_the_page()
    print("OK: plantuml")
