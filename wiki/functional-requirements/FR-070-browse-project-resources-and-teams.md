---
id: FR-070
type: functional-requirement
title: Browse project resources and teams
status: draft
created: 2026-12-06
updated: 2026-12-06
sources:
- '[[SRC-062-resources-teams-and-roadmap-in-the-dashboard]]'
related: []
tags:
- functional-requirement
stereotype: agile
level: story
parent:
- '[[FR-044-sections-come-from-the-repositorys-metamodel]]'
building-blocks: ["[[BB-001-python-dashboard]]", "[[BB-003-go-dashboard]]"]
priority: Must
release: unscheduled
lane: backbone
order: 70
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-06T21:53:16+01:00
---

# Browse project resources and teams

## Story

As a [[STK-001-readers|reader]] I want to **open R4 (Resources & Teams) and browse its resource pages**, so that **I can find the resources available to the project**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- Given a wiki whose metamodel declares R4 (Resources & Teams) and whose resources include Team Alpha, when a reader opens that section, then the ordinary section list includes Team Alpha.
- Given Team Alpha in the resource list, when the reader selects it, then the dashboard opens the resource page.

## Hierarchy

- **Parent:** [[FR-044-sections-come-from-the-repositorys-metamodel]]

## History

> Priority and scope were confirmed in the [[SRC-062-resources-teams-and-roadmap-in-the-dashboard#Closing round|closing round]].
