---
id: SRC-068
type: source
title: "Dashboard notes: visualization of the roadmap"
status: captured
created: 2026-12-23
updated: 2026-12-23
tags: [source]
source-type: document
origin: archive/captured/dashboard-notes-visualization.md
captured: 2026-12-23
sha256: fd9280d67f2370a53e30f0fe92ce0f492cb653d1f5073beaf304f0385ce7f428
captured-pages: ["[[FR-080-see-the-progress-of-each-roadmap-entry]]"]
---

# Dashboard notes: visualization of the roadmap

Note on showing the roadmap as cards with delivery progress, written by Claude Code from a conversation with Gernot Starke about [systems42#257](https://github.com/systems42-org/systems42/issues/257).

## Closing round
- Q1: Which priority does [[FR-080-see-the-progress-of-each-roadmap-entry]] get? → `Should`.
- Q2: Are the display and counting rules that Claude proposed right? → Yes, all five: open work first and implemented requirements folded away; building blocks and epics listed but not counted; "No delivery record" for a requirement without a delivery status, and no progress in a wiki without any; no card for a deprecated entry; a target without a page shown by name and marked as not found.
- Q3: Does [[FR-048-show-the-delivery-status-of-a-requirement]] still have an open point? → No, the badge and the filter are built. Its `delivery` stays empty until Implement verifies it.

## Decisions in the opening round
- The cards are for readers in general ([[STK-001-readers]]). They answer what is left before a roadmap entry is delivered.
- The cards are a story of their own, not an extension of [[FR-071-browse-roadmap-entries-in-delivery-order]].
- A use-case slice counts as implemented only once its whole use case is implemented.
- The period board and the dependency graph get no requirement for now. The Gantt chart, the timeline and the matrix stay in the note only.
