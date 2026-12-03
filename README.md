# Systems42 Dashboard: requirements wiki

This repository holds the **requirements** for the Systems42 dashboard: the
browsable, read-only view over a Systems42 requirements wiki. It is itself a
[Systems42](https://github.com/systems42-org) requirements wiki, structured along
[req42](https://req42.de), and it carries a copy of the dashboard it describes.
Everything here is written in English.

The dashboard code under `_system/apps/dashboard/` was copied from the iSAQB
atrium wiki, where it is developed. Here it is the subject of the requirements
and the viewer for them.

## The pattern

`raw/` holds the sources: notes, drafts, transcripts. They are dropped in and
never edited. `wiki/` holds the structured, interlinked requirements (glossary,
stakeholders, goals, requirements, decisions, issues and more), written from those
sources. `AGENTS.md`, `_system/templates/`, `_system/anchors/` and `_system/metamodel/`
define the content types and conventions.

## Quick start

1. Start the dashboard in one of three ways:
   - **Docker:** `./dashboard.sh` (or `make dev`) starts the release that
     `dashboard_version:` in `_system/wiki.yaml` names at
     `http://localhost:8080`. Set `local` there to build from the code in
     this repository.
   - **uv (no Docker):** `./dashboard.sh uv` (or `make uv`) starts the same
     pinned release with [uv](https://docs.astral.sh/uv/).
   - **Desktop app (no Docker, uv or Python):** install **Systems42 Dashboard**
     from the release `.dmg` on macOS and open any Systems42 wiki folder (or run
     `make app-start` / `make app-bundle` in this repository). See
     [`docs/go-dashboard-requirements-summary.md`](docs/go-dashboard-requirements-summary.md).
2. Open this folder in Obsidian with **Open folder as vault**.
3. Point your agent at this folder. `AGENTS.md` holds the rules; Claude Code reads
   it through `CLAUDE.md` and finds the skills in `.claude/skills/`.
4. To turn a file in `raw/` into wiki pages, ask for a capture
   (`_system/workflows/capture.md`).

Every step to install, start and update each of the three: [`docs/INSTALL.md`](docs/INSTALL.md).
For the full walkthrough, see [`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md).
What changed in the method: [`CHANGELOG.md`](CHANGELOG.md).

## Public website (`dashboard.systems42.org`)

`site/` holds the public showcase, docs, downloads and static `/demo/` export, deployed from `site/_site/` by [`.github/workflows/site.yml`](.github/workflows/site.yml) using GitHub Actions Pages.

- `make site` builds the static site into `site/_site/` in Docker.
- `make site-show` / `make site-down` start and stop a local Docker preview server at `http://localhost:8090`.
- See [`site/README.md`](site/README.md) for switching the demo wiki (for example to `isaqb-atrium`).
