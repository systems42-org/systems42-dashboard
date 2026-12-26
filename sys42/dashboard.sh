#!/usr/bin/env bash
#
# Launcher for the Systems42 dashboard (FR-042). The only dashboard code a
# wiki holds: the dashboard itself comes as a container image.
#
#   ./sys42/dashboard.sh          start the release this wiki names, open the browser
#   ./sys42/dashboard.sh down     stop and remove the container
#   ./sys42/dashboard.sh logs     follow the container's log
#   ./sys42/dashboard.sh update   name the newest release in sys42/sys42.yaml
#   ./sys42/dashboard.sh clean    remove what can be rebuilt: container, caches
#   ./sys42/dashboard.sh uv       start the same release with uv, without a container
#                                 engine, in the foreground. Ctrl+C stops it.
#   ./sys42/dashboard.sh check-diagrams
#                           check that every PlantUML diagram in sys42/spec/wiki/ renders,
#                           with the release's own PlantUML. Exit 1 if one
#                           does not. Agents run it before a commit.
#   ./sys42/dashboard.sh engine   print the container engine the launcher uses. With
#                           arguments, run it with them. Other scripts call it.
#
# The release is `dashboard_version:` in sys42/sys42.yaml, e.g. "0.9.0".
# `local` builds the image from dashboard/, which only the dashboard's own
# repository has. That repository adds more commands (rebuild, local, test),
# see dashboard/dev.sh. The dashboard reads only sys42/ (meta DR-049).
#
# DASH_PORT sets the port (8080). DASH_PUBLIC_URL sets the address of the QR
# code. DASH_NO_BROWSER=1 starts without opening a browser. DASH_NO_SHUTDOWN=1
# keeps the dashboard running after the last browser tab has closed. DASH_WHEEL names
# the wheel `uv` runs, as a file or an address, for a machine that cannot reach
# GitHub. uv still needs Python 3.12 and the libraries, from its cache or an index.
# The container engine is Docker or Podman (FR-077). The launcher uses the one that
# is installed. If both are, it uses the one that runs, Docker first. DASH_ENGINE
# names one and skips the search.
#
# These variables can also stand in an optional file .env in the repository's root,
# one plain DASH_NAME=value per line (#316). One set in the shell wins. The file is
# read, not executed, and every line that sets no DASH_ variable is ignored.
#
set -euo pipefail

# This file sits in sys42/; ROOT is the repository around it.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="$ROOT/sys42/sys42.yaml"

