---
type: metamodel
construct: projection
name: implements
reads:
  - {type: functional-requirement, fields: [title, status, implemented-by]}
output: list
anchor: arc42
---

# Projection: implements

The inverse of [[relation.implemented-by]] on a building block: the functional
requirements that name this block. Requirements that name a block below it
belong to that block.
