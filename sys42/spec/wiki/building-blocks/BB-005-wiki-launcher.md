---
id: BB-005
type: building-block
title: Wiki launcher
aliases: ["Wiki launcher and Make facade"]
status: draft
created: 2026-11-22
updated: 2026-12-19
sources: ["[[SRC-044-building-blocks-of-the-systems42-dashboard]]", "[[SRC-045-grilling-session-on-context-and-building-blocks]]", "[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[SOL-002-three-ways-to-run-the-dashboard]]", "[[STK-010-operators]]", "[[FR-063-manage-development-with-make]]"]
tags: [building-block]
parent: "[[CTX-001-systems42-dashboard-context]]"
drivers: ["[[GOAL-008-one-way-into-every-systems42-wiki]]", "[[FR-042-start-a-pinned-release-with-one-command]]", "[[FR-054-a-start-without-a-container-engine]]", "[[QR-002-runs-alike-on-linux-and-macos]]", "[[CON-002-dashboard-never-writes-to-the-wiki]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[FR-077-start-the-dashboard-with-docker-or-podman]]"]
decisions: ["[[DR-004-releases-are-container-images-pinned-per-wiki]]", "[[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]]"]
uses: ["[[BB-001-python-dashboard]]", "[[BB-002-uv-cli-and-package-wrapper]]", "[[EIF-001-systems42-wiki]]"]
location: "sys42/dashboard.sh"
state: current
superseded-by:
---

# Wiki launcher

> follows [[arc42]] (section 5, black box)

## Purpose / Responsibility

The one command-line entry point that ships into every Systems42 wiki: `sys42/dashboard.sh`. It reads `dashboard_version:` from `sys42/sys42.yaml` and starts that release with Docker or Podman, or with `uv` ([[FR-077-start-the-dashboard-with-docker-or-podman]]). It opens the browser and prints the LAN address for a workshop. It also stops the container, names the newest release in `dashboard_version:`, and removes what can be rebuilt without touching wiki content ([[FR-042-start-a-pinned-release-with-one-command]], [[FR-054-a-start-without-a-container-engine]]).

A wiki gets no `Makefile`: one in the root collides with a code repository's own, and it needs Make, which Windows lacks ([meta DR-049](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/decisions/DR-049-systems42-lives-in-one-visible-sys42-folder-with-method-spec.md)). Only the dashboard's own repository has a `Makefile`, which wraps this launcher and the development scripts ([[FR-063-manage-development-with-make]]).

## Interfaces

- **Provides:** `./sys42/dashboard.sh [up|down|logs|update|clean|uv|check-diagrams]` in every Systems42 wiki. In the dashboard's repository it hands `rebuild`, `local`, `test`, `version` and `publish` to `dashboard/dev.sh`.
- **Needs:** `sys42/sys42.yaml` from [[EIF-001-systems42-wiki]], and the container image of [[BB-001-python-dashboard]] (for `up`) or the release wheel of [[BB-002-uv-cli-and-package-wrapper]] (for `uv`).

## Quality / Performance

Runs alike on Linux and macOS, including macOS Bash 3.2 ([[QR-002-runs-alike-on-linux-and-macos]]). Mounts the wiki read-only into the container, and `clean` never touches `sys42/spec/` or `sys42/custom/` ([[CON-002-dashboard-never-writes-to-the-wiki]]).

## Open issues

None.
