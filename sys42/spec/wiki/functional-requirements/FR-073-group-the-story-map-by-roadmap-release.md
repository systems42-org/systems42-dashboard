---
id: FR-073
type: functional-requirement
title: See the requirements map by release
aliases: ["Group the story map by roadmap release"]
status: draft
created: 2026-12-06
updated: 2026-12-28
sources:
- '[[SRC-062-resources-teams-and-roadmap-in-the-dashboard]]'
- '[[SRC-071-requirements-map-views-and-filters]]'
related:
- '[[FR-072-show-and-sort-releases-from-the-roadmap]]'
tags:
- functional-requirement
stereotype: agile
level: story
parent:
- '[[FR-047-see-the-requirements-as-a-story-map]]'
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 73
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
delivery: implemented
delivery-checked: 2026-12-28T20:26:53+01:00
---

# See the requirements map by release

## Story

As a [[STK-001-readers|reader]] I want to **see one row per release in the requirements map**, so that **I can see what work is scheduled together**.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- Given a requirement assigned to a release, when the reader views the map by release, then its card stands in the row of that release, as the release entry in R5 (Roadmap) says.
- Given a requirement with slices assigned to different releases, then its card appears in the row of each of those releases with the identifier of the slice assigned there.
- Given releases and requirements with no release assignment, then the rows follow the roadmap order defined by [[FR-072-show-and-sort-releases-from-the-roadmap|the release sort]], and a row "Without a release" comes last.
- Given the row "Without a release", then it marks the implemented requirements and counts them separately.
- Given a release, then the title of its row shows the release's title and the target date at the precision recorded in R5 (Roadmap), for example `2027-Q2`. A release with an open target date shows Open. The row "Without a release" has no target date.

## Hierarchy

- **Parent:** [[FR-047-see-the-requirements-as-a-story-map]]

This follow-up builds on [[FR-072-show-and-sort-releases-from-the-roadmap]]. [Meta DR-046 – Roadmap owns release assignments](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/decisions/DR-046-roadmap-owns-release-assignments.md)

## History

> Priority and scope were confirmed in the [[SRC-062-resources-teams-and-roadmap-in-the-dashboard#Closing round|closing round]].
