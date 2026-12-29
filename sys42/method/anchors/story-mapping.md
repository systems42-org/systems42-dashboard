---
type: anchor
title: Story Mapping
aliases: [story-mapping, story-map, user-story-map]
tags: [anchor, technique, functional-requirements]
applies-to: [functional requirements (req42 section 04), epics, features, user-stories]
---

# Story Mapping

A technique (Jeff Patton) for arranging the functional requirements (req42 block 04) as a **2-D map**
instead of a flat, context-free backlog list — so you can explain the whole system, find gaps, and slice
releases. It is the way req42 recommends *maintaining* the functional-requirements
hierarchy (Hruschka cites Patton).

- **Backbone** (top row, left→right in **narrative / time order**): the coarsest
  items, such as epics or use cases at the top. "The order you'd explain the system" is the correct order.
- **Ribs** (down each column, ordered by **priority**): the finer items below them, such as
  **features and stories** under an epic.
- **Swim-lanes** = releases. The top row across the whole map is the **walking skeleton /
  MVP** — the smallest end-to-end system. You don't prioritise the backbone against
  itself; you prioritise the ribs.
- **Naming:** every item is **verb + object** (active goal): backbone items
  (epics), features, the ribs (stories) and use cases. The title says what a
  person does or gets. The `level:` field carries the granularity.

**In this vault.** The map is the [[projection.requirements-map|requirements map]]: a
projection over **all** functional requirements, whatever their stereotype, not a separate
content type. Its columns follow from `parent:` alone, so epics and use cases stand side by
side and nobody has to say which level of one equals a level of the other. The tree gives
membership; the map adds two
things, so the FR nodes must carry them: **sibling order** (backbone narrative
order), **priority** ([[MoSCoW]]) and release assignments in [[type.roadmap-entry|R5 (Roadmap)]]. With those, the map is
fully derivable — render it as a report; don't store it as data.

## Representation (markdown)

A map is **generated from the FR nodes**, never hand-authored as a second source (that
would drift). [[projection.requirements-map]] holds the rules: which requirement is a card, which one a
heading, and which release a card stands in. How the map looks is up to the tool. Background: `sys42/method/docs/methods/story-mapping.md`.

## Checklist (audit / grill)
- [ ] Backbone identified — coarse items in narrative order?
- [ ] Walking skeleton sliced — top row is a coherent end-to-end MVP?
- [ ] Narrative gaps — any step a user would expect that's missing?
- [ ] Every rib traces up to its backbone item (`parent:` set) **and** to one or
      more goals (`goal: [[GOAL-...]]`) — **or** is an explicit Enabler
      (`goal: []` with `lane: platform`/`display`). Goal-Coverage projects from
      this field; missing goals on a backbone/feature item ⇒ flag as
      `[[ISS-...]]`.
- [ ] Very many siblings under one item? The map gets long and hard to read. Look for a
      feature that groups some of them. Never add a level only to fill the map.
- [ ] Naming grammar: is every title verb + object, on epics, features and stories?

A set of functional requirements that is a flat list with no backbone → suggest mapping it; raise an `ISS-NNN`
if scope-completeness is in doubt.

> Cite as `[[story-mapping]]`. Distilled from Jeff Patton, *"The New Backlog is a Map"*
> (2008) — fuller attributed reference in `sys42/method/docs/methods/story-mapping.md`.
