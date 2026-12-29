#!/usr/bin/env bash
#
# Create a fresh Systems42 specification wiki from this one, or refresh the
# method of an existing one — without ever copying project content
# (DR-031, resolving ISS-006). Projects use the sys42/ layout (DR-049).
#
#   sys42/method/scripts/new-project.sh new     <target-dir> --name "<System>" [--tagline "<one line>"] [--language <code>] [--no-git]
#   sys42/method/scripts/new-project.sh sync    <target-dir> [--force]
#   sys42/method/scripts/new-project.sh harvest <target-dir> [--out <patch-file>]
#
# `new`  copies the method (sys42/method/), the skills and the vault settings
#        into an empty <target-dir>, starts the project files (sys42/spec/,
#        sys42/sys42.yaml, sys42/custom/), a README.md from the starter
#        template, CHANGELOG.md, .gitignore and a root AGENTS.md
#        with the Systems42 block, installs the launcher sys42/dashboard.sh of
#        the dashboard release it pins, and makes an initial git commit.
#        `--language` sets the project language in sys42.yaml (ISO 639-1,
#        default en): pages are captured in it (meta#65).
# `sync` re-copies the method into an existing project so that method fixes
#        made here flow forward. It mirrors sys42/method/, keeps skills the
#        project added, and never touches sys42/spec/, sys42/sys42.yaml, the
#        project's own files in sys42/custom/, README.md, CHANGELOG.md or the
#        root AGENTS.md outside its Systems42 block (decision records are
#        wiki content, so they never travel either way).
#        It refuses Starter Kit projects, which use an install manifest.
#        It stops when sys42.yaml names no `language:`, and at a project in
#        the old root layout: move that with migrate-layout.py first.
#        It replaces sys42/dashboard.sh with the launcher of the dashboard
#        release the project pins (meta#132), and ends with a hint when that
#        release is not the one this repository names.
#        It overwrites (and in sys42/method/ deletes) the project's copies of
#        the method, so it refuses when a file it would change has
#        uncommitted changes or is ignored by git (inside a submodule too), or
#        when it would change any file in a project that is not a git
#        repository — that work could not be got back. If one of these checks
#        cannot be completed, it stops rather than guess.
#        Commit it (or `harvest` it first), or pass --force to overwrite anyway.
# `harvest` is the way BACK: it diffs the method of a project against this
#        repository and writes a patch you review and `git apply` here, then
#        lists the project's new wiki folders (new content types need their
#        folder here) and its own decision records (a method decision among
#        them gets re-recorded here as a DR under the next free number).
#        It writes nothing but the patch.
#
# Run it from the project you want to copy FROM: every Systems42 instance
# carries this script, so a customised wiki can spawn another in its image.
#
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_ROOT="$(cd "$HERE/../../.." && pwd)"   # the repository that holds sys42/

# --- the product allow-list ---------------------------------------------------
# Single files, copied as-is. sys42/custom/stereotypes/ and custom/templates/
# belong to the project (its own stereotypes, FR-023, DR-044): only the READMEs
# there are product, so the folders are neither mirrored, merged nor harvested.
PRODUCT_FILES=(CLAUDE.md sys42/custom/stereotypes/README.md sys42/custom/templates/README.md)
# README.md and CHANGELOG.md belong to the project from its first commit on
# (meta#141): `new` copies the starter README and writes a fresh
# changelog; `sync` and `harvest` never touch either. .gitignore belongs to
# the project too (meta#132): `new` copies it as a start, `sync` adds one only
# when it is missing. Systems42 ships no Makefile (DR-049).
PROJECT_STARTER_FILES=(.gitignore)
# The launcher sys42/dashboard.sh is developed in systems42-dashboard. `new`
# and `sync` take it from the dashboard release the project pins, never from a
# copy here (meta#132). DASH_LAUNCHER_URL overrides the address, with %s for
# the version (the tests use file://).
LAUNCHER_URL="${DASH_LAUNCHER_URL:-https://raw.githubusercontent.com/systems42-org/systems42-dashboard/v%s/sys42/dashboard.sh}"
CONFIG=sys42/sys42.yaml
MANIFEST=sys42/method/install-manifest.json
LAUNCHER=sys42/dashboard.sh
SPEC=sys42/spec
# Directories owned entirely by the product: mirrored, stale files removed on sync.
PRODUCT_DIRS_MIRROR=(sys42/method)
# Directories the product ships but a project may add to: merged, nothing removed.
# sys42/.obsidian carries the vault settings the guide relies on (excluded
# files); workspace.json is gitignored and never travels. Skills live
# in .agents/skills; .claude/skills holds generated copies for Claude Code.
PRODUCT_DIRS_MERGE=(.agents/skills .claude/skills sys42/.obsidian)
# Skills the product shipped under names it no longer uses: sync removes them
# from .agents/skills and .claude/skills, since today's sys42-* skills replace
# them and an agent would otherwise find two skills for the same loop.
RETIRED_SKILLS=(1-new-project 2-capture 3-inspect 4-resolve 5-implement 6-recover
                7-operate 7-requirements-wiki capture grill-me grill-requirements
                grill-with-docs grilling implement inspect new-project operate
                recover requirements-wiki resolve)
