---
id: QR-002
type: quality-requirement
title: Runs alike on macOS, Windows and Linux
status: draft
created: 2026-11-13
updated: 2026-12-19
sources: ["[[SRC-019-the-dashboard-as-a-product]]", "[[SRC-020-grilling-session-on-the-dashboard-as-a-product]]", "[[SRC-036-grilling-session-on-running-without-a-container-engine]]", "[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[FR-029-the-dashboard-as-a-product]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[STK-008-workshop-participants-and-facilitators]]", "[[GOAL-008-one-way-into-every-systems42-wiki]]", "[[FR-054-a-start-without-a-container-engine]]", "[[FR-077-start-the-dashboard-with-docker-or-podman]]", "[[FR-078-start-the-dashboard-on-windows]]"]
tags: [quality-requirement]
aliases: ["Runs alike on Linux and macOS"]
dimensions: [flexible, operable]
priority: must
testable: true
---

# Runs alike on macOS, Windows and Linux

**Q42 dimensions.** Flexible, operable.

One release of the dashboard starts the same way and shows the same pages on macOS, on Windows and on Linux.

**Scenario (Q42 quality scenario).**  <!-- follows [[Q42]], https://quality.arc42.org -->
- **Source.** A [[STK-008-workshop-participants-and-facilitators|workshop participant]].
- **Stimulus.** Runs `./sys42/dashboard.sh`, or `./sys42/dashboard.sh uv` where no container engine runs, in a fresh starter kit on their own laptop.
- **Environment.** A clean macOS, Windows or Linux machine with Docker, Podman or uv installed, network available for the first start.
- **Response.** The dashboard starts and shows the wiki.
- **Measure.** That one command is the only step on every system. The same release and the same wiki give the same pages on all three, with Docker, with Podman and with uv ([[FR-077-start-the-dashboard-with-docker-or-podman]], [[FR-054-a-start-without-a-container-engine]]). Started a second time without network, the dashboard still comes up.
- **Supported.** An engine on a system is supported when the launcher's commands and the make targets have run with it for the release. On Windows only the launcher's commands count. A failure blocks the release. CI checks Linux on every push. A person checks macOS and Windows before each minor release, not before a patch release.

**Applies to.** [[FR-029-the-dashboard-as-a-product]] and its features.
**Tensions.** None known.

> [!note] History
> Raised by Gernot Starke on 2026-11-13 ([[SRC-019-the-dashboard-as-a-product]]). Windows dropped for now in question 4, no offline installation in question 6 ([[SRC-020-grilling-session-on-the-dashboard-as-a-product]]). The start with uv added on 2026-11-20 ([[SRC-036-grilling-session-on-running-without-a-container-engine]]).