# Reads the DASH_ variables of .env, see above. Only those: the file may belong to
# another program in this repository, and its PATH or passwords are not ours.
# Exported, because dev.sh and a start with uv read them from the environment.
read_env_file() {
  local key value
  [ -f "$ROOT/.env" ] || return 0
  while IFS='=' read -r key value || [ -n "$key" ]; do
    [[ "$key" =~ ^DASH_[A-Z_]+$ ]] || continue
    [ -z "${!key+set}" ] || continue
    value="${value%$'\r'}"
    case "$value" in \"*\" | \'*\') value="${value:1:${#value}-2}" ;; esac
    export "$key=$value"
  done < "$ROOT/.env"
}
read_env_file

# The container engine, set by find_engine. OTHER_ENGINE is the second one when
# both are installed: it may still hold a container from an earlier start.
ENGINE=""
OTHER_ENGINE=""
DEV_DIR="$ROOT/dashboard"
IMAGE_REPO="ghcr.io/systems42-org/dashboard"
RELEASE_FILES="https://github.com/systems42-org/systems42-dashboard/releases/download"
LATEST_RELEASE="https://api.github.com/repos/systems42-org/systems42-dashboard/releases/latest"
LOCAL_IMAGE="systems42-dashboard:local"
# One container per wiki, so two wikis on one machine do not replace each other.
# The folder name alone is not enough: ~/a/wiki and ~/b/wiki would share it.
# So the name ends in a checksum of the wiki's path (cksum is POSIX).
LEGACY_NAME="systems42-dashboard-$(basename "$ROOT" | tr -c 'A-Za-z0-9_.\n-' '-')"
NAME="$LEGACY_NAME-$(printf '%08x' "$(printf '%s' "$ROOT" | cksum | cut -d ' ' -f 1)")"
PORT="${DASH_PORT:-8080}"
URL="http://localhost:$PORT"

die() { echo "✗ $*" >&2; exit 1; }

# Sets ENGINE: DASH_ENGINE, else the installed one of Docker and Podman. With
# both installed, the one that answers, Docker first. Fails when there is none.
find_engine() {
  if [ -n "${DASH_ENGINE:-}" ]; then
    ENGINE="$DASH_ENGINE"
    command -v "$ENGINE" >/dev/null 2>&1
    return
  fi
  if ! command -v docker >/dev/null 2>&1; then
    ENGINE=podman
    command -v podman >/dev/null 2>&1
    return
  fi
  ENGINE=docker
  command -v podman >/dev/null 2>&1 || return 0
  OTHER_ENGINE=podman
  if ! docker ps >/dev/null 2>&1 && podman ps >/dev/null 2>&1; then
    ENGINE=podman
    OTHER_ENGINE=docker
  fi
}

# Stops with a message when no engine is installed, or when it does not answer.
need_engine() {
  local said
  if ! find_engine; then
    [ -z "${DASH_ENGINE:-}" ] || die "DASH_ENGINE names $ENGINE, which is not installed or not on PATH."
    die "Neither Docker nor Podman is installed or on PATH. You need one of three:
  Docker  https://docs.docker.com/get-docker/
  Podman  https://podman.io/docs/installation
  uv      https://docs.astral.sh/uv/ and then start with ./sys42/dashboard.sh uv"
  fi
  said="$("$ENGINE" ps 2>&1 >/dev/null)" && return 0
  [ -z "$said" ] || echo "$said" >&2
  if [ -n "$OTHER_ENGINE" ]; then
    "$OTHER_ENGINE" ps 2>&1 >/dev/null | cat >&2 || true
    die "Docker and Podman are installed, but neither answers. Start one of them. Podman on macOS: podman machine start"
  elif is_podman; then
    die "Podman does not answer. On macOS, start its machine: podman machine start"
  fi
  die "$ENGINE does not answer. Is it running?"
}

# Asks the program, not its name: podman-docker installs Podman as `docker`.
is_podman() {
  case "$("$ENGINE" --version 2>/dev/null)" in *[Pp]odman*) return 0 ;; esac
  return 1
}

# Runs the engine. `run` gets what Podman needs on Linux to read the mounted
# folders, and what changes nothing elsewhere:
# - keep-id: with --user, the calling user keeps its number in a container
#   without root. Without --user it would take root away inside the container.
# - label=disable: SELinux (Fedora, RHEL) otherwise denies the mount. The other
#   way, the :z option, would relabel the files of the wiki.
engine() {
  if [ "${1:-}" = run ] && is_podman; then
    shift
    # - pasta:-4: Podman without root on Linux otherwise accepts IPv6 connections,
    #   where the dashboard does not listen, and resets them. `localhost` is
    #   IPv6 first there. The answer "true pasta false" means: no root, the network
    #   program pasta, and not a virtual machine as on macOS.
    case " $* " in
      *" -p "*)
        if [ "$("$ENGINE" info -f '{{.Host.Security.Rootless}} {{.Host.RootlessNetworkCmd}} {{.Host.ServiceIsRemote}}' 2>/dev/null)" = "true pasta false" ]; then
          set -- --network pasta:-4 "$@"
        fi ;;
    esac
    case " $* " in *" --user "*) export PODMAN_USERNS="${PODMAN_USERNS:-keep-id}" ;; esac
    "$ENGINE" run --security-opt label=disable "$@"
  else
    "$ENGINE" "$@"
  fi
}

