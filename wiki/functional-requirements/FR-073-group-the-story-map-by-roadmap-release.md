---
id: FR-073
type: functional-requirement
title: Group the story map by roadmap release
status: draft
created: 2026-12-06
updated: 2026-12-06
sources:
- '[[SRC-062-resources-teams-and-roadmap-in-the-dashboard]]'
related:
- '[[FR-072-show-and-sort-releases-from-the-roadmap]]'
tags:
- functional-requirement
stereotype: agile
level: story
parent:
- '[[FR-047-see-the-requirements-as-a-story-map]]'
building-blocks: []
priority: Should
release: unscheduled
lane: backbone
order: null
goal: []
delivery: null
delivery-checked: null
---

# Group the story map by roadmap release

## Story

As a [[STK-001-readers]] reader I want to **see release groups in the story map**, so that **I can see what work is scheduled together**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- Given a story map that includes a requirement assigned to a release, when the reader views release groups, then its placement comes from the release entry in R5 (Roadmap).
- Given the view includes a requirement with slices assigned to different releases, then the requirement appears in each of those release groups with the identifier of the slice assigned there.

## Hierarchy

- **Parent:** [[FR-047-see-the-requirements-as-a-story-map]]

This follow-up builds on [[FR-072-show-and-sort-releases-from-the-roadmap]]. [Meta DR-046 – Roadmap owns release assignments](https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-046-roadmap-owns-release-assignments.md)
