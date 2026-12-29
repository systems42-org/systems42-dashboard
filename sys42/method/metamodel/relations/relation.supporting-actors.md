---
type: metamodel
construct: relation
name: supporting-actors
field: supporting-actors
direction: directed
semantics: actor
inverse: functional-requirements-supported
edges:
  - {from: functional-requirement, to: stakeholder, cardinality: "0..*", note: "for stereotype use-case"}
  - {from: functional-requirement, to: external-interface, cardinality: "0..*", note: "for stereotype use-case"}
  - {from: functional-requirement, to: building-block, cardinality: "0..*", note: "for stereotype use-case; a block outside the scope of the use case"}
---

# Relation: supporting actors

The other actors of a Cockburn use-case requirement, also called secondary
actors. Each acts in a step of the main flow or an extension. Someone who only
has an interest is no actor, nor is a group of the primary actor. Supporting
actors stand outside the use case's [[relation.use-case-scope|scope]], as the
[[relation.primary-actor|primary actor]] does. A block that only implements the
use case is an [[relation.implemented-by|implemented-by]] link, not an actor.