# Launchers before the checksum named the container after the folder only.
# A container under that name is this wiki's only if it mounts this wiki:
# another wiki in a folder of the same name may own it.
legacy_is_ours() {
  local src
  src="$("$ENGINE" inspect -f '{{range .Mounts}}{{if eq .Destination "/repo"}}{{.Source}}{{end}}{{end}}' "$LEGACY_NAME" 2>/dev/null)" || return 1
  [ -n "$src" ] && { [ "$src" = "$ROOT" ] || [ "$src" = "$(cd "$ROOT" && pwd -P)" ]; }
}

# Remove this wiki's container, and its container under the old name.
remove_container() {
  if legacy_is_ours; then "$ENGINE" rm -f "$LEGACY_NAME" >/dev/null 2>&1 || true; fi
  if [ -n "$OTHER_ENGINE" ]; then "$OTHER_ENGINE" rm -f "$NAME" >/dev/null 2>&1 || true; fi
  "$ENGINE" rm -f "$NAME" >/dev/null 2>&1
}

# Whether the container $2 runs in the engine $1.
is_running() {
  [ "$("$1" inspect -f '{{.State.Running}}' "$2" 2>/dev/null)" = "true" ]
}

# Removes the container $2 of the engine $1, also one that stopped by itself.
# Sets STOPPED if it was running. The engine's answer to `rm` decides: one that
# no longer answers says nothing about the container.
stop_container() {
  local said running=""
  if is_running "$1" "$2"; then running=1; fi
  if said="$("$1" rm -f "$2" 2>&1 >/dev/null)"; then
    [ -z "$running" ] || STOPPED=1
  elif [ -n "$running" ]; then
    die "The dashboard could not be stopped, container $2: $said"
  fi
}

# Stops with a message when a container in one of the given engines holds the port.
refuse_held_port() {
  local candidate holder owner
  for candidate in "$@"; do
    [ -n "$candidate" ] || continue
    # Ports reads "0.0.0.0:8080->8000/tcp, [::]:8080->8000/tcp". Podman's `ps`
    # has no filter for a published port.
    holder="$("$candidate" ps --format '{{.Names}} {{.Ports}}' 2>/dev/null \
      | awk -v port=":$PORT->" '{ for (i = 2; i <= NF; i++) if (!found && index($i, port) && $i ~ /\/tcp/) found = $1 } END { print found }')" || true
    case "$holder" in
      "") continue ;;
      systems42-dashboard-*) owner="the dashboard of another wiki, container $holder.
  Stop it: ./sys42/dashboard.sh down in that wiki, or $candidate stop $holder." ;;
      *) owner="the container $holder.
  Stop it: $candidate stop $holder." ;;
    esac
    die "Port $PORT is already in use by $owner Or set DASH_PORT to another port."
  done
}

# Stops with a message: the port is in use, by a container or anything else.
# Without an engine (uv) it names no container.
port_in_use() {
  refuse_held_port "$ENGINE" "$OTHER_ENGINE"
  die "Port $PORT is already in use. Is a dashboard still running? Stop it: Ctrl+C in the terminal of a uv start, ./sys42/dashboard.sh down in its own wiki for a start with Docker or Podman, or close its browser tabs. Or set DASH_PORT to another port."
}

# The release this wiki names: the value of `dashboard_version:`, without quotes.
wiki_version() {
  sed -n 's/^dashboard_version:[[:space:]]*"\{0,1\}\([^"#[:space:]]*\).*/\1/p' "$CONFIG" | head -n 1
}

# The host's LAN address, for the QR code on the home page.
lan_ip() {
  if command -v ipconfig >/dev/null 2>&1; then
    ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || true
  elif command -v hostname >/dev/null 2>&1; then
    hostname -I 2>/dev/null | awk '{print $1}' || true
  fi
}

# Up to 30 s until the dashboard answers, so the browser never opens on an error page.
wait_for_dashboard() {
  local tries=60
  command -v curl >/dev/null 2>&1 || return 0
  while [ "$tries" -gt 0 ]; do
    curl -sf --max-time 1 -o /dev/null "$URL/" && return 0
    is_running "$ENGINE" "$NAME" || return 1
    tries=$((tries - 1))
    sleep 0.5
  done
  return 1
}

