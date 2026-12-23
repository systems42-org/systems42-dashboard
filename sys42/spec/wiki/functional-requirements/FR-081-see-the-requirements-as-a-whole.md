---
id: FR-081
type: functional-requirement
title: See the requirements as a whole
status: draft
created: 2026-12-23
updated: 2026-12-23
sources: ["[[SRC-070-see-the-use-case-diagram]]"]
related: ["[[STK-001-readers]]", "[[FR-017-browse-by-area-and-section]]", "[[FR-037-domain-terms]]"]
tags: [functional-requirement]
stereotype: agile
level: epic
parent: []
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 81
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]", "[[GOAL-004-requirements-with-reasons-and-checks]]"]
delivery:
delivery-checked:
---

# See the requirements as a whole

## Story

As a [[STK-001-readers|reader]] I want **to see the requirements in views that connect them**, so that **I understand what the system does, for whom and why, without reading every page**.

**PROBLEM / GOAL**

A requirement page explains one need. How the needs fit together, which goals they serve, who they are for and what comes first is spread over many pages. Each feature below answers one of these questions in one view.

**Success metric(s).**

On a test wiki, a reader can answer from the views alone which goals a requirement serves, which requirements refine it, who uses the system for what, and what is planned first ([[SRC-070-see-the-use-case-diagram#Closing round|decision]]).

**Scope.** in: views that connect functional requirements with each other, with goals, with actors and with releases · out: finding and listing pages ([[FR-017-browse-by-area-and-section]]), architecture views ([[FR-066-see-the-architecture-views]]), editing.

## Hierarchy

- **Parent:** none (epic).
- **Children:** projected from the `parent:` backlinks.

> [!note] Open points
> None.
