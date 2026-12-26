# Install, start and update the dashboard

The Systems42 dashboard shows a Systems42 wiki in the browser, read-only. You need one of three programs: Docker, Podman or uv. All three show the same pages.

| You need one of | Runs on | Take it when |
|-----------------|---------|--------------|
| **[Docker](https://docs.docker.com/get-docker/)** | Linux, macOS | you have Docker anyway |
| **[Podman](https://podman.io/docs/installation)** | Linux, macOS | you have Podman, or cannot use Docker |
| **[uv](https://docs.astral.sh/uv/)** | Linux, macOS | no container engine can run, for example in a virtual machine |

All three start through the launcher script `sys42/dashboard.sh` and run exactly the release your wiki names.

The uv form exists from release 0.13.0 on. All downloads are on <https://dashboard.systems42.org/downloads/>.

## Before you start

The dashboard opens a Systems42 wiki only. That is a repository with a `sys42/` folder that holds `spec/wiki/`, `sys42.yaml`, `method/metamodel/` and `method/anchors/`. It refuses any other folder and names what is missing. A wiki in the layout from before Systems42 0.8 (`_system/`, `wiki/`, `raw/` in the repository root) moves with `migrate-layout.py`; the launcher says how.

The dashboard reads nothing outside `sys42/`.

The dashboard never changes your wiki. After the first start it needs no network.

## Docker or Podman

### Install

1. Install [Docker](https://docs.docker.com/get-docker/) or [Podman](https://podman.io/docs/installation) and start it. On macOS, Podman runs in a small virtual machine: `podman machine init` once, then `podman machine start`.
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

**Which one it uses.** The launcher finds the engine itself. If both are installed, it takes the one that runs, and Docker if both run. `./sys42/dashboard.sh engine` shows which one. To choose yourself, set `DASH_ENGINE`, for example `DASH_ENGINE=podman ./sys42/dashboard.sh`.

**Podman on Linux** needs no settings. The launcher starts it so that it can read your wiki without root (`--userns=keep-id`), with SELinux switched on (`--security-opt label=disable`, for this container only), and over IPv4 only (`--network pasta:-4`). Set `PODMAN_USERNS` to use another user mapping.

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

`./sys42/dashboard.sh down` stops and removes the container. The fetched release stays on the machine for other wikis. Remove it with `./sys42/dashboard.sh engine rmi ghcr.io/systems42-org/dashboard:<release>`.

## uv

### Install

1. Install uv, see <https://docs.astral.sh/uv/getting-started/installation/>. You do not need to install Python: uv fetches it.
2. Get the launcher and name a release, as in steps 2 to 4 above. The release must be 0.26.0 or newer.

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

## Keep your settings in a file

The launcher reads its `DASH_` variables also from an optional file `.env` in the root of your repository, next to the folder `sys42/`:

```
DASH_PORT=8090
DASH_NO_BROWSER=1
```

- One plain `NAME=value` per line. The file is read, not executed, so `$OTHER` and `$(command)` stay as they are.
- A variable that is set in the shell wins over the file.
- The launcher ignores every line that sets no `DASH_` variable. So it can share the file with another program.
- The file holds the settings of one machine. Add `.env` to your `.gitignore`.

The comment at the top of `sys42/dashboard.sh` lists the variables.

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
| "Neither Docker nor Podman is installed or on PATH" | Install one of them, or use uv. If you have just installed Podman, open a new terminal. |
| "does not answer", "neither answers" | Start Docker or Podman. Podman on macOS: `podman machine start`. |
| "unable to connect to Podman socket: knownhosts" | `~/.ssh/known_hosts` has a malformed line, which Podman does not accept. Correct the line that the message names. |
| "Port 8080 is already in use" | Usually another dashboard is running, perhaps that of another wiki. Stop it with `./sys42/dashboard.sh down` in its own wiki. If another program uses the port, choose a port: `DASH_PORT=8081 ./sys42/dashboard.sh`, or keep it in [a file](#keep-your-settings-in-a-file). |
| "uv could not fetch dashboard" | The first start of a release needs network. Releases before 0.13.0 have no uv form: run `./sys42/dashboard.sh update`. |
| A phone in the room cannot open the QR code's address | Phone and computer must be in the same network. Set the address yourself: `DASH_PUBLIC_URL=http://<your-address>:8080 ./sys42/dashboard.sh`. |
