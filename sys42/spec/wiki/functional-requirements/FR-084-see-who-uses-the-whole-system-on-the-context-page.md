---
id: FR-084
type: functional-requirement
title: See who uses the whole system on the context page
status: draft
created: 2026-12-24
updated: 2026-12-24
sources: ["[[SRC-070-see-the-use-case-diagram]]"]
related: ["[[FR-083-see-who-uses-the-system-in-a-use-case-diagram]]", "[[FR-022-lists-keep-sort-and-filter-in-their-address]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-082-see-the-use-case-diagram]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 84
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-24T09:37:16+01:00
---

# See who uses the whole system on the context page

## Story

As a [[STK-001-readers|reader]] I want **to see the use cases of the whole system on the context page**, so that **I see who uses the system next to its neighbours**.

> follows [[user-story-format]]

**Acceptance criteria.**

> follows [[acceptance-criteria]]

1. **Given** use cases for the whole system, **when** a reader opens the context page, **then** it shows their diagram.
2. **Given** an address with "Agreed only", **when** the context page opens, **then** its diagram still shows every use case.
3. **Given** only building blocks have use cases, or an older metamodel, **when** the context page opens, **then** it shows no diagram and no heading for one.

**Scope.** in: the Scope section and the page of the context · out: diagrams of building blocks ([[FR-083-see-who-uses-the-system-in-a-use-case-diagram]])

## Hierarchy

- **Parent:** [[FR-082-see-the-use-case-diagram]]
- **Children:** none (a story).

> [!note] Open points
> None.
