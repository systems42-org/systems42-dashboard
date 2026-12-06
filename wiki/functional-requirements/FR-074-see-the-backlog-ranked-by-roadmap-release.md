---
id: FR-074
type: functional-requirement
title: See the backlog ranked by roadmap release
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
level: feature
parent:
- '[[FR-017-browse-by-area-and-section]]'
building-blocks: []
priority: Should
release: unscheduled
lane: backbone
order: null
goal: []
---

# See the backlog ranked by roadmap release

## Story

As a [[STK-001-readers]] reader I want to **see a ranked backlog grouped by roadmap release**, so that **I can see the order of planned work**.

**PROBLEM / GOAL**

- The backlog is a ranked list of requirements, grouped by the release assignments in R5 (Roadmap) and ranked within each release by priority and order.
- A requirement whose slices are assigned to different releases appears under each assigned release with the slice identifier for that release.

**Success metric(s).** In a wiki with a whole FR in one release and a use case split across two releases, the backlog shows each assigned scope in its release, labels both slices, and follows priority and order within each release.

## Hierarchy

- **Parent:** [[FR-017-browse-by-area-and-section]]

This follow-up builds on [[FR-072-show-and-sort-releases-from-the-roadmap]]. [Meta DR-046 – Roadmap owns release assignments](https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-046-roadmap-owns-release-assignments.md)
