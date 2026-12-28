---
id: FR-048
type: functional-requirement
title: Show the delivery status of a requirement
status: draft
created: 2026-11-19
updated: 2026-12-28
sources: ["[[SRC-034-dashboard-requirements-moved-from-meta]]", "[[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]", "[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-008-workshop-participants-and-facilitators]]", "[[GOAL-006-source-and-status-on-every-statement]]", "[[FR-047-see-the-requirements-as-a-story-map]]"]
tags: [functional-requirement, story-map]
stereotype: agile
level: story
parent: ["[[FR-047-see-the-requirements-as-a-story-map]]"]
priority: Could
lane: backbone
order: 48
goal: ["[[GOAL-006-source-and-status-on-every-statement]]"]
delivery: implemented
delivery-checked: 2026-12-23T17:24:22+01:00
---

# Show the delivery status of a requirement

## Story

> follows [[user-story-format]], [[INVEST]]

As a [[STK-008-workshop-participants-and-facilitators|workshop facilitator]] I want **the dashboard to show and filter requirements by delivery status**, so that **I see what is implemented, partial or outdated without opening each page**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- **Given** requirements have delivery values **when** I open a requirement in the dashboard **then** its delivery status is shown as a badge.
- **Given** requirements have different delivery values **when** I filter the dashboard by delivery status **then** only the matching requirements are shown. The requirements map also shows the requirements above and below a match as context ([[FR-086-filter-the-requirements-map]]).

## Hierarchy

- **Parent:** [[FR-047-see-the-requirements-as-a-story-map]]
- **Children:** none.

> [!note] Open points
> None.

## History

> Moved from the Systems42 method wiki (meta FR-034) on 2026-11-19. Peter Gerstbach decided on 2026-11-19: a story under the story map, Could, depends on meta's Implement loop ([[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]).
