---
id: FR-091
type: functional-requirement
title: Export a wiki to the root of a site
status: draft
created: 2026-12-28
updated: 2026-12-28
sources: ["[[SRC-073-story-export-a-wiki-to-the-root-of-a-site]]"]
related: ["[[STK-010-operators]]", "[[FR-043-the-dashboard-checks-the-metamodel-version]]"]
tags: [functional-requirement]
stereotype: agile
level: story
parent: ["[[FR-088-publish-a-project-s-own-wiki-as-a-static-site]]"]
building-blocks: ["[[BB-006-public-website-builder]]"]
priority: Should
lane: backbone
order: 91
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]", "[[GOAL-008-one-way-into-every-systems42-wiki]]"]
delivery: implemented
delivery-checked: 2026-12-28T21:50:00+01:00
---

# Export a wiki to the root of a site

## Story

As a [[STK-010-operators|person who sets up a project wiki]] I want **to export my wiki as static files for the root of an address**, so that **I can publish it with any static host**.

> follows [[user-story-format]]

**Acceptance criteria.**

> follows [[acceptance-criteria]]

1. **Given** a wiki, **when** the person exports it as a site of its own, **then** its start page is `index.html` in the output folder, without the dashboard's website and the demos.
2. **Given** the export, **when** someone looks through it, **then** nothing points to `/demo/`, no page has a demo bar, and every footer says "Static · read-only".
3. **Given** the export is served at the root of an address, **when** a reader uses search, issue filters, a clickable diagram or the brand's intro, **then** it works as in the demo.
4. **Given** a missing required page, a broken link, a call to a running dashboard or a broken issue filter, **when** the export runs, **then** it fails and names the fault.
5. **Given** the person asked to stop on a version mismatch, **when** the release does not fit the wiki, **then** the export fails.
6. **Given** the person did not ask for a site of its own, **when** the build runs, **then** it produces the dashboard's website and demos as before.

**Scope.** in: the export and its checks · out: as in [[FR-088-publish-a-project-s-own-wiki-as-a-static-site]].

## Hierarchy

- **Parent:** [[FR-088-publish-a-project-s-own-wiki-as-a-static-site]]
- **Children:** none (a story).

> [!note] Open points
> None.
