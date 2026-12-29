---
type: metamodel
construct: relation
name: use-case-scope
aliases: [rel-scope-building-block]
field: use-case-scope
direction: directed
semantics: scope
inverse: use-cases-scoped
edges:
  - {from: functional-requirement, to: building-block, cardinality: "0..1", note: "for stereotype use-case; alternative to context, exactly one scope target in total"}
  - {from: functional-requirement, to: context, cardinality: "0..1", note: "for stereotype use-case; the whole system, alternative to building-block"}
---

# Relation: use-case scope

The one system under discussion of a Cockburn use-case requirement: either
a [[type.building-block|building block]] at any level, or the
[[type.context|context]] when the use case covers the whole system. The field
is required and carries exactly one link in total; the two target types are
alternatives, not two separate scopes. No whole-system building-block page
is needed merely to provide a scope target.

Blocks that only implement the use case are [[relation.implemented-by|implemented-by]] links.
