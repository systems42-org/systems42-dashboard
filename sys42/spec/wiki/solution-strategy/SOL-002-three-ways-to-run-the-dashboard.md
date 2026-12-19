---
id: SOL-002
type: solution-strategy
title: Two ways to run the dashboard
status: draft
created: 2026-11-22
updated: 2026-12-19
sources: ["[[SRC-039-solution-strategy-of-the-dashboard]]", "[[SRC-040-grilling-session-on-the-solution-strategy]]", "[[SRC-046-grilling-session-on-modularizing-the-solution-strategy]]", "[[SRC-049-grilling-session-on-the-mac-native-app]]", "[[SRC-059-dropping-the-mac-native-app]]", "[[SRC-064-dropping-the-go-and-macos-apps]]", "[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[BB-001-python-dashboard]]", "[[BB-002-uv-cli-and-package-wrapper]]", "[[BB-005-wiki-launcher]]", "[[FR-029-the-dashboard-as-a-product]]", "[[FR-042-start-a-pinned-release-with-one-command]]", "[[FR-054-a-start-without-a-container-engine]]", "[[FR-077-start-the-dashboard-with-docker-or-podman]]"]
tags: [solution-strategy]
drivers: ["[[GOAL-008-one-way-into-every-systems42-wiki]]", "[[QR-002-runs-alike-on-linux-and-macos]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[CON-007-the-python-dashboard-is-the-reference-for-the-other-implementations]]"]
decisions: ["[[DR-004-releases-are-container-images-pinned-per-wiki]]", "[[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]]"]
state: current
superseded-by:
---

# Two ways to run the dashboard

> follows [[arc42]] (section 4)

## Strategy

- **Same start on every machine** ([[GOAL-008-one-way-into-every-systems42-wiki]], [[QR-002-runs-alike-on-linux-and-macos]]) → a Flask application in a container image ([[BB-001-python-dashboard]]), run by Docker or Podman ([[FR-077-start-the-dashboard-with-docker-or-podman]]), is the primary form, pinned per wiki in `sys42/sys42.yaml` and started by [[BB-005-wiki-launcher]]. Decided in [[DR-004-releases-are-container-images-pinned-per-wiki]].
- **Run where no container engine starts** ([[FR-054-a-start-without-a-container-engine]], [[CON-003-docker-is-the-supported-way-to-run-it]]) → the same Python code ships as a release wheel wrapped for `uv` ([[BB-002-uv-cli-and-package-wrapper]]). Decided in [[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]].
