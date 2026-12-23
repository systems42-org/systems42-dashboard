---
id: FR-080
type: functional-requirement
title: See the progress of each roadmap entry
status: draft
created: 2026-12-23
updated: 2026-12-23
sources: ["[[SRC-068-dashboard-notes-visualization-of-the-roadmap]]"]
related: ["[[FR-071-browse-roadmap-entries-in-delivery-order]]", "[[FR-048-show-the-delivery-status-of-a-requirement]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-044-sections-come-from-the-repositorys-metamodel]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 80
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-23T17:24:22+01:00
---

# See the progress of each roadmap entry

## Story

As a [[STK-001-readers|reader]] I want **to see how far each roadmap entry has got**, so that **I know what is left before it is delivered without opening every requirement**.

> follows [[user-story-format]]

**Acceptance criteria.** > follows [[acceptance-criteria]]

- **Given** a wiki with roadmap entries **when** a reader opens R5 (Roadmap) **then** one card per entry stands above the list, in the order of [[FR-071-browse-roadmap-entries-in-delivery-order|the list]]. A deprecated entry has no card and stays in the list.
- **Given** an entry **when** a reader looks at its card **then** it shows the target date at the recorded precision or "Open", who is responsible if recorded, and the targets as links. A target without a page is shown by name, marked as not found.
- **Given** an entry with 7 targeted requirements, 6 of them with delivery status `implemented` **when** a reader looks at its card **then** it says "6 of 7 requirements implemented", in words and as a bar. The seventh requirement stands first, the implemented ones are folded away.
- **Given** an entry that targets building blocks, or requirements at a level that carries no delivery status, such as an epic **when** a reader looks at its card **then** these targets are listed and not counted.
- **Given** an entry that targets a slice of a use case **when** the use case is only `partial` **then** the card names the slice, shows the use case as partly implemented and does not count it as implemented.
- **Given** a targeted requirement without a delivery status, in a wiki where others have one **when** a reader looks at the card **then** it says "No delivery record" and the requirement does not count as implemented.
- **Given** a wiki in which no requirement has a delivery status **when** a reader opens R5 (Roadmap) **then** the cards list the targets without progress.

**Scope.** in: the cards on the Roadmap page · out: grouping entries by period, showing dependencies between entries, delivery status per slice.

## Hierarchy

- **Parent:** [[FR-044-sections-come-from-the-repositorys-metamodel]]
- **Children:** none (a story).

> [!note] Open points
> None.
