---
type: metamodel
construct: type
name: context
aliases: [type-context, CTX]
prefix: CTX
folder: wiki/context
label: Context
label_de: Kontext
block: C1
lifecycle: content
naming: "system context name"
fields:
  - {name: kind, kind: enum, values: [business, technical]}
  - {name: diagram, kind: scalar, doc: "always `generated`: the diagram is projected from EIF.flows and STK.provides/receives, never stored (DR-013)"}
anchors: [req42]
projections: [context-diagram]
---

# Type: context

req42 block 03, the scope node: boundary, in / out of scope, user roles, external
interfaces. The context diagram is a [[projection.context-diagram|projection]]; this page
owns the prose and the non-goals, not the picture.

## Writing a page

- `related:` `[[EIF-...]]` interfaces, `[[STK-...]]` roles
- `diagram:` projected on-the-fly from EIF.flows + STK.provides/receives; not stored
