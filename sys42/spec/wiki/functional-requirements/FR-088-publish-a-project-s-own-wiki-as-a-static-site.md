---
id: FR-088
type: functional-requirement
title: Publish a project's own wiki as a static site
status: draft
created: 2026-12-28
updated: 2026-12-28
sources: ["[[SRC-072-static-site-build-export-a-project-s-own-wiki-to-the-root]]"]
related: ["[[STK-010-operators]]", "[[FR-076-demos-of-other-wikis-on-the-website]]", "[[FR-043-the-dashboard-checks-the-metamodel-version]]", "[[QR-004-the-wikis-content-stays-on-the-machine]]"]
tags: [functional-requirement]
stereotype: agile
level: feature
parent: ["[[FR-029-the-dashboard-as-a-product]]"]
building-blocks: ["[[BB-006-public-website-builder]]"]
priority: Should
lane: backbone
order: 88
goal: ["[[GOAL-003-answers-without-asking-a-colleague]]", "[[GOAL-008-one-way-into-every-systems42-wiki]]"]
delivery:
delivery-checked:
---

# Publish a project's own wiki as a static site

## Story

As a [[STK-010-operators|person who sets up a project wiki]] I want **to publish my project's wiki at the root of its own address**, so that **people read it as the project's real specification, without installing or starting anything**.

**PROBLEM / GOAL**

- **The project's site.** The export holds one wiki. Its start page is the start page of the site. The dashboard's website, the demos and the word "demo" do not appear.
- **What works.** Reading every page, search, the issue filters, clickable diagrams and the brand's intro.
- **Static and read-only.** Every page says so. What needs a running dashboard is left out, as in [[FR-058-a-demo-to-try-without-installing]].
- **The project's release.** A project exports with a released dashboard ([[FR-030-numbered-releases]]).
- **The build checks itself.** It fails when a required page is missing, when a link inside the site leads nowhere, when a page still tries to reach a running dashboard, or when an issue filter does not work. On request it also fails on a version mismatch ([[FR-043-the-dashboard-checks-the-metamodel-version]]).
- **Public as a whole.** Publishing makes the whole wiki public, drafts and open issues included. The project decides that, the dashboard never publishes by itself ([[SRC-072-static-site-build-export-a-project-s-own-wiki-to-the-root#Closing round|decision]]).
- **Only when asked for.** Without the project's choice, the build produces the dashboard's website as before.

**Success metric(s).** A wiki exported to an empty folder and served at the root of an address opens with its own start page. No link, script, search result or diagram points to `/demo/`. Each check fails on an export with the matching fault.

**Scope.** in: the finished, checked folder of static files · out: hosting, the address, redirects from old links, whether search engines may list the site, and additions to its pages. The project takes care of these ([[SRC-072-static-site-build-export-a-project-s-own-wiki-to-the-root#Decisions in the opening round|decision]]).

## Hierarchy

- **Parent:** [[FR-029-the-dashboard-as-a-product]]
- **Children:** [[FR-091-export-a-wiki-to-the-root-of-a-site]]

> [!note] Open points
> None.