# Decision records are wiki content (DR-034): a new project inherits none and
# starts at DR-001; the product states its rules in place.
DR_DIR=sys42/spec/wiki/decisions
# Never copied or deleted: a project's install baseline and local files such
# as .git markers for submodules the project keeps inside the method.
RSYNC_EXCLUDES=(--exclude '.git' --exclude '.venv/' --exclude '__pycache__/'
                --exclude '*.pyc' --exclude '.pytest_cache/' --exclude '.DS_Store'
                --exclude "/${MANIFEST##*/}"
                --exclude 'workspace.json' --exclude 'workspace-mobile.json')

usage() { sed -n '2,/^set -euo/p' "${BASH_SOURCE[0]}" | sed '$d' | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
die()   { echo "new-project.sh: $*" >&2; exit 1; }

copy_product() {  # copy_product <target> <mirror|merge-only>
  local target="$1" mode="$2" p
  for p in "${PRODUCT_FILES[@]}"; do
    mkdir -p "$target/$(dirname "$p")"
    rsync -a "$SRC_ROOT/$p" "$target/$p"
  done
  for p in "${PRODUCT_DIRS_MIRROR[@]}"; do
    [ -d "$SRC_ROOT/$p" ] || continue
    mkdir -p "$target/$p"
    if [ "$mode" = mirror ]; then
      rsync -a --delete "${RSYNC_EXCLUDES[@]}" "$SRC_ROOT/$p/" "$target/$p/"
    else
      rsync -a "${RSYNC_EXCLUDES[@]}" "$SRC_ROOT/$p/" "$target/$p/"
    fi
  done
  # A legacy source can still have links in .claude/skills. rsync cannot turn
  # a destination folder into a link, so remove that folder before copying.
  local s
  for s in "$SRC_ROOT"/.claude/skills/*; do
    [ -L "$s" ] || continue
    s="$target/.claude/skills/$(basename "$s")"
    if [ -d "$s" ] && [ ! -L "$s" ]; then rm -rf "$s"; fi
  done
  for p in "${PRODUCT_DIRS_MERGE[@]}"; do
    [ -d "$SRC_ROOT/$p" ] || continue
    mkdir -p "$target/$p"
    rsync -a "${RSYNC_EXCLUDES[@]}" "$SRC_ROOT/$p/" "$target/$p/"
  done
  # Generated adapters must match their source. Only mirror known product
  # adapters, leaving project-specific skills alone.
  for s in "$SRC_ROOT"/.claude/skills/*; do
    [ -d "$s" ] && [ ! -L "$s" ] || continue
    rsync -a --delete "${RSYNC_EXCLUDES[@]}" "$s/" "$target/.claude/skills/$(basename "$s")/"
  done
}

# The launcher of dashboard release <version> into <out>. Fails for an empty
# version, for `local`, without curl, or when the download fails.
fetch_launcher() {  # fetch_launcher <version> <out>
  local version="$1" out="$2"
  case "$version" in ""|local) return 1 ;; esac
  command -v curl >/dev/null 2>&1 || return 1
  # shellcheck disable=SC2059  # the address is the format
  curl -fsSL "$(printf "$LAUNCHER_URL" "$version")" -o "$out" 2>/dev/null || return 1
  head -n 1 "$out" | grep -q '^#!' || return 1
  chmod +x "$out"
}

pinned_version() {  # pinned_version <sys42.yaml>
  sed -n 's/^dashboard_version:[[:space:]]*"\{0,1\}\([^"#[:space:]]*\).*/\1/p' "$1" | head -n 1
}

old_scope_fields() {  # old_scope_fields <target>: the use cases that still carry scope-building-block:
  python3 - "$HERE" "$1" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import install
for name in sum(install.old_scope_fields(Path(sys.argv[2])), []):
    print("  " + name)
PY
}

old_links() {  # old_links <target>: why the links between requirements and building blocks need migrating
  python3 - "$HERE" "$1" "$SRC_ROOT" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import install
try:
    links = install.assignment_links(Path(sys.argv[2]), Path(sys.argv[3]))
except ValueError as exc:
    sys.exit(f"ERROR: {exc}")
for line in links["repair"] or ["building-blocks: or drivers: still hold them"] * links["pending"]:
    print("  " + line)
PY
}

language_problem() {  # language_problem <code> | language_problem --file <sys42.yaml>
  # Prints why the code (or sys42.yaml's language:) is no ISO 639-1 code; empty if it is one.
  # Apply the same language check as metamodel-lint.py.
  python3 - "$HERE" "$@" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import metamodel
if sys.argv[2] == "--file":
    yaml = metamodel.yaml
    if yaml is None:
        sys.exit("new-project.sh: sync: Install PyYAML with `python3 -m pip install PyYAML` before syncing.")
    try:
        with open(sys.argv[3], encoding="utf-8") as config:
            data = yaml.safe_load(config) or {}
    except (OSError, ValueError, yaml.YAMLError) as exc:
        sys.exit(f"new-project.sh: sync: Could not read {sys.argv[3]}: {exc}")
    if not isinstance(data, dict) or data.get("language") is None:
        print("names no project language")
        sys.exit()
    code = data["language"]
else:
    code = sys.argv[2]
problem = metamodel.language_code_problem(code)
if problem:
    print(f"language {problem}")
PY
}

ensure_starter_files() {  # ensure_starter_files <target>: add a missing .gitignore
  local p
  for p in "${PROJECT_STARTER_FILES[@]}"; do
    if [ -f "$SRC_ROOT/$p" ] && [ ! -e "$1/$p" ]; then
      cp "$SRC_ROOT/$p" "$1/$p"
      echo "  added $p"
    fi
  done
}

# The root AGENTS.md belongs to the project; Systems42 keeps only its block in
# it, pointing to the schema in sys42/method/AGENTS.md (DR-049).
# The block's text comes from this repository's own AGENTS.md, as install.py
# takes it, so the two cannot drift apart. new and sync check it before they
# change anything.
check_source_agents_block() {
  python3 - "$HERE/migrate-layout.py" "$SRC_ROOT/AGENTS.md" <<'PY' || die "$SRC_ROOT/AGENTS.md has no valid Systems42 block (one sys42:begin line before one sys42:end line)"
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("migrate_layout", sys.argv[1])
layout = importlib.util.module_from_spec(spec); spec.loader.exec_module(layout)
path = Path(sys.argv[2])
sys.exit(0 if path.is_file() and layout.agents_block(path.read_text(encoding="utf-8")) else 1)
PY
}

ensure_agents_block() {  # ensure_agents_block <target>
  python3 - "$HERE/migrate-layout.py" "$1/AGENTS.md" "$SRC_ROOT/AGENTS.md" <<'PY' || die "no valid Systems42 block in $SRC_ROOT/AGENTS.md"
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("migrate_layout", sys.argv[1])
layout = importlib.util.module_from_spec(spec); spec.loader.exec_module(layout)
block = layout.agents_block(Path(sys.argv[3]).read_text(encoding="utf-8"))
if block is None:
    sys.exit(1)
path = Path(sys.argv[2])
old = path.read_text(encoding="utf-8") if path.exists() else ""
new = layout.with_agents_block(old, block)
if new != old:
    path.write_text(new, encoding="utf-8")
    print("  AGENTS.md: " + ("updated the Systems42 block" if old else "created with the Systems42 block"))
PY
}

# --- what a sync would change -------------------------------------------------
# sync's safety check needs the files copy_product would create, overwrite or
# delete. It compares contents itself instead of reading rsync's dry-run
# output: that output differs between GNU rsync and Apple's openrsync (macOS
# reports deletions without the itemize column and lists unchanged single
# files as transfers), and a guard that misreads it either deletes unprotected
# work or blocks a sync that would change nothing.

# True when <path> (relative to a copied folder) matches RSYNC_EXCLUDES —
# such files are neither copied nor deleted. Keep the two lists together.
is_excluded() {  # is_excluded <path relative to the copied folder>
  local rel="$1" part n i=0 IFS=/
  [ "$rel" != "${MANIFEST##*/}" ] || return 0
  set -f; set -- $rel; set +f
  n=$#
  for part; do
    i=$((i + 1))
    case "$part" in .git|.DS_Store|workspace.json|workspace-mobile.json|*.pyc) return 0 ;; esac
    if [ "$i" -lt "$n" ]; then                             # folder patterns: '.venv/' …
      case "$part" in .venv|__pycache__|.pytest_cache) return 0 ;; esac
    fi
  done
  return 1
}

