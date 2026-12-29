---
type: anchor
title: arc42
aliases: [arc42, arc42-template]
tags: [anchor, framework, architecture]
applies-to: [architecture area, building blocks, decision records]
---

# arc42

The template for communicating and documenting software architecture, by
**Dr. Peter Hruschka & Dr. Gernot Starke** (template V9, July 2025;
<https://arc42.org>, docs at <https://docs.arc42.org>).

## Sections

The sections, with their titles and content types, are on
[[framework.arc42]] and, where shared with req42, on [[framework.commons]].
The type pages linked there say how to write each page. Systems42 defines them.
Where it differs from the original arc42, Systems42 applies.

## Checklist (advisory, during capture and inspect)

- Every block has a purpose sentence; every level-1 block has a `parent:` (or
  deliberately none).
- A block's `drivers:` name the quality requirements and constraints it answers;
  `decisions:` the records that shaped it. The functional requirements it
  implements name it in `implemented-by:`.
- White boxes are not drawn by hand — they are projected from `parent:` and
  `uses:`.
