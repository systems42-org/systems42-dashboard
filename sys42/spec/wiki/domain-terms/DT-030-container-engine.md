---
id: DT-030
type: domain-term
title: Container engine
status: draft
created: 2026-12-19
updated: 2026-12-19
sources: ["[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[DT-025-docker]]", "[[DT-026-podman]]", "[[DT-027-uv]]", "[[DT-001-dashboard]]", "[[FR-077-start-the-dashboard-with-docker-or-podman]]"]
tags: [domain-term]
aliases: []
translations: {}
bounded-context: Technology
agreed: false
stereotype:
---

# Container engine

**Definition.** A program that runs the container image of the [[DT-001-dashboard|dashboard]]. The dashboard supports two, [[DT-025-docker|Docker]] and [[DT-026-podman|Podman]], alike.

**In context.** Starting a [[DT-007-release|release]] from its container image ([[FR-077-start-the-dashboard-with-docker-or-podman]]).

**Distinguish from.** [[DT-027-uv|uv]], which starts the dashboard without a container.