# Files and symlinks below <dir>, relative to it, without excluded ones.
list_files() {  # list_files <dir>
  local f
  # prune the excluded folders instead of walking them (a local .venv holds
  # thousands of files); is_excluded still has the final word on every path
  (cd "$1" && find . \( -name .git -o -name .venv -o -name __pycache__ -o -name .pytest_cache \) \
     -type d -prune -o \( -type f -o -type l \) -print) | sed 's#^\./##' \
    | while IFS= read -r f; do is_excluded "$f" || printf '%s\n' "$f"; done
}

# True when <dst> already is what rsync -a would make of <src>: the same
# symlink target, or a regular file with the same content and the same
# executable bit (rsync -a copies the mode too; git tracks only that bit).
same_entry() {  # same_entry <src> <dst>
  if [ -L "$1" ] || [ -L "$2" ]; then
    [ -L "$1" ] && [ -L "$2" ] && [ "$(readlink "$1")" = "$(readlink "$2")" ]
  else
    [ -f "$2" ] && cmp -s "$1" "$2" || return 1
    if [ -x "$1" ]; then [ -x "$2" ]; else [ ! -x "$2" ]; fi
  fi
}

# What copying the source entry <src> to <target>/<rel> would change, as
# paths relative to <target>. rsync -a puts a real folder at every ancestor
# of <rel>, so a file or symlink sitting at one of them is replaced; a folder
# sitting at <rel> itself is replaced by the file, with everything in it.
entry_changes() {  # entry_changes <src> <target> <rel>
  local src="$1" target="$2" rel="$3" rest="$3" anc="" f
  while [ "${rest#*/}" != "$rest" ]; do
    anc="${anc:+$anc/}${rest%%/*}"
    rest="${rest#*/}"
    if [ -L "$target/$anc" ] || { [ -e "$target/$anc" ] && [ ! -d "$target/$anc" ]; }; then
      printf '%s\n' "$anc"
      return
    fi
  done
  if [ -d "$target/$rel" ] && [ ! -L "$target/$rel" ]; then
    list_files "$target/$rel" | while IFS= read -r f; do printf '%s\n' "$rel/$f"; done
    return
  fi
  same_entry "$src" "$target/$rel" || printf '%s\n' "$rel"
}

