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
level: feature
parent: ["[[FR-029-the-dashboard-as-a-product]]"]
building-blocks: ["[[BB-001-python-dashboard]]", "[[BB-003-go-dashboard]]"]
priority: Should
lane: backbone
order: 75
goal: ["[[GOAL-008-one-way-into-every-systems42-wiki]]"]
delivery:
delivery-checked:
---

# The dashboard follows the project language

## Story

As a [[STK-010-operators|person who sets up a project wiki]] I want **the dashboard to follow the language I set for my project**, so that **my readers see the metamodel's titles in the language the project uses**.

**PROBLEM / GOAL**

The dashboard shows each metamodel type's title with its German translation, whatever language the project uses. An English project such as isaqb-atrium sees German; a French one would see German instead of French. The metamodel already carries titles in other languages as `translations:` (meta [DR-045](https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-045-the-product-is-multilingual-the-project-language-selects.md)).

- **The setting.** The project language is `language:` in `_system/wiki.yaml`, a two-letter ISO 639-1 code. Without it, the dashboard uses `en`.
- **The title in the project language.** Where the dashboard shows a metamodel type's or framework section's title, it shows the title in the project language, else the English one, as meta DR-045 decides ([closing round 1](../../raw/sources/SRC-063-the-dashboard-follows-the-project-language.md#closing-round)). It never shows a translation the project language does not ask for, and leaves no stray separator.
- **Where.** Everywhere such a title appears: navigation, home tiles, page titles, the metamodel page, its graph and the help ([closing round 4](../../raw/sources/SRC-063-the-dashboard-follows-the-project-language.md#closing-round)). The rest of the interface stays English until [[QR-007-the-interface-can-be-translated]] is implemented, so translated titles beside English controls are a deliberate interim state.
- **The page's language.** Every page's `<html lang>` names the project language instead of a fixed `en`.

**Success metric(s).** Checked on every place listed under **Where**, in both implementations, which produce the same output:

- With `language: en`, and with no `language:`, every title shows in English, no translation shows, and every page has `<html lang="en">`.
- With `language: de`, a title the metamodel translates into German shows only in German, a title without a German translation shows in English, and every page has `<html lang="de">`.
- In every case, no separator is left without text on both sides.

**Scope.** in: titles the metamodel translates, `<html lang>` · out: the dashboard's own interface text ([[QR-007-the-interface-can-be-translated]]); `translations:` on a wiki's own pages, which stay shown and searchable as they are.

## Hierarchy

- **Parent:** [[FR-029-the-dashboard-as-a-product]]
- **Children:** none. The first part is [systems42-dashboard#273](https://github.com/systems42-org/systems42-dashboard/issues/273).

> [!note] Open points
> None.

## History

> Raised by Peter Gerstbach on 2026-12-08 from issue #273, widened from the metamodel page to the whole dashboard ([[SRC-063-the-dashboard-follows-the-project-language]]).
