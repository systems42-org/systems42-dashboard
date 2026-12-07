---
id: FR-073
type: functional-requirement
title: Group the story map by roadmap release
status: draft
created: 2026-12-06
updated: 2026-12-07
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
building-blocks: ["[[BB-001-python-dashboard]]", "[[BB-003-go-dashboard]]"]
priority: Should
lane: backbone
order: 73
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-07T17:21:24+01:00
---

# Group the story map by roadmap release

## Story

As a [[STK-001-readers|reader]] I want to **see release groups in the story map**, so that **I can see what work is scheduled together**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- Given a wiki on metamodel 0.6, when the reader opens the story map, then the release-grouped view is unavailable. The release-grouped view is available for metamodel 0.7.
- Given a story map that includes a requirement assigned to a release, when the reader views release groups, then its placement comes from the release entry in R5 (Roadmap).
- Given the view includes a requirement with slices assigned to different releases, then the requirement appears in each of those release groups with the identifier of the slice assigned there.
- Given release groups and requirements with no release assignment in the view, when the groups are displayed, then the releases follow the roadmap order defined by [[FR-072-show-and-sort-releases-from-the-roadmap|the release sort]] and an Unplanned group comes last.
- Given a release in the story map, when the reader views its group, then the heading shows the target date next to the release title at the precision recorded in R5 (Roadmap), for example `2027-Q2`. A release with an open target date shows Open. The Unplanned heading has no target date.

## Hierarchy

- **Parent:** [[FR-047-see-the-requirements-as-a-story-map]]

This follow-up builds on [[FR-072-show-and-sort-releases-from-the-roadmap]]. [Meta DR-046 – Roadmap owns release assignments](https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-046-roadmap-owns-release-assignments.md)

## History

> Priority and scope were confirmed in the [[SRC-062-resources-teams-and-roadmap-in-the-dashboard#Closing round|closing round]].
