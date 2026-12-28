---
id: FR-087
type: functional-requirement
title: Open the requirements map on its own page
aliases: ["Switch between the map, the use case diagram and the table"]
status: draft
created: 2026-12-28
updated: 2026-12-28
sources: ["[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-001-readers]]", "[[FR-022-lists-keep-sort-and-filter-in-their-address]]", "[[FR-089-see-the-requirements-from-the-goals-down]]", "[[FR-085-read-the-requirements-map]]", "[[FR-086-filter-the-requirements-map]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-047-see-the-requirements-as-a-story-map]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 87
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-28T20:26:53+01:00
---

# Open the requirements map on its own page

## Story

> follows [[user-story-format]], [[INVEST]]

As a [[STK-001-readers|reader]] I want **to open the requirements map on its own page and send a colleague exactly the view I see**, so that **we both talk about the same requirements without describing how to get there**.

**Acceptance criteria.**

> follows [[acceptance-criteria]]

- **Given** the functional requirements page, **then** a link leads to the map. **Given** a wiki with a roadmap, **then** a link on the roadmap page leads there too, with releases as rows.
- **Given** the map with its rows, order, filters and the columns the reader opened, collapsed or fanned out, **when** another reader opens the same address, **then** they see the same. Columns nobody changed follow the size of the screen ([[SRC-071-requirements-map-views-and-filters#Decisions in the opening round|decision]]).
- **Given** the former address of "Story Map by Release", **when** a reader opens it, **then** the map opens with releases as rows.

**Scope.** in: the page of the map, its address and the links to it · out: the views of the functional requirements page ([[FR-089-see-the-requirements-from-the-goals-down]], [[FR-082-see-the-use-case-diagram]]).

## Hierarchy

- **Parent:** [[FR-047-see-the-requirements-as-a-story-map]]
- **Children:** none (a story).

> [!note] Open points
> None.

## History

> [[SRC-071-requirements-map-views-and-filters]] had the map replace the goal diagram and the cards on the functional requirements page, with a switch between the map, the use case diagram and the table. Peter Gerstbach decided on 2026-12-28, before it was released: the map is an additional view on its own page, and the functional requirements page stays as it was. If the map turns out to be the better entry, this can change.