# The paths on stdin that are one of the <dirty> paths or lie below one.
# git reports a submodule with uncommitted changes as a single path
# (`docs/patterns`), not as the files inside it.
under_dirty() {  # under_dirty <dirty paths, one per line>  < paths
  DIRTY="$1" awk '
    BEGIN { n = split(ENVIRON["DIRTY"], D, "\n"); for (i = 1; i <= n; i++) if (D[i] != "") dirty[D[i]] = 1 }
    $0 != "" {
      p = $0
      while (1) {
        if (p in dirty) { print $0; next }
        if (index(p, "/") == 0) break
        sub(/\/[^\/]*$/, "", p)
      }
    }'
}

# The paths on stdin (relative to <repo>) that git ignores in <repo>, printed
# with <prefix> in front. Exit 2 when git cannot answer.
check_ignored_in() {  # check_ignored_in <repo> <prefix>  < paths
  local out rc=0 f
  out="$(git -C "$1" -c core.quotePath=false check-ignore --stdin)" || rc=$?
  [ "$rc" -le 1 ] || return 2                  # 0: some ignored, 1: none, else: failed
  [ -z "$out" ] || printf '%s\n' "$out" | while IFS= read -r f; do printf '%s%s\n' "$2" "$f"; done
}

# Those of <path>s (relative to <target>, one per line on stdin) that exist
# in <target> and that git ignores there: `git status` never shows them, and
# git could not bring them back after sync overwrote or deleted them. A path
# inside a submodule is asked of that submodule's repository (the outer one
# refuses to answer for it). Exit 2 when a check cannot be completed.
ignored_existing() {  # ignored_existing <target>  < paths
  local target="$1" f s existing subs pairs
  existing="$(while IFS= read -r f; do
                if [ -n "$f" ] && { [ -e "$target/$f" ] || [ -L "$target/$f" ]; }; then printf '%s\n' "$f"; fi
              done)"
  [ -n "$existing" ] || return 0
  # registered submodules (gitlinks, mode 160000), relative to <target>
  subs="$(git -C "$target" -c core.quotePath=false ls-files --stage -- . \
          | awk -F'\t' '{ split($1, m, " ") } m[1] == "160000" { print $2 }')" || return 2
  # "<submodule>\t<path inside it>", or "\t<path>" outside any submodule
  pairs="$(printf '%s\n' "$existing" | SUBS="$subs" awk '
    BEGIN { n = split(ENVIRON["SUBS"], S, "\n") }
    {
      best = ""
      for (i = 1; i <= n; i++)
        if (S[i] != "" && index($0, S[i] "/") == 1 && length(S[i]) > length(best)) best = S[i]
      print best "\t" (best == "" ? $0 : substr($0, length(best) + 2))
    }')"
  while IFS= read -r s; do
    printf '%s\n' "$pairs" | awk -F'\t' -v s="$s" '$1 == s { print $2 }' \
      | check_ignored_in "$target${s:+/$s}" "${s:+$s/}" || return 2
  done <<EOF
$(printf '%s\n' "$pairs" | cut -f1 | LC_ALL=C sort -u)
EOF
}

# Every file `sync` would create, overwrite or delete in <target>, one per
# line, relative to <target> (duplicates possible). Follows copy_product
# step by step.
changed_paths() {  # changed_paths <target>
  local target="$1" p f s name
  for p in "${PRODUCT_FILES[@]}"; do
    [ -e "$SRC_ROOT/$p" ] || continue
    entry_changes "$SRC_ROOT/$p" "$target" "$p"
  done
  for p in "${PRODUCT_DIRS_MIRROR[@]}" "${PRODUCT_DIRS_MERGE[@]}"; do
    [ -d "$SRC_ROOT/$p" ] || continue
    list_files "$SRC_ROOT/$p" | while IFS= read -r f; do
      entry_changes "$SRC_ROOT/$p/$f" "$target" "$p/$f"
    done
  done
  for p in "${PRODUCT_DIRS_MIRROR[@]}"; do                 # --delete: what the source lacks
    [ -d "$SRC_ROOT/$p" ] && [ -d "$target/$p" ] || continue
    list_files "$target/$p" | while IFS= read -r f; do
      [ -e "$SRC_ROOT/$p/$f" ] || [ -L "$SRC_ROOT/$p/$f" ] || printf '%s\n' "$p/$f"
    done
  done
  retired_skills "$target" | while IFS= read -r f; do       # retired skills go
    if [ -d "$target/$f" ] && [ ! -L "$target/$f" ]; then list_files "$target/$f" | sed "s#^#$f/#"; else printf '%s\n' "$f"; fi
  done
  for s in "$SRC_ROOT"/.claude/skills/*; do
    name="$(basename "$s")"
    f="$target/.claude/skills/$name"
    [ -d "$f" ] && [ ! -L "$f" ] || continue
    if [ -L "$s" ]; then
      list_files "$f" | sed "s#^#.claude/skills/$name/#"
    elif [ -d "$s" ]; then
      list_files "$f" | while IFS= read -r p; do
        [ -e "$s/$p" ] || [ -L "$s/$p" ] || printf '%s\n' ".claude/skills/$name/$p"
      done
    fi
  done
}

retired_skills() {  # retired_skills <target>: the retired skill folders and links there
  local target="$1" d name
  for d in .agents/skills .claude/skills; do
    for name in "${RETIRED_SKILLS[@]}"; do
      if [ -e "$target/$d/$name" ] || [ -L "$target/$d/$name" ]; then printf '%s\n' "$d/$name"; fi
    done
  done
}

dr_title() {  # frontmatter "title:" of a decision record, unquoted
  sed -n 's/^title: *//p' "$1" | head -1 | sed -E 's/^"(.*)"$/\1/'
}

