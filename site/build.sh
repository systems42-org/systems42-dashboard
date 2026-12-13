#!/usr/bin/env bash
# Builds the static dashboard.systems42.org site into site/_site/ using Docker.
#
# Usage:
#   site/build.sh
#   DEMO_WIKI=/path/to/isaqb-atrium site/build.sh
#   make site
#   make site DEMO_WIKI=/path/to/isaqb-atrium
#   SITE_DEMOS=/dev/null make site      # without the further demos of demos.txt
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
DEMO_WIKI="${DEMO_WIKI:-$ROOT}"
DEMO_WIKI="$(cd "$DEMO_WIKI" && pwd)"
OUT="${SITE_OUT:-$HERE/_site}"
DEMOS="${SITE_DEMOS:-$HERE/demos.txt}"

mkdir -p "$OUT"
# Docker takes a bare file name for a named volume: mount an absolute path.
DEMOS="$(cd "$(dirname "$DEMOS")" && pwd)/$(basename "$DEMOS")"

# Fetch the wiki of every further demo: path | repository | ref | label | note.
# A repository is owner/name on GitHub, or a URL or absolute path git can clone.
WIKIS="$(mktemp -d)"
trap 'rm -rf "$WIKIS"' EXIT
while IFS='|' read -r path repo ref _ || [ -n "$path" ]; do
  path="${path//[[:space:]]/}"
  case "$path" in "" | \#*) continue ;; esac
  if ! [[ "$path" =~ ^demo-[a-z0-9-]+$ ]]; then
    echo "✗ Not a demo path in $DEMOS: $path" >&2
    exit 1
  fi
  repo="${repo//[[:space:]]/}"
  ref="${ref//[[:space:]]/}"
  case "$repo" in *://* | /*) url="$repo" ;; *) url="https://github.com/${repo}.git" ;; esac
  GIT_TERMINAL_PROMPT=0 git -c credential.helper= clone -q --depth 1 --branch "$ref" -- "$url" "$WIKIS/$path" </dev/null
done < "$DEMOS"

if [ -n "${SITE_NO_DOCKER:-}" ]; then
  python3 "$HERE/build.py" --repo "$ROOT" --demo-wiki "$DEMO_WIKI" --out "$OUT" \
    --demos "$DEMOS" --demos-dir "$WIKIS"
  exit
fi

IMAGE="systems42-dashboard-site"
docker build -q --target base -t "$IMAGE" "$ROOT/dashboard" >/dev/null

docker run --rm \
  --user "$(id -u):$(id -g)" \
  -v "$ROOT:/repo:ro" \
  -v "$DEMO_WIKI:/demo-wiki:ro" \
  -v "$OUT:/out" \
  -v "$WIKIS:/demos:ro" \
  -v "$DEMOS:/demos.txt:ro" \
  "$IMAGE" \
  python /repo/site/build.py --repo /repo --demo-wiki /demo-wiki --out /out \
    --demos /demos.txt --demos-dir /demos
