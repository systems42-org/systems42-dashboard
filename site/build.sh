#!/usr/bin/env bash
# Builds the static dashboard.systems42.org site into site/_site/ using Docker.
#
# Usage:
#   site/build.sh
#   DEMO_WIKI=/path/to/isaqb-atrium site/build.sh
#   make site
#   make site DEMO_WIKI=/path/to/isaqb-atrium
#   SITE_FAIL_ON_VERSION_MISMATCH=1 site/build.sh
#
# SITE_FAIL_ON_VERSION_MISMATCH=1 stops the build when the dashboard does not
# support the demo wiki's metamodel version, or is not the release the wiki
# names. Without it the build goes through and every page carries a notice.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
DEMO_WIKI="${DEMO_WIKI:-$ROOT}"
DEMO_WIKI="$(cd "$DEMO_WIKI" && pwd)"
OUT="${SITE_OUT:-$HERE/_site}"
OPTIONS=()
if [ -n "${SITE_FAIL_ON_VERSION_MISMATCH:-}" ]; then OPTIONS+=(--fail-on-version-mismatch); fi

mkdir -p "$OUT"

if [ -n "${SITE_NO_DOCKER:-}" ]; then
  exec python3 "$HERE/build.py" --repo "$ROOT" --demo-wiki "$DEMO_WIKI" --out "$OUT" ${OPTIONS[@]+"${OPTIONS[@]}"}
fi

IMAGE="systems42-dashboard-site"
docker build -q --target base -t "$IMAGE" "$ROOT/dashboard" >/dev/null

docker run --rm \
  --user "$(id -u):$(id -g)" \
  -v "$ROOT:/repo:ro" \
  -v "$DEMO_WIKI:/demo-wiki:ro" \
  -v "$OUT:/out" \
  "$IMAGE" \
  python /repo/site/build.py --repo /repo --demo-wiki /demo-wiki --out /out ${OPTIONS[@]+"${OPTIONS[@]}"}
