---
id: FR-071
type: functional-requirement
title: Browse roadmap entries in delivery order
status: draft
created: 2026-12-06
updated: 2026-12-28
sources:
- '[[SRC-062-resources-teams-and-roadmap-in-the-dashboard]]'
- '[[SRC-071-requirements-map-views-and-filters]]'
related: []
tags:
- functional-requirement
stereotype: agile
level: story
parent:
- '[[FR-044-sections-come-from-the-repositorys-metamodel]]'
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 71
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-28T20:26:53+01:00
---

# Browse roadmap entries in delivery order

## Story

As a [[STK-001-readers|reader]] I want to **browse R5 (Roadmap) in delivery order**, so that **I can see when work is planned and open the relevant entries**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- Given a wiki whose metamodel declares R5 (Roadmap), when a reader opens that section from the requirements area, then the dashboard lists its roadmap entries.
- Given target periods at day, month, quarter or year precision, when the list is displayed, then it shows the recorded precision and orders entries by period start. For the same start, coarser periods sort first, then entries sort by ID. Entries with open timing sort last by ID.
- Given a listed entry, when a reader opens it, then the reader can see what it delivers and follow any links it provides to planned work, the responsible stakeholder or team, and resources it uses.
- Given a wiki on metamodel 0.7 with R5 (Roadmap), when the reader browses the Requirements overview or opens the Roadmap page, then both the roadmap tile in the overview and the Roadmap page link directly to the [[FR-073-group-the-story-map-by-roadmap-release|requirements map by release]] and [[FR-074-see-the-backlog-ranked-by-roadmap-release|Backlog Ranking]].

## Hierarchy

- **Parent:** [[FR-044-sections-come-from-the-repositorys-metamodel]]

[Meta FR-048 – R5 (Roadmap)](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/functional-requirements/FR-048-record-roadmap-entries.md)

## History

> Priority and scope were confirmed in the [[SRC-062-resources-teams-and-roadmap-in-the-dashboard#Closing round|closing round]].
