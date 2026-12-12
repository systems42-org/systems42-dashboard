---
type: metamodel
construct: relation
name: captured-pages
aliases: [rel-captured-pages]
field: captured-pages
direction: directed
semantics: provenance
inverse: sources
edges:
  - {from: source, to: any, cardinality: "0..*"}
---

# Relation: captured pages

The reverse of [[relation.sources]], maintained by capture: the pages a source
was captured into.
