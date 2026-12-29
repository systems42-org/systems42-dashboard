---
name: sys42-inspect
description: >
  Run the Inspect loop: check the wiki against its rules (contradictions, stale
  claims, requirement delivery drift, orphans, broken links, stale diagrams,
  untestable quality requirements, unsourced claims, source drift, coverage
  gaps) and the relations between pages, fix only mechanical findings, and queue
  the rest for the human. Use when the user runs `/sys42-inspect`, asks to
  inspect, audit, lint or health-check the wiki, or to check its relations or
  links. With the argument `relations`, or when asked only to check the
  relations, run only the relationship inspection.
argument-hint: "[relations]"
---

# Inspect  (the "lint" / health-check pass)

Keep the wiki consistent, current, and complete. This loop was called **audit**
until 2026-10; "inspect" is the Systems42 name for the same loop (see
[[DT-004-inspect]] and [[ACT-002-inspect]]).

## The loop in one breath

> Inspection is triggered automatically (after a capture, at fixed intervals) or
> explicitly by a human.
> 1. The content of the spec is checked against predefined rules / guardrails.
> 2. Every finding is added to the list of Issues for humans to resolve (→ resolve).

The **Checks** below are this wiki's rules ([[DT-028-rule|DT-028]], loop step 1); the **Output** section
realises loop step 2. Run after a capture, periodically, or on request.

**Relations only.** When the argument is `relations`, or the human asks only to
check the relations or links between pages, run [relations.md](relations.md)
and skip the checks below.

## Checks

- **Contradictions** — claims that conflict across pages. Open an `ISS-NNN`
  (kind: contradiction) with both sides quoted; do not pick a winner.
- **Stale claims** — pages a newer source has superseded. Flag and propose update.
- **Orphans** — pages with no inbound wikilinks; decide link or deprecate.
- **Domain terms** — apply [[rule.structure-needs-stereotype]] and
  [[rule.one-term-per-meaning]]. Ask before changing a term’s classification.
- **Missing pages** — concepts referenced but with no page (domain terms used
  but undefined, stakeholders mentioned but not profiled).
- **Broken links and inbox citations** — `metamodel-lint.py` reports every
  wikilink on a wiki page that resolves to no file, and every wikilink or path
  to an inbox file. For an inbox file, propose to capture it or to link a
  permalink pinned to a commit.
- **Link targets** — `metamodel-lint.py` reports every link in a relation
  field that points at a page of a type the relation's `edges` do not allow
  (a stakeholder in `goal:`). If the link points at the wrong page, propose
  the right one. If the pairing is right but missing, that is a gap in the
  method: raise it with the human. The fix belongs in the method's
  repository, never in a project's copy of the relation page, which the next
  sync overwrites.
- **Anchor conformance** — check instances against `sys42/method/anchors/` checklists:
  goals not following [[SMART]]/[[PAM]], stories failing [[INVEST]] or the
  [[user-story-format]], priorities misusing [[MoSCoW]] (e.g. a mostly-`Must`
  hierarchy of functional requirements). Raise an Issue per misfit with the proposed fix; advisory, never auto-rewrite.
- **Untestable quality requirements** — any `QR-NNN` with `testable: false` or no
  quantified measure → Issue.
- **Unsourced claims** — assertions with empty `sources:` and no `> [!assumption]`.
- **Page history and open points** — pages that tell how they came about: a
  History section, dated notes such as "(human, 2026-10-13)", a former name
  in the text instead of `aliases:` (`sys42/method/writing-style.md`). An Open
  points block that is missing where the template has one, open points that
  are settled, and an `accepted` page whose block says anything but "None."
  (in the project language). Propose moving what is not recorded elsewhere
  to the source record and deleting the rest, but keep any requirement
  content of such a note in the page body; for a missing block, propose
  adding it; for an open point on an `accepted` page, propose an Issue or
  `review`.
