---
id: SRC-062
type: source
title: Resources & Teams and Roadmap in the dashboard
status: captured
created: 2026-12-06
updated: 2026-12-06
tags:
- source
source-type: document
origin: archive/captured/resources-and-teams-dashboard.md
captured: 2026-12-06
sha256: 4fbbd24f16177fa6978bbd291f0b18734a73655479c18e54b418e16aba4921c5
captured-pages:
- '[[FR-070-browse-project-resources-and-teams]]'
- '[[FR-071-browse-roadmap-entries-in-delivery-order]]'
- '[[FR-072-show-and-sort-releases-from-the-roadmap]]'
- '[[FR-073-group-the-story-map-by-roadmap-release]]'
- '[[FR-074-see-the-backlog-ranked-by-roadmap-release]]'
---

# Resources & Teams and Roadmap in the dashboard

Approved raw input for resource browsing, chronological roadmap browsing, and release information in the Systems42 Dashboard.

## Closing round

1. Confirm the capture priorities and separate follow-up views → Must for resource browsing and migration of the existing release displays and sort. Should for the chronological roadmap list and for the release-grouped Story Map and Backlog Ranking as separate follow-up requirements.

2. How do metamodel 0.6 wikis show and sort releases alongside 0.7 support? → Keep the existing frontmatter-based display and sorting for 0.6. Use R5 (Roadmap) for 0.7 and apply roadmap ordering even before the browse view is delivered. In both grouped follow-up views, place unassigned work in a final Unplanned group. Confirmed after the requirements tandem review.

3. Which metamodel version is in scope for the two new grouped views? → The release-grouped Story Map and Backlog Ranking are for metamodel 0.7 only. Existing 0.6 views keep the behavior recorded above.

## Decisions while grilling

- Use the ordinary section list for R4 (Resources & Teams) and list R5 (Roadmap) by delivery period. Equal starts sort by coarser precision then ID. Open timing sorts last by ID.
- For metamodel 0.7, keep one row per requirement and read the existing release column, sort and badges from the roadmap. Multiple assignments are displayed with their slice identifiers; sorting uses the earliest release. Requirements without an assignment sort last and show no release label.
- For the two grouped follow-up views, show a sliced requirement under each assigned release and label the slice for that release. [Meta DR-046 – Roadmap owns release assignments](https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-046-roadmap-owns-release-assignments.md)
