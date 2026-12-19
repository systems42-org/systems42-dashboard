---
id: FR-077
type: functional-requirement
title: Start the dashboard with Docker or Podman
status: draft
created: 2026-12-19
updated: 2026-12-19
sources: ["[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[QR-002-runs-alike-on-linux-and-macos]]", "[[FR-042-start-a-pinned-release-with-one-command]]", "[[FR-054-a-start-without-a-container-engine]]", "[[FR-063-manage-development-with-make]]", "[[FR-078-start-the-dashboard-on-windows]]", "[[DT-030-container-engine]]", "[[DT-025-docker]]", "[[DT-026-podman]]", "[[ISS-006-other-container-engines-than-docker]]"]
tags: ["functional-requirement", "product"]
stereotype: agile
level: feature
parent: ["[[FR-029-the-dashboard-as-a-product]]"]
building-blocks: ["[[BB-005-wiki-launcher]]", "[[BB-006-public-website-builder]]"]
priority: Must
lane: backbone
order: 77
goal: ["[[GOAL-008-one-way-into-every-systems42-wiki]]"]
delivery:
delivery-checked:
---

# Start the dashboard with Docker or Podman

## Story

As a [[STK-010-operators|person who runs the dashboard]] on a machine without Docker I want **the launcher to start the dashboard with Podman, without any setting**, so that **my team uses Systems42 on the machines it has**.

**PROBLEM / GOAL**

- **Why.** Some projects that use Systems42 run on machines where Docker is not installed and Podman is.
- **Either engine.** Every launcher command that uses a container works with Docker and with Podman ([[DT-030-container-engine]]): start, stop, logs, clean and the diagram check ([[FR-042-start-a-pinned-release-with-one-command]]).
- **No configuration.** The launcher finds the engine itself. With one engine installed, it uses that one. With both installed, it uses the one that answers, Docker first. `DASH_ENGINE` names an engine and overrides the search.
- **A clear message.** With no engine installed, the launcher names the three things of which a person needs one: Docker, Podman or uv ([[CON-003-docker-is-the-supported-way-to-run-it]]).
- **The make targets too.** Every target of the `Makefile` in the dashboard's repository works with either engine and is called as before ([[FR-063-manage-development-with-make]]).
- **Documented.** `docs/INSTALL.md` says that a person needs one of Docker, Podman or uv. It names every setting that Podman needs on Linux.
- **Order.** macOS comes first, Linux second. Windows is [[FR-078-start-the-dashboard-on-windows]].
- **When.** In the next release of the dashboard, before the first release of the Systems42 starter kit.

**Success metric(s).** On a macOS machine with Podman and without Docker, `./sys42/dashboard.sh`, its commands `down`, `logs`, `clean` and `check-diagrams`, and every make target work without `DASH_ENGINE` or any other setting. On a Linux machine with Podman, they work with the settings that `docs/INSTALL.md` names. On a machine with Docker, every command behaves as before.

**Scope.** in: the launcher, the scripts behind the make targets, `docs/INSTALL.md` · out: Windows ([[FR-078-start-the-dashboard-on-windows]]), engines other than Docker and Podman, the start without a container engine ([[FR-054-a-start-without-a-container-engine]]).

## Hierarchy

- **Parent:** see `parent:`.
- **Children:** none.

> [!note] Open points
> - Podman on Linux is not tested. Which settings it needs is not known.
