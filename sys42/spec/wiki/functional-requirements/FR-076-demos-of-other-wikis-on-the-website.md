---
id: FR-076
type: functional-requirement
title: Demos of other wikis on the website
status: draft
created: 2026-12-13
updated: 2026-12-28
sources: ["[[SRC-065-further-demos-on-the-public-website]]", "[[SRC-071-static-site-build-export-a-project-s-own-wiki-to-the-root]]"]
related: ["[[FR-058-a-demo-to-try-without-installing]]", "[[FR-062-the-website-is-built-and-published-from-the-repository]]", "[[QR-006-hostile-wiki-content-is-inert]]", "[[STK-012-maintainers]]"]
tags: ["functional-requirement", "website"]
stereotype: agile
level: feature
parent: ["[[FR-056-a-public-website-for-the-dashboard]]"]
building-blocks: ["[[BB-006-public-website-builder]]"]
priority: Should
lane: backbone
order: 76
goal: ["[[GOAL-002-show-what-systems42-can-do]]"]
delivery:
delivery-checked:
---

# Demos of other wikis on the website

## Story

As a [[STK-013-people-learning-or-presenting-systems42|person who considers using Systems42]] I want **to choose between demos of several wikis**, so that **I see the dashboard and Systems42 on more than one example**.

**PROBLEM / GOAL**

- **Beside the own demo.** The demo of the dashboard's own wiki ([[FR-058-a-demo-to-try-without-installing]]) stays under `/demo/`. Further demos show other Systems42 wikis and follow its rules, except those on which wiki it shows and how the overview introduces it.
- **The list.** The [[STK-012-maintainers|maintainers]] list the further demos in `site/demos.txt`: path, repository, branch or tag, name, short description.
- **Shop Example.** The first demos show `shop-example`, one per model that captured the same sources. `site/demos.txt` alone names their branches. Each demo is labelled with its model, and its content stays unedited, open gaps included.
- **Public and agreed.** A demo shows only a public repository whose owner agrees: it makes the whole wiki public.
- **Harmless files only.** A further demo's wiki brings only images, text files and SVG without script or references outside the file; anything else fails the build ([[QR-006-hostile-wiki-content-is-inert]]).
- **Choice.** Every demo page offers all demos in a drop-down.
- **Found on the overview.** The overview lists every further demo with its name, description and a link ([[SRC-065-further-demos-on-the-public-website|closing round]]).
- **Telling them apart.** The browser tab's title of a further demo carries the demo's own name. Its start page says what the demo shows.

**Success metric(s).** From any demo page a visitor opens every other demo through the drop-down. Two demos of one system differ in their tab titles.

**Scope.** in: further demos, their list, the choice between demos · out: publishing a wiki that is not in the list ([[FR-085-publish-a-project-s-own-wiki-as-a-static-site]]).

## Hierarchy

- **Parent:** [[FR-056-a-public-website-for-the-dashboard]]
- **Children:** none.

> [!note] Open points
> None.
