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
building-blocks: []
priority: Must
release: unscheduled
lane: backbone
order: null
goal: []
delivery: null
delivery-checked: null
---

# Show and sort releases from the roadmap

## Story

As a [[STK-001-readers]] reader I want to **see release information from R5 (Roadmap) on the views I already use**, so that **I can find what is scheduled after my wiki moves to metamodel 0.7**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- Given a metamodel 0.7 wiki with a whole requirement assigned to release June in R5 (Roadmap), then the release column and the release badges on the hierarchy and requirement page show June. The flat requirements list keeps one row per requirement.
- Given separate slice assignments such as main in June and 1a in July, then the release column and badges show both with their slice identifiers, such as `June (main), July (1a)`.
- Given a reader sorts the requirements by release, alone or with other sort keys, then the release sort follows the roadmap list order and uses the earliest assigned release per requirement. Requirements with no assignment sort last and show an empty release cell and no release badge.

## Hierarchy

- **Parent:** [[FR-021-sort-lists]]

[Meta DR-046 – Roadmap owns release assignments](https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-046-roadmap-owns-release-assignments.md)
