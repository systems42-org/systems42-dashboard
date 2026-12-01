---
type: metamodel
construct: notation
name: use-case
aliases: [Cockburn, "Use case"]
title: Cockburn use case
summary: "Multi-step interactions with successful alternatives and failure paths, written as Cockburn-style use cases on the goal levels kite, sea and fish."
extends: functional-requirement
levels: [kite, sea, fish]
implementable_levels: [sea, fish]
delivery_states: [partial, implemented, outdated, removed]
fields:
  - {name: primary-actor, kind: link, relation: primary-actor, required: true, doc: "stakeholder whose goal the use case is"}
  - {name: scope-building-block, kind: link, relation: scope-building-block, required: true, doc: "exactly one building block, or the context for a whole-system use case (FR-005)"}
---

<!-- Capture: copy the page template for `notation: use-case` from `# {{title}}`
     onward. Keep only the blocks whose `levels:` marker names the page's
     level, and drop the markers. Title: the primary actor's goal as verb +
     object. New pages get `FR-NNN` IDs. Migrated use cases keep their
     `UC-NNN` IDs. -->

## Derive use cases during Capture

Use the source and recorded human clarifications as evidence for which use
cases to draft. A Kite needs an overarching goal and enough of the interaction
to summarize it. A Sea use case needs a distinct user goal, its primary actor
and an observable outcome. Either level can stand on its own if the evidence
supports that level alone. If it is unclear whether to create a use case or
which level applies, ask in the initial grilling pass. Draft that use case
only once the evidence supports the decision.

When the evidence supports both levels, capture the Kite and its supported Sea
use cases in the same run. Reuse an existing Sea use case with the same actor,
goal and scope. Link new or reused Sea cases to the Kite in `parent:`.
Summarize the overall interaction and handoffs in the Kite. Put detailed steps
in the use case that owns the goal.

In Sea-level main flows and extensions, name who acts in each step. Show the
user's actions, the system's observable responses and any supporting actor's
actions in the order they occur. Use consecutive steps for the same actor when
the interaction calls for it. Include interface details only when the evidence
specifies them.

Use the main flow for a typical successful path. At each step, check for
successful alternatives and failures. Draft the paths and guarantees supported
by the source and the existing wiki. Number each extension after the step where
it branches. Record its condition, the handling and where the flow resumes or
ends as far as the evidence supports them.

Keep branch details in the use case that owns their handling. A Kite extension
links to any Sea or Fish case that describes the detailed handling.

After drafting the supported flow, ask the human about unresolved behavior of
that draft in the Capture closing round. Record confirmed answers with their
provenance and link any questions left open from the affected draft as Issues.

During [implementation or verification](../../workflows/implement.md), derive
acceptance tests from the main flow, extensions and guarantees. Set up each
test using the applicable preconditions and the conditions of the path it
exercises. Check the observable outcomes and the guarantees for that exit.

# {{title}}

<!-- levels: kite, sea, fish -->
## Goal

**Primary actor.** see `primary-actor:` · **Supporting actors.** <[[STK-...]], [[EIF-...]]>
**Scope.** see `scope-building-block:` · **Goal.** <one sentence, from the primary actor's perspective>

<!-- levels: kite, sea, fish -->
## Rationale

<why the primary actor and the business need this outcome>

<!-- levels: kite, sea, fish -->
## Stakeholders & interests

- <[[STK-...]]> — <what they need from this use case>

<!-- levels: sea, fish -->
## Preconditions

- <must hold before the trigger>

<!-- levels: sea, fish -->
## Trigger

<the event that starts the use case>

<!-- levels: kite, sea, fish -->
## Main flow

1. <named actor or system takes an action that advances the goal>
2. <next action or observable response>

<!-- levels: kite, sea, fish -->
## Extensions

<!-- Include extensions supported by the evidence. At Kite level, include a
     branch only if it changes the Kite's outcome, the next user goal or a
     handoff between goals. Keep a retry in the use case that handles it when
     the Kite continues with the same handoff. Number each extension after its
     main-flow step. -->
- *1a.* <condition> → <handling, and where the flow resumes or ends>

<!-- levels: kite, sea, fish -->
## Minimal guarantee

<what holds even when the goal fails>

<!-- levels: kite, sea, fish -->
## Success guarantee

<the end state when the goal succeeds>

<!-- levels: sea, fish -->
## Special requirements

<quality requirements and constraints tied to this use case → [[QR-...]], [[CON-...]]>

<!-- levels: kite, sea, fish -->
## Hierarchy

- **Parent:** see `parent:`.
- **Children:** <lower-level use cases, or rely on `parent:` backlinks; at sea and fish level, Agile features and stories may also refine this use case (the dashboard lists them under "Realized by")>

> [!note] Open points
> <links to [[ISS-...]] for questions left open after the closing round>

<!-- levels: kite, sea, fish -->
## History

<!-- Optional, always last. -->
