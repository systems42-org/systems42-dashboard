---
id: DT-001
type: domain-term
title: Dashboard
status: draft
created: 2026-11-22
updated: 2026-12-19
sources: ["[[SRC-050-domain-terms-of-the-dashboard]]", "[[SRC-064-dropping-the-go-and-macos-apps]]", "[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[DT-002-systems42-wiki]]", "[[DT-025-docker]]", "[[DT-027-uv]]", "[[DT-007-release]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[CON-002-dashboard-never-writes-to-the-wiki]]", "[[DT-026-podman]]", "[[DT-030-container-engine]]"]
tags: [domain-term]
aliases: ["Systems42 dashboard"]
bounded-context: Systems42 dashboard
agreed: false
---

# Dashboard

**Definition.** The read-only program that shows a [[DT-002-systems42-wiki|Systems42 wiki]] in a browser. It comes in two forms: a container image, which [[DT-025-docker|Docker]] or [[DT-026-podman|Podman]] runs, and a [[DT-027-uv|uv]] start.
