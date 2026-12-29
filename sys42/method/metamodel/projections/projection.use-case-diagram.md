---
type: metamodel
construct: projection
name: use-case-diagram
reads:
  - {type: functional-requirement, fields: [title, status, stereotype, level, parent, primary-actor, supporting-actors, use-case-scope]}
  - {type: stakeholder, fields: [title, nature]}
  - {type: external-interface, fields: [title, short-title]}
  - {type: building-block, fields: [title]}
  - {type: context, fields: [title]}
output: diagram
anchor: req42
---

# Projection: use case diagram

Who uses a system, and for what: a UML use case diagram computed from the use
cases, never stored.

- **One diagram per scope.** Use cases with the same
  [[relation.use-case-scope|scope]] share a diagram, and the scope is its system
  boundary. The boundary carries the title of the building block, or for the
  whole system the name of the system. A use case appears only in the diagram
  of its own scope.
- **Which use cases.** Every use case at sea and fish level. A kite appears
  unless a use case below it, directly or further down through `parent:`, is
  shown in the same diagram. Deprecated use cases and
  requirements with another stereotype appear in no diagram.
- **Actors and lines.** Every use case stands inside the boundary. Each actor
  in its [[relation.primary-actor]] and [[relation.supporting-actors]] fields
  stands outside, and a line connects the two. A use case without a primary
  actor is still shown, without that line.
- **Only fields count.** An actor that a use case names only in its text gets
  no line.
- **Not drawn.** `include`, `extend`, actor generalization and the flow inside
  a use case. A `parent:` link means "coarser goal", not "always runs this use
  case", so it is not drawn as `include`.
