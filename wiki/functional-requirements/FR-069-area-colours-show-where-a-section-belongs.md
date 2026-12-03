---
id: FR-069
type: functional-requirement
title: Area colours show where a section belongs
status: draft
created: 2026-12-01
updated: 2026-12-01
sources: ["[[SRC-057-github-issue-232-area-and-section-colours]]", "[[SRC-058-grilling-session-on-area-colours]]", "[[SRC-059-dropping-the-mac-native-app]]", "[[SRC-060-github-issue-242-colour-legibility-check]]"]
related: ["[[STK-001-readers]]", "[[DT-005-area]]", "[[DT-006-section]]", "[[FR-044-sections-come-from-the-repositorys-metamodel]]", "[[ISS-012-is-the-organisation-colour-still-needed]]"]
tags: ["functional-requirement", "navigation"]
stereotype: agile
level: story
parent: ["[[FR-020-know-where-you-are]]"]
building-blocks: ["[[BB-001-python-dashboard]]", "[[BB-003-go-dashboard]]"]
priority: Should
release: unscheduled
lane: backbone
order: 69
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery:
delivery-checked:
---

# Area colours show where a section belongs

## Story

As a [[STK-001-readers|reader]] I want **every area and section to carry one colour, the same as on systems42.org**, so that **I see at a glance where I am and recognise the same place on the website and in the help graphic**.

> follows [[user-story-format]]

**Acceptance criteria.**

- **Given** any area or section **when** its colour is shown **then** it is one colour, never two halves of different colours.
- **Given** the Requirements, Architecture and Commons areas **when** they are shown **then** they are green (`req`), blue (`arc`) and teal (`fuse`), and every section has the colour of its area.
- **Given** the light or the dark theme **when** a page is shown **then** `req`, `arc` and `fuse` equal the tokens of that theme in `_sass/_tokens.scss` of [systems42.org-site](https://github.com/systems42-org/systems42.org-site).
- **Given** any place that shows an area or section colour **when** it is shown **then** a label next to it or the breadcrumb of [[FR-020-know-where-you-are]] names the same area or section, so colour is never the only cue.
- **Given** the Python and the Go dashboard **when** either shows an area **then** it uses the same colour.

**Scope.** in: the area bar under the header, the area page header, the home page tiles, the section ID chips · out: the colours of page types in diagrams, and the help graphic, whose source is in meta.

## Hierarchy

- **Parent:** [[FR-020-know-where-you-are]]
- **Children:** none.

> [!note] Colour blindness
> Under tritanopia `req` and `fuse` look alike, and in the dark theme `arc` and `fuse` are hard to tell apart for every type of colour blindness. Gernot Starke accepted this on 2026-12-01, because the label or breadcrumb of the fifth criterion names the area wherever a colour shows ([[SRC-060-github-issue-242-colour-legibility-check]]).
