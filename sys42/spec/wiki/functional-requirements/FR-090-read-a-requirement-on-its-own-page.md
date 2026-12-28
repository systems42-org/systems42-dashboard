---
id: FR-090
type: functional-requirement
title: Read a requirement on its own page
status: draft
created: 2026-12-28
updated: 2026-12-28
sources: ["[[SRC-034-dashboard-requirements-moved-from-meta]]", "[[SRC-035-grilling-session-on-the-requirements-moved-from-meta]]"]
related: ["[[STK-001-readers]]", "[[FR-027-issues-on-the-page-they-affect]]", "[[FR-047-see-the-requirements-as-a-story-map]]", "[[FR-048-show-the-delivery-status-of-a-requirement]]", "[[FR-079-trace-a-page-to-its-sources]]", "[[FR-089-see-the-requirements-from-the-goals-down]]", "[[DR-006-interactive-diagrams-are-projected-on-the-server-and-laid-out-in-the-browser]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-081-see-the-requirements-as-a-whole]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 90
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]", "[[GOAL-004-requirements-with-reasons-and-checks]]"]
delivery: implemented
delivery-checked: 2026-12-28T20:37:06+01:00
---

# Read a requirement on its own page

## Story

> follows [[user-story-format]], [[INVEST]]

As a [[STK-001-readers|reader]] I want **to read a requirement on its own page, together with what it belongs to and what belongs to it**, so that **I understand it in its context and can go up or down from there**.

**Acceptance criteria.**

> follows [[acceptance-criteria]]

- **Given** a requirement of any stereotype, **when** the reader opens it, **then** its page shows its text, stereotype, level, status, priority and release.
- **Given** a requirement with a parent, **then** the path at the top of the page leads up through the requirements above it.
- **Given** a requirement with others below it, **then** a diagram shows them, whatever their stereotype. With more than 15 below it, the diagram shows only the direct children, and each says how many more are below it.
- **Given** building blocks linked to the requirement, **then** the diagram shows them too. From metamodel 11 on, the requirement names them in `implemented-by:`. In older wikis, the block names the requirement in `drivers:`.
- **Given** a requirement or building block in the diagram, **when** the reader selects it, **then** its page opens. The same links stand as text below the diagram.
- **Given** a requirement with nothing below it and no building block, **then** its page shows no diagram.

**Scope.** in: the text, the path upwards and the diagram · out: what other requirements describe on this page, such as the delivery status ([[FR-048-show-the-delivery-status-of-a-requirement]]), its issues ([[FR-027-issues-on-the-page-they-affect]]) and its sources ([[FR-079-trace-a-page-to-its-sources]]).

## Hierarchy

- **Parent:** [[FR-081-see-the-requirements-as-a-whole]]
- **Children:** none (a story).

> [!note] Open points
> - The diagram is a static Mermaid diagram. A diagram the reader can drag and filter ([[DR-006-interactive-diagrams-are-projected-on-the-server-and-laid-out-in-the-browser]]) is not built.

## History

> The diagram was part of [[FR-047-see-the-requirements-as-a-story-map]], as its detail diagram. Peter Gerstbach decided on 2026-12-28 that the page of a requirement has a requirement of its own.
