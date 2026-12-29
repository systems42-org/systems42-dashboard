---
type: metamodel
construct: rule
name: use-case-step-actor-in-field
applies-to: {type: functional-requirement, stereotype: use-case}
check: "Every stakeholder and external interface that a numbered step or extension of the use case links is in primary-actor or supporting-actors. If the scope is a building block, the same holds for a building block outside it. Deprecated use cases are not checked."
confidence: high
action: ask
derived-from: "[[stereotype.functional-requirement.use-case]]: the fields record every actor that takes part"
---

# Rule: use-case step actor in field

The [[projection.use-case-diagram]] reads only the fields, so an actor that only
a step links would be missing from the diagram. Add it to `supporting-actors:`,
or remove the link if it takes no part. The lint finds a step by its number
(`1.` or `*1a.*`). It sees no actor that a step names without a link, and no
actor in the field that acts in no step: Capture and Inspect compare those.
