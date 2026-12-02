#!/usr/bin/env bash
#
# Commands for working on the dashboard itself. Only the dashboard's own
# repository has this file. The launcher (dashboard.sh in the repository
# root) hands every command it does not know to this script, so these work:
#
#   ./dashboard.sh rebuild    build the local image from scratch, then start
#   ./dashboard.sh local      run Flask directly, without Docker, on port 8000;
#                             Ctrl+C stops it
#   ./dashboard.sh app-start  build and run the Go dashboard without Docker;
#                             Ctrl+C stops it
#   ./dashboard.sh app-bundle build the macOS .app bundle and .dmg into dist/
#   ./dashboard.sh test       run the test scripts in Docker
#   ./dashboard.sh version X.Y.Z   raise VERSION, as a pull request
#   ./dashboard.sh publish  publish the release that VERSION names
#
# A release takes three steps: `version X.Y.Z`, merge its pull request,
# `publish`.
#
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
LOCAL_URL="http://localhost:8000"

stop() { echo "✗ $1" >&2; exit 1; }

# The release number after $1 with the last part raised by one: 1.2.3 -> 1.2.4
next_patch() { echo "${1%.*}.$(( ${1##*.} + 1 ))"; }

# Stops unless this is main without uncommitted changes. Then brings main up
# to origin/main when it is only behind, and stops when it has commits of its own.
on_current_main() {
  [ "$(git rev-parse --abbrev-ref HEAD)" = main ] || stop "This starts from main. You are on $(git rev-parse --abbrev-ref HEAD): git checkout main"
  [ -z "$(git status --porcelain --untracked-files=no)" ] || stop "There are uncommitted changes. Commit or drop them first."
  git fetch -q origin main --tags || stop "Could not reach origin."
  if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
    git merge-base --is-ancestor HEAD origin/main \
      || stop "main has commits that origin/main does not have. Push them or drop them first."
    git merge -q --ff-only origin/main
    echo "→ main was behind origin/main and is now up to date."
  fi
}

