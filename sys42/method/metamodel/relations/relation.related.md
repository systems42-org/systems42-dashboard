---
type: metamodel
construct: relation
name: related
aliases: [rel-related]
field: related
direction: symmetric
semantics: association
inverse: related
edges:
  - {from: any, to: any, cardinality: "0..*", note: "same-slug pages of different types may represent the same concept across views"}
---

# Relation: related

The one **symmetric** relation: "see also", with no further meaning. One page
naming the other is enough, the reverse is projected. Only pages about the same
concept link each other ([[rule.same-slug-same-concept]]).
