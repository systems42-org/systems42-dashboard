---
type: metamodel
construct: projection
name: requirements-map
aliases: [proj-story-map]
reads:
  - {type: functional-requirement, fields: [title, status, stereotype, level, parent, priority, order, goal, delivery, implemented-by]}
  - {type: roadmap-entry, fields: [title, kind, release-key, target-date, targets]}
output: table
anchor: story-mapping
---

# Projection: requirements map

One map of all functional requirements, whatever their stereotype, arranged by
[[relation.parent]] and by release. It grew out of Patton's
[[story-mapping|story map]] and is never stored.

- **Which requirements.** All but the deprecated ones, each with its level. The
  map does not claim that a level of one stereotype equals a level of another.
- **Columns.** Each requirement without a parent that has children is a column,
  by `order`, then ID. Those with neither parent nor children share one column.
- **Below them.** The children, stacked and indented. A requirement with several
  parents appears under each of them and is marked. A `parent:` that leads to no
  page is reported.
- **Card.** A requirement at a level its stereotype declares directly
  implementable (`implementable-levels`), also when it has children.
- **Card "not broken down yet".** A requirement at another level without
  children, such as a feature without stories.
- **Heading.** A requirement at another level with children.
- Cards and headings are worked out without the deprecated pages and before any
  filter. A filter never turns a heading into a card.
- **Rows.** The [[type.roadmap-entry|roadmap entries]] of kind `release` in
  roadmap order: by the start of the delivery period, open timing last. The last
  row holds the cards without a release. Only these entries place a card. A
  deliverable does not, and no card inherits the release of its parent.
- **Slices.** A use case split over several releases appears under each of them,
  with the labels of the slices assigned there.
- **Order of the cards.** Among cards with the same parent, and in the shared
  column: by `priority`, `order` and ID, or by `order` and ID. Cards without a
  value come last.
- **Counts.** A requirement with several parents counts once in the total and
  once in each of its columns. Cards "not broken down yet" are counted apart.
- **Goals.** The map shows only the goals a page names itself, never those of
  its parent.

How the map looks, what collapses and which filters it has is up to the tool.