- **Source drift** — recompute sha256 for each `SRC-NNN` against the file at its
  `origin:` path (archived sources live in `sys42/spec/archive/captured/`); mismatch means
  the captured original changed after capture → re-capture. A missing file at `origin:` is itself
  an Issue.
- **Requirement delivery drift** — run `python3 sys42/method/scripts/delivery.py`.
  For pages with `delivery: implemented` or `partial`, compare the current FR
  with its latest committed active-delivery baseline while ignoring `delivery`
  and `delivery-checked`, and a moved folder in a link to a file in `sys42/spec/`.
  Content changes set `delivery: outdated` and print a diff. Even a likely typo
  requires human review; only the human may confirm no functional change before
  the prior delivery value and a new check timestamp are restored.
  A `REVIEW` line for a page that is `outdated` without drift is a question to
  the human: does the earlier delivery value hold again? Never restore it yourself.
  When a story that refines a use case is `outdated`, the check also lists the
  use case for a human recheck; it never changes the use case itself.
- **Stereotype conformance** — run `python3 sys42/method/scripts/metamodel-lint.py`
  (known stereotype and level, only the fields of the page's type and
  stereotype, required fields filled in, no template variable left; for a use
  case also: one primary actor and one scope, no building block as an actor
  that is the scope, lies inside it or contains it, and every actor that a step
  links in an actor field). Then
  compare each page with its stereotype's template: every block marked for the
  page's level is present and filled in, no `{…}` placeholder is left, and the
  stereotype's anchors for that level hold. For
  use cases: every main-flow step that can fail has an extension, and the
  minimal guarantee is stated (FR-024). Missing content is a finding, never a
  rewrite.
- **Coverage gaps** — Agile features with no stories; Cockburn use-case
  requirements with no acceptance path.
- **Actors in text and fields** — every actor that a use case's text names as
  taking part, even without a link, is in an actor field, and every supporting
  actor acts in a step. The lint finds only actors that a step links. Propose
  the change; the human confirms it.
- **Context edges & projection** — the edges the context diagram is projected from
  (`EIF.flows`, `STK.provides`/`receives`) are the single source of truth.
  Check: every flow names an existing partner/role, the flows are mutually
  consistent, and `build_context_diagram()` renders valid mermaid. There is no
  drift by construction (a pure projection, nothing persisted) — so this is a
  consistency check only, not a redraw loop.
- **Diagrams** — `metamodel-lint.py` checks the structure of every page in
  `sys42/spec/wiki/diagrams/` (one diagram block in the language `syntax:` names, values
  from the lists, existing `shows:` targets). Then report every diagram whose
  `updated:` date is older than that of a page it shows, and raise an Issue
  for a diagram that draws what a projection already shows (context diagram,
  entity diagram, white box, sequence diagram, deployment diagram, goal tree,
  use case diagram).
  Report every fenced ` ```plantuml ` or ` ```mermaid ` block in the body of a
  page that is not a diagram page: a diagram lives only on a diagram page and
  reaches the page through that diagram's `shows:`
  ([meta#102](https://github.com/systems42-org/systems42/issues/102), decision 13).
  Propose the diagram page that replaces the block. Run the dashboard's
  diagram check
  ([systems42-dashboard#250](https://github.com/systems42-org/systems42-dashboard/issues/250))
  for syntax errors. A stale diagram is a finding, never a silent redraw.
- **Relationship / graph edges** — concept-identity links across types (e.g. domain
  term ⇄ building block of the same slug), entity ⇄ import-format. Any other
  one-sided `related:` link is valid, not a finding. This
  is a structural check over the edge graph; run the dedicated [relations.md](relations.md) (the
  graph linter) for it rather than inlining it here.

## Output
1. An **inspection report** presented in chat (or filed as a wiki page if lasting).
2. New/updated `ISS-NNN` for every finding worth tracking.
3. Auto-fix only high-confidence, mechanical issues (exact-match broken link to an
   existing page). Everything judgmental → queue as an Issue for the human.
4. Commit as `Inspect: <scope> (<n> findings, ISS-NNN, …)`.