case "${1:-}" in
  version)
    # Raises VERSION, which is the first step of a release. VERSION sits in
    # _system/, so the change goes through a pull request: this command makes
    # the branch, the commit and the pull request, and returns to main.
    cd "$ROOT"
    current="$(tr -d '[:space:]' < "$HERE/VERSION")"
    new="${2:-}"
    if [ -z "$new" ]; then
      echo "The dashboard is at $current. To raise the version:" >&2
      echo "  make version V=$(next_patch "$current")" >&2
      exit 2
    fi
    [[ "$new" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || stop "'$new' is not a release number like 1.2.3."
    on_current_main
    current="$(tr -d '[:space:]' < "$HERE/VERSION")"
    newest="$(git tag -l 'v[0-9]*' | sort -V | tail -n 1)"
    for other in "$current" "${newest#v}"; do
      [ -z "$other" ] && continue
      if [ "$other" = "$new" ] || [ "$(printf '%s\n%s\n' "$other" "$new" | sort -V | tail -n 1)" != "$new" ]; then
        stop "$new is not above $other. Try: make version V=$(next_patch "$other")"
      fi
    done
    # The release is what [Unreleased] of CHANGELOG.md says (Keep a Changelog),
    # so there must be something there: a line with text that is no heading.
    ! grep -q "$(printf '\r')" CHANGELOG.md || stop "CHANGELOG.md has Windows line endings (CRLF). Convert it to LF first."
    grep -qx '## \[Unreleased\]' CHANGELOG.md || stop "CHANGELOG.md has no line '## [Unreleased]'."
    entries="$(awk '$0 == "## [Unreleased]" { in_part = 1; next } in_part && /^## / { exit }
                    in_part && !/^#/ && /[[:alnum:]]/ { n++ } END { print n + 0 }' CHANGELOG.md)"
    [ "$entries" -gt 0 ] || stop "CHANGELOG.md says nothing under [Unreleased]. Say what release $new changes there first, by pull request."
    branch="release-$new"
    git checkout -q -b "$branch" || stop "A branch $branch exists already."
    echo "$new" > "$HERE/VERSION"
    # [Unreleased] becomes the release's own section, and a new, empty
    # [Unreleased] goes on top of it.
    awk -v head="## [$new] - $(date +%Y-%m-%d)" '
      !done && $0 == "## [Unreleased]" { print; print ""; print head; done = 1; next }
      { print }
    ' CHANGELOG.md > CHANGELOG.md.new && mv CHANGELOG.md.new CHANGELOG.md
    git commit -q -m "Dashboard release $new" -- "$HERE/VERSION" CHANGELOG.md
    if ! git push -q -u origin "$branch"; then
      git checkout -q main
      stop "Could not push the branch $branch. It exists locally, with the change."
    fi
    url=""
    if command -v gh >/dev/null 2>&1; then
      url="$(gh pr create --head "$branch" --title "Dashboard release $new" \
        --body "Raises \`VERSION\` from $current to $new. After the merge, \`make publish\` on \`main\` publishes the release." 2>/dev/null | tail -n 1)" || url=""
    fi
    git checkout -q main
    echo "✓ VERSION $current → $new, on the branch $branch."
    if [ -n "$url" ]; then
      echo "  1. Merge the pull request: $url"
    else
      echo "  1. Open a pull request for the branch $branch and merge it."
    fi
    echo "  2. Then run: make publish"
    echo "  CHANGELOG.md lists the release under [$new], with what [Unreleased] said."
    ;;
  rebuild)
    # Needs `dashboard_version: local` in _system/wiki.yaml to be started.
    "${DASH_ENGINE:-docker}" build --no-cache -t systems42-dashboard:local "$HERE"
    exec "$ROOT/dashboard.sh" up
    ;;
  local)
    # A fallback for machines where Docker will not start, without any promise
    # that it works (CON-003).
    cd "$HERE"
    fresh_venv=0
    if [ ! -d .venv ]; then
      echo "→ First run: building the virtualenv and installing requirements (~20 s)…"
      python3 -m venv .venv
      fresh_venv=1
    fi
    # Install again whenever requirements.txt changed since the last install
    # (an update can add a dependency), not only on the first run — otherwise
    # an existing venv starts the new app without it. The stamp lives inside
    # .venv, so deleting the venv resets it too.
    req_sum="$(cksum < requirements.txt)"
    if [ "$(cat .venv/.requirements.cksum 2>/dev/null)" != "$req_sum" ]; then
      [ "$fresh_venv" = 1 ] || echo "→ requirements.txt changed: updating the virtualenv…"
      .venv/bin/pip install -q --disable-pip-version-check -r requirements.txt
      printf '%s\n' "$req_sum" > .venv/.requirements.cksum
    fi
    export REPO_DIR="$ROOT"
    .venv/bin/python -c 'import preflight; preflight.stop_if_not_a_systems42_wiki()'
    # Something already answering on the port is most likely a dashboard left
    # running by an earlier `local` run. Without this check the readiness poll
    # below would get its answer and report success for a server that never
    # started.
    if command -v curl >/dev/null 2>&1 && curl -s --max-time 1 -o /dev/null "$LOCAL_URL/"; then
      echo "✗ Port 8000 is already in use — another dashboard still running?" >&2
      echo "  Close its browser tabs (it then stops by itself) or stop it: lsof -ti tcp:8000 | xargs kill" >&2
      exit 1
    fi
    .venv/bin/python app.py &
    server_pid=$!
    # A job started with & in a script ignores Ctrl+C, so Ctrl+C would end only
    # this script and leave the server running (kept alive by any open tab).
    # Stop it whenever the script ends, and turn Ctrl+C into such an end.
    trap 'kill "$server_pid" 2>/dev/null || true' EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    # Wait until it answers — or stop at once if it died, e.g. because a
    # program that does not speak HTTP holds the port (Flask says why above).
    tries=60
    while :; do
      kill -0 "$server_pid" 2>/dev/null || { echo "✗ The dashboard did not start (see the error above)." >&2; exit 1; }
      command -v curl >/dev/null 2>&1 || break           # nothing to poll with; don't stall
      curl -sf --max-time 1 -o /dev/null "$LOCAL_URL/" && break
      tries=$((tries - 1))
      if [ "$tries" -le 0 ]; then echo "… server did not answer yet; reload if the page fails."; break; fi
      sleep 0.5
    done
    echo "✓ Dashboard (local, no Docker) on $LOCAL_URL"
    if [ -z "${DASH_NO_BROWSER:-}" ]; then
      if command -v open >/dev/null 2>&1; then open "$LOCAL_URL"
      elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$LOCAL_URL"
      fi
    fi
    wait "$server_pid" || true
    ;;
  app-start)
    # Build and start the Go dashboard (FR-055, issue #80) without Docker, in
    # the foreground. Ctrl+C stops it. The binary goes into a temp file and is
    # removed on exit so the repository stays clean.
    command -v go >/dev/null 2>&1 || stop "Go is not installed or not on PATH."
    port="${DASH_PORT:-8080}"
    url="http://localhost:$port"
    if command -v curl >/dev/null 2>&1 && curl -s --max-time 1 -o /dev/null "$url/"; then
      stop "Port $port is already in use. Stop the other dashboard first (make down), or set DASH_PORT."
    fi
    ip=""
    if command -v ipconfig >/dev/null 2>&1; then
      ip="$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || true)"
    elif command -v hostname >/dev/null 2>&1; then
      ip="$(hostname -I 2>/dev/null | awk '{print $1}' || true)"
    fi
    public="${DASH_PUBLIC_URL:-http://${ip:-localhost}:$port}"
    bin="$(mktemp "${TMPDIR:-/tmp}/systems42-dashboard-go.XXXXXX")"
    server_pid=""
    cleanup_app() {
      if [ -n "$server_pid" ]; then kill "$server_pid" 2>/dev/null || true; fi
      rm -f "$bin"
    }
    trap cleanup_app EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    (cd "$HERE" && CGO_ENABLED=0 go build -o "$bin" ./cmd/systems42-dashboard) || stop "Go build failed."
    version="$("$bin" --version)"
    DASH_PORT="$port" DASH_PUBLIC_URL="$public" "$bin" "$ROOT" &
    server_pid=$!
    tries=60
    while :; do
      kill -0 "$server_pid" 2>/dev/null || stop "The Go dashboard did not start (see the error above)."
      command -v curl >/dev/null 2>&1 || break
      curl -sf --max-time 1 -o /dev/null "$url/" && break
      tries=$((tries - 1))
      if [ "$tries" -le 0 ]; then echo "… server did not answer yet; reload if the page fails."; break; fi
      sleep 0.25
    done
    echo "✓ Go dashboard ${version} running at ${url} (no Docker). Ctrl+C stops it."
    echo "✓ Others in the room: ${public} (QR on the home page)"
    if [ -z "${DASH_NO_BROWSER:-}" ]; then
      if command -v open >/dev/null 2>&1; then open "$url"
      elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$url"
      fi
    fi
    wait "$server_pid" || true
    ;;
  app-bundle)
    shift
    exec "$HERE/macos/build-app.sh" "$@"
    ;;
  test)
    # The test stage of the Dockerfile: the shipped image's Python and
    # libraries, plus make and node, which some scripts call. The repository
    # is mounted read-only and copied inside the container, so the tests run
    # against the code as it is here and cannot change a file on the host
    # (one script touches a metamodel file).
    "${DASH_ENGINE:-docker}" build -q --target test -t systems42-dashboard-test "$HERE" >/dev/null
    "${DASH_ENGINE:-docker}" run --rm -v "$ROOT:/repo:ro" systems42-dashboard-test sh -c '
      mkdir /work &&
      tar -C /repo --exclude=./.git --exclude=.venv --exclude=__pycache__ -cf - . | tar -C /work -xf - &&
      sh /work/_system/apps/dashboard/tests/run-all.sh'
    ;;
  publish)
    # Publishes the release that VERSION names. The release itself is built by
    # .github/workflows/release.yml, which a tag vX.Y.Z starts. This command
    # only sets that tag, after checking what makes a release go wrong: a tag
    # on the wrong commit, a number that exists or is lower than the newest,
    # or code that fails its tests. It changes nothing until every check holds.
    cd "$ROOT"
    on_current_main
    version="$(tr -d '[:space:]' < "$HERE/VERSION")"
    tag="v$version"
    [[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || stop "VERSION holds '$version', not a release number like 1.2.3."
    newest="$(git tag -l 'v[0-9]*' | sort -V | tail -n 1)"
    raise="To publish a new release, raise the version first:
    make version V=$(next_patch "${newest#v}")
  That opens a pull request. Merge it, then run make publish again."
    if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then
      stop "Release $version is published already, and main still names it.
  $raise"
    fi
    if [ -n "$newest" ] && [ "$(printf '%s\n%s\n' "$newest" "$tag" | sort -V | tail -n 1)" != "$tag" ]; then
      stop "main names release $version, which is lower than the newest release (${newest#v}).
  $raise"
    fi
    # A heading line of its own, as the website reads it (site/build.py), not a mention.
    grep -qE "^## \[${version//./\\.}\]( |$)" CHANGELOG.md \
      || stop "CHANGELOG.md has no section '## [$version]'. make version makes it; add it by pull request."
    # ${version}, not $version: macOS bash 3.2 under a UTF-8 locale reads the
    # bytes of "…" as part of the name and stops with "unbound variable".
    echo "→ Running the tests before release ${version}…"
    "$0" test || stop "The tests failed. Nothing was published."
    git tag "$tag"
    git push -q origin "$tag" || { git tag -d "$tag" >/dev/null; stop "Could not push the tag. Nothing was published."; }
    echo "✓ Tag $tag is pushed. GitHub now builds release $version (about 3 minutes):"
    echo "  $(git remote get-url origin | sed -e 's|^git@github.com:|https://github.com/|' -e 's|\.git$||')/actions/workflows/release.yml"
    ;;
  *)
    echo "Unknown command: ${1:-}" >&2
    echo "Usage: ./dashboard.sh [up|down|logs|update|clean|uv|rebuild|local|app-start|app-bundle|test|version X.Y.Z|publish]" >&2
    exit 2
    ;;
esac