write_index() {  # write_index <target>
  local target="$1"
  {
    cat <<'EOF'
# Index

Content catalog, one line per page, grouped by type. The agent updates this on
every capture (the `sys42-capture` skill, step 7).

## Domain terms

## Goals

## Stakeholders

## Context

## External interfaces

## Diagrams

## Functional requirements

## Quality requirements

## Constraints

## Resources

## Roadmap

## Building blocks

## Decisions

## Issues

## Sources
EOF
  } > "$target/$SPEC/index.md"
}

write_config() {  # write_config <target> <name> <tagline> <language>
  local target="$1" name="$2" tagline="$3" language="$4" version
  # The new project runs the dashboard release this repository runs.
  version="$(pinned_version "$SRC_ROOT/$CONFIG")"
  cat > "$target/$CONFIG" <<EOF
# Project identity for this specification wiki.
#
# The dashboard reads this file live; edit it and refresh the browser.
system_name: "$name"  # the system whose specification this vault holds
tagline: "$tagline"  # one line, shown under the name in the dashboard hero
# about: custom/about/README.md   # optional: a page in sys42/custom/ shown at /about (hero mark + link); paths here are relative to sys42/
# about_label: ""                  # optional: link text and page title; empty → "About <system_name>"
# default_stereotypes: {functional-requirement: agile}  # optional: the stereotype new pages get, per type (FR-004)
language: "$language"  # the project language (ISO 639-1): pages are captured in it; templates come from method/templates/<language>/, else en
# brand: custom/brand/             # optional: a folder in sys42/custom/ with this wiki's marks, favicon and intro; empty → systems42
dashboard_version: "$version"  # the dashboard release this wiki runs; \`./sys42/dashboard.sh update\` names the newest
EOF
}

write_changelog() {  # write_changelog <target> <name> <ref>
  cat > "$1/CHANGELOG.md" <<EOF
# Changelog

What changed in the $2 specification wiki: its conventions, its setup and each
sync of the method. Changes to requirements are in the git history.
Changes to the method itself are in the changelog of the Systems42 repository
this wiki was created from ($3).

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]
EOF
}

