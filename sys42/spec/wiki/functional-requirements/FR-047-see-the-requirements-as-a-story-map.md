---
id: FR-047
type: functional-requirement
title: See all requirements in one map
aliases: ["See the requirements as a story map"]
status: draft
created: 2026-11-19
updated: 2026-12-28
sources: ["[[SRC-034-dashboard-requirements-moved-from-meta]]", "[[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]", "[[SRC-070-see-the-use-case-diagram]]", "[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-001-readers]]", "[[FR-017-browse-by-area-and-section]]", "[[FR-036-goal-coverage-matrix]]", "[[FR-090-read-a-requirement-on-its-own-page]]", "[[DR-006-interactive-diagrams-are-projected-on-the-server-and-laid-out-in-the-browser]]"]
tags: [functional-requirement, requirements-map]
stereotype: agile
level: feature
parent: ["[[FR-081-see-the-requirements-as-a-whole]]"]
priority: Should
lane: backbone
order: 47
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
---

# See all requirements in one map

## Story

As a [[STK-001-readers|business analyst]] I want **to see all functional requirements in one map**, so that **I grasp the structure at a glance instead of reading lists**.

**PROBLEM / GOAL**

- One map shows all functional requirements, whatever their stereotype, arranged by `parent:` and by release. Systems42 defines what it contains: columns, cards, headings, release assignment, order and counts ([Systems42 FR-070](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/functional-requirements/FR-070-see-all-requirements-in-one-map.md)).
- The map uses the project's own level names.
- Selecting a requirement opens its page ([[FR-090-read-a-requirement-on-its-own-page]]).
- A changed page changes the map. Nobody redraws it by hand.

**Success metric(s).** On a test wiki with epics, features and stories, every requirement that is not deprecated appears in the map under each of its parents and counts once in the total.

**Scope.** in: the map · out: editing requirements in the map, the page of a requirement ([[FR-090-read-a-requirement-on-its-own-page]]), other diagrams ([[FR-036-goal-coverage-matrix]], [[FR-040-two-views-of-the-same-terms]]).

## Hierarchy

- **Parent:** [[FR-081-see-the-requirements-as-a-whole]]
- **Children:** [[FR-073-group-the-story-map-by-roadmap-release]], [[FR-085-read-the-requirements-map]], [[FR-086-filter-the-requirements-map]], [[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]]

> [!note] Open points
> None.

## History

> Moved from the Systems42 method wiki (meta FR-012) on 2026-11-19, where it was a story of the dashboard feature. Peter Gerstbach decided on 2026-11-19: it is a feature here, the detail diagram with building blocks stays in the requirement because the wikis the dashboard shows have them, Should ([[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]). On 2026-11-21 the detail diagram got the building blocks (issue #66). The link is read from the block's `drivers:` only, so the unused `building-blocks:` field left the requirement pages. Peter Gerstbach decided on 2026-12-28: the detail diagram shows the whole branch, and only the direct children when more than 15 requirements are below. The same day it moved to [[FR-090-read-a-requirement-on-its-own-page]], which describes the whole page of a requirement.
