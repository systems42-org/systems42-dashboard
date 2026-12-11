---
id: ISS-011
type: issue
title: Modularize the Python dashboard application module
status: resolved
created: 2026-11-24
updated: 2026-12-02
sources: []
related: ["[[BB-001-python-dashboard]]", "[[CON-007-the-python-dashboard-is-the-reference-for-the-other-implementations]]", "[[CC-001-tests-of-the-python-dashboard-are-plain-scripts]]"]
tags: [issue]
severity: major
kind: risk
category: architecture
raised-by: agent
owner: "[[STK-012-maintainers]]"
resolved: 2026-12-02
---

# Modularize the Python dashboard application module

**What's unresolved.** `_system/apps/dashboard/app.py` is 5,342 lines and combines application setup, configuration and security, wiki parsing and rendering, projections, search, HTTP routes, workshop presence, and settings. Decide how to split these responsibilities while keeping the Python app as the reference implementation.

**Affects.** [[BB-001-python-dashboard]], [[CON-007-the-python-dashboard-is-the-reference-for-the-other-implementations]] and [[CC-001-tests-of-the-python-dashboard-are-plain-scripts]]. Changes to shared behavior can affect the Go and Swift parity work.

**Context / evidence.** The module has more than 200 top-level functions and one `Page` class. Existing `catalog.py` and `metamodel.py` show that some responsibilities are already separate. The dashboard is also imported by its CLI and website builder, so moving routes or shared functions needs a stable application entry point.

**Options.**
1. Keep one module and add local conventions — lowest migration cost, but responsibility boundaries remain implicit.
2. Extract cohesive modules behind a small application factory — recommended. Keep `app.py` as the compatibility entry point; move configuration/security, wiki loading and Markdown rendering, domain projections (grouped by area), search, and workshop presence into focused modules. Put route groups in Flask blueprints and keep handlers thin. Pass shared services explicitly to avoid circular imports.
3. Split only when each feature changes — smaller steps, but temporary duplication and inconsistent boundaries may persist.

**Resolution.** Done on 2026-11-24 and confirmed on 2026-12-02: `app.py` holds
229 lines of application setup. The routes live in `web/` (`pages`,
`projections`, `search_session`, `help`, `brand`, `common`), the projections in
`project/` (`architecture`, `common`, `context`, `goals`, `requirements`,
`terms`). `tests/test_module_imports.py` checks which module may import which.
The Python app stays the reference implementation.