cmd_new() {
  local target="" name="" tagline="" language="en" do_git=1
  check_source_agents_block
  while [ $# -gt 0 ]; do
    case "$1" in
      --name)    name="${2:-}"; shift 2 ;;
      --tagline) tagline="${2:-}"; shift 2 ;;
      --language) language="${2:-}"; shift 2 ;;
      --no-git)  do_git=0; shift ;;
      -h|--help) usage ;;
      -*)        die "unknown option: $1" ;;
      *)         [ -z "$target" ] || die "unexpected argument: $1"; target="$1"; shift ;;
    esac
  done
  [ -n "$target" ] || die "new: missing <target-dir>"
  [ -n "$name" ]   || die "new: --name is required (the system whose requirements the new wiki holds)"
  local problem
  problem="$(language_problem "$language")" || die "new: could not check --language"
  [ -z "$problem" ] || die "new: --language: $problem; use a two-letter ISO 639-1 code, e.g. en or de"
  if [ -e "$target" ] && [ -n "$(ls -A "$target" 2>/dev/null)" ]; then
    die "new: $target exists and is not empty — use 'sync' to refresh an existing project"
  fi
  mkdir -p "$target"
  target="$(cd "$target" && pwd)"

  echo "Creating $name in $target"
  copy_product "$target" mirror

  local d
  for d in "$SRC_ROOT/$SPEC"/wiki/*/; do
    mkdir -p "$target/$SPEC/wiki/$(basename "$d")"; touch "$target/$SPEC/wiki/$(basename "$d")/.gitkeep"
  done
  for d in inbox archive/captured archive/sources; do
    mkdir -p "$target/$SPEC/$d"; touch "$target/$SPEC/$d/.gitkeep"
  done

  local ref="$SRC_ROOT"
  if git -C "$SRC_ROOT" rev-parse --short HEAD >/dev/null 2>&1; then
    ref="$(basename "$SRC_ROOT") @ $(git -C "$SRC_ROOT" rev-parse --short HEAD)"
  fi
  rsync -a "$SRC_ROOT/sys42/method/docs/STARTER-README.md" "$target/README.md"
  write_changelog "$target" "$name" "$ref"
  write_config "$target" "$name" "$tagline" "$language"
  write_index "$target"
  ensure_starter_files "$target"
  ensure_agents_block "$target"
  local version
  version="$(pinned_version "$target/$CONFIG")"
  if ! fetch_launcher "$version" "$target/$LAUNCHER"; then
    rsync -a "$SRC_ROOT/$LAUNCHER" "$target/$LAUNCHER"
    echo "  WARNING: could not download the launcher of dashboard $version; copied this repository's $LAUNCHER instead." >&2
    echo "           Replace it later: $0 sync from a machine that reaches GitHub." >&2
  fi

  if [ "$do_git" -eq 1 ]; then
    if [ ! -d "$target/.git" ]; then git -C "$target" init -q; fi
    git -C "$target" add -A
    git -C "$target" -c user.name="${GIT_AUTHOR_NAME:-new-project.sh}" \
                     -c user.email="${GIT_AUTHOR_EMAIL:-new-project@localhost}" \
                     commit -q -m "New project: $name specification wiki from Systems42 ($ref)" \
                       -m "No decision records are inherited: $DR_DIR/ starts empty and this project's own decisions start at DR-001."
  fi

  cat <<EOF

Done. Next:
  1. cd "$target"
  2. open sys42/ in Obsidian and start Claude Code in the repository
  3. tell the agent: "Run the Bootstrap loop"
EOF
}

# Paths of <target> with uncommitted changes (modified, staged, deleted or
# untracked), one per line, relative to <target>; empty when clean. Exit 2
# when <target> is not inside a git work tree, so "clean" and "unknown" differ.
dirty_paths() {  # dirty_paths <target>
  local target="$1" prefix rec skip=0
  git -C "$target" rev-parse --is-inside-work-tree >/dev/null 2>&1 || return 2
  prefix="$(git -C "$target" rev-parse --show-prefix)"   # target may sit below the repo root
  # --ignore-submodules=none overrides `submodule.<name>.ignore` and
  # `diff.ignoreSubmodules`, which would otherwise hide edits inside a submodule
  git -C "$target" status --porcelain -z --untracked-files=all --ignore-submodules=none -- . \
    | while IFS= read -r -d '' rec; do
    if [ "$skip" = 1 ]; then skip=0; continue; fi          # a rename's old path: gone anyway
    case "$rec" in R*|C*) skip=1 ;; esac
    rec="${rec:3}"
    printf '%s\n' "${rec#"$prefix"}"
  done
}

cmd_sync() {  # sync <target-dir> [--force]
  local target="${1:-}" force=0
  [ -n "$target" ] || die "sync: missing <target-dir>"
  check_source_agents_block
  shift
  while [ $# -gt 0 ]; do
    case "$1" in
      --force) force=1; shift ;;
      *) die "sync: unknown option $1" ;;
    esac
  done
  if [ -f "$target/_system/wiki.yaml" ]; then
    die "sync: $target still has the old root layout (_system/, wiki/, raw/). Move it into sys42/ first:
  python3 $HERE/migrate-layout.py \"$target\"   (twice, committing after each run; see its help)"
  fi
  [ -f "$target/$CONFIG" ] || die "sync: $target is not a Systems42 project (no $CONFIG)"
  target="$(cd "$target" && pwd)"
  [ "$target" != "$SRC_ROOT" ] || die "sync: target is this project"
  if [ -e "$target/$MANIFEST" ] || [ -L "$target/$MANIFEST" ]; then
    die "sync: $target is managed by a Starter Kit manifest ($MANIFEST). Legacy sync cannot update Starter Kit projects."
  fi
  # Metamodel 9 replaced raw/ with inbox/ and archive/ (DR-054). The layout
  # tells whether a project has moved: its version file stays 0.8 until this sync.
  if [ -d "$target/$SPEC/raw" ]; then
    if [ -e "$target/$SPEC/inbox" ] || [ -e "$target/$SPEC/archive" ]; then
      die "sync: $target/$SPEC has raw/ and also inbox/ or archive/. Merge them by hand into one layout first."
    fi
    die "sync: $target still has $SPEC/raw/. Move it to inbox/ and archive/ first (DR-054), then sync again:
  python3 $HERE/install.py migrate --target \"$target\""
  fi
  # Metamodel 10 renamed the scope field of a use case. Here too the pages tell.
  local old_scope
  old_scope="$(old_scope_fields "$target")" || return 1
  if [ -n "$old_scope" ]; then
    die "sync: these use cases still name their scope in scope-building-block:. Rename it to use-case-scope: first, then sync again:
  python3 $HERE/install.py migrate --target \"$target\"
$old_scope"
  fi
  # Metamodel 11 keeps one link between a requirement and a building block.
  local old_links
  old_links="$(old_links "$target")" || return 1
  if [ -n "$old_links" ]; then
    die "sync: the links between requirements and building blocks must move to implemented-by: first. Then sync again:
  python3 $HERE/install.py migrate --target \"$target\"
$old_links"
  fi
  local problem
  problem="$(language_problem --file "$target/$CONFIG")" || return 1
  if [ -n "$problem" ]; then
    die "sync: $target/$CONFIG $problem (meta#65). Set the language the
wiki's pages are written in, as a two-letter code (ISO 639-1), e.g.
  language: en
If the project records a language elsewhere (a Constraint or sys42/custom/conventions.md),
use that one. Then commit and sync again."
  fi

  # sync overwrites the project's copies of the product files and deletes
  # stale ones in the mirrored folders. Method edits made there and not yet
  # committed would be gone for good, so stop unless told otherwise — but only
  # for files this sync would really change: a project's own skills or files
  # outside the method are never touched and never block.
  # Files git ignores count as uncommitted: git status hides them, and git
  # could not restore them either.
  local launcher version
  launcher="$(mktemp)"
  trap 'rm -f "${launcher:-}"' EXIT   # a refusal below exits through die
  version="$(pinned_version "$target/$CONFIG")"
  if ! fetch_launcher "$version" "$launcher"; then
    rm -f "$launcher"; launcher=""
  fi
  if [ "$force" -eq 0 ]; then
    local touched dirty at_risk rc=0
    touched="$({ changed_paths "$target" || exit 1
                 if [ -n "$launcher" ] && ! cmp -s "$launcher" "$target/$LAUNCHER"; then echo "$LAUNCHER"; fi
               } | LC_ALL=C sort -u)" \
      || die "sync: could not work out which files sync would change in $target"
    dirty="$(dirty_paths "$target")" || rc=$?
    if [ "$rc" -eq 2 ]; then
      if [ -n "$touched" ]; then
        die "sync: $target is not a git repository, and sync would overwrite or delete $(printf '%s\n' "$touched" | wc -l | tr -d ' ') file(s) there
that could not be restored afterwards:
$(printf '%s\n' "$touched" | head -20 | sed 's/^/  /')
Put the project under git and commit first, or run again with --force to overwrite anyway."
      fi
    elif [ "$rc" -ne 0 ]; then
      die "sync: git status failed in $target (exit $rc)"
    else
      local ignored
      ignored="$(printf '%s\n' "$touched" | ignored_existing "$target")" \
        || die "sync: could not check which files in $target git ignores, so sync cannot tell what it would destroy.
Run again with --force to sync anyway."
      at_risk="$({ printf '%s\n' "$touched" | under_dirty "$dirty"; printf '%s\n' "$ignored"; } \
                 | sed '/^$/d' | LC_ALL=C sort -u)"
      if [ -n "$at_risk" ]; then
        die "sync: $target has uncommitted (or git-ignored) files sync would overwrite or delete:
$(printf '%s\n' "$at_risk" | sed 's/^/  /')
Commit them there first (method changes worth keeping: run \`$0 harvest \"$target\"\` before syncing),
or run again with --force to overwrite them."
      fi
    fi
  fi

  echo "Syncing product files from $SRC_ROOT into $target"
  copy_product "$target" mirror
  local gone
  retired_skills "$target" | while IFS= read -r gone; do
    rm -rf "${target:?}/$gone"
    echo "  removed $gone: the product no longer ships it (its sys42-* skill replaces it)"
  done
  ensure_type_folders "$target"
  ensure_starter_files "$target"
  ensure_agents_block "$target"
  if [ -n "$launcher" ]; then
    if ! cmp -s "$launcher" "$target/$LAUNCHER"; then
      cp "$launcher" "$target/$LAUNCHER" && chmod +x "$target/$LAUNCHER"
      echo "  $LAUNCHER is now the launcher of dashboard $version"
    fi
    rm -f "$launcher"
  else
    echo "  $LAUNCHER unchanged: no launcher for dashboard_version \"${version:-}\" could be downloaded" >&2
  fi
  echo
  echo "Done. Review with: git -C \"$target\" status"
  dashboard_hint "$version"
}

# The synced method can need a newer dashboard than the project names. Only the
# release this repository names is known to fit, so a newer one is named too,
# but without advice to go back. `local` is a checkout: there is no release to compare.
dashboard_hint() {  # dashboard_hint <the project's version>
  local pinned="$1" used
  used="$(pinned_version "$SRC_ROOT/$CONFIG")"
  case "$used" in ""|local|"$pinned") return 0 ;; esac
  [ "$pinned" != local ] || return 0
  {
    echo
    echo "This method is used with dashboard $used. The project names ${pinned:-none}."
    if [ "$(printf '%s\n' "$pinned" "$used" | sort -V | tail -n 1)" = "$used" ]; then
      echo "Set dashboard_version: \"$used\" in $CONFIG and commit, then sync again to get that release's launcher."
    fi
  } >&2
}

ensure_type_folders() {  # <target>: every content type's wiki folder exists (a new type added since)
  local f folder
  for f in "$1"/sys42/method/metamodel/types/type.*.md; do
    folder="$(sed -n 's/^folder: *//p' "$f" | head -1)"
    [ -n "$folder" ] && [ ! -d "$1/$SPEC/$folder" ] || continue
    mkdir -p "$1/$SPEC/$folder" && touch "$1/$SPEC/$folder/.gitkeep"
    echo "  created $folder/ (new content type)"
  done
}