# The image of the release this wiki names; `local` builds it from the code here.
release_image() {
  local version
  version="$(wiki_version)"
  [ -n "$version" ] || die "sys42/sys42.yaml names no dashboard release. Run ./sys42/dashboard.sh update, or set dashboard_version: yourself."
  if [ "$version" = "local" ]; then
    [ -f "$DEV_DIR/Dockerfile" ] || die "dashboard_version: local needs the dashboard code in dashboard/."
    "$ENGINE" build -q -t "$LOCAL_IMAGE" "$DEV_DIR" >/dev/null
    echo "$LOCAL_IMAGE"
  else
    "$ENGINE" image inspect "$IMAGE_REPO:$version" >/dev/null 2>&1 || "$ENGINE" pull "$IMAGE_REPO:$version" >&2
    echo "$IMAGE_REPO:$version"
  fi
}

cmd="${1:-up}"
# Needs no wiki: the scripts of the dashboard's repository ask for the engine.
if [ "$cmd" = engine ]; then
  shift
  need_engine
  if [ $# -eq 0 ]; then echo "$ENGINE"; else engine "$@"; fi
  exit
fi
if [ ! -f "$CONFIG" ] && [ -f "$ROOT/_system/wiki.yaml" ]; then
  die "This wiki still has the layout from before Systems42 0.8 (_system/, wiki/, raw/), and this launcher reads sys42/.
  Move it with sys42/method/scripts/migrate-layout.py from a current Systems42 checkout."
fi
[ -f "$CONFIG" ] || die "This is not a Systems42 wiki: sys42/sys42.yaml is missing in $ROOT."

case "$cmd" in
  up)
    need_engine
    version="$(wiki_version)"
    [ -n "$version" ] || die "sys42/sys42.yaml names no dashboard release. Run ./sys42/dashboard.sh update, or set dashboard_version: yourself."
    if [ "$version" = "local" ]; then
      [ -f "$DEV_DIR/Dockerfile" ] || die "dashboard_version: local needs the dashboard code in dashboard/."
      image="$LOCAL_IMAGE"
      "$ENGINE" build -q -t "$image" "$DEV_DIR" >/dev/null
    else
      image="$IMAGE_REPO:$version"
      "$ENGINE" image inspect "$image" >/dev/null 2>&1 || "$ENGINE" pull "$image"
    fi
    # Footer time in the host's zone: containers default to UTC.
    if [ -z "${TZ:-}" ] && [ -L /etc/localtime ]; then
      TZ="$(readlink /etc/localtime | sed 's#.*/zoneinfo/##')"
    fi
    ip="$(lan_ip 2>/dev/null || true)"
    public="${DASH_PUBLIC_URL:-http://${ip:-localhost}:$PORT}"
    remove_container || true
    # Before the start, not only after it failed: on macOS a `podman run` with
    # keep-id that fails on the port cuts off the container that holds it.
    # Only this engine: the other one may run on another host.
    refuse_held_port "$ENGINE"
    # One mount: sys42/, read-only, at the place it has in the repository.
    # The dashboard reads nothing else and writes nothing (FR-046, meta DR-049).
    # The container runs as the calling user, not as root.
    failed=0
    said="$(engine run -d --name "$NAME" -p "$PORT:8000" \
      --user "$(id -u):$(id -g)" \
      -e TZ="${TZ:-UTC}" -e DASH_PUBLIC_URL="$public" \
      ${DASH_NO_SHUTDOWN:+-e DASH_NO_SHUTDOWN="$DASH_NO_SHUTDOWN"} \
      -v "$ROOT/sys42:/repo/sys42:ro" \
      "$image" 2>&1 >/dev/null)" || failed=$?
    # Docker: "port is already allocated" or "address already in use".
    # Podman: "address already in use", its machine also "proxy already running".
    if [ "$failed" -ne 0 ] \
        && grep -Eiq 'address already in use|port is already allocated|proxy already running' <<<"$said"; then
      # The engine keeps the container it could not start. After other errors
      # nothing is removed: the name may belong to a start at the same time.
      remove_container || true
      port_in_use
    fi
    [ -z "$said" ] || printf '%s\n' "$said" >&2
    [ "$failed" -eq 0 ] || exit "$failed"
    if ! wait_for_dashboard; then
      echo "✗ The dashboard did not start. Last log lines:" >&2
      "$ENGINE" logs --tail 25 "$NAME" >&2 || true
      exit 1
    fi
    echo "✓ Dashboard $version running at $URL"
    echo "✓ Others in the room: $public (QR on the home page, /join to project it)"
    if [ -z "${DASH_NO_BROWSER:-}" ]; then
      if command -v open >/dev/null 2>&1; then open "$URL"
      elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$URL"
      fi
    fi
    ;;
  check-diagrams)
    need_engine
    image="$(release_image)"
    # The repository read-only, as for the dashboard. PlantUML runs in its
    # sandbox, without network (#250).
    engine run --rm --network none --user "$(id -u):$(id -g)" \
      -v "$ROOT/sys42:/repo/sys42:ro" "$image" python check_diagrams.py /repo
    ;;
  down)
    need_engine
    STOPPED=""
    stop_container "$ENGINE" "$NAME"
    if [ -n "$OTHER_ENGINE" ]; then stop_container "$OTHER_ENGINE" "$NAME"; fi
    if legacy_is_ours; then stop_container "$ENGINE" "$LEGACY_NAME"; fi
    if [ -n "$STOPPED" ]; then
      echo "✓ Dashboard stopped."
    else
      echo "… No dashboard was running for this wiki in a container. A uv start stops with Ctrl+C in its terminal."
    fi
    ;;
  logs)
    need_engine
    # The container may run in the second engine, started while this one was off.
    if [ -n "$OTHER_ENGINE" ] && ! "$ENGINE" inspect "$NAME" >/dev/null 2>&1 \
        && "$OTHER_ENGINE" inspect "$NAME" >/dev/null 2>&1; then
      ENGINE="$OTHER_ENGINE"
    fi
    if ! "$ENGINE" inspect "$NAME" >/dev/null 2>&1 && legacy_is_ours; then
      "$ENGINE" logs -f "$LEGACY_NAME"
    else
      "$ENGINE" logs -f "$NAME"
    fi
    ;;
  update)
    command -v curl >/dev/null 2>&1 || die "update needs curl."
    newest="$(curl -fsSL "$LATEST_RELEASE" | sed -n 's/.*"tag_name"[[:space:]]*:[[:space:]]*"v\{0,1\}\([^"]*\)".*/\1/p' | head -n 1)"
    [ -n "$newest" ] || die "Could not find the newest release at $LATEST_RELEASE."
    current="$(wiki_version)"
    if [ "$current" = "$newest" ]; then
      echo "✓ This wiki already names the newest release, $newest."
      exit 0
    fi
    # The launcher writes this one line, not the dashboard (CON-002).
    line="dashboard_version: \"$newest\"  # the dashboard release this wiki uses, quoted"
    tmp="$(mktemp)"
    if grep -q '^#\{0,1\}[[:space:]]*dashboard_version:' "$CONFIG"; then
      awk -v line="$line" '!done && /^#?[[:space:]]*dashboard_version:/ { print line; done = 1; next } { print }' "$CONFIG" > "$tmp"
    else
      { cat "$CONFIG"; echo "$line"; } > "$tmp"
    fi
    cat "$tmp" > "$CONFIG"
    rm -f "$tmp"
    echo "✓ sys42/sys42.yaml now names dashboard $newest (was: ${current:-none}). Start it with ./sys42/dashboard.sh."
    ;;
  clean)
    # Only what a start rebuilds. A pulled release image stays: other wikis
    # on this machine may use it. No volumes: the mounts are the content.
    if find_engine && remove_container; then
      "$ENGINE" rmi "$LOCAL_IMAGE" >/dev/null 2>&1 || true
      echo "✓ Container removed."
    else
      echo "… No container engine reachable: container left in place." >&2
    fi
    rm -rf "$DEV_DIR/.venv"
    # Human-owned content and git's own files are not searched at all.
    (cd "$ROOT" && find . \( -path ./.git -o -path ./sys42/spec -o -path ./sys42/custom \
        -o -path ./docs -o -path ./sandbox \) -prune \
        -o \( -type d -name __pycache__ -o -type f -name .DS_Store \) -exec rm -rf {} +)
    echo "✓ Removed caches and .DS_Store. sys42/spec/ and sys42/custom/ untouched."
    ;;
  uv)
    # The same dashboard without a container (FR-054). uv fetches Python and
    # the wheel of the release this wiki names. It runs in the foreground:
    # Ctrl+C stops it, and so does closing the last browser tab (FR-050).
    command -v uv >/dev/null 2>&1 || die "uv is not installed or not on PATH. Install it: https://docs.astral.sh/uv/getting-started/installation/"
    version="$(wiki_version)"
    [ -n "$version" ] || die "sys42/sys42.yaml names no dashboard release. Run ./sys42/dashboard.sh update, or set dashboard_version: yourself."
    if [ "$version" = "local" ]; then
      [ -f "$DEV_DIR/cli.py" ] || die "dashboard_version: local needs the dashboard code in dashboard/."
      run=(uv run --quiet --no-project --python 3.12 --with-requirements "$DEV_DIR/requirements.txt" python "$DEV_DIR/cli.py")
    else
      wheel="${DASH_WHEEL:-$RELEASE_FILES/v$version/systems42_dashboard-$version-py3-none-any.whl}"
      # A release that uv has fetched before starts without network.
      if ! uv tool run --quiet --offline --python 3.12 --from "$wheel" systems42-dashboard --version >/dev/null 2>&1; then
        echo "→ First start of dashboard $version with uv: fetching it…"
        uv tool run --python 3.12 --from "$wheel" systems42-dashboard --version >/dev/null \
          || die "uv could not fetch dashboard $version from $wheel.
  The first start needs network. Releases up to 0.12.0 have no package for uv: ./sys42/dashboard.sh update names the newest release."
      fi
      run=(uv tool run --quiet --offline --python 3.12 --from "$wheel" systems42-dashboard)
    fi
    # Without this check the wait below would get its answer from a dashboard
    # that runs already, and report a start that failed.
    if command -v curl >/dev/null 2>&1 && curl -s --max-time 1 -o /dev/null "$URL/"; then
      port_in_use
    fi
    ip="$(lan_ip 2>/dev/null || true)"
    public="${DASH_PUBLIC_URL:-http://${ip:-localhost}:$PORT}"
    # `exec` below turns this shell into the server, under the same process
    # number. This helper waits up to 30 s for the answer, as long as that
    # process lives, then opens the browser.
    server=$$
    (
      command -v curl >/dev/null 2>&1 || exit 0
      tries=60
      while [ "$tries" -gt 0 ]; do
        kill -0 "$server" 2>/dev/null || exit 0
        if curl -sf --max-time 1 -o /dev/null "$URL/"; then
          echo "✓ Dashboard $version running at $URL (uv, no container). Ctrl+C stops it."
          echo "✓ Others in the room: $public (QR on the home page, /join to project it)"
          if [ -z "${DASH_NO_BROWSER:-}" ]; then
            if command -v open >/dev/null 2>&1; then open "$URL"
            elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$URL"
            fi
          fi
          exit 0
        fi
        tries=$((tries - 1))
        sleep 0.5
      done
    ) &
    REPO_DIR="$ROOT" DASH_PORT="$PORT" DASH_PUBLIC_URL="$public" exec "${run[@]}"
    ;;
  *)
    # The dashboard's own repository has more commands.
    if [ -x "$DEV_DIR/dev.sh" ]; then
      exec "$DEV_DIR/dev.sh" "$@"
    fi
    echo "Unknown command: $cmd" >&2
    echo "Usage: ./sys42/dashboard.sh [up|down|logs|update|clean|uv|check-diagrams|engine]" >&2
    exit 2
    ;;
esac
