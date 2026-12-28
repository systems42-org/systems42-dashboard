---
id: FR-047
type: functional-requirement
title: See all requirements in one map
aliases: ["See the requirements as a story map"]
status: draft
created: 2026-11-19
updated: 2026-12-28
sources: ["[[SRC-034-dashboard-requirements-moved-from-meta]]", "[[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]", "[[SRC-070-see-the-use-case-diagram]]", "[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-001-readers]]", "[[FR-017-browse-by-area-and-section]]", "[[FR-036-goal-coverage-matrix]]", "[[DR-006-interactive-diagrams-are-projected-on-the-server-and-laid-out-in-the-browser]]"]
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

As a [[STK-001-readers|business analyst]] I want **to see all functional requirements in one map, and a detail diagram for an element I select**, so that **I grasp the structure at a glance instead of reading lists**.

**PROBLEM / GOAL**

- One map shows all functional requirements, whatever their stereotype, arranged by `parent:` and by release. Systems42 defines what it contains: columns, cards, headings, release assignment, order and counts ([Systems42 FR-070](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/functional-requirements/FR-070-see-all-requirements-in-one-map.md)).
- The map uses the project's own level names.
- Selecting one element shows a detail diagram: the requirements below it and the building blocks it is linked to. With more than 15 requirements below it, the diagram shows only the direct children, and each says how many more are below it. From metamodel 11 on, a building block is linked when the requirement names it in `implemented-by:`. Before, it is linked when its `drivers:` name the requirement.
- A changed page changes the map and the diagram. Nobody redraws it by hand.
- The wikis the dashboard shows have building blocks, so the detail diagram shows them, whether or not this wiki has any.

**Success metric(s).** On a test wiki with epics, features, stories and building blocks, every requirement that is not deprecated appears in the map under each of its parents and counts once in the total, and the detail diagram of any element shows its linked building blocks and everything below it, up to 15 requirements. Above that it shows only the direct children, and each says how many more are below it.

**Scope.** in: the map, the detail diagram · out: editing requirements in a diagram, other diagrams ([[FR-036-goal-coverage-matrix]], [[FR-040-two-views-of-the-same-terms]]).

## Hierarchy

- **Parent:** [[FR-081-see-the-requirements-as-a-whole]]
- **Children:** [[FR-048-show-the-delivery-status-of-a-requirement]], [[FR-073-group-the-story-map-by-roadmap-release]], [[FR-085-read-the-requirements-map]], [[FR-086-filter-the-requirements-map]], [[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]]

> [!note] Open points
> - Built: the detail diagram on each requirement's page, with the requirements below it and its building blocks. The map is not built. A goal diagram and one card per epic stand in its place.
> - The detail diagram is a static Mermaid diagram. A diagram the reader can drag and filter ([[DR-006-interactive-diagrams-are-projected-on-the-server-and-laid-out-in-the-browser]]) is not built.

## History

> Moved from the Systems42 method wiki (meta FR-012) on 2026-11-19, where it was a story of the dashboard feature. Peter Gerstbach decided on 2026-11-19: it is a feature here, the detail diagram with building blocks stays in the requirement because the wikis the dashboard shows have them, Should ([[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]). On 2026-11-21 the detail diagram got the building blocks (issue #66). The link is read from the block's `drivers:` only, so the unused `building-blocks:` field left the requirement pages. Peter Gerstbach decided on 2026-12-28: the detail diagram shows the whole branch, and only the direct children when more than 15 requirements are below.
