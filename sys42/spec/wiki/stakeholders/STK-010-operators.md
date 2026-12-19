---
id: STK-010
type: stakeholder
title: Operators
status: draft
created: 2026-11-10
updated: 2026-12-19
sources: ["[[SRC-001-stakeholders-of-the-systems42-dashboard]]", "[[SRC-002-grilling-session-on-stakeholders]]", "[[SRC-036-grilling-session-on-running-without-a-container-engine]]", "[[SRC-066-podman-next-to-docker-and-windows-from-day-1]]"]
related: ["[[STK-023-keyholder]]", "[[STK-012-maintainers]]", "[[ISS-001-who-holds-the-keys-in-parallel-work]]", "[[FR-054-a-start-without-a-container-engine]]", "[[FR-077-start-the-dashboard-with-docker-or-podman]]", "[[FR-078-start-the-dashboard-on-windows]]"]
tags: ["stakeholder"]
aliases: ["People who run the dashboard", "People who set up a project wiki"]
role: Person who sets up a project wiki and runs its dashboard
influence: low
interest: medium
provides: ["start and stop"]
receives: ["the running dashboard", "its address and QR code"]
nature: person
context-role: Operator
---

# Operators

**Snapshot.** Operators set up a project wiki and give it its name, tagline and About page. They start, stop and clean up the dashboard (`./sys42/dashboard.sh`, with `down` and `clean`). Whoever starts it is usually the [[STK-023-keyholder|Keyholder]].

**Goals.**
- Start and stop the dashboard reliably, with Docker, with Podman or without a container engine.

**Concerns / pains.**
- On a workshop laptop, Docker may not start.
- Some projects run on machines without Docker and use Podman, and some work on Windows machines ([[SRC-066-podman-next-to-docker-and-windows-from-day-1]]).
- Inside a virtual machine, no container engine runs ([[SRC-036-grilling-session-on-running-without-a-container-engine]]).
