---
id: ISS-003
type: issue
title: The goal coverage projection cites decisions from another wiki
status: resolved
created: 2026-11-13
updated: 2026-12-02
sources: ["[[SRC-024-grilling-session-on-the-goal-coverage-matrix]]"]
related: ["[[FR-036-goal-coverage-matrix]]", "[[CON-004-the-dashboard-shows-the-metamodel-it-does-not-define-it]]"]
tags: [issue]
severity: minor
kind: contradiction
category: method
raised-by: Claude
owner: "[[STK-012-maintainers]]"
resolved: 2026-12-02
---

# The goal coverage projection cites decisions from another wiki

**What's unresolved.** Systems42's projection `proj-goal-coverage` (`_system/metamodel/projections/projection.goal-coverage.md`) names `decision: DR-018-projections-from-typed-edges` and cites DR-011 in its text. Both decision records exist only in isaqb-atrium. In this wiki, DR-011 and DR-018 do not exist, and the numbers are taken by nothing or by other decisions later.

**Affects.** [[FR-036-goal-coverage-matrix]], which shows this projection. By [[CON-004-the-dashboard-shows-the-metamodel-it-does-not-define-it]] the fix belongs to Systems42, not to the dashboard.

**Context / evidence.**
- The metamodel says a `decision` reference names a full stem because "projects number their own decisions". A project created from Systems42 still inherits references to decisions it does not have.
- Its field `implemented: "/goals (covering-epic counts)"` also describes an older state of the dashboard.
- Its text says "an objective no epic serves is a gap". Gernot Starke decided on 2026-11-14 that a goal at least one feature serves is not a gap ([[FR-036-goal-coverage-matrix]]). The projection should say so.
- Raised in Systems42 as [meta issue #37](https://github.com/systems42-org/meta/issues/37), covering all three points.

**Options.**
1. The metamodel cites Systems42's own decisions (in `systems42-org/meta`) by a stable name or link, never a project's DR number.
2. Each project rewrites the references when it syncs the method.

**Resolution.** A third option, decided by the human on 2026-12-02 because it is
the simplest and puts no load on derived projects: shipped metamodel pages
cite no decision records. Systems42 drops the `decision:` field from its
projection pages, its lint rejects the field, and `proj-goal-coverage` states
the gap rule of [[FR-036-goal-coverage-matrix]]
([meta PR #127](https://github.com/systems42-org/meta/pull/127)). Resolve this
Issue when this repository has synced the method after that PR. Done on 2026-12-02: this repository synced the method after meta PR #127. Its projection pages carry no `decision:` field, and `proj-goal-coverage` states the gap rule of [[FR-036-goal-coverage-matrix]].
