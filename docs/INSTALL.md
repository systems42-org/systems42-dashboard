# Install, start and update the dashboard

The Systems42 dashboard shows a Systems42 wiki in the browser, read-only. It comes in two forms. Pick one. Both show the same pages.

| Form | You need | Runs on | Take it when |
|------|----------|---------|--------------|
| **Docker** | Docker | Linux, macOS | you have Docker anyway |
| **uv** | [uv](https://docs.astral.sh/uv/) | Linux, macOS | Docker cannot run, for example in a virtual machine |

Both start through the launcher script `sys42/dashboard.sh` and run exactly the release your wiki names.

The uv form exists from release 0.13.0 on. All downloads are on <https://dashboard.systems42.org/downloads/>.

## Before you start

The dashboard opens a Systems42 wiki only. That is a repository with a `sys42/` folder that holds `spec/wiki/`, `spec/raw/`, `sys42.yaml`, `method/metamodel/` and `method/anchors/`. It refuses any other folder and names what is missing. A wiki in the layout from before Systems42 0.8 (`_system/`, `wiki/`, `raw/` in the repository root) moves with `migrate-layout.py`; the launcher says how.

The dashboard reads nothing outside `sys42/`.

The dashboard never changes your wiki. After the first start it needs no network.

## Docker

### Install

1. Install [Docker](https://docs.docker.com/get-docker/) and start it.
2. In a terminal, go to the folder of your wiki.
3. Get the launcher, unless your wiki already has a `sys42/dashboard.sh`.
4. Name the newest release in your wiki.

Steps 3 and 4 as commands:

```sh
curl -fsSL -o sys42/dashboard.sh https://dashboard.systems42.org/downloads/dashboard.sh
chmod +x sys42/dashboard.sh
./sys42/dashboard.sh update
```

The last command writes one line to `sys42/sys42.yaml`, for example `dashboard_version: "0.26.0"`. Commit that file, so that everybody on the team runs the same release.

**Another container engine.** `DASH_ENGINE` names an engine that takes the same commands as Docker, for example `DASH_ENGINE=podman ./sys42/dashboard.sh`. This should work, but it is not tested.

### Start and stop

```sh
./sys42/dashboard.sh         # start, the browser opens at http://localhost:8080
./sys42/dashboard.sh down    # stop
```

The first start fetches the release, which takes a minute. Later starts take seconds.

### Update

```sh
./sys42/dashboard.sh update  # name the newest release in sys42/sys42.yaml
./sys42/dashboard.sh         # start it
```

Commit `sys42/sys42.yaml` again. To go back to an older release, set `dashboard_version:` to its number by hand and start again. A wiki in the `sys42/` layout needs 0.26.0 or newer.

### Remove

`./sys42/dashboard.sh down` stops and removes the container. The fetched release stays on the machine for other wikis. Remove it with `docker rmi ghcr.io/systems42-org/dashboard:<release>`.

## uv

### Install

1. Install uv, see <https://docs.astral.sh/uv/getting-started/installation/>. You do not need to install Python: uv fetches it.
2. Get the launcher and name a release, as in steps 2 to 4 for Docker. The release must be 0.26.0 or newer.

### Start and stop

```sh
./sys42/dashboard.sh uv      # start, the browser opens at http://localhost:8080
```

The dashboard runs in this terminal. Stop it with Ctrl+C. It also stops by itself when you close its last browser tab.

The first start of a release needs network, because uv fetches Python 3.12, the dashboard and its libraries. Later starts work offline.

### Update

```sh
./sys42/dashboard.sh update  # name the newest release in sys42/sys42.yaml
./sys42/dashboard.sh uv      # start it, the first time with network
```

### Remove

Nothing is installed in your wiki. uv keeps what it fetched in its cache. `uv cache clean` empties it.

## Check the release you run

The footer of every dashboard page shows the release. From a terminal:

```sh
grep dashboard_version sys42/sys42.yaml   # the release your wiki names
```

## When something does not work

| What you see | What to do |
|--------------|------------|
| "This is not a Systems42 wiki" | Start the launcher that sits in the wiki's `sys42/` folder, next to `sys42.yaml`. |
| "the layout from before Systems42 0.8" | Move the wiki with `migrate-layout.py`, as the message says. |
| "names no dashboard release" | Run `./sys42/dashboard.sh update`. |
| "docker is not installed or not on PATH" | Start Docker, set `DASH_ENGINE` to the engine you have, or use uv. |
| "Port 8080 is already in use" | Another dashboard is running. Stop it, or choose a port: `DASH_PORT=8081 ./sys42/dashboard.sh`. |
| "uv could not fetch dashboard" | The first start of a release needs network. Releases before 0.13.0 have no uv form: run `./sys42/dashboard.sh update`. |
| A phone in the room cannot open the QR code's address | Phone and computer must be in the same network. Set the address yourself: `DASH_PUBLIC_URL=http://<your-address>:8080 ./sys42/dashboard.sh`. |
