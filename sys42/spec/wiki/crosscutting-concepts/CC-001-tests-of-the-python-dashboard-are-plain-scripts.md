---
id: CC-001
type: crosscutting-concept
title: Tests of the Python dashboard are plain scripts
status: draft
created: 2026-11-22
updated: 2026-12-19
sources: ["[[SRC-039-solution-strategy-of-the-dashboard]]", "[[SRC-040-grilling-session-on-the-solution-strategy]]", "[[SRC-044-building-blocks-of-the-systems42-dashboard]]", "[[SRC-045-grilling-session-on-context-and-building-blocks]]", "[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[SOL-002-three-ways-to-run-the-dashboard]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[FR-077-start-the-dashboard-with-docker-or-podman]]"]
tags: [crosscutting-concept]
category: development
applies-to: ["[[BB-001-python-dashboard]]"]
drivers: []
decisions: []
state: current
superseded-by:
---

# Tests of the Python dashboard are plain scripts

> follows [[arc42]] (section 8)

## Concept

- Each test of the Python dashboard is a Python script that runs on its own, without a test framework.
- One command, `./sys42/dashboard.sh test`, runs all of them in a container, with Docker or Podman. A developer runs it on their machine, and it runs on every pull request.
- The concept applies to the Python dashboard only. Another implementation brings its own tests.
