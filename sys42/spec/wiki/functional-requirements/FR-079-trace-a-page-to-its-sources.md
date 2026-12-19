---
id: FR-079
type: functional-requirement
title: Trace a page to its sources
status: draft
created: 2026-12-19
updated: 2026-12-19
sources: ["[[SRC-067-github-issue-305-read-both-spec-layouts]]"]
related: ["[[GOAL-006-source-and-status-on-every-statement]]", "[[DT-002-systems42-wiki]]"]
tags: [functional-requirement, navigation]
stereotype: agile
level: story
parent: ["[[FR-034-read-a-page-with-its-links]]"]
building-blocks: ["[[BB-001-python-dashboard]]"]
priority: Must
lane: backbone
order: 79
goal: ["[[GOAL-006-source-and-status-on-every-statement]]"]
delivery: implemented
delivery-checked: 2026-12-19T20:34:20+01:00
---

# Trace a page to its sources

## Story

As a [[STK-001-readers|reader]] I want **to see which sources a page rests on and open each source's record**, so that **I can tell where a statement came from and which other pages the same source fed**.

> follows [[user-story-format]]

A source is the material a page rests on, such as an interview, a ticket or a document. For each captured source the wiki keeps a short record of it in `sys42/spec/archive/sources/`. The dashboard shows these records. It does not show sources that are not captured yet, or the originals.

**Acceptance criteria.** > follows [[acceptance-criteria]]

- **Given** a wiki page that names its sources **when** a reader opens it **then** a "Sources" row shows each source with its ID and title, and each leads to that source's page.
- **Given** a page that names a source the wiki has no record of **when** a reader opens it **then** the row shows that source's ID, marked as not found.
- **Given** a page that names no source **when** a reader opens it **then** the row says "unsourced".
- **Given** a source's page **when** a reader opens it **then** it shows what kind of source it is, where the original lies, when it was captured, the pages it fed as links, and the text of the record.
- **Given** a page whose text links a source, as `[[SRC-001-x]]` or with a folder in front **when** a reader opens it **then** the link leads to that source's page, and the source is not listed among the page's links to other wiki pages.
- **Given** a wiki with sources **when** a reader opens the home page **then** it says how many sources the wiki has.
- **Given** a wiki with sources **when** a reader opens the metamodel page **then** the Source type shows how many sources the wiki has and links one of them as an example.

**Scope.** in: the Sources row, the source page, links to source records, the count on the home page and on the metamodel page · out: a list of all sources, which does not exist yet; the inbox and the captured originals.

## Hierarchy

- **Parent:** [[FR-034-read-a-page-with-its-links]]
- **Children:** none (a story).

> [!note] Open points
> None.
