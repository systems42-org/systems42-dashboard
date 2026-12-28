---
id: FR-048
type: functional-requirement
title: Show the delivery status of a requirement
status: draft
created: 2026-11-19
updated: 2026-12-28
sources: ["[[SRC-034-dashboard-requirements-moved-from-meta]]", "[[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]", "[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-008-workshop-participants-and-facilitators]]", "[[GOAL-006-source-and-status-on-every-statement]]", "[[FR-080-see-the-progress-of-each-roadmap-entry]]", "[[FR-085-read-the-requirements-map]]", "[[FR-086-filter-the-requirements-map]]", "[[FR-090-read-a-requirement-on-its-own-page]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-081-see-the-requirements-as-a-whole]]"]
priority: Could
lane: backbone
order: 48
goal: ["[[GOAL-006-source-and-status-on-every-statement]]"]
delivery: implemented
delivery-checked: 2026-12-28T20:42:12+01:00
---

# Show the delivery status of a requirement

## Story

> follows [[user-story-format]], [[INVEST]]

As a [[STK-008-workshop-participants-and-facilitators|workshop facilitator]] I want **to see the delivery status of a requirement on its page and in the table of all requirements, and to filter the table by it**, so that **I see what is implemented, partial or outdated without opening each page**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- **Given** a requirement with a delivery status, **when** the reader opens its page, **then** a badge at the top shows the status and the day it was last checked.
- **Given** a wiki where at least one requirement has a delivery status, **then** the table on the functional requirements page has a column with the status.
- **Given** that table, **when** the reader filters it by a delivery status, **then** only the matching requirements are shown.
- **Given** a wiki where no requirement has a delivery status, **then** the table has neither the column nor the filter.

**Scope.** out: the delivery status in the requirements map ([[FR-085-read-the-requirements-map]], [[FR-086-filter-the-requirements-map]]) and on the roadmap ([[FR-080-see-the-progress-of-each-roadmap-entry]]).

## Hierarchy

- **Parent:** [[FR-081-see-the-requirements-as-a-whole]]
- **Children:** none.

> [!note] Open points
> None.

## History

> Moved from the Systems42 method wiki (meta FR-034) on 2026-11-19. Peter Gerstbach decided on 2026-11-19: a story under the story map, Could, depends on meta's Implement loop ([[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]). Peter Gerstbach decided on 2026-12-28: the text names the places that show the status, and the story stands under [[FR-081-see-the-requirements-as-a-whole]], because [[FR-047-see-the-requirements-as-a-story-map]] is only the map now.
