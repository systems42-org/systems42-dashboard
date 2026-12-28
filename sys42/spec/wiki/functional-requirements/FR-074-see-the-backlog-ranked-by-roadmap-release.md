---
id: FR-074
type: functional-requirement
title: See the backlog ranked by roadmap release
status: draft
created: 2026-12-06
updated: 2026-12-28
sources:
- '[[SRC-062-resources-teams-and-roadmap-in-the-dashboard]]'
- '[[SRC-070-see-the-use-case-diagram]]'
- '[[SRC-071-requirements-map-views-and-filters]]'
related:
- '[[FR-072-show-and-sort-releases-from-the-roadmap]]'
tags:
- functional-requirement
stereotype: agile
level: feature
parent:
- '[[FR-081-see-the-requirements-as-a-whole]]'
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Should
lane: backbone
order: 74
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]"]
---

# See the backlog ranked by roadmap release

## Story

As a [[STK-001-readers|reader]] I want to **see a ranked backlog grouped by roadmap release**, so that **I can see the order of planned work**.

**PROBLEM / GOAL**

- The backlog is a ranked list of requirements, grouped by the release assignments in R5 (Roadmap) and ranked within each release by priority and order.
- Release groups follow the roadmap order defined by [[FR-072-show-and-sort-releases-from-the-roadmap|the release sort]], with unassigned requirements in a group "Without a release" at the end.
- A requirement whose slices are assigned to different releases appears under each assigned release with the slice identifier for that release.

**Success metric(s).** In a wiki with a whole FR in one release and a use case split across two releases, the backlog shows each assigned scope in its release, labels both slices, uses roadmap order for the groups, and follows priority and order within each release. An unassigned requirement appears in the final group "Without a release". In the group headings, the backlog shows target dates next to release titles at the precision recorded in R5 (Roadmap), shows Open for releases with an open target date, and omits the date for "Without a release".

**Scope.** In: the ranked backlog with release and slice labels for metamodel 0.7. Out: the ranked backlog for metamodel 0.6, editing release assignments, and the requirements map.

## Hierarchy

- **Parent:** [[FR-081-see-the-requirements-as-a-whole]]

This follow-up builds on [[FR-072-show-and-sort-releases-from-the-roadmap]]. [Meta DR-046 – Roadmap owns release assignments](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/decisions/DR-046-roadmap-owns-release-assignments.md)

## History

> Priority and scope were confirmed in the [[SRC-062-resources-teams-and-roadmap-in-the-dashboard#Closing round|closing round]].
