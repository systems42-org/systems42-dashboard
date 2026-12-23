---
title: See the use case diagram
author: Claude Code, at the request of Peter Gerstbach
date: 2026-12-23
origin: https://github.com/systems42-org/systems42-dashboard/issues/228
---

# See the use case diagram

The first section is the issue, copied unchanged on 2026-12-23. It had no
comments. Claude Code wrote the rest as a proposal, with corrections and
answers from Peter Gerstbach. This file covers how the dashboard shows the
diagram. What the diagram means and which fields it reads is a separate source
in the systems42 repository, "Use case diagram as a projection".

## The issue (pgerstbach, 2026-11-30)

> Show a UML use case diagram, projected from the wiki and never drawn by hand: the system boundary, the use cases (functional requirements in use-case notation) and the actors (stakeholders) connected to them.
>
> - Define the projection in meta's metamodel (a new page next to the existing ones in [projections](https://github.com/systems42-org/meta/tree/main/_system/metamodel/projections)): which fields it reads, e.g. `level`, `parent` and the primary actor of a use case.
> - Render it in the dashboard, for example per sea-level goal or per kite-level use case.
>
> Source: team meeting Munich, 2026-11-30.

## What exists today

The dashboard has no use case diagram. It draws the context diagram from page
fields as a Mermaid flowchart.

## Where the diagram appears

There is one diagram per scope: the whole system or one building block.

- The functional requirements page shows the diagrams of all scopes that have
  use cases.
- The context page shows the diagram of the whole system.

## Requirements

- The system boundary is a frame labelled with the name of the scope.
- Use cases are ellipses inside the frame, labelled with their title.
- Primary actors stand to the left of the frame, supporting actors to the
  right. This is a common convention, not a UML rule.
- People are drawn as stick figures or the nearest available symbol.
  Organizations, external systems and building blocks are drawn as boxes. A
  building block is recognizable as one, for example by the label
  «building block».
- Each actor is drawn once per diagram.
- Every use case and every actor links to its page. The same links are listed
  as text below the diagram (QR-001).
- The diagram is computed from the current pages on every view. It cannot be
  edited in the dashboard.
- Without use cases, the dashboard shows no empty diagram.

## Optional, not in the first version

- An actor may appear more than once in a diagram where that makes it easier
  to read, for example to avoid long or crossing lines. Every copy has the
  same name and links to the same page. The text list names the actor once.
  Whether the dashboard decides this or the reader switches it on is left open
  until a real diagram proves hard to read.
- The page of a kite shows a diagram with only the use cases below it.

## Example

The book shop example has one kite, "order a book for delivery", with three
sea-level use cases, all with the whole system as their scope:

| Use case | Primary actor | Supporting actor |
|---|---|---|
| Find a known title | Shopper | |
| Check out as guest | Shopper | Payperback (external system) |
| View a confirmed order | Bookseller | |

Expected result: one frame, three ellipses, three actors and four lines. The
kite is not an ellipse.

## Dependency

The diagram needs the metamodel version that adds `supporting-actors:`, allows
building blocks as actors and renames `scope-building-block:` to
`use-case-scope:`. In a wiki with an older version, the dashboard shows no use
case diagram.
