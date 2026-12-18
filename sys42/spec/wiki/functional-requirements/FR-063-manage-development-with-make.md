---
id: FR-063
type: functional-requirement
title: Manage development with make
status: draft
created: 2026-11-22
updated: 2026-12-17
sources: ["[[SRC-041-managing-development-with-make]]", "[[SRC-042-grilling-session-on-development-with-make]]", "[[SRC-064-dropping-the-go-and-macos-apps]]"]
related: ["[[STK-012-maintainers]]", "[[STK-010-operators]]", "[[BB-005-wiki-launcher]]", "[[FR-030-numbered-releases]]", "[[FR-042-start-a-pinned-release-with-one-command]]", "[[FR-054-a-start-without-a-container-engine]]", "[[FR-062-the-website-is-built-and-published-from-the-repository]]", "[[CON-002-dashboard-never-writes-to-the-wiki]]", "[[CC-001-tests-of-the-python-dashboard-are-plain-scripts]]"]
tags: ["functional-requirement", "product"]
stereotype: agile
level: feature
parent: ["[[FR-029-the-dashboard-as-a-product]]"]
priority: Should
lane: backbone
order: 63
goal: ["[[GOAL-008-one-way-into-every-systems42-wiki]]"]
---

# Manage development with make

## Story

As a [[STK-012-maintainers|maintainer]] I want **a short `make` target for each routine task of development**, so that **I run, test, preview and release the dashboard without looking up a script**.

**PROBLEM / GOAL**

- **Four task areas.** Each has its targets in the `Makefile` at the root of the dashboard's repository:
  - run the dashboard: `dev`, `uv`, `down` ([[FR-042-start-a-pinned-release-with-one-command]], [[FR-054-a-start-without-a-container-engine]])
  - test and clean: `test`, `clean` ([[CC-001-tests-of-the-python-dashboard-are-plain-scripts]])
  - the public website: `site`, `site-show`, `site-down` ([[FR-062-the-website-is-built-and-published-from-the-repository]])
  - releases: `version`, `publish` ([[FR-030-numbered-releases]])
- **The list is in `make`.** `make` without a target prints every target with one line on what it does.
- **A thin wrapper.** A target calls one script. The logic is in `sys42/dashboard.sh`, in `dashboard/dev.sh` and in the scripts under `site/`.
- **Only in the dashboard's repository.** A Systems42 wiki ships no `Makefile` ([meta DR-049](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/decisions/DR-049-systems42-lives-in-one-visible-sys42-folder-with-method-spec.md)). There, the [[STK-010-operators|people who run a dashboard]] call the launcher `./sys42/dashboard.sh` ([[BB-005-wiki-launcher]]). `make` names the launcher command behind `dev`, `uv`, `down` and `clean`.
- **Content is safe.** No target changes `sys42/spec/` or `sys42/custom/` ([[CON-002-dashboard-never-writes-to-the-wiki]]). `clean` removes only what can be rebuilt.

**Success metric(s).** `make` lists every target of the `Makefile`. Each recipe is one call of a script. After `make clean`, `git status` shows no change in `sys42/spec/` and `sys42/custom/`.

**Scope.** in: the targets of the four task areas, the help text · out: a `Makefile` in a Systems42 wiki; other commands of the launcher such as `logs`, `update`, `rebuild` and `local`, which are called on the script.

## Hierarchy

- **Parent:** [[FR-029-the-dashboard-as-a-product]]
- **Children:** none.

> [!note] Open points
> None.
