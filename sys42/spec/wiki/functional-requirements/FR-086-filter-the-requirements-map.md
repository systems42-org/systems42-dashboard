---
id: FR-086
type: functional-requirement
title: Filter the requirements map
status: draft
created: 2026-12-28
updated: 2026-12-28
sources: ["[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-001-readers]]", "[[FR-048-show-the-delivery-status-of-a-requirement]]", "[[FR-022-lists-keep-sort-and-filter-in-their-address]]", "[[FR-085-read-the-requirements-map]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-047-see-the-requirements-as-a-story-map]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 86
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery:
delivery-checked:
---

# Filter the requirements map

## Story

> follows [[user-story-format]], [[INVEST]]

As a [[STK-001-readers|reader]] I want **to filter and search the requirements map**, so that **I find the requirements that matter for my question and still see where they belong**.

**Acceptance criteria.**

> follows [[acceptance-criteria]]

Choosing:

- **Given** the map, **then** the reader can filter by goal, stereotype, building block, priority, delivery, `lane`, "Agreed only" and text.
- **Given** several filters, **then** a requirement matches only if it meets all of them itself.
- **Given** the goal filter, **then** a requirement matches only if its own page names the goal.
- **Given** a requirement FR-017, **when** the reader searches "FR 017" or "fr17", **then** it matches.
- **Given** the delivery filter, **then** the reader can also choose "No delivery status" ([[SRC-071-requirements-map-views-and-filters#Closing round|decision]]).
- **Given** a wiki from metamodel 11 on, **then** the building block filter reads `implemented-by:` and not `use-case-scope:`. In a wiki on an older version the filter does not appear.

Showing:

- **Given** a match, **then** it stands out, and the requirements above it that do not match stay visible in grey as context.
- **Given** a heading that matches, **then** it stays visible even if nothing below it matches, and the requirements below it that do not match stay visible in grey as context.
- **Given** a requirement that matches and also stands above or below another match, **then** it shows and counts as a match, not as context.
- **Given** a heading whose children are all hidden by a filter, **then** it stays a heading and does not become a card.
- **Given** a card that neither matches nor is context, **then** it is hidden.
- **Given** context, **then** no number counts it as a match.
- **Given** a collapsed column, **then** it shows how many matches it holds.
- **Given** a release without a match, **then** its row shrinks to one line.

Using:

- **Given** the map, **then** the search and the choice of rows are always visible. The other filters open on demand.
- **Given** active filters, **then** each is listed and can be removed on its own.
- **Given** active filters, **when** the reader clears them all, **then** the rows and the columns stay as they are.
- **Given** filters that nothing matches, **then** the map names them and offers to clear them.

**Scope.** in: the filters and the search of the map · out: the building block filter for wikis before metamodel 11.

## Hierarchy

- **Parent:** [[FR-047-see-the-requirements-as-a-story-map]]
- **Children:** none (a story).

> [!note] Open points
> None.
