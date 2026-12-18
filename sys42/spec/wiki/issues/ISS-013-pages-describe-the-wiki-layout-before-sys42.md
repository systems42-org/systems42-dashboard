---
id: ISS-013
type: issue
title: Pages describe the wiki layout before sys42
status: resolved
created: 2026-12-17
updated: 2026-12-18
sources: []
related: ["[[BB-005-wiki-launcher]]", "[[FR-063-manage-development-with-make]]"]
tags: [issue]
severity: major
kind: contradiction
category: requirements
raised-by: "[[STK-012-maintainers]]"
owner:
resolved: 2026-12-18
---

# Pages describe the wiki layout before sys42

**What's unresolved.** Since release 0.26.0 the dashboard reads a wiki only from `sys42/`: the configuration in `sys42/sys42.yaml`, the pages in `sys42/spec/wiki/`, the launcher `sys42/dashboard.sh`, and no `Makefile` in a wiki ([meta DR-049](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/decisions/DR-049-systems42-lives-in-one-visible-sys42-folder-with-method-spec.md)). Many current pages described the layout before it: `_system/wiki.yaml`, `_system/apps/dashboard/`, `wiki/` and `raw/` at the root, `./dashboard.sh`, and `make dev`, `make uv` or `make down` in every wiki. Which pages to update, and whether to record DR-049 in this wiki, was open.

**Affects.**
- Building blocks: [[BB-001-python-dashboard]], [[BB-002-uv-cli-and-package-wrapper]]
- Constraints: [[CON-002-dashboard-never-writes-to-the-wiki]], [[CON-003-docker-is-the-supported-way-to-run-it]], [[CON-005-the-dashboard-works-on-systems42-derivatives-only]]
- Crosscutting concept: [[CC-001-tests-of-the-python-dashboard-are-plain-scripts]]
- Decision: [[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]] (draft)
- Domain terms: [[DT-002-systems42-wiki]], [[DT-008-pinned-release]], [[DT-018-metamodel]]
- External interface: [[EIF-001-systems42-wiki]]
- Functional requirements: [[FR-011-explain-the-five-loops]] (its links `[[capture]]`, `[[inspect]]`, `[[resolve]]`, `[[implement]]` and `[[recover]]` point at `_system/workflows/`, which is gone: the loops are skills now), [[FR-029-the-dashboard-as-a-product]], [[FR-030-numbered-releases]], [[FR-031-branding-is-configuration]], [[FR-042-start-a-pinned-release-with-one-command]], [[FR-043-the-dashboard-checks-the-metamodel-version]], [[FR-044-sections-come-from-the-repositorys-metamodel]], [[FR-054-a-start-without-a-container-engine]], [[FR-057-overview-of-the-dashboard-on-the-website]], [[FR-059-downloads-on-the-website]], [[FR-060-documentation-on-the-website]], [[FR-062-the-website-is-built-and-published-from-the-repository]], [[FR-075-the-dashboard-follows-the-project-language]] 
- Quality requirement: [[QR-002-runs-alike-on-linux-and-macos]]
- Solution strategy: [[SOL-002-three-ways-to-run-the-dashboard]], [[SOL-004-the-metamodel-drives-the-dashboard]]
- Stakeholder: [[STK-010-operators]]

Resolved issues and accepted or deprecated decision records also name `_system/`. They tell history and stay as they are.

**Context / evidence.** Meta DR-049, quoted: "Systems42 ships no `Makefile`: one in the root collides with a code repository's own and needs Make, which Windows lacks." Against it, for example, [[FR-029-the-dashboard-as-a-product]]: "`make dev` starts it, `make down` stops it, `make clean` removes what can be rebuilt." The commits "Migrate: move the dashboard repository into the sys42/ layout (DR-049)" and "Edit: links into Systems42 follow its sys42/ layout (DR-049)" moved the files and fixed the links into Systems42, but not the paths in the page text. [[BB-005-wiki-launcher]] and [[FR-063-manage-development-with-make]] are updated already.

**Options.**
1. Update the paths and commands in every affected page in one edit, citing meta DR-049 inline — fast; the pages state a rule whose reasoning lives in another wiki.
2. Capture meta DR-049 as a source first, then update the pages with it in `sources:` — clean provenance; one more step.
3. Update only the pages that make a user-visible claim (FRs, QR, STK, SOL) and leave the rest for their next edit — less churn; stale text stays where readers rarely look.

**Resolution.** Option 1, decided by Gernot Starke on 2026-12-18. The affected pages name the `sys42/` paths and the launcher `./sys42/dashboard.sh`, and cite meta DR-049 where they state the rule. No source record for meta DR-049. [[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]] names `_system/` only in a dated note on what was removed, which stays.
