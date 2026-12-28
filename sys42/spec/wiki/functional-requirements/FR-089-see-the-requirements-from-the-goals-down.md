---
id: FR-089
type: functional-requirement
title: See the requirements from the goals down
status: draft
created: 2026-12-28
updated: 2026-12-28
sources: ["[[SRC-034-dashboard-requirements-moved-from-meta]]"]
related: ["[[STK-001-readers]]", "[[FR-036-goal-coverage-matrix]]", "[[FR-047-see-the-requirements-as-a-story-map]]", "[[FR-090-read-a-requirement-on-its-own-page]]", "[[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-081-see-the-requirements-as-a-whole]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 89
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]", "[[GOAL-004-requirements-with-reasons-and-checks]]"]
delivery: implemented
delivery-checked: 2026-12-28T20:26:53+01:00
---

# See the requirements from the goals down

## Story

> follows [[user-story-format]], [[INVEST]]

As a [[STK-001-readers|reader]] I want **to start at the goals and click down through epics and features to a story**, so that **I understand why a requirement exists before I look at its details**.

**Acceptance criteria.**

> follows [[acceptance-criteria]]

- **Given** the functional requirements page, **then** a diagram shows each objective with the epics and use cases that name it in `goal:`. One that serves several goals appears once, linked to each of them.
- **Given** an epic in the platform or display lane without a goal, **then** it stands under "Platform / Enabler". **Given** any other epic without a goal, **then** it stands under "No goal".
- **Given** an epic or a use case in the diagram, **when** the reader selects it, **then** its page opens ([[FR-090-read-a-requirement-on-its-own-page]]), which leads on to its children.
- **Given** an epic, or a use case refined by features or stories, **then** a card below the diagram shows its priority, release, status and number of features and stories.

**Scope.** in: the goal diagram and the cards on the functional requirements page · out: the requirements map ([[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]]), the goal coverage matrix ([[FR-036-goal-coverage-matrix]]).

## Hierarchy

- **Parent:** [[FR-081-see-the-requirements-as-a-whole]]
- **Children:** none (a story).

> [!note] Open points
> None.

## History

> Built before it had a page of its own: it was part of [[FR-047-see-the-requirements-as-a-story-map]] until that became the requirements map. Peter Gerstbach decided on 2026-12-28 that the way from the goals down stays.
