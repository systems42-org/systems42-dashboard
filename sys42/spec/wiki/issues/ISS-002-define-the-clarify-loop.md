---
id: ISS-002
type: issue
title: Define the clarify loop
status: resolved
created: 2026-11-11
updated: 2026-12-01
sources: ["[[SRC-008-grilling-session-on-showing-the-method]]", "[[SRC-056-closing-round-on-recovery-report]]"]
related: ["[[FR-011-explain-the-five-loops]]"]
tags: [issue]
severity: minor
kind: gap
category: method
raised-by: Gernot Starke
owner: "[[STK-012-maintainers]]"
resolved: 2026-12-01
---

# Define the clarify loop

**What's unresolved.** Whether the current Clarify workflow expresses the principle the Systems42 team wants. Gernot Starke and the Systems42 team take this over.

**Affects.** [[FR-011-explain-the-five-loops]], which explains Clarify as one of the five current Systems42 loops.

**Context / evidence.**
- Clarify is pieced together from the grilling step of `_system/workflows/capture.md` (step 6) and the handover at the end of `inspect.md`.
- A starting point, proposed by Claude and not agreed: open questions go to a human, who decides. The answer flows back into the pages. Whatever stays unanswered is kept as an Issue.
- A Clarify workflow now exists. Its existence and the dashboard's explanation do not establish that the Systems42 team has accepted the principle.

**Options.**
1. Take the starting point as it is.
2. The Systems42 team writes its own definition.

**Resolution.** Reopened on 2026-11-24: the earlier closure assumed that the workflow's existence settled the issue. The team has not confirmed that decision.

Resolved on 2026-12-01 by the Systems42 team in Munich, on 2026-11-30 ([meta#75](https://github.com/systems42-org/meta/issues/75#issuecomment-7286026033)). The loop is renamed **Resolve** and defined by its principle: a human picks an open Issue, discusses it with the AI and decides it, and the AI applies the decision. The Issue ends `resolved` or `wontfix`. The workflow is the skill `sys42-resolve`. The title stays as it was, for the record.
