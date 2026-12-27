---
title: Requirements map, views and filters
author: Claude (Claude Code), for Peter Gerstbach
date: 2026-12-27
origin: Working session of Peter Gerstbach with Claude on 2026-12-26 and 2026-12-27, and a design review by Codex (gpt-6.3-astra) in two rounds on 2026-12-27
---

# Requirements map, views and filters

Claude wrote this note. Everything under "Decided" was decided or agreed by Peter Gerstbach in the session.

Metamodel 11 replaces the projection `story-map` with `requirements-map`: one map for all functional requirements, arranged by `parent:`. Systems42 defines what the map contains: columns, cards, headings, release assignment, order and counts. This note says how the dashboard shows it. It belongs to [systems42-dashboard#227](https://github.com/systems42-org/systems42-dashboard/issues/227). The method side is in [systems42#43](https://github.com/systems42-org/systems42/issues/43) and [systems42#105](https://github.com/systems42-org/systems42/issues/105).

## Decided: views

- **Three views** on the functional requirements page: map, use case diagram and table, never below each other. The map always opens first. The use case diagram view appears only if there is a diagram. The context page keeps the diagram of the whole system.
- **The map replaces** the goal diagram, the epic and use case cards, the list "Outside the Agile hierarchy", the list of orphaned requirements and the page "Story Map by Release". The old address leads to the map.
- **Address:** view, rows, order and filters are in the URL. "Agreed only" holds across the views.

## Decided: the map on the screen

- **Rows:** by release, delivery, priority or none. The map starts with releases if at least one requirement is assigned to one, else with delivery.
- **"Without a release"** marks what is implemented and counts it separately.
- **Releases** keep what FR-073 asks for: version, precision of the target date, and "Open" without a date.
- **Order of the cards:** by priority or by `order`, the reader chooses.
- **Columns** can be collapsed, and several can be fanned out so that their children stand side by side. A collapsed column is narrow, keeps a horizontal title and shows the number of cards per row. If the map does not fit the screen, the columns with a card in a release open first, then as many others from the left as fit. What the reader opens or collapses stays that way.
- **Implemented cards** stand out by color and a symbol. Headings show their priority and how many of the cards below them are implemented.
- **Row and column names** stay visible while scrolling. Each row counts cards and "not broken down yet" separately.
- **A short explanation** says how to read the map.
- **On a phone** the columns become a list to unfold.
- **Targets** to click are at least 24 pixels high, 44 on a phone.
- **Access:** every entry links to its page. The keyboard focus survives collapsing, and buttons name the requirement they act on.

## Decided: filters

- Goal, stereotype, building block, priority, delivery, `lane`, text and "Agreed only". All conditions must hold for the same requirement.
- **Matches** stand out, their parents stay visible in grey as context. A filter never turns a heading into a card.
- **Goal filter:** a requirement matches if it names the goal itself. The branch below it stays visible as context. Context is never counted as a match.
- **Matches in headings** stay visible even if no card below them matches. A collapsed column shows how many matches it holds.
- **A matching heading** keeps the requirements below it visible in grey as context, with every filter.
- **Search** finds FR-017 as "FR 017" and "fr17" too.
- **Building block filter:** reads `implemented-by` only, not `use-case-scope`. It appears from metamodel 11 on.
- **Cards that do not match** are hidden. A release without a match shrinks to one line.
- **Search and rows** are always visible, the other filters open on demand. Active filters are listed and can be removed one by one. Clearing them leaves rows and columns as they are.
- **No match:** the map names the active filters and offers to clear them.

## Versions

- The dashboard lists 11 among its supported metamodel versions and shows the map for older wikis too.
- A dashboard release that supports 11 comes before Systems42 v0.9.0.
- The detail diagram of a requirement reads `drivers:` today. From metamodel 11 on it reads `implemented-by`.

## Affected requirements

FR-047 and FR-073 (story map), FR-082 and FR-083 (they expect the use case diagram to be visible as soon as the page opens), FR-022 (addresses and the filter "Agreed only").

## Not part of this

- Grouping the map by goal. It repeats columns and needs a rule on whether goals hold for children. The goal filter is enough.
- The building block filter for wikis before metamodel 11.
- A notice when `order` is missing.

## Evidence

[prototype.html](prototype.html) shows the map with the data of three wikis, as of 2026-12-27. Download it and open it in a browser. Where it differs from this text, the text holds. The use case diagram is only a placeholder in it, and "Agreed only" finds nothing, because all requirements in the three wikis are still drafts.

![The map of systems42 by release, as it opens](images/map.png)

- Collapsed, the 12 columns of systems42 take 1,344 pixels. Expanded, they take 3,000.
- Today "Story Map by Release" leaves out features without stories, so three of this wiki's eight epics are missing.
- In this wiki, 43 of the 62 requirements without children are features, which cannot be assigned to a release.

What the rules of the method give, to check the build against:

| Wiki | Cards | Not broken down yet | Headings |
|---|---|---|---|
| systems42 | 47 | 4 | 10 |
| systems42-dashboard | 19 | 43 | 17 |
| shop example (Opus) | 2 | 0 | 1 |
