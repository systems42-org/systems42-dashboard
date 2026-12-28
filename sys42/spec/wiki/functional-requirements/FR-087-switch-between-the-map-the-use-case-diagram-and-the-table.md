---
id: FR-087
type: functional-requirement
title: Switch between the map, the use case diagram and the table
status: draft
created: 2026-12-28
updated: 2026-12-28
sources: ["[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-001-readers]]", "[[FR-022-lists-keep-sort-and-filter-in-their-address]]", "[[FR-082-see-the-use-case-diagram]]", "[[FR-085-read-the-requirements-map]]", "[[FR-086-filter-the-requirements-map]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-047-see-the-requirements-as-a-story-map]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 87
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery:
delivery-checked:
---

# Switch between the map, the use case diagram and the table

## Story

> follows [[user-story-format]], [[INVEST]]

As a [[STK-001-readers|reader]] I want **to switch between the requirements map, the use case diagram and the table**, so that **each has the whole page, and I can send a colleague exactly the view I see**.

**Acceptance criteria.**

> follows [[acceptance-criteria]]

- **Given** the functional requirements page, **when** a reader opens it without a view in the address, **then** the map shows.
- **Given** the page, **then** it shows one view at a time: the map, the use case diagram or the table.
- **Given** a wiki without a use case diagram, **then** the page does not offer that view.
- **Given** a view, its rows, its order, its filters and the columns the reader opened, collapsed or fanned out, **when** another reader opens the same address, **then** they see the same. Columns nobody changed follow the size of the screen ([[SRC-071-requirements-map-views-and-filters#Decisions in the opening round|decision]]).
- **Given** "Agreed only" is on, **when** the reader switches the view, **then** it stays on.
- **Given** a search or any filter of the map ([[FR-086-filter-the-requirements-map]]), **when** the reader switches to the table, **then** the table lists only the matches. The use case diagram follows only "Agreed only" ([[SRC-071-requirements-map-views-and-filters#Closing round|decision]]).
- **Given** a wiki with use case diagrams and no accepted use case, **when** "Agreed only" is on, **then** the use case diagram view stays available and says that no use case is agreed ([[SRC-071-requirements-map-views-and-filters#Closing round|decision]]).
- **Given** the former address of "Story Map by Release", **when** a reader opens it, **then** the map opens with releases as rows.
- **Given** the functional requirements page, **then** the goal diagram, the epic and use case cards, the list "Outside the Agile hierarchy" and the list of orphaned requirements no longer appear. The map shows what they showed.

**Scope.** in: the three views and their address · out: the use case diagram on the context page ([[FR-084-see-who-uses-the-whole-system-on-the-context-page]]).

## Hierarchy

- **Parent:** [[FR-047-see-the-requirements-as-a-story-map]]
- **Children:** none (a story).

> [!note] Open points
> None.
