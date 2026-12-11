---
type: metamodel
construct: rule
name: use-case-child-below-parent
aliases: [rule-use-case-child-below-parent]
applies-to: {type: functional-requirement}
check: "A use case whose parent is a use case sits on a lower level than that parent. It may skip a level (fish directly under kite), but never sits on the same or a higher level. Parents with another stereotype are not checked."
confidence: high
action: ask
derived-from: "[[stereotype.functional-requirement.use-case]]: the goal levels kite, sea and fish, ordered from coarse to fine"
---

# Rule: use-case child below parent

A use case whose parent is a use case sits on a lower level than that parent.
It may skip a level, because an intermediate use case may be added later and
the children moved under it. It never sits on the same or a higher level, so
a kite never has a kite as a child. Parents with another stereotype are not
checked: mixing stereotypes across `parent:` is allowed.
