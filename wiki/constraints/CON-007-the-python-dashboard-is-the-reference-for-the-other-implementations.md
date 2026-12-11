---
id: CON-007
type: constraint
title: The Python dashboard is the reference implementation
status: draft
created: 2026-11-22
updated: 2026-12-10
sources: ["[[SRC-039-solution-strategy-of-the-dashboard]]", "[[SRC-040-grilling-session-on-the-solution-strategy]]", "[[SRC-049-grilling-session-on-the-mac-native-app]]", "[[SRC-059-dropping-the-mac-native-app]]", "[[SRC-064-dropping-the-go-and-macos-apps]]"]
related: ["[[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[SOL-002-three-ways-to-run-the-dashboard]]"]
tags: [constraint]
category: organizational
---

# The Python dashboard is the reference implementation

**Constraint.** For what a page shows, the Python dashboard is the reference. A feature exists there before another implementation gets it. Where they differ, the Python dashboard is right.

**Rationale / origin.** Two implementations must show the same content ([[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]]). Gernot Starke named the Python dashboard as the reference ([[SRC-039-solution-strategy-of-the-dashboard]], [[SRC-040-grilling-session-on-the-solution-strategy]]).

**Impact.**
- On 2026-11-22 Gernot Starke set the three implementations, with Swift, as equal products and kept the Python dashboard as the reference ([[SRC-049-grilling-session-on-the-mac-native-app]]). On 2026-12-01 he dropped the Swift app ([[SRC-059-dropping-the-mac-native-app]]). On 2026-12-10 he dropped the Go app and kept this constraint ([[SRC-064-dropping-the-go-and-macos-apps]]).
