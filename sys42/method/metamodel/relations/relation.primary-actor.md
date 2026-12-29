---
type: metamodel
construct: relation
name: primary-actor
aliases: [rel-primary-actor]
field: primary-actor
direction: directed
semantics: actor
inverse: functional-requirements
edges:
  - {from: functional-requirement, to: stakeholder, cardinality: "0..1", note: "for stereotype use-case; exactly one primary actor in total"}
  - {from: functional-requirement, to: external-interface, cardinality: "0..1", note: "an external system whose goal the use case is"}
  - {from: functional-requirement, to: building-block, cardinality: "0..1", note: "a block outside the scope of the use case"}
---

# Relation: primary actor

The one actor whose goal a Cockburn use-case requirement is: a stakeholder, a
neighbouring system behind an external interface, or a building block outside
the use case's [[relation.use-case-scope|scope]]. The field carries exactly one
link in total; the target types are alternatives. Everyone else who takes part
is a [[relation.supporting-actors|supporting actor]].

A stakeholder that no use case names as an actor and no FR mentions is a
coverage gap (inspect).
