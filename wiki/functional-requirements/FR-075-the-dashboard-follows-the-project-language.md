---
id: FR-075
type: functional-requirement
title: The dashboard follows the project language
status: draft
created: 2026-12-08
updated: 2026-12-08
sources: ["[[SRC-063-the-dashboard-follows-the-project-language]]"]
related: ["[[FR-068-read-the-metamodel-as-a-reference]]", "[[FR-031-branding-is-configuration]]", "[[QR-007-the-interface-can-be-translated]]", "[[CON-004-the-dashboard-shows-the-metamodel-it-does-not-define-it]]", "[[DR-001-english-brief-plain-writing]]"]
tags: [functional-requirement, product]
stereotype: agile
level: story
parent: ["[[FR-029-the-dashboard-as-a-product]]"]
building-blocks: ["[[BB-001-python-dashboard]]", "[[BB-003-go-dashboard]]"]
priority: Should
lane: backbone
order: 75
goal: ["[[GOAL-008-one-way-into-every-systems42-wiki]]"]
delivery: implemented
delivery-checked: 2026-12-08T14:33:46+01:00
---

# The dashboard follows the project language

## Story

As a [[STK-010-operators|person who sets up a project wiki]] I want **the dashboard to follow the language I set for my project**, so that **my readers see the metamodel's titles in the language the project uses**.

> follows [[user-story-format]]

The dashboard used to show each metamodel type's title with its German translation, whatever language the project uses. The metamodel carries titles in other languages as `translations:`, and the dashboard shows the title in the project language, else English (meta [DR-045](https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-045-the-product-is-multilingual-the-project-language-selects.md), [closing round 1](../../raw/sources/SRC-063-the-dashboard-follows-the-project-language.md#closing-round)). The project language is `language:` in `_system/wiki.yaml`, a two-letter ISO 639-1 code.

**Acceptance criteria.** A title is a metamodel type's or framework section's title, wherever it appears: navigation, home tiles, page titles and breadcrumbs, the metamodel page, its graph and the help ([closing round 4](../../raw/sources/SRC-063-the-dashboard-follows-the-project-language.md#closing-round)).

- **Given** a wiki without `language:`, or with `language: en`, **when** any page is shown **then** every title is in English, no translation shows, and the page has `<html lang="en">`.
- **Given** `language: de` and a title the metamodel translates into German **when** a page shows it **then** only the German title shows.
- **Given** `language: de` and a title without a German translation **when** a page shows it **then** the English title shows.
- **Given** `language: de` **when** any page is shown **then** it has `<html lang="de">`.
- **Given** any language **when** a title is shown **then** no separator is left without text on both sides.
- **Given** one wiki **when** the Python and the Go dashboard show the same page **then** both show the same titles.

**Scope.** in: titles the metamodel translates, `<html lang>` · out: the dashboard's own interface text, which stays English until [[QR-007-the-interface-can-be-translated]] is implemented; `translations:` on a wiki's own pages, which stay shown and searchable as they are.

## Hierarchy

- **Parent:** [[FR-029-the-dashboard-as-a-product]]
- **Children:** none (a story). The first part is [systems42-dashboard#273](https://github.com/systems42-org/systems42-dashboard/issues/273).

> [!note] Open points
> None.

## History

> Raised by Peter Gerstbach on 2026-12-08 from issue #273, widened from the metamodel page to the whole dashboard ([[SRC-063-the-dashboard-follows-the-project-language]]).
> Changed from feature to story on 2026-12-08 by Peter Gerstbach, so that Implement can record its delivery; the success metrics became acceptance criteria.
