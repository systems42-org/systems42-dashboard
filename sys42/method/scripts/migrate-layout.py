#!/usr/bin/env python3
"""Move a Systems42 project from the old root layout into one `sys42/` folder (DR-049).

    python3 <method>/scripts/migrate-layout.py [--dry-run] [--method-source]
                                               [--github-repo ORG/NAME ...] <project-dir>

Old layout: `_system/`, `wiki/`, `raw/`, `custom/`, `docs/`, `AGENTS.md`,
`dashboard.sh` and `.obsidian/` in the repository root. New layout:

    sys42/
    ├── dashboard.sh
    ├── sys42.yaml          was _system/wiki.yaml; _system/dashboard.yaml is dropped
    ├── method/             AGENTS.md, ABOUT-SYSTEMS42.md, writing style, anchors,
    │                       metamodel, templates, scripts, docs
    ├── spec/
    │   ├── index.md        was _system/index.md
    │   ├── raw/            captured sources in raw/captured/, was raw/ingested/
    │   └── wiki/
    ├── custom/             the project's own conventions, stereotypes, templates
    └── .obsidian/

The root `AGENTS.md` keeps only a managed block that points to
`sys42/method/AGENTS.md`. Skills stay in `.agents/skills/` and `.claude/skills/`.

The script moves files with `git mv` and rewrites only files the project owns:
the index links, the source records (`captured-pages`, `status: captured`,
`origin: raw/captured/...`), `sys42.yaml` and GitHub file links to the moved
paths. It never edits a raw source, whose checksum its source record holds.
Method files are replaced by the next method sync.

--method-source is for the method's own repository (meta): its changelog and
brand are the method's, and its maintainer files go to `maintainer/`.

It runs in two phases, so that Git keeps every file's history: the first run
only moves files; commit them. The second run, with the same options, rewrites
paths and fields; commit that too. A further run changes nothing.

The script stops before changing anything when the working tree is not clean,
the project's metamodel is older than 0.7, or `_system/` holds something it
does not know: move that first.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

# Old path -> new path, for every project. Applied in order, only when the
# old path exists. raw/ingested must come before raw.
MOVES = [
    ("_system/anchors", "sys42/method/anchors"),
    ("_system/metamodel", "sys42/method/metamodel"),
    ("_system/templates", "sys42/method/templates"),
    ("_system/scripts", "sys42/method/scripts"),
    ("_system/writing-style.md", "sys42/method/writing-style.md"),
    ("_system/README.md", "sys42/method/README.md"),
    ("_system/index.md", "sys42/spec/index.md"),
    ("_system/wiki.yaml", "sys42/sys42.yaml"),
    ("ABOUT-SYSTEMS42.md", "sys42/method/ABOUT-SYSTEMS42.md"),
    ("docs/FIRST-STEPS.md", "sys42/method/docs/FIRST-STEPS.md"),
    ("docs/GETTING-STARTED.md", "sys42/method/docs/GETTING-STARTED.md"),
    ("docs/methods", "sys42/method/docs/methods"),
    ("docs/patterns", "sys42/method/docs/patterns"),
    ("docs/sections", "sys42/method/docs/sections"),
    ("wiki", "sys42/spec/wiki"),
    ("raw/ingested", "sys42/spec/raw/captured"),
    ("raw", "sys42/spec/raw"),  # moved entry by entry, see move_all
    ("custom", "sys42/custom"),
    ("dashboard.sh", "sys42/dashboard.sh"),
    (".obsidian", "sys42/.obsidian"),
]

# Only in the method's own repository (--method-source). The brand there is
# the systems42 brand, which the method ships; elsewhere it is the project's.
METHOD_SOURCE_MOVES = [
    ("CHANGELOG.md", "sys42/method/CHANGELOG.md"),
    ("brand", "sys42/method/brand"),
    # Preserve the notes when migrating a checkout that predates their removal.
    ("docs/superpowers", "maintainer/superpowers"),
    ("_system/scripts/tests", "maintainer/tests"),
    ("_system/scripts/test-new-project.sh", "maintainer/test-new-project.sh"),
]

# Dropped: dashboard.yaml (no dashboard reads it), the empty examples folder,
# and leftovers of older methods: the workflows that became skills and the
# operations log, which the schema no longer keeps. Git history holds them.
DROPPED = ["_system/dashboard.yaml", "raw/examples/.gitkeep", "_system/workflows", "_system/log.md"]

# What _system/ may hold. Anything else stops the run.
KNOWN_SYSTEM = {"anchors", "metamodel", "templates", "scripts", "writing-style.md",
                "README.md", "index.md", "wiki.yaml", "dashboard.yaml", "workflows", "log.md"}

SCHEMA_HEADINGS = ("# Specification Wiki — Agent Schema", "# Requirements Wiki — Agent Schema")
BLOCK_BEGIN = "<!-- sys42:begin (managed by Systems42; do not edit inside) -->"
BLOCK_END = "<!-- sys42:end -->"
# The block this script writes: a project it moves lands at metamodel 0.8, whose
# inbox is still sys42/spec/raw/. A sync writes the block of its source
# repository's AGENTS.md instead (new-project.sh, ensure_agents_block).
BLOCK = f"""{BLOCK_BEGIN}
This repository holds a Systems42 specification wiki in `sys42/`. Before you
work on it, read `sys42/method/AGENTS.md`, the schema, and follow it. The
`sys42-` skills in `.agents/skills/` run its loops.
Never write a file into `sys42/spec/raw/` before the human has approved its
text (Recover reports are exempt).
{BLOCK_END}
"""

# The last commit of the method in meta before the sys42/ layout: its
# new-project.sh and migrations bring an older project to metamodel 0.7.
LAST_ROOT_LAYOUT = "systems42-org/systems42 at commit 38a597f"

TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".py", ".sh", ".json", ".txt", ".html", ".toml"}


def git(root: Path, *args: str, check: bool = True) -> str:
    out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if check and out.returncode != 0:
        sys.exit(f"migrate-layout: git {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout


def origin_repo(root: Path) -> str | None:
    url = git(root, "remote", "get-url", "origin", check=False).strip()
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    return m.group(1) if m else None


class Run:
    def __init__(self, root: Path, dry: bool):
        self.root, self.dry, self.changes = root, dry, []

    def note(self, msg: str) -> None:
        self.changes.append(msg)
        print(("would " if self.dry else "") + msg)

    def move(self, old: str, new: str) -> None:
        src, dst = self.root / old, self.root / new
        if not src.exists() or dst.exists():
            return
        self.note(f"move {old} -> {new}")
        if not self.dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            git(self.root, "mv", old, new)

    def remove(self, rel: str) -> None:
        if (self.root / rel).exists():
            self.note(f"remove {rel}")
            if not self.dry:
                git(self.root, "rm", "-r", "-q", rel)

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old == text:
            return
        self.note(f"{'rewrite' if old is not None else 'create'} {rel}")
        if not self.dry:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            git(self.root, "add", rel)


def preflight(root: Path) -> bool:
    """True when the project still has the old layout, False when migrated."""
    if not (root / ".git").exists():
        sys.exit(f"migrate-layout: {root} is not the root of a Git repository")
    if git(root, "status", "--porcelain").strip():
        sys.exit("migrate-layout: the working tree is not clean; commit or stash first")
    if (root / "sys42" / "sys42.yaml").exists() and not (root / "_system").exists():
        return False
    if not (root / "_system" / "wiki.yaml").exists():
        sys.exit("migrate-layout: no _system/wiki.yaml and no sys42/sys42.yaml: not a Systems42 project")
    version = root / "_system" / "metamodel" / "metamodel-version.md"
    m = re.search(r'^version:\s*"?([0-9.]+)', version.read_text(encoding="utf-8"), re.M) if version.exists() else None
    if not m or tuple(int(x) for x in m.group(1).split(".")) < (0, 7):
        sys.exit(f"migrate-layout: the project's metamodel is {m.group(1) if m else 'unknown'}, the move needs 0.7. "
                 "Bring it to 0.7 first with new-project.sh sync and its migrations from the last "
                 f"method before the sys42/ layout ({LAST_ROOT_LAYOUT}), then run this script.")
    unknown = sorted(p.name for p in (root / "_system").iterdir()
                     if p.name not in KNOWN_SYSTEM and p.name != "__pycache__")
    if unknown:
        sys.exit("migrate-layout: _system/ holds files this script does not know; "
                 "move or delete them first: " + ", ".join(unknown))
    return True


def move_all(run: Run, method_source: bool) -> None:
    for rel in DROPPED:
        run.remove(rel)
    # Method-source moves first: they take files out of folders that move as a whole.
    for old, new in (METHOD_SOURCE_MOVES if method_source else []) + MOVES:
        if old == "raw":
            # raw/ingested already sits in sys42/spec/raw/, so move the rest entry by entry.
            for child in sorted((run.root / "raw").iterdir()) if (run.root / "raw").is_dir() else []:
                if child.name not in JUNK:
                    run.move(f"raw/{child.name}", f"sys42/spec/raw/{child.name}")
        else:
            run.move(old, new)


JUNK = {"__pycache__", ".DS_Store", ".pytest_cache"}


OBSIDIAN_STATE = ("workspace.json", "workspace-mobile.json")


def ignore_obsidian_state(run: Run) -> None:
    """Obsidian's window state moved with .obsidian/; ignore it at the new
    place, or the next `git add -A` commits it."""
    rel = ".gitignore"
    path = run.root / rel
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    lines = [l for l in text.splitlines()
             if l.strip().lstrip("/") not in {f".obsidian/{f}" for f in OBSIDIAN_STATE}]
    lines += [f"sys42/.obsidian/{f}" for f in OBSIDIAN_STATE if f"sys42/.obsidian/{f}" not in lines]
    new = "\n".join(lines) + "\n"
    moved = (run.root / ("." if run.dry else "sys42") / ".obsidian").is_dir()
    if moved and new != text:
        run.write(rel, new)


def remove_leftovers(root: Path) -> None:
    """Delete old folders that git mv left holding only ignored files."""
    import shutil
    for name in ("_system", "wiki", "raw", "custom", "docs", "brand"):
        folder = root / name
        if not folder.is_dir():
            continue
        rest = [p for p in folder.rglob("*") if p.is_file()
                and not any(part in JUNK for part in p.relative_to(folder).parts)]
        if not rest:
            shutil.rmtree(folder)


def path_map(method_source: bool) -> list[tuple[str, str]]:
    """Moved paths, longest first, for rewriting links."""
    pairs = (METHOD_SOURCE_MOVES if method_source else []) + MOVES
    pairs += [("_system", "sys42/method")]
    return sorted(pairs, key=lambda p: len(p[0]), reverse=True)


SHIPPED_BRANDS = {"systems42"}
# The first dashboard release whose launcher and app read the sys42/ layout.
FIRST_SYS42_DASHBOARD = (0, 26, 0)


def _release(version: str) -> tuple[int, ...] | None:
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version)
    return tuple(int(p) for p in m.groups()) if m else None


# Paths of the old layout that a page, README or Makefile may still name in
# running text. The script rewrites only links, index, config and source
# fields; these need judgement (the path may be gone, or named as history).
PINNED_LINK = re.compile(r"/(?:blob|tree)/[0-9a-f]{7,40}/\S*")  # history: keeps its path
OLD_PATH = re.compile(r"_system/|raw/ingested/|ingested-pages|(?<![\w/.])\./dashboard\.sh")


def old_path_mentions(root: Path) -> list[str]:
    """Tracked text files outside the method and the raw sources that still
    name a path of the old layout, with their line numbers. Changelogs are
    history and stay out."""
    found = []
    for rel in git(root, "ls-files").splitlines():
        if rel == "sys42/dashboard.sh" or rel.startswith(("sys42/method/", "sys42/spec/raw/", "sys42/.obsidian/", ".agents/", ".claude/")):
            continue
        path = root / rel
        if Path(rel).name == "CHANGELOG.md" or path.is_symlink() or not path.is_file():
            continue
        if path.suffix not in TEXT_SUFFIXES and path.name != "Makefile":
            continue
        lines = [str(n) for n, line in enumerate(
            path.read_text(encoding="utf-8", errors="surrogateescape").splitlines(), 1)
            if OLD_PATH.search(PINNED_LINK.sub("", line))]
        if lines:
            found.append(f"{rel} (line {', '.join(lines[:5])}{', …' if len(lines) > 5 else ''})")
    return found


def hand_moves(root: Path) -> list[str]:
    """What the script leaves to the human or their agent: paths in sys42.yaml
    are relative to sys42/, and the dashboard reads nothing outside it, so a
    brand folder or About page elsewhere in the repository has to move into
    sys42/custom/. Moving it needs judgement (names, linked files), so the
    script only says what to do. The same goes for the dashboard release the
    project names: one from before the sys42/ layout cannot start the moved
    project, and choosing a release is the project's decision. Paths of the
    old layout in running text are listed too: whether one is to change,
    to go or to stay as history needs reading it."""
    cfg = root / "sys42" / "sys42.yaml"
    if not cfg.exists():
        return []
    text = cfg.read_text(encoding="utf-8")
    todo = []
    m = re.search(r"^brand:[ \t]*([^\s#]+)", text, re.M)
    brand = m.group(1).strip("\"'").rstrip("/") if m else ""
    if brand and brand not in SHIPPED_BRANDS and not (root / "sys42" / brand).is_dir():
        name = Path(brand).name
        todo.append(f"brand: names {brand}/. Move that folder into sys42/custom/ "
                    f"(git mv {brand} sys42/custom/{name}) and set brand: custom/{name}/ "
                    "in sys42/sys42.yaml.")
    m = re.search(r"^about:[ \t]*([^\s#]+)", text, re.M)
    about = m.group(1).strip("\"'") if m else ""
    m = re.search(r"^dashboard_version:[ \t]*([^\s#]+)", text, re.M)
    version = m.group(1).strip("\"'") if m else ""
    release = _release(version)
    if version != "local" and (release is None or release < FIRST_SYS42_DASHBOARD):
        first = ".".join(map(str, FIRST_SYS42_DASHBOARD))
        named = (f"names dashboard release {version}, which reads only the old layout."
                 if release else "names no dashboard release that reads sys42/.")
        todo.append(f"sys42/sys42.yaml {named} "
                    f'Set dashboard_version: "{first}" (or a newer release) there before the next '
                    "sync, so that the sync installs a launcher that reads sys42/.")
    if about and not (root / "sys42" / about).is_file():
        todo.append(f"about: names {about}. Move that page, with the images and pages it "
                    "links to, into a folder in sys42/custom/ (e.g. sys42/custom/about/) and "
                    "set about: to its path relative to sys42/, e.g. custom/about/README.md.")
    mentions = old_path_mentions(root)
    if mentions:
        listed = "; ".join(mentions[:20]) + (f"; and {len(mentions) - 20} more" if len(mentions) > 20 else "")
        todo.append("These files still name paths of the old layout (_system/, raw/ingested/, "
                    "./dashboard.sh). Change each to its new place or drop it where the thing "
                    f"is gone; leave a mention that tells history: {listed}.")
    return todo


def rewrite_config(run: Run) -> None:
    rel = "sys42/sys42.yaml"
    path = run.root / rel
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    new = text.replace("_system/templates/", "method/templates/")
    new = new.replace("`./dashboard.sh", "`./sys42/dashboard.sh")
    run.write(rel, new)


def rewrite_index(run: Run) -> None:
    rel = "sys42/spec/index.md"
    path = run.root / rel
    if path.exists():
        text = path.read_text(encoding="utf-8")
        new = text.replace("](../raw/ingested/", "](raw/captured/")
        new = new.replace("](../wiki/", "](wiki/").replace("](../raw/", "](raw/")
        new = new.replace("`raw/ingested/", "`raw/captured/")
        run.write(rel, new)


def rewrite_sources(run: Run) -> None:
    folder = run.root / "sys42" / "spec" / "raw" / "sources"
    if not folder.is_dir():
        return
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        m = re.match(r"\A---\n.*?\n---\n", text, re.S)
        if not m:
            continue
        front = m.group(0)
        new_front = re.sub(r"^ingested-pages:", "captured-pages:", front, flags=re.M)
        new_front = re.sub(r"^status:\s*ingested\s*$", "status: captured", new_front, flags=re.M)
        new_front = re.sub(r"^(origin:\s*[\"']?)raw/ingested/", r"\1raw/captured/", new_front, flags=re.M)
        run.write(str(path.relative_to(run.root)), new_front + text[len(front):])


def rewrite_github_links(run: Run, repos: list[str], method_source: bool) -> None:
    """Point blob/tree links into the given repositories at the moved paths."""
    if not repos:
        return
    pairs = path_map(method_source)
    names = "|".join(re.escape(r) for r in repos)
    # A link pinned to a commit keeps its path: in that commit the file was there.
    link = re.compile(rf"(https://github\.com/(?:{names})/(?:blob|tree)/(?![0-9a-f]{{7,40}}/)[^/\s)]+/)([^\s)\"'>#]+)")

    def fix(m: re.Match) -> str:
        path = m.group(2)
        for old, new in pairs:
            if path == old or path.startswith(old + "/"):
                return m.group(1) + new + path[len(old):]
        return m.group(0)

    captured = "sys42/spec/raw/"
    for rel in git(run.root, "ls-files").splitlines():
        if rel.startswith(captured) and not rel.startswith(captured + "sources/"):
            continue  # raw sources are never edited
        path = run.root / rel
        if path.suffix not in TEXT_SUFFIXES or path.is_symlink() or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="surrogateescape")
        new = link.sub(fix, text)
        if new != text:
            run.write(rel, new)


BLOCK_RE = re.escape(BLOCK_BEGIN) + r".*?" + re.escape(BLOCK_END) + r"\n?"


def agents_block(text: str) -> str | None:
    """The Systems42 block of an AGENTS.md, ending in a newline. None when it
    has none, or when its markers are not one begin before one end (as
    install.py's managed_block rules). The begin line must be BLOCK_BEGIN
    exactly, the marker with_agents_block replaces, or a later sync would add
    a second block."""
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.startswith("<!-- sys42:begin")]
    if any(lines[i].rstrip("\r\n") != BLOCK_BEGIN for i in starts):
        return None
    ends = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == BLOCK_END]
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        return None
    return "".join(lines[starts[0]:ends[0] + 1]).replace("\r\n", "\n").rstrip("\n") + "\n"


def with_agents_block(text: str, block: str = BLOCK) -> str:
    """The root AGENTS.md with the Systems42 block added or brought up to date.
    Also used by new-project.sh, with the block of its source repository;
    everything outside the block stays as it is."""
    if BLOCK_BEGIN in text:
        return re.sub(BLOCK_RE, lambda _: block, text, count=1, flags=re.S)
    if text.strip():
        return text.rstrip("\n") + "\n\n" + block
    return "# Agent instructions\n\n" + block


def write_agents_block(run: Run) -> None:
    path = run.root / "AGENTS.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if text.lstrip().startswith(SCHEMA_HEADINGS):
        sys.exit("migrate-layout: the root AGENTS.md is still the schema; it should have moved")
    run.write("AGENTS.md", with_agents_block(text))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("project", type=Path)
    ap.add_argument("--dry-run", action="store_true", help="say what would change, change nothing")
    ap.add_argument("--method-source", action="store_true", help="the method's own repository (meta)")
    ap.add_argument("--github-repo", action="append", default=[], metavar="ORG/NAME",
                    help="also rewrite file links into this repository (repeatable); "
                         "the project's own origin is always included")
    args = ap.parse_args()
    root = args.project.resolve()
    old_layout = preflight(root)
    run = Run(root, args.dry_run)
    repos = sorted(set(args.github_repo) | ({origin_repo(root)} - {None}))

    if old_layout:
        # Phase 1: moves only, so Git sees every file as renamed, not rewritten.
        agents = root / "AGENTS.md"
        if agents.exists() and agents.read_text(encoding="utf-8").lstrip().startswith(SCHEMA_HEADINGS):
            run.move("AGENTS.md", "sys42/method/AGENTS.md")
        move_all(run, args.method_source)
        ignore_obsidian_state(run)
        if not run.dry:
            remove_leftovers(root)
            print("\nmigrate-layout: files moved. Commit them, then run this script "
                  "again with the same options to rewrite paths and fields.")
        return
    # Phase 2: rewrites. Each one leaves a file it already rewrote unchanged.
    rewrite_config(run)
    rewrite_index(run)
    rewrite_sources(run)
    rewrite_github_links(run, repos, args.method_source)
    write_agents_block(run)

    if not run.changes:
        print("migrate-layout: already migrated, nothing to do")
    elif run.dry:
        print("\nmigrate-layout: dry run of the rewrites; nothing changed")
    else:
        print("\nmigrate-layout: done. Next: sync the method into sys42/method/, change "
              "anything of your own that calls ./dashboard.sh to ./sys42/dashboard.sh, and "
              "pin a dashboard release that reads sys42/.")
    todo = hand_moves(root)
    if todo:
        print("\nmigrate-layout: left for you (or your agent) to do by hand, then commit:")
        for item in todo:
            print(f"  - {item}")


if __name__ == "__main__":
    main()
