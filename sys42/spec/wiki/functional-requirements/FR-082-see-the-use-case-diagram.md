---
id: FR-082
type: functional-requirement
title: See the use case diagram
status: draft
created: 2026-12-23
updated: 2026-12-28
sources: ["[[SRC-070-see-the-use-case-diagram]]", "[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-001-readers]]", "[[CON-004-the-dashboard-shows-the-metamodel-it-does-not-define-it]]", "[[QR-001-usable-on-phone-and-tablet]]", "[[FR-043-the-dashboard-checks-the-metamodel-version]]", "[[DR-006-interactive-diagrams-are-projected-on-the-server-and-laid-out-in-the-browser]]"]
tags: [functional-requirement]
stereotype: agile
level: feature
parent: ["[[FR-081-see-the-requirements-as-a-whole]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 82
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery:
delivery-checked:
---

# See the use case diagram

## Story

As a [[STK-001-readers|requirements engineer]] I want **to see the use cases and their actors in a UML use case diagram**, so that **I see who uses the system and for what, and notice missing actors and use cases**.

**PROBLEM / GOAL**

Systems42 defines what the diagram contains: one diagram per scope (the whole system or one building block), which use cases it shows and which fields name the actors ([Systems42 FR-069](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/functional-requirements/FR-069-see-who-uses-a-system-and-for-what-in-a-use-case-diagram.md), [[CON-004-the-dashboard-shows-the-metamodel-it-does-not-define-it]]).

**Where it appears**

- The functional requirements page has a view for the use case diagrams ([[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]]). It shows the diagram of every scope that has use cases. The whole system comes first and is open. Each building block follows folded, as one line with its name and its number of use cases, ordered by ID. Without a diagram of the whole system, the first building block is open ([[SRC-070-see-the-use-case-diagram#Decisions in the opening round|decision]]).
- On the functional requirements page, the "Agreed only" filter applies to the diagrams too ([[FR-022-lists-keep-sort-and-filter-in-their-address]]). The diagram on the context page ignores the filter ([[SRC-070-see-the-use-case-diagram#Closing round|decision]]).
- The context page shows the diagram of the whole system.
- A page without a diagram to show has no empty frame or heading for it.

**How it looks**

- The system boundary is a frame labelled with the name of the scope. Use cases are ellipses inside it, labelled with their title.
- Each actor is drawn once per diagram, outside the frame. An actor that is the primary actor of at least one use case in the diagram stands on the left, every other actor on the right ([[SRC-070-see-the-use-case-diagram#Decisions in the opening round|decision]]).
- People are drawn as stick figures or the nearest available symbol. Organizations, external systems and building blocks are drawn as boxes. A building block is recognizable as one, for example by the label «building block».
- Every use case and every actor opens its page. The same links stand as text below the diagram ([[QR-001-usable-on-phone-and-tablet]]).

The diagram is computed from the current pages on every view. It needs the metamodel version that has the fields `supporting-actors:` and `use-case-scope:`. In a wiki with an older version, no use case diagram appears.

**Success metric(s).** A test wiki has one kite with three use cases below it, all for the whole system. The shopper is the primary actor of two of them, the bookseller of the third, and a payment provider supports one. The diagram shows one frame, three ellipses, three actors and four lines, with the shopper and the bookseller on the left and the payment provider on the right. The kite is not an ellipse. Every ellipse and every actor opens its page. When the bookseller also supports one of the shopper's use cases, the bookseller still appears once, on the left. In a second test wiki, whose use cases all belong to two building blocks, the use case diagram view of the functional requirements page shows the first block's diagram open and the second one folded, and the context page shows none.

**Scope.** in: the diagrams on the functional requirements page and the context page · out, possible later: drawing an actor more than once where that is easier to read, a diagram on the page of a kite with only the use cases below it · out: what the diagram contains (Systems42), editing.

## Hierarchy

- **Parent:** [[FR-081-see-the-requirements-as-a-whole]]
- **Children:** [[FR-083-see-who-uses-the-system-in-a-use-case-diagram]], [[FR-084-see-who-uses-the-whole-system-on-the-context-page]]

> [!note] Open points
> None.
