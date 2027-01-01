#!/usr/bin/env bash
# Builds the static dashboard.systems42.org site into site/_site/ in a container,
# with Docker or Podman: the launcher finds the engine (FR-077).
#
# Usage:
#   site/build.sh
#   DEMO_WIKI=/path/to/isaqb-atrium site/build.sh
#   make site
#   make site DEMO_WIKI=/path/to/isaqb-atrium
#   SITE_DEMOS=/dev/null make site      # without the further demos of demos.txt
#   SITE_FAIL_ON_VERSION_MISMATCH=1 site/build.sh
#   SITE_WIKI_ONLY=1 DEMO_WIKI=/path/to/wiki SITE_OUT=/path/to/output site/build.sh
#
# SITE_FAIL_ON_VERSION_MISMATCH=1 stops the build when the dashboard does not
# support the demo wiki's metamodel version, or is not the release the wiki
# names. Without it the build goes through and every page carries a notice.
#
# SITE_WIKI_ONLY=1 exports the wiki to the root of the output and leaves out the
# website, the further demos and the demo bar: for a project that publishes its
# own specification (#334).
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
DEMO_WIKI="${DEMO_WIKI:-$ROOT}"
DEMO_WIKI="$(cd "$DEMO_WIKI" && pwd)"
OUT="${SITE_OUT:-$HERE/_site}"
OPTIONS=()
if [ -n "${SITE_FAIL_ON_VERSION_MISMATCH:-}" ]; then OPTIONS+=(--fail-on-version-mismatch); fi
DEMOS="${SITE_DEMOS:-$HERE/demos.txt}"
if [ -n "${SITE_WIKI_ONLY:-}" ]; then
  OPTIONS+=(--wiki-only)
  DEMOS=/dev/null   # nothing to clone
fi

mkdir -p "$OUT"
# The engine takes a bare file name for a named volume: mount an absolute path.
DEMOS="$(cd "$(dirname "$DEMOS")" && pwd)/$(basename "$DEMOS")"

# Fetch the wiki of every further demo: path | repository | ref | label | note.
# A line "old path -> path" is a former address and has no wiki (see build.py).
# A repository is owner/name on GitHub, or a local path or file:// URL.
WIKIS="$(mktemp -d)"
trap 'rm -rf "$WIKIS"' EXIT
while IFS='|' read -r path repo ref _ || [ -n "$path" ]; do
  path="${path//[[:space:]]/}"
  case "$path" in "" | \#* | *"->"*) continue ;; esac
  if ! [[ "$path" =~ ^demo-[a-z0-9-]+$ ]]; then
    echo "✗ Not a demo path in $DEMOS: $path" >&2
    exit 1
  fi
  repo="${repo//[[:space:]]/}"
  ref="${ref//[[:space:]]/}"
  # A public GitHub repository, or a local one to try things out. No other
  # address, so no credentials can travel in one.
  if [[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]; then
    url="https://github.com/${repo}.git"
  elif [[ "$repo" == /* || "$repo" == file:///* ]]; then
    url="$repo"
  else
    echo "✗ Not owner/name or a local path in $DEMOS: $repo" >&2
    exit 1
  fi
  GIT_TERMINAL_PROMPT=0 git -c credential.helper= clone -q --depth 1 --branch "$ref" -- "$url" "$WIKIS/$path" </dev/null
done < "$DEMOS"

if [ -n "${SITE_NO_DOCKER:-}" ]; then
  python3 "$HERE/build.py" --repo "$ROOT" --demo-wiki "$DEMO_WIKI" --out "$OUT" \
    --demos "$DEMOS" --demos-dir "$WIKIS" ${OPTIONS[@]+"${OPTIONS[@]}"}
  exit
fi

engine() { "$ROOT/sys42/dashboard.sh" engine "$@"; }
IMAGE="systems42-dashboard-site"
engine build -q --target base -t "$IMAGE" "$ROOT/dashboard" >/dev/null

engine run --rm \
  --user "$(id -u):$(id -g)" \
  -v "$ROOT:/repo:ro" \
  -v "$DEMO_WIKI:/demo-wiki:ro" \
  -v "$OUT:/out" \
  -v "$WIKIS:/demos:ro" \
  -v "$DEMOS:/demos.txt:ro" \
  "$IMAGE" \
  python /repo/site/build.py --repo /repo --demo-wiki /demo-wiki --out /out \
    --demos /demos.txt --demos-dir /demos ${OPTIONS[@]+"${OPTIONS[@]}"}