cmd_harvest() {  # harvest <target-dir> [--out <patch-file>]
  local target="${1:-}" out=""
  [ -n "$target" ] || die "harvest: missing <target-dir>"
  shift
  while [ $# -gt 0 ]; do
    case "$1" in
      --out) out="${2:-}"; [ -n "$out" ] || die "harvest: --out needs a path"; shift 2 ;;
      *) die "harvest: unknown option $1" ;;
    esac
  done
  [ -f "$target/$CONFIG" ] || die "harvest: $target is not a Systems42 project in the sys42/ layout (no $CONFIG)"
  target="$(cd "$target" && pwd)"
  [ "$target" != "$SRC_ROOT" ] || die "harvest: target is this project"

  local slug
  slug="$(sed -n 's/^system_name: *//p' "$target/$CONFIG" | head -1 | sed 's/#.*//' | tr -d '"' \
          | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]\{1,\}/-/g; s/^-//; s/-$//')"
  [ -n "$slug" ] || slug="$(basename "$target")"
  [ -n "$out" ] || out="$SRC_ROOT/harvest-$slug-$(date +%Y%m%d).patch"
  case "$out" in /*) ;; *) out="$PWD/$out" ;; esac
  [ -d "$(dirname "$out")" ] || die "harvest: directory for --out does not exist: $(dirname "$out")"

  # Stage the product paths of both sides in a scratch dir — `a` this repository,
  # `b` the project — with the same excludes `new` and `sync` use, then let git
  # diff them, so the patch carries a/ and b/ prefixes and `git apply` (-p1)
  # applies it here. Harvest canonical skills once and regenerate their
  # Claude copies after applying the patch. Standalone Claude skills still
  # travel as project additions.
  local work; work="$(mktemp -d)"
  # set -e can stop the script anywhere below (a failing rsync); the scratch
  # copy of both sides must not be left behind in $TMPDIR when it does.
  trap "rm -rf '$work'" EXIT
  local side src p rc
  for side in a b; do
    if [ "$side" = a ]; then src="$SRC_ROOT"; else src="$target"; fi
    for p in "${PRODUCT_FILES[@]}"; do
      [ -e "$src/$p" ] || continue
      mkdir -p "$work/$side/$(dirname "$p")"
      rsync -a "$src/$p" "$work/$side/$p"
    done
    for p in "${PRODUCT_DIRS_MIRROR[@]}" "${PRODUCT_DIRS_MERGE[@]}"; do
      [ -d "$src/$p" ] || continue
      mkdir -p "$work/$side/$p"
      rsync -a "${RSYNC_EXCLUDES[@]}" "$src/$p/" "$work/$side/$p/"
    done
    local skill
    for skill in "$src"/.agents/skills/*/SKILL.md; do
      [ -f "$skill" ] || continue
      rm -rf "$work/$side/.claude/skills/$(basename "$(dirname "$skill")")"
    done
  done
  # Diff into the scratch dir first: `git diff` exits 1 for "there are
  # differences", which a failed redirect into an unwritable $out would also
  # return, and a half-written patch must never look like a finished one.
  rc=0
  (cd "$work" && git diff --no-index --no-prefix --binary --no-renames --no-color \
                  --no-ext-diff --no-textconv a b > "$work/harvest.patch") || rc=$?
  [ "$rc" -le 1 ] || die "harvest: git diff failed (exit $rc)"
  cp "$work/harvest.patch" "$out" || die "harvest: cannot write $out"
  rm -rf "$work"
  trap - EXIT
  local n_files; n_files="$(grep -c '^diff --git ' "$out" || true)"

  # New content types need their wiki folder here, or the next `new` lacks it.
  local d n folders=()
  for d in "$target/$SPEC"/wiki/*/; do
    [ -d "$d" ] || continue
    n="$(basename "$d")"
    [ -d "$SRC_ROOT/$SPEC/wiki/$n" ] || folders+=("$n")
  done

  # The project's own decision records: a method decision among them gets
  # re-recorded here as a DR; decisions about the project's system stay there.
  local f id drs=() next=0
  for f in "$SRC_ROOT/$DR_DIR"/DR-*.md; do
    [ -e "$f" ] || continue
    id="$(basename "$f" | cut -c4-6)"
    [ "$((10#$id))" -gt "$next" ] && next="$((10#$id))"
  done
  next="$((next + 1))"
  for f in "$target/$DR_DIR"/DR-*.md; do
    [ -e "$f" ] || continue
    drs+=("$(basename "$f" .md) — $(dr_title "$f")")
  done

  echo "Harvesting method changes from $target into $SRC_ROOT"
  echo
  if [ "$n_files" -gt 0 ]; then
    echo "Patch: $out ($n_files file(s) differ on the product paths)"
    echo "  review it, then apply here:  git apply --3way \"$out\""
    echo "  (dry run first:              git apply --check \"$out\")"
  else
    rm -f "$out"
    echo "No differences on the product paths — nothing to patch."
  fi
  if [ "${#folders[@]}" -gt 0 ]; then
    echo
    echo "Wiki folders the project has and this repository lacks (new content types?):"
    for n in "${folders[@]}"; do
      echo "  $SPEC/wiki/$n/   →  mkdir -p $SPEC/wiki/$n && touch $SPEC/wiki/$n/.gitkeep   (plus its type page and template, AGENTS.md row, catalog entry)"
    done
  fi
  if [ "${#drs[@]}" -gt 0 ]; then
    echo
    echo "The project's decision records — re-record any method decision here as DR-$(printf '%03d' "$next") onward, citing its origin:"
    printf '  %s\n' "${drs[@]}"
  fi
  echo
  echo "After applying: record the decision behind a schema change, open a PR (AGENTS.md commit policy), then"
  echo "  $0 sync \"$target\"   # so the project matches again"
}

case "${1:-}" in
  new)     shift; cmd_new "$@" ;;
  sync)    shift; cmd_sync "$@" ;;
  harvest) shift; cmd_harvest "$@" ;;
  -h|--help|"") usage ;;
  *) die "unknown command: $1 (expected new|sync|harvest)" ;;
esac
