---
id: FR-072
type: functional-requirement
title: Show and sort releases from the roadmap
status: draft
created: 2026-12-06
updated: 2026-12-06
sources:
- '[[SRC-062-resources-teams-and-roadmap-in-the-dashboard]]'
related:
- '[[FR-043-the-dashboard-checks-the-metamodel-version]]'
- '[[FR-034-read-a-page-with-its-links]]'
- '[[FR-047-see-the-requirements-as-a-story-map]]'
tags:
- functional-requirement
stereotype: agile
level: story
parent:
- '[[FR-021-sort-lists]]'
building-blocks: ["[[BB-001-python-dashboard]]", "[[BB-003-go-dashboard]]"]
priority: Must
release: unscheduled
lane: backbone
order: 72
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-06T21:53:16+01:00
---

# Show and sort releases from the roadmap

## Story

As a [[STK-001-readers|reader]] I want to **see release information from R5 (Roadmap) on the views I already use**, so that **I can find what is scheduled after my wiki moves to metamodel 0.7**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- Given a metamodel 0.7 wiki with a whole requirement assigned to release June in R5 (Roadmap), when the reader views the requirements list, hierarchy or requirement page, then the release column or badge shows June. The flat requirements list keeps one row per requirement.
- Given a metamodel 0.7 wiki with separate slice assignments such as main in June and 1a in July, when the reader views those surfaces, then the release column and badges show both with their slice identifiers, such as `June (main), July (1a)`.
- Given a metamodel 0.7 wiki with a requirement that has no release assignment, when the reader views those surfaces, then the release cell is empty and no release badge is shown.
- Given a metamodel 0.7 wiki, when the reader sorts by release alone or as part of a sort preset, then the sort uses the first assigned release in roadmap order. This order applies whether or not [[FR-071-browse-roadmap-entries-in-delivery-order|the roadmap list]] is available: by delivery-period start, coarser period first for equal starts, then entry ID, with open periods last in ID order. Requirements with no assigned release sort last.
- Given a metamodel 0.6 wiki, when the reader views or sorts releases, then its column, badges and sort still use the FR's `release` frontmatter and existing 0.6 behavior, as recorded in the [[SRC-062-resources-teams-and-roadmap-in-the-dashboard#Closing round|closing round]].

## Hierarchy

- **Parent:** [[FR-021-sort-lists]]

[Meta DR-046 – Roadmap owns release assignments](https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-046-roadmap-owns-release-assignments.md)

## History

> Priority and scope were confirmed in the [[SRC-062-resources-teams-and-roadmap-in-the-dashboard#Closing round|closing round]].
