---
type: metamodel
construct: type
name: building-block
aliases: [type-building-block, BB]
prefix: BB
folder: wiki/building-blocks
label: Building block
translations: {de: Baustein}
lifecycle: content
fields:
  - {name: parent, kind: link, relation: parent, doc: "the enclosing block; empty or a [[type.context|context]] page = level 1"}
  - {name: drivers, kind: link-list, relation: drivers, doc: "the quality requirements and constraints this block answers; functional requirements name the block in implemented-by"}
  - {name: decisions, kind: link-list, relation: shaped-by, doc: "the decision records that shaped this block"}
  - {name: uses, kind: link-list, relation: uses, doc: "static dependencies on other blocks or external interfaces — the arrows of the white box"}
  - {name: location, kind: scalar, doc: "optional: directory / module / package in the code"}
  - {name: state, kind: enum, values: [outdated, current, planned, target], doc: "outdated = historical, no longer in use; current = in use today; planned = decided, not built yet; target = the intended end state; empty = target"}
  - {name: superseded-by, kind: link, relation: superseded-by, doc: "on a replaced page: its successor"}
anchors: [arc42]
---

# Type: building block

arc42 section 5, the Building Block View: one page per block, described as a
**black box** (purpose, interfaces, quality, open issues). Levels come from
[[relation.parent]]; a block's **white box** — its children and their [[relation.uses]]
arrows — is a [[projection.whitebox|projection]], never drawn by hand. A block names the
glossary terms it implements in `related:`, and the quality requirements and
constraints it answers in [[relation.drivers]]. The functional requirements it
implements are [[projection.implements|projected]] from their `implemented-by:`. A block can also be the [[relation.use-case-scope|scope]] of a
use case, or an actor of a use case whose scope lies elsewhere.

## Writing a page

- Title: the block's name as the team says it, e.g. "Capture pipeline".

One page per building block. The white box (children + their `uses:` arrows) is projected by the dashboard from the children's `parent:` — never draw it here. Prefer relevance over completeness.

- `related:` `[[DT-...]]` the domain terms this block implements, `[[ISS-...]]`
- `drivers:` `[[QR-...]]`, `[[CON-...]]` this block answers. Never a goal or a functional requirement: add this block to `implemented-by:` on each requirement it implements, also when the block comes later than the requirement
- `decisions:` `[[DR-...]]` that shaped this block
- `uses:` `[[BB-...]]` / `[[EIF-...]]` it depends on (arrows of the white box)
- `state:` outdated | current | planned | target; empty = target
- `parent:` `[[BB-...]]` the enclosing block; empty or `[[CTX-...]]` = level 1
- `location:` optional: directory / module / package in the code
- `superseded-by:` `[[BB-...]]` on a replaced page: its successor
