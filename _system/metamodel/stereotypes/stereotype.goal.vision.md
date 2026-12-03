---
type: metamodel
construct: stereotype
name: vision
extends: goal
fields:
  - {name: tile_claim, kind: scalar, doc: "one short line for the dashboard's Vision tile"}
rules:
  - "exactly one vision per wiki"
anchors: []
---

# Stereotype: vision

The overarching narrative of the system: the one roof all objectives hang
under. Exactly one per wiki. Objectives point to it with `parent:`; the vision
itself has no parent.

## Writing a vision

- The vision follows the Geoffrey Moore format: for a target group with a
  need, the system is a category that brings a key benefit. The template's
  placeholders say how to fill it, including when to drop the contrast clause.
- `tile_claim:` is one short line (about 90 characters or fewer) for the
  dashboard's Vision tile and the req42 section-01 sub-headline. It is the
  pitch, not the whole Moore paragraph. Empty means no claim is shown.
