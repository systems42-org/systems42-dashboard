---
id: SRC-072
type: source
title: "Static site build: export a project's own wiki to the root"
status: captured
created: 2026-12-28
updated: 2026-12-28
tags: [source]
source-type: ticket
origin: archive/captured/static-site-build-export-a-projects-own-wiki-to-the-root.md
captured: 2026-12-28
sha256: b002b84a976fd3f68ec165f8a54612b9e62c2c73f488b707a24291b4bac772f4
captured-pages: ["[[FR-088-publish-a-project-s-own-wiki-as-a-static-site]]", "[[FR-029-the-dashboard-as-a-product]]", "[[FR-056-a-public-website-for-the-dashboard]]", "[[FR-076-demos-of-other-wikis-on-the-website]]", "[[FR-060-documentation-on-the-website]]", "[[BB-006-public-website-builder]]"]
---

# Static site build: export a project's own wiki to the root

GitHub issue [systems42-dashboard#334](https://github.com/systems42-org/systems42-dashboard/issues/334): a project publishes its own wiki at the root of its site, without the dashboard's website and without the demo bar.

## Closing round
- Q1: Is the open point in [[FR-060-documentation-on-the-website]] settled, that the docs page recommends the static export for publishing a wiki? → Yes, removed. The page no longer recommends it.
- Q2: Does [[FR-088-publish-a-project-s-own-wiki-as-a-static-site]] say that publishing makes the whole wiki public ([[QR-004-the-wikis-content-stays-on-the-machine]])? → Yes: drafts and open issues included. The project decides that, the dashboard never publishes by itself.

## Decisions in the opening round
- [[FR-088-publish-a-project-s-own-wiki-as-a-static-site]] belongs to [[FR-029-the-dashboard-as-a-product]], not to [[FR-056-a-public-website-for-the-dashboard]], whose scope only points to it.
- The dashboard's part ends at the finished, checked folder. Hosting, the address, redirects, search engines and additions to the pages are the project's own. So the redirect from `/demo/*` that the source plans for atrium is not part of the requirement.
- It serves [[GOAL-003-answers-without-asking-a-colleague]] and [[GOAL-008-one-way-into-every-systems42-wiki]], not [[GOAL-002-show-what-systems42-can-do]]. Priority Should. The person in the story is the operator ([[STK-010-operators]]).
