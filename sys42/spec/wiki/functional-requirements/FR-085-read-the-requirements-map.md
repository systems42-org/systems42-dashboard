---
id: FR-085
type: functional-requirement
title: Arrange the rows and columns of the requirements map
aliases: ["Read the requirements map"]
status: draft
created: 2026-12-28
updated: 2026-12-28
sources: ["[[SRC-071-requirements-map-views-and-filters]]"]
related: ["[[STK-001-readers]]", "[[QR-001-usable-on-phone-and-tablet]]", "[[FR-073-group-the-story-map-by-roadmap-release]]", "[[FR-086-filter-the-requirements-map]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-047-see-the-requirements-as-a-story-map]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 85
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-28T21:18:08+01:00
---

# Arrange the rows and columns of the requirements map

## Story

> follows [[user-story-format]], [[INVEST]]

As a [[STK-001-readers|reader]] I want **to choose what the rows of the requirements map stand for and which columns are open**, so that **I see the whole scope on one screen and can still look into one part of it**.

**Acceptance criteria.**

> follows [[acceptance-criteria]]

Rows and cards:

- **Given** the map, **when** the reader chooses the rows, **then** they stand for releases, delivery, priority, or there is only one row for everything.
- **Given** a wiki with at least one requirement assigned to a release, **when** the map opens, **then** its rows are releases. In any other wiki they are delivery.
- **Given** rows by delivery, **then** there is one row per delivery status and a last row "No delivery status" for the requirements without one ([[SRC-071-requirements-map-views-and-filters#Closing round|decision]]).
- **Given** rows by delivery or priority, **then** those without a card share one line at the end.
- **Given** the map, **when** the reader chooses how the cards are sorted, **then** they follow priority or the sequence in `order`.
- **Given** an implemented requirement, **then** its card stands out by a color and a symbol.
- **Given** a heading, **then** it shows its priority and how many of the cards below it are implemented, such as "3 of 7 implemented".
- **Given** any row, **then** its title counts the cards and says how many of them are not broken down yet.

Columns:

- **Given** an open column, **when** the reader collapses it, **then** it becomes narrow, keeps its title in horizontal text and shows the number of cards in each row. An icon shows that it can be opened again, and selecting its title or a number opens it.
- **Given** a column with several children, **when** the reader fans it out, **then** the children stand side by side, each with its title. Several columns can be fanned out at the same time.
- **Given** a map wider than the screen, **when** it opens, **then** the columns with a card in a release are open, and then as many others from the left as fit. The rest are collapsed.
- **Given** a column the reader opened, collapsed or fanned out, **when** the rows, the order, the filters or the window size change, **then** it stays that way.
- **Given** the map on a screen wider than a phone, **when** the reader opens or collapses all columns at once, **then** every column follows. The reader can also go back to the columns the map opened with.
- **Given** columns out of sight on the right, **then** the map says how many there are, and the reader can go to them from there.

Reading and access:

- **Given** a map larger than the screen, **when** the reader scrolls, **then** the names of the rows and columns stay visible.
- **Given** the map, **when** the reader asks how to read it, **then** a short explanation names columns, cards, headings, colors and levels.
- **Given** any card or heading, **when** the reader selects it, **then** the page of the requirement opens.
- **Given** a phone 320 pixels wide, **then** the columns form a list to unfold, and the page does not scroll sideways. An unfolded column shows only the rows that hold one of its cards.
- **Given** a phone, **then** sorting and the explanation open together with the filters.
- **Given** any button or link of the map, **then** its target is at least 24 pixels high, and 44 pixels on a phone. The width follows [[QR-001-usable-on-phone-and-tablet]].
- **Given** a reader who uses the keyboard, **when** they collapse or expand something, **then** the focus stays on the same control. The name of each button says which requirement it acts on.

Wikis:

- **Given** a wiki on any metamodel version the dashboard supports, also before 11, **then** the dashboard shows the map.
- **Given** a wiki on metamodel 11, **then** the dashboard supports its version and shows no notice about it ([[FR-043-the-dashboard-checks-the-metamodel-version]]).

**Scope.** in: rows, order, columns, reading and access · out: the release rows ([[FR-073-group-the-story-map-by-roadmap-release]]), filters ([[FR-086-filter-the-requirements-map]]), what the map contains (Systems42), a map grouped by goal, a notice when `order` is missing.

## Hierarchy

- **Parent:** [[FR-047-see-the-requirements-as-a-story-map]]
- **Children:** none (a story).

> [!note] Open points
> None.
