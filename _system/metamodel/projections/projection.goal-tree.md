---
type: metamodel
construct: projection
name: goal-tree
aliases: [proj-goal-tree]
reads:
  - {type: goal, fields: [stereotype, parent, short_title, tile_claim]}
  - {type: functional-requirement, fields: [stereotype, level, goal]}
output: mermaid
stored: false
implemented: "/goals and /req42/functional-requirements"
anchor: PAM
---

# Projection: goal tree

Vision → objectives from [[relation.parent]]; the goal/epic map on the functional-
requirements page extends it one level down through [[relation.goal]].
