---
type: metamodel
construct: rule
name: use-case-actor-outside-scope
applies-to: {type: functional-requirement, stereotype: use-case}
check: "A building block in primary-actor or supporting-actors is not the scope of the use case, does not lie inside it and does not contain it, following parent on the building blocks. With the context as scope, every building block lies inside."
confidence: high
action: ask
derived-from: "[[stereotype.functional-requirement.use-case]]: an actor stands outside the boundary of the system under discussion"
---

# Rule: use-case actor outside scope

An actor stands outside the system boundary that `use-case-scope:` draws. A
building block is therefore no actor of a use case whose scope is that block,
a block above it or a block below it. A use case of the whole system has no
building block as an actor at all. A block that takes part inside the boundary
belongs in `implemented-by:`.
