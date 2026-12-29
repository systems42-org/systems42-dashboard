---
type: metamodel
construct: type
name: functional-requirement
aliases: [type-functional-requirement, FR]
prefix: FR
folder: wiki/functional-requirements
label: Functional requirement
translations: {de: Funktionale Anforderung}
lifecycle: content
default-stereotype: agile
stereotypes-open: true
fields:
  - {name: stereotype, kind: enum, values: [agile, use-case, ears, prose], required: true, doc: "writing form and level vocabulary. The product stereotypes; on this open type a project stereotype under sys42/custom/stereotypes/ is valid too. An explicit choice, else the parents' shared stereotype, else default_stereotypes.functional-requirement in wiki.yaml, else default-stereotype"}
  - {name: level, kind: scalar, required: true, doc: "one of the stereotype's levels; independent of graph depth"}
  - {name: parent, kind: link-list, relation: parent, doc: "coarser item(s); several allowed, so the hierarchy is a graph"}
  - {name: implemented-by, kind: link-list, relation: implemented-by, doc: "building blocks that implement this requirement or are to implement it; not inherited, and no delivery status"}
  - {name: priority, kind: enum, values: [Must, Should, Could, "Won't"], doc: "MoSCoW"}
  - {name: lane, kind: enum, values: [backbone, platform, display], doc: "backbone = visible scope; platform and display = enabler"}
  - {name: order, kind: int, doc: "narrative order among siblings"}
  - {name: goal, kind: link-list, relation: goal, doc: "goals served; [] = explicit enabler"}
  - {name: delivery, kind: enum, values: [partial, implemented, outdated, removed], doc: "optional implementation state on directly implementable levels; absent means no delivery record"}
  - {name: delivery-checked, kind: timestamp, doc: "optional ISO 8601 check timestamp; Git derives the implementation baseline from the commit that changes either delivery field"}
anchors: [MoSCoW, req42]
---

# Type: functional requirement

req42 section 04, **one functional-requirement type** whose stereotype brings
the levels, the extra fields and the whole body:
[[stereotype.functional-requirement.agile|agile]],
[[stereotype.functional-requirement.use-case|use-case]],
[[stereotype.functional-requirement.ears|ears]] or
[[stereotype.functional-requirement.prose|prose]]. This type has no body of
its own. The hierarchy is the `parent` relation, independent of level; the
requirements map, ranked backlog and goal coverage are projections. Renamed from
"Product Backlog item" in the 2026 edition of req42.

`stereotypes-open: true`: a project may add its own stereotypes for this type.
A project stereotype has the same form as the product's: a page under
`sys42/custom/stereotypes/` and a template under `sys42/custom/templates/<language>/`.
They stay the project's, and sync never touches them. Their names are valid
values of `stereotype:` next to the product's.

- Direct delivery fields are optional and may appear only on levels declared
  implementable by their stereotype. Git history derives the latest baseline
  from a committed `implemented` or `partial` record; an `outdated` state
  preserves that prior baseline.
- `goal: []` is a statement, not an omission: the item is an enabler
  ([[projection.goal-coverage]]).
- A new requirement takes its parents' stereotype and the level directly
  below its deepest parent, unless a stereotype is chosen explicitly. A use
  case sits strictly below each use-case parent and may skip a level
  ([[rule.use-case-child-below-parent]]).
- `parent:` may cross stereotypes. It is unusual and not enforced. The common
  case is an Agile feature or story that refines a use case at level `sea` or
  `fish` (a slice of its flows). The use case's page shows what realizes it;
  it is projected, never stored.

## Writing a page

- Title: see the stereotype's page. On every stereotype the title says what a
  person does or gets: "Record decisions in one place", not "Decision
  records" (a thing); "Browse the wiki in a dashboard", not "Requirements
  dashboard" (a solution); "Redact a meeting source before capture", not
  "… before it enters the inbox" (a folder).
- A problem statement describes the problem of the users or the business,
  not the state of the spec or the tools ("no requirement covers this yet").
- `parent:` is a graph and may skip levels.
- Title language: the wiki's ubiquitous language (AGENTS.md).
- Leave `delivery` and `delivery-checked` blank: only an Implement run sets
  them, and only on levels the stereotype lists in `implementable-levels`.
