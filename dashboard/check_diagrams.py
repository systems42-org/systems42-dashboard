"""Check that every PlantUML diagram of a wiki renders (#250, meta#102).

    python check_diagrams.py [REPO]
    ./sys42/dashboard.sh check-diagrams                 in a wiki, with Docker
    systems42-dashboard check-diagrams [WIKI]     with uv, where Java runs

An agent runs this before it commits a changed diagram. It renders each
fenced ```plantuml block of every page under REPO/sys42/spec/wiki/ with the dashboard's
own PlantUML (plantuml.py), so the check passes exactly when the dashboard
can draw the diagram. Each error prints as `path:line: message`, with the
line in the page file.

Mermaid blocks are counted, not checked: Mermaid runs in the browser, and the
dashboard shows a Mermaid error on the page.

Exit status: 0 every PlantUML diagram renders, 1 at least one does not,
2 PlantUML does not run here (no Java or no jar) or REPO is no wiki.
"""
from __future__ import annotations

import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import plantuml

_FENCE_RE = re.compile(r"^(`{3,}|~{3,})\s*([\w+-]*)\s*$")


@dataclass(frozen=True)
class Block:
    path: Path
    line: int          # the line of the opening fence, 1-based
    language: str
    source: str


def blocks(text: str, path: Path) -> list[Block]:
    """The fenced code blocks of a page, with the line of each opening fence."""
    out: list[Block] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = _FENCE_RE.match(lines[i].strip())
        if not m:
            i += 1
            continue
        fence, language, start = m.group(1), m.group(2).lower(), i
        i += 1
        body: list[str] = []
        while i < len(lines) and not (lines[i].strip().startswith(fence[0] * len(fence))
                                      and not lines[i].strip().strip(fence[0])):
            body.append(lines[i])
            i += 1
        out.append(Block(path, start + 1, language, "\n".join(body) + "\n"))
        i += 1
    return out


_DIAGRAM_TYPE_RE = re.compile(r"\A---\s*\n(?:.*\n)*?type:\s*diagram\s*\n(?:.*\n)*?---\s*\n")


def is_diagram(text: str) -> bool:
    """A page whose frontmatter says `type: diagram`: the only pages the
    dashboard draws a PlantUML block on (#250)."""
    return bool(_DIAGRAM_TYPE_RE.match(text))


def wiki_pages(repo: Path) -> list[Path]:
    """Every page under REPO/sys42/spec/wiki/ that lies inside it: a symlink
    that leads out of the wiki is left out."""
    folder = repo / "sys42" / "spec" / "wiki"
    wiki = folder.resolve()
    return sorted(p for p in folder.rglob("*.md")
                  if p.is_file() and p.resolve().is_relative_to(wiki))


def check(repo: Path) -> tuple[list[str], int, int]:
    """The error lines, the number of PlantUML blocks checked and the number
    of Mermaid blocks seen."""
    found: list[Block] = []
    for page in wiki_pages(repo):
        try:
            text = page.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            found.append(Block(page, 1, "unreadable", str(e)))
            continue
        if is_diagram(text):
            found.extend(blocks(text, page))
    puml = [b for b in found if b.language == "plantuml"]
    mermaid = sum(1 for b in found if b.language == "mermaid")
    errors = [f"{b.path.relative_to(repo)}:{b.line}: cannot read the page: {b.source}"
              for b in found if b.language == "unreadable"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda b: plantuml.check(b.source), puml))
    for b, r in zip(puml, results):
        if r.svg is None:
            line = b.line + (r.line or 1)
            errors.append(f"{b.path.relative_to(repo)}:{line}: PlantUML: {r.error}")
    return errors, len(puml), mermaid


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    repo = Path(args[0] if args else os.environ.get("REPO_DIR") or ".").resolve()
    if not (repo / "sys42" / "spec" / "wiki").is_dir():
        print(f"✗ {repo} has no sys42/spec/wiki/ folder.", file=sys.stderr)
        return 2
    if not plantuml.enabled():
        print("✗ PlantUML does not run here: it needs Java and the PlantUML jar "
              f"({plantuml.jar()}). Run ./sys42/dashboard.sh check-diagrams, which uses the container.",
              file=sys.stderr)
        return 2
    errors, n, mermaid = check(repo)
    for e in errors:
        print(e)
    note = f" {mermaid} Mermaid diagram(s) not checked here: open their pages." if mermaid else ""
    if errors:
        print(f"✗ {len(errors)} of {n} PlantUML diagram(s) do not render.{note}", file=sys.stderr)
        return 1
    print(f"✓ {n} PlantUML diagram(s) render.{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
