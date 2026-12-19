---
id: FR-078
type: functional-requirement
title: Start the dashboard on Windows
status: draft
created: 2026-12-19
updated: 2026-12-19
sources: ["[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[QR-002-runs-alike-on-linux-and-macos]]", "[[FR-042-start-a-pinned-release-with-one-command]]", "[[FR-054-a-start-without-a-container-engine]]", "[[FR-077-start-the-dashboard-with-docker-or-podman]]", "[[FR-063-manage-development-with-make]]"]
tags: ["functional-requirement", "product"]
stereotype: agile
level: feature
parent: ["[[FR-029-the-dashboard-as-a-product]]"]
building-blocks: ["[[BB-005-wiki-launcher]]"]
priority: Must
lane: backbone
order: 78
goal: ["[[GOAL-008-one-way-into-every-systems42-wiki]]"]
delivery:
delivery-checked:
---

# Start the dashboard on Windows

## Story

As a [[STK-010-operators|person who runs the dashboard]] on a Windows machine I want **to start the release my wiki names on Windows**, so that **my team uses Systems42 on the machines it has**.

**PROBLEM / GOAL**

- **Why.** Projects that use Systems42 work on Windows machines.
- **One of three.** A person installs Docker, Podman or uv and starts the dashboard ([[CON-003-docker-is-the-supported-way-to-run-it]], [[FR-077-start-the-dashboard-with-docker-or-podman]], [[FR-054-a-start-without-a-container-engine]]).
- **The same dashboard.** The same release shows the same pages as on macOS and Linux ([[QR-002-runs-alike-on-linux-and-macos]]).
- **When.** In the release after [[FR-077-start-the-dashboard-with-docker-or-podman]], before the first release of the Systems42 starter kit.

**Success metric(s).** On a Windows machine with one of Docker, Podman or uv, one command shows the dashboard in the release the wiki names. Started a second time without network, the dashboard still comes up.

**Scope.** in: starting, stopping and updating the dashboard in a wiki on Windows · out: installing Docker, Podman or uv, the make targets of the dashboard's repository ([[FR-063-manage-development-with-make]]).

## Hierarchy

- **Parent:** see `parent:`.
- **Children:** none.

> [!note] Open points
> - How a person starts the launcher on Windows is not decided. `sys42/dashboard.sh` is a Bash script, which Windows does not run by itself.
> - The Starter Kit is tested on Windows ([systems42#87](https://github.com/systems42-org/systems42/issues/87)). Whether that test started the dashboard, and with which engine, is not recorded.
