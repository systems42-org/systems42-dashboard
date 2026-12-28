---
id: FR-083
type: functional-requirement
title: See who uses the system in a use case diagram
status: draft
created: 2026-12-24
updated: 2026-12-28
sources: ["[[SRC-070-see-the-use-case-diagram]]", "[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[FR-022-lists-keep-sort-and-filter-in-their-address]]", "[[QR-001-usable-on-phone-and-tablet]]", "[[DR-006-interactive-diagrams-are-projected-on-the-server-and-laid-out-in-the-browser]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-082-see-the-use-case-diagram]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 83
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-24T09:37:16+01:00
---

# See who uses the system in a use case diagram

## Story

As a [[STK-001-readers|requirements engineer]] I want **to see the use cases of each scope with their actors on the functional requirements page**, so that **I notice missing actors and use cases**.

> follows [[user-story-format]]

**Acceptance criteria.**

> follows [[acceptance-criteria]]

1. **Given** a wiki on metamodel 10 with one kite and three use cases below it, all for the whole system, the shopper as primary actor of two, the bookseller of the third, and a payment provider supporting one, **when** a reader opens the use case diagram view of the functional requirements page ([[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]]), **then** one open diagram shows a frame with the system's name, three ellipses with their titles, three actors and four lines. The shopper and the bookseller stand on the left, the payment provider on the right. The kite is no ellipse.
2. **Given** the bookseller also supports one of the shopper's use cases, **when** the diagram is drawn, **then** the bookseller still appears once, on the left.
3. **Given** a use case without a primary actor, a deprecated use case, a requirement of another stereotype and a kite with no shown use case below it, **when** the diagram is drawn, **then** the first and the last appear and the other two do not.
4. **Given** a person, an organization, an external system and a building block as primary or supporting actors, **when** the diagram is drawn, **then** the person is a stick figure, the others are boxes, and the building block is labelled «building block».
5. **Given** use cases for the whole system and for two building blocks, **when** a reader opens the view, **then** the whole system comes first and is open. The blocks follow folded, by ID, each as one line with its name and number of use cases. Without use cases for the whole system, the first block is open.
6. **Given** a diagram, **when** a reader selects an ellipse or an actor, **then** its page opens. The same links stand as text below the diagram.
7. **Given** "Agreed only" is on, also through the address, **when** the diagrams show, **then** they are worked out anew from accepted use cases only:
   - A kite appears again if no accepted use case below it is left in its diagram.
   - An actor that now only supports moves to the right.
   - The numbers of use cases follow.
   - A scope without accepted use cases shows no diagram, and the first remaining diagram is open.
   - An actor stays whatever its own status.
   - Without any accepted use case, the view stays available and says so ([[SRC-071-requirements-map-views-and-filters#Closing round|decision]]).
8. **Given** a phone 320 pixels wide, **when** a reader opens the view or unfolds a diagram, **then** the diagram shows whole, can be zoomed by touch, and the page does not scroll sideways.
9. **Given** an older metamodel or no use cases, **when** a reader opens the page, **then** it does not offer the view, and there is no frame or heading for a diagram.
10. **Given** a kite whose use cases below it all belong to another scope, and a kite with a use case of its own scope two steps below it, **when** the diagrams are drawn, **then** the first kite appears and the second does not. Every use case appears only in the diagram of its own scope.

**Scope.** in: the diagrams on the functional requirements page · out: the context page ([[FR-084-see-who-uses-the-whole-system-on-the-context-page]]), what the diagram contains (Systems42)

## Hierarchy

- **Parent:** [[FR-082-see-the-use-case-diagram]]
- **Children:** none (a story).

> [!note] Open points
> None.
