---
type: metamodel
construct: projection
name: goal-tree
aliases: [proj-goal-tree]
reads:
  - {type: goal, fields: [stereotype, parent, short-title]}
output: tree
anchor: PAM
---

# Projection: goal tree

Vision → objectives from [[relation.parent]]. Which requirements serve an
objective is on [[projection.goal-coverage]].
