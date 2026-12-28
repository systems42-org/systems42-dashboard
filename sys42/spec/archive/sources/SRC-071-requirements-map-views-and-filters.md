---
id: SRC-071
type: source
title: Requirements map, views and filters
status: captured
created: 2026-12-28
updated: 2026-12-28
tags: [source]
source-type: document
origin: archive/captured/requirements-map-view-and-filters/requirements-map-view-and-filters.md
captured: 2026-12-28
sha256: ace2f3572c5ad7f3258177fbf7add5458fdc769d0528670e7390357430a70da8
captured-pages: ["[[FR-047-see-the-requirements-as-a-story-map]]", "[[FR-073-group-the-story-map-by-roadmap-release]]", "[[FR-085-read-the-requirements-map]]", "[[FR-086-filter-the-requirements-map]]", "[[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]]", "[[FR-074-see-the-backlog-ranked-by-roadmap-release]]", "[[FR-082-see-the-use-case-diagram]]", "[[FR-083-see-who-uses-the-system-in-a-use-case-diagram]]", "[[FR-071-browse-roadmap-entries-in-delivery-order]]", "[[FR-048-show-the-delivery-status-of-a-requirement]]", "[[FR-022-lists-keep-sort-and-filter-in-their-address]]", "[[SOL-003-read-only-projections-over-markdown-files]]", "[[BB-001-python-dashboard]]"]
---

# Requirements map, views and filters

Note on [systems42-dashboard#227](https://github.com/systems42-org/systems42-dashboard/issues/227): how the dashboard shows the requirements map of metamodel 11, with its views and filters. A clickable prototype and a screenshot lie next to it.

## Decisions in the opening round

- The capture rests on the note and its prototype. Peter Hruschka's proposal for the layout, which the issue names, is not available. He sees the prototype before the map is built.
- [[FR-047-see-the-requirements-as-a-story-map]] is reworked and keeps its ID. [[FR-073-group-the-story-map-by-roadmap-release]] is adapted to the map, and three stories are new: [[FR-085-read-the-requirements-map]], [[FR-086-filter-the-requirements-map]] and [[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]].
- Requirements that belong to no release stand under "Without a release" in the map and in the backlog ranking ([[FR-074-see-the-backlog-ranked-by-roadmap-release]]). "Unplanned" is wrong for those that are already implemented.
- The address also carries the columns the reader opened, collapsed or fanned out ([[FR-087-switch-between-the-map-the-use-case-diagram-and-the-table]]).

## Closing round

1. **Two implemented stories.** [[FR-083-see-who-uses-the-system-in-a-use-case-diagram]] and [[FR-071-browse-roadmap-entries-in-delivery-order]] are adapted to the map. Their delivery is checked again once the map is built.
2. **Search and filters in the table.** All of them hold there. In the use case diagram only "Agreed only" holds.
3. **"Agreed only" without an agreed use case.** The use case diagram view stays available and says that no use case is agreed.
4. **Priority of the three new stories.** Should.
5. **Requirements without a delivery status.** They stand in a last row "No delivery status", and the delivery filter offers the same value.
6. **[[FR-048-show-the-delivery-status-of-a-requirement]] and the context in the map.** The story now allows the context. Its delivery is checked again once the map is built.
