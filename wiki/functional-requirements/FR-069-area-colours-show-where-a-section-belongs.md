---
id: FR-069
type: functional-requirement
title: Area colours show where a section belongs
status: draft
created: 2026-12-01
updated: 2026-12-01
sources: ["[[SRC-057-github-issue-232-area-and-section-colours]]", "[[SRC-058-grilling-session-on-area-colours]]"]
related: ["[[STK-001-readers]]", "[[DT-005-area]]", "[[DT-006-section]]", "[[FR-044-sections-come-from-the-repositorys-metamodel]]", "[[ISS-012-is-the-organisation-colour-still-needed]]"]
tags: ["functional-requirement", "navigation"]
notation: agile
level: story
parent: ["[[FR-020-know-where-you-are]]"]
building-blocks: ["[[BB-001-python-dashboard]]", "[[BB-003-go-dashboard]]", "[[BB-007-mac-native-dashboard-app]]"]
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
- **Given** the Requirements, Architecture and Commons areas **when** they are shown **then** they are green (`req`), blue (`arc`) and teal (`fuse`), and every Commons section is teal.
- **Given** the light or the dark theme **when** a page is shown **then** `req`, `arc` and `fuse` equal the tokens of that theme in `_sass/_tokens.scss` of [systems42.org-site](https://github.com/systems42-org/systems42.org-site).
- **Given** the organisation and project sections of req42 (Vision & Goals, Resources & Team(s), Roadmap) **when** they are shown **then** they carry a colour of their own, different from the three above ([[ISS-012-is-the-organisation-colour-still-needed]]).
- **Given** any place that shows an area or section colour **when** it is shown **then** a label next to it or the breadcrumb of [[FR-020-know-where-you-are]] names the same area or section, so colour is never the only cue.
- **Given** the web dashboard or the macOS app **when** either shows an area **then** it uses the same colour.

**Scope.** in: the area bar under the header, the area page header, the home page tiles, the section ID chips, the macOS sidebar · out: the colours of page types in diagrams, and the help graphic, whose source is in meta.

## Hierarchy

- **Parent:** [[FR-020-know-where-you-are]]
- **Children:** none.

> [!note] Open points
> Whether `fuse` and `req` can be told apart, also with colour blindness, is checked in a separate GitHub issue.
