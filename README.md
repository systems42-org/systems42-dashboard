# Systems42 Dashboard: requirements wiki

[![systems42-dashboard: browse a systems42 spec: vision, requirements, architecture and open issues](docs/assets/social-preview.png)](https://dashboard.systems42.org/demo/)

This repository holds the **requirements** for the Systems42 dashboard: the
browsable, read-only view over a Systems42 requirements wiki. It is itself a
[Systems42](https://github.com/systems42-org) requirements wiki, structured along
[req42](https://req42.de), and it carries a copy of the dashboard it describes.
Everything here is written in English.

The dashboard code is in `dashboard/`. Here it is the subject of the requirements
and the viewer for them.

## The pattern

Everything Systems42 sits in `sys42/`. New sources (notes, drafts, transcripts) go
into the inbox, `sys42/spec/inbox/`. Once captured, they move unchanged to the
archive, `sys42/spec/archive/`. `sys42/spec/wiki/` holds
the structured, interlinked requirements (glossary, stakeholders, goals,
requirements, decisions, issues and more), written from those sources.
`sys42/method/` (its `AGENTS.md`, templates, anchors and metamodel) defines the
content types and conventions.

## Quick start

1. Start the dashboard with one of three programs:
   - **Docker or Podman:** `./sys42/dashboard.sh` (or `make dev`) starts the release that
     `dashboard_version:` in `sys42/sys42.yaml` names at
     `http://localhost:8080`. Set `local` there to build from the code in
     this repository.
   - **uv (no container):** `./sys42/dashboard.sh uv` (or `make uv`) starts the same
     pinned release with [uv](https://docs.astral.sh/uv/).
2. Open `sys42/` in Obsidian with **Open folder as vault**.
3. Point your agent at this folder. `AGENTS.md` leads to the rules in `sys42/method/AGENTS.md`; Claude Code reads
   it through `CLAUDE.md` and finds the skills in `.claude/skills/`.
4. To turn a file in `sys42/spec/inbox/` into wiki pages, ask for a capture
   (the `sys42-capture` skill).

Every step to install, start and update both: [`docs/INSTALL.md`](docs/INSTALL.md).
For the full walkthrough, see [`sys42/method/docs/GETTING-STARTED.md`](sys42/method/docs/GETTING-STARTED.md).
What changed in the method: [`CHANGELOG.md`](CHANGELOG.md).

## Public website (`dashboard.systems42.org`)

`site/` holds the public showcase, docs, downloads and static `/demo/` export, deployed from `site/_site/` by [`.github/workflows/site.yml`](.github/workflows/site.yml) using GitHub Actions Pages.

- `make site` builds the static site into `site/_site/` with Docker or Podman.
- `make site-show` / `make site-down` start and stop a local preview server in a container at `http://localhost:8090`.
- See [`site/README.md`](site/README.md) for switching the demo wiki (for example to `isaqb-atrium`).

## License

Code is under the MIT License, the method, the documentation and this wiki under CC BY-SA 4.0.

1. **Your content is yours**, also when it is written from our templates. You never have to publish it. We do not treat it as an adaptation.
2. **Change the method inside your organisation as you like.** Nothing has to be published.
3. **If you pass a changed method on to others**, name Systems42 and use the same license.

[LICENSE](LICENSE) says what to do when you pass files on. Third-party files retain their own licenses.
