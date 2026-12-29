---
type: metamodel
construct: relation
name: implemented-by
aliases: [rel-concerns]
field: implemented-by
direction: directed
semantics: assignment
inverse: implements
edges:
  - {from: functional-requirement, to: building-block, cardinality: "0..*", note: "set at capture, or when the building block is created later; not inherited from a parent"}
---

# Relation: implemented by

"That building block implements this requirement, or is to implement it." The
one link between a functional requirement and a building block. It says nothing
about the delivery status, which the delivery fields hold.

The link is stored on the requirement only. The page of the building block
shows the inverse as a projection ([[projection.implements]]). A requirement
belongs only to the blocks it names itself: a child does not inherit the
blocks of its parent. What drives a building block beyond its functions,
quality requirements and constraints, stands in its
[[relation.drivers|drivers]].
