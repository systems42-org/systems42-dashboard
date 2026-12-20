---
id: SRC-067
type: source
title: "GitHub issue #305: read both spec layouts"
status: captured
created: 2026-12-19
updated: 2026-12-19
tags: [source]
source-type: ticket
origin: archive/captured/read-both-spec-layouts.md
captured: 2026-12-19
sha256: 206f94c91bb21b934e13071d980a6b9af9764f056484ff82d924c602698014de
captured-pages: ["[[FR-079-trace-a-page-to-its-sources]]", "[[FR-034-read-a-page-with-its-links]]", "[[CON-005-the-dashboard-works-on-systems42-derivatives-only]]", "[[CON-002-dashboard-never-writes-to-the-wiki]]", "[[DT-002-systems42-wiki]]"]
---

# GitHub issue #305: read both spec layouts

GitHub issue [systems42-dashboard#305](https://github.com/systems42-org/systems42-dashboard/issues/305) by Gernot Starke: one dashboard release reads a wiki in the raw layout (metamodel 0.8) and in the inbox and archive layout (metamodel 0.9).

## Closing round
- Q1: Which priority does [[FR-079-trace-a-page-to-its-sources]] get? → `Must`: provenance on every page is the core of [[GOAL-006-source-and-status-on-every-statement]].
- Q2: Do [[CON-002-dashboard-never-writes-to-the-wiki]] and [[DT-002-systems42-wiki]] name the inbox and the archive instead of `raw/`? → Yes for DT-002. CON-002 names no folder inside: the dashboard writes nothing under `sys42/spec/`.

## Decisions in the opening round
- "Both spec layouts" is unclear. The requirement describes what the dashboard shows of a wiki's sources, not the layouts it reads.
- The dashboard shows only the source records, not the inbox or the captured originals. Their folder, `sys42/spec/archive/sources/`, is a short mention in the story.
- The requirement stays fully valid after the move: it names neither `raw/` nor the move. Mentions of `raw/` on other pages change to the new layout.
- The move gets no transition requirement. A release that lists metamodel 0.8 as supported ([[FR-043-the-dashboard-checks-the-metamodel-version]]) reads a wiki on 0.8 in full, source records in `raw/sources/` included. The release that drops 0.8 drops that too.
- The start check needs no source folder: the dashboard reads neither the inbox nor `raw/`, and Git keeps no empty inbox. [[CON-005-the-dashboard-works-on-systems42-derivatives-only]] names only the folders the dashboard needs.
- The requirement is a story under [[FR-034-read-a-page-with-its-links]], not under [[FR-043-the-dashboard-checks-the-metamodel-version]].
