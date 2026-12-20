---
id: SRC-066
type: source
title: Podman next to Docker, and Windows from day 1
status: captured
created: 2026-12-19
updated: 2026-12-19
tags: [source]
source-type: document
origin: archive/captured/podman-next-to-docker-and-windows-from-day-1.md
captured: 2026-12-19
sha256: 96edf11f92ce4c329a8d2cbb50f5a5e34f6219f32224eb9cbdc32979bdd97b56
captured-pages: ["[[FR-077-start-the-dashboard-with-docker-or-podman]]", "[[FR-078-start-the-dashboard-on-windows]]", "[[DT-030-container-engine]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[QR-002-runs-alike-on-linux-and-macos]]", "[[DT-001-dashboard]]", "[[DT-025-docker]]", "[[DT-026-podman]]", "[[FR-029-the-dashboard-as-a-product]]", "[[FR-042-start-a-pinned-release-with-one-command]]", "[[FR-054-a-start-without-a-container-engine]]", "[[QR-004-the-wikis-content-stays-on-the-machine]]", "[[SOL-002-three-ways-to-run-the-dashboard]]", "[[SOL-005-local-and-offline-execution]]", "[[STK-010-operators]]", "[[ISS-006-other-container-engines-than-docker]]", "[[FR-059-downloads-on-the-website]]", "[[BB-001-python-dashboard]]", "[[BB-005-wiki-launcher]]", "[[BB-006-public-website-builder]]", "[[CC-001-tests-of-the-python-dashboard-are-plain-scripts]]"]
---

# Podman next to Docker, and Windows from day 1

GitHub issue [systems42-dashboard#297](https://github.com/systems42-org/systems42-dashboard/issues/297) by Gernot Starke, the answers they gave in a chat with Claude on 2026-12-18, and a test run with Podman on macOS.

## Closing round
- Q1: Does [[ISS-006-other-container-engines-than-docker]] keep its resolution "other engines work without a promise"? → No. Its resolution becomes option 3, "Podman is tested and supported", and it stays resolved.
- Q2: Which priority does [[QR-002-runs-alike-on-linux-and-macos]] get, now that two `Must` requirements are checked against it? → `must`.
- Q3: Do the make targets of the dashboard's repository have to work on Windows? → No. On Windows only the launcher's commands count. The make targets count on macOS and Linux.
- Q4: Does [[FR-059-downloads-on-the-website]] name the three systems and Podman now, or only with the release that delivers each? → Now. Peter Gerstbach has tested Windows, Gernot Starke will too, and both are sure enough that it works.

## Decisions in the opening round
- Day 1 is the first release of the Systems42 starter kit. Podman lands in the next release of the dashboard, Windows in the one after. Both requirements are `Must`.
- "Supported" means that the launcher's commands and the make targets have run with that engine on that system for the release, and a failure blocks the release. CI checks Linux on every push. A person checks macOS and Windows before each minor release, not before a patch release.
- The container image is the primary form. Docker and Podman are equal engines for it.
