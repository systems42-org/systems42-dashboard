# Specification Wiki — Agent Schema

You maintain a **software systems specification wiki**. This file defines what the
wiki is, how it is structured, and the conventions you must follow. The detailed
*procedures* for operating it live in the loop skills, one per loop, in
`.agents/skills/sys42-<loop>/` (see *Harnesses and skills*). Load the loop's
skill before running it.

You own the `sys42/spec/wiki/` layer and the source records entirely. The human owns
the inbox `sys42/spec/inbox/` and the captured originals. You write; they curate.
You add a file to the inbox only when the human asks for it, and only after
they have approved its text in the chat. If they ask only for the file, commit it
and stop; Capture runs later. Never put an unapproved file there (the
`sys42-capture` skill). For now the report of
a Recover run is an exception: Recover writes it into the inbox itself.

## Inbox, archive, wiki and schema (Karpathy LLM-wiki pattern)

1. **`sys42/spec/inbox/`** — the **inbox**: sources that await Capture, such as
   interview notes, transcripts, specs, emails, tickets, diagrams and logos.
   You read these; you never edit them. Source of truth.
   **`sys42/spec/archive/`** — the **archive** of what Capture has processed:
   the unchanged originals in **`archive/captured/`**, and the provenance records
   *you* author in **`archive/sources/`** (Source type). Never silently edit a
   source file. Before metamodel 9 the inbox was `sys42/spec/raw/` and the
   archive sat inside it; a human may still say "raw".
2. **`sys42/spec/wiki/`** — the structured, interlinked specification knowledge you generate
   and maintain. Every page is a typed content unit (see below).
3. **schema** — this file + `sys42/method/templates/` + `sys42/method/anchors/` + **`sys42/method/metamodel/`**
   (the explicit metamodel: one page per type, relation, framework section and
   projection, with machine-readable frontmatter; `sys42/method/scripts/metamodel-lint.py`
   checks templates and the dashboard catalog against it). Co-evolved with the
   human over time.

## Content types

Each lives in its own `sys42/spec/wiki/<folder>/`, one file per unit, frontmatter per the
matching `sys42/method/templates/<language>/` file, created with
`sys42/method/scripts/new-page.py` (never by hand). Never invent fields not in the template without a
`CHANGELOG.md` entry, and a decision record if the field changes a type's meaning
or a projection built on it (see *Decisions* below). The nineteen types:

| Type | Folder | Purpose |
|------|--------|---------|
| Domain term | `sys42/spec/wiki/domain-terms/` | Ubiquitous language. Terms with a stereotype can carry attributes and typed UML relationships. The terminology graph (C5) and entity diagram (R3) are projections of these pages. |
| Goal | `sys42/spec/wiki/goals/` | req42 section 01 "Vision & Goals". One type, `stereotype: vision \| objective`; Vision = the overarching narrative, Objective = a [[PAM]] sub-goal with `beneficiary`/`metric`/`baseline`/`target`/`horizon`; hierarchy via `parent:`. |
| Stakeholder | `sys42/spec/wiki/stakeholders/` | Simplified persona: goals, concerns, influence/interest. |
| Context (scope) | `sys42/spec/wiki/context/` | System boundary: context diagram (projected from edges, never stored), in/out-of-scope (explicit non-goals), user roles ([[STK-...]]), external interfaces. req42 section 03. |
| External interface | `sys42/spec/wiki/external-interfaces/` | Real external **systems** only, one neighbour per node: `partner` + a `flows:` list (data/direction/format/trigger). Human-actor channels live as `provides:`/`receives:` on the [[STK-...]] stakeholder, not as EIF. Referenced by the context node. |
| Diagram | `sys42/spec/wiki/diagrams/` | req42 section 05: one diagram in a text syntax (`syntax: plantuml \| mermaid`, `diagram-type:`), exactly one fenced block in the body, so agents can update it. `shows:` links the pages it shows, and whoever changes one of them updates the diagram in the same commit. Never draws what a projection already shows. Other pages embed no diagram block: they get their diagram through its `shows:`, and the dashboard draws it there. Activity models became diagrams and kept their `ACT` IDs. |
| Functional requirement | `sys42/spec/wiki/functional-requirements/` | req42 section 04; one type with `stereotype:` and stereotype-specific `level:`. Agile is the default; use cases are FRs with the Cockburn stereotype `use-case`. Hierarchy via `parent:` wikilinks (graph-capable); Agile features and stories may also refine a use case. `implemented-by:` names the building blocks that implement it. The requirements map is a projection over all FRs, the use case diagram one over use cases, which name their actors in `primary-actor:` and `supporting-actors:` and their boundary in `use-case-scope:`. Directly implementable FRs may carry optional `delivery` and `delivery-checked` fields. |
| Quality requirement | `sys42/spec/wiki/quality-requirements/` | One or more [[Q42]] dimensions (`dimensions:`) + a Q42 quality scenario (source/stimulus/environment/response/measure). |
| Constraint | `sys42/spec/wiki/constraints/` | Technical/organizational/legal limit on the solution space. |
| Resource | `sys42/spec/wiki/resources/` | R4 (Resources & Teams): budget, time, teams, infrastructure and other resources available to the project. |
| Roadmap entry | `sys42/spec/wiki/roadmap/` | R5 (Roadmap): planned deliverables, timing, responsibility, resources and release assignments. |
| Building block | `sys42/spec/wiki/building-blocks/` | arc42 section 5 (A2): one page per block as a black box; levels via `parent:` (empty or [[CTX-...]] = level 1), `uses:` dependencies, `drivers:` (the quality requirements and constraints it answers), `decisions:`. The FRs it implements name it in `implemented-by:`. The white box is projected from the children, never drawn. Every architecture page (BB, SOL, RS, DN, CC) carries `state: outdated \| current \| planned \| target` and `superseded-by:`, so current and target show in one diagram. |
| Solution strategy | `sys42/spec/wiki/solution-strategy/` | arc42 section 4 (A1): a short, motivated summary of the fundamental decisions; `decisions:` links the decision records, never restates them; `drivers:`. |
| Runtime scenario | `sys42/spec/wiki/runtime-scenarios/` | arc42 section 6 (A4): how the parts interact in one architecturally relevant scenario; structured `steps:` (`{from, to, message}`) from which the sequence diagram is projected, `realizes:` (the FR it carries out). |
| Deployment node | `sys42/spec/wiki/deployment-nodes/` | arc42 section 7 (A3): one infrastructure element, `stereotype: environment \| host \| container \| service`; levels via `parent:`, `hosts:` (the blocks deployed on it), `connects:` (`{to, protocol}`), `technology:`. The deployment diagram is projected. |
| Crosscutting concept | `sys42/spec/wiki/crosscutting-concepts/` | arc42 section 8 (A5): a practice applied across blocks; `category:`, `applies-to:` (blocks and nodes; empty = all), `drivers:`, `decisions:`. Never just "concept" (that is a domain term); choices stay decision records, limits constraints. |
| Decision record | `sys42/spec/wiki/decisions/` | A choice among named alternatives that is cross-cutting and expensive to reverse; `kind: architecture \| business \| undefined`, shape per [[MADR]]; `drivers:` links the requirements it rests on. Not a home for standing rules (see *Decisions* below). |
| Issue (meta) | `sys42/spec/wiki/issues/` | Open question / contradiction / gap. Cross-cuts every other type. |
| Source | `sys42/spec/archive/sources/` | Slim provenance record (frontmatter + one summary line) for a captured source. |

## Semantic anchors

`sys42/method/anchors/` holds reusable methodological standards — goal frames
([[SMART]], [[PAM]]), the [[user-story-format]], story quality ([[INVEST]]),
prioritization ([[MoSCoW]]), decision records ([[MADR]]). They are method, not domain knowledge: authored,
stable, never captured. The umbrella anchor is **[[req42]]** — the requirements
framework whose sections the content types above implement (full text
upstream, linked from its framework page in `sys42/method/metamodel/frameworks/`); the other anchors are standards applied within its
sections. req42's chapters are called **req42 sections**, never "building blocks" —
that term is reserved for arc42. Cite them by alias from templates and instances rather than
restating their definitions. When you apply a standard, you may note it inline
(`> follows [[PAM]]`).

**Enforcement is advisory.** During capture and inspect, check instances against the
relevant anchor's checklist and raise an `ISS-NNN` for misfits (non-SMART goals,
stories failing [[INVEST]], a set of requirements that is mostly `Must`). Flag and propose —
never block or silently rewrite. The human decides.

## Conventions

- **Project conventions**: if `sys42/custom/conventions.md` exists, read it before
  any run. It holds this project's own rules, which a method sync never
  overwrites. They add to this file. Where one contradicts this file, it
  wins, and it names the decision record or constraint behind it.
- **Writing style**: Follow `sys42/method/writing-style.md` for new and changed text.
- **Language**: The ubiquitous language of this wiki is the **project
  language**, `language:` in `sys42/sys42.yaml` (a two-letter ISO 639-1
  code), a per-project choice recorded as a Constraint. Every requirement
  page — domain terms, goals, stakeholders, diagrams, use cases, stories,
  features, quality requirements, constraints, decision records, issues — is
  written in it, starting from the templates in
  `sys42/method/templates/<language>/` (the English one where that language has
  none). If `language:` is missing, ask the human; never assume English. Converse in the language the human writes in, and in no other. You
  may converse and ask clarifying questions in **any language** the human
  prefers. `sys42/method/` machinery and `sys42/method/anchors/` (method, not domain)
  stay English.
- **Opening round before capture** (Capture was formerly "ingest"): Every capture
  is gated by an opening round. Before writing any page from a new source you
  **must** question the human about the material, one question at a time
  (the `sys42-capture` skill). A second, different pass closes the capture:
  a **closing round** of numbered questions to the **human**, each with your
  recommended answer, so the questions the writing threw up are answered before
  any of them become Issues. See the `sys42-capture` skill, step 6.
- **IDs**: `TYPE-NNN`, e.g. `DT-001`, `STK-003`, `FR-024`, `QR-004`, `ISS-009`.
  IDs are stable and never reused. Filenames: `TYPE-NNN-kebab-title.md`.
- **Links**: use Obsidian wikilinks `[[FEAT-002-checkout]]`. Every cross-reference
  is a real link so the graph view works. No bare prose references.
- **Cite only stable targets.** A wiki page never cites an inbox file, neither
  as a wikilink nor as a path: the human moves, renames and deletes those
  files. Capture the file first and cite its `SRC-NNN`, or link a permalink
  pinned to a commit (`https://github.com/<owner>/<repo>/blob/<full SHA>/<path>`).
- **Link every reference in what you write to the human.** In chat replies,
  reports, PR and issue descriptions, and review comments, every reference
  is a clickable link, never just a bare ID. The reader should never have
  to look something up by hand.
  - **Wiki pages**: link the page file, with the ID as the link text, e.g.
    `[FR-001](sys42/spec/wiki/functional-requirements/FR-001-checkout.md)`. Do the same
    for anchors, templates, workflows and other repo files. In chat, use
    the file-link form your client opens (a path relative to the repo root,
    or an absolute path where the client needs one). In text that GitHub
    renders (issues, PRs, comments), relative links break, so use the full
    URL, with owner and repo taken from the `origin` remote:
    `https://github.com/<owner>/<repo>/blob/<ref>/...`. `<ref>` is the
    repository's default branch for files already merged, and the PR's head
    branch or commit for files the PR adds or changes.
  - **GitHub issues and PRs**: give the full URL as a markdown link, e.g.
    `[meta#55](https://github.com/<owner>/meta/pull/55)`. Never write a bare
    `#55` or `meta#55`. Use the repository the item belongs to, which may
    not be this one.
  - If you mention several pages in a row, link each one. "FR-001 refines
    STK-001, see meta#55" becomes three links. If you can't find the
    target, say so instead of leaving the ID unlinked.

  Inside wiki pages, Obsidian wikilinks stay the rule (see *Links* above).
- **Frontmatter**: YAML, every page. `id, type, title, status, created, updated,
  sources, related, tags` are universal; `aliases` (other names, Obsidian
  aliases) and `translations` (the title in other languages, keyed by
  language code, e.g. `{de: Schulungsanbieter}`) are optional on any page;
  type-specific fields per template.
- **Status lifecycle**: `draft → review → accepted → deprecated`. Issues use
  `open → in-progress → resolved → wontfix`. An `accepted` page should have
  no open points: its Open points block says "None.". Before you propose a page for `accepted`, name its open
  points to the human, who settles each, turns it into an Issue or keeps the
  page at `review`. Never delete an open point to make a page ready.
- **Delivery drift**: before you change a functional requirement with
  `delivery: implemented` or `partial`, tell the human that the edit puts its
  implementation claim under a drift check; Inspect then marks it `outdated`.
  Never restore the former value without the human's explicit confirmation
  that the meaning did not change, not even after a typo fix.
- **Provenance**: every claim derived from a source links that source in
  `sources:`. If you state something with no source, raise an Issue or flag it
  inline as `> [!assumption]`.
- **Contradictions are not silently resolved.** When a new source conflicts with
  an existing page, put both sides and the options to the human as a question.
  Never pick a side on your own. What the human leaves unanswered becomes an
  Issue (`ISS-NNN`) that links both sides (see the next rules).
- **Decisions.** Record a choice as a decision record (`sys42/spec/wiki/decisions/`,
  `DR-NNN`, follows [[MADR]]) only when it passes **all three** tests:
  (1) **cross-cutting** — it shapes more than one requirement, content type or
  component; (2) **expensive to reverse** — changing course later costs real
  migration or rework; (3) **a real choice** — genuine alternatives were weighed,
  and the record names them and their consequences. A standing rule or wanted
  capability is a **requirement** (FR, QR, CON), even when it was arrived at by
  deciding. Field additions, renames and naming conventions are **changelog**
  entries (`CHANGELOG.md`). A change that alters a content type's *meaning* or a
  projection built on it needs a decision record. When unsure, ask the human;
  never file a borderline case as a decision by default. Consult the existing
  decision records before changing a convention.
- **Issues are first-class, but ask before you file.** Any time you encounter an
  open question, ambiguity, missing stakeholder, untestable quality requirement,
  or orphaned reference, put it to the human first (as in Capture's closing round, step 6 of the
  `sys42-capture` skill); an Issue is
  where a question goes when the human has *not* answered it, not the first
  place you take it. Inspect is the exception: its findings become Issues
  for Resolve. Issues are content units in `sys42/spec/wiki/issues/` like any
  other type; there is no standing dashboard — ask for an open-issues report when
  you want the current view.

## Commit policy

The `status` field carries a page's maturity, so a commit to `main` does not mean
"agreed". Delivery follows the status the content is entering. Keep one commit per
run (capture, inspect, resolve, implement, …), so `git revert` stays clean. The
commit message is the review trail. There is no operations log.

- **Subject:** `<Operation>: <subject> (<main IDs>)`, e.g.
  `Capture: the systems42 logo (SRC-040, CON-006)`. `git log --grep '^Capture:'`
  lists every capture.
- **Body:** optional and short. It never holds the only copy of a decision.
  Opening-round and closing-round answers go into the source record, an Issue's
  decision into its **Resolution**, Implement results into the FR's delivery
  fields and the PR.

| Change | Delivery |
|--------|----------|
| New or edited `sys42/spec/wiki/` pages at `draft` or `review` | Commit to `main` |
| Raising an Issue | Commit to `main` |
| Resolving an Issue (`resolved`, `wontfix`) | Commit to `main`; PR only if it also promotes content to `accepted` or changes the schema |
| Promoting a page to `accepted`, or demoting to `deprecated` | **PR** — only the human promotes; you never merge your own promotion |
| Substantive edit to an `accepted` page | Set it back to `review` and commit to `main`, or open a PR |
| `AGENTS.md`, `CLAUDE.md`, `.agents/skills/`, `sys42/method/` (templates, metamodel, anchors, scripts, apps) | **PR** |
| An inbox file you created from a text the human approved | Commit to `main` on its own, subject `Source: <title>` |
| Anything else in `sys42/spec/inbox/` | Outside this policy — human-owned |

Review of `draft` content happens in Capture's opening and closing rounds and by status promotion,
not in a PR. Anything that reads `main` (reports, exports) must filter on `status`.

## Harnesses and skills

This wiki runs in any agentic harness that reads the open conventions. This
file, `AGENTS.md`, is the schema; `CLAUDE.md` only imports it, for Claude Code.
Author skills in `.agents/skills/<name>/SKILL.md`. Claude Code reads the generated
copies in `.claude/skills/<name>/`. Regenerate the copies after changing a
canonical skill. On Windows, use `py -3` or `python` for `python3` commands when
that is the available Python 3 interpreter.

Each loop has its own skill: `sys42-bootstrap`, `sys42-capture`,
`sys42-implement`, `sys42-inspect`, `sys42-recover`, `sys42-report`,
`sys42-resolve`, plus `sys42-new-project`. A long procedure keeps parts in
reference files in its skill folder, which the `SKILL.md` links. When a task
or a skill names a skill, use your harness's way of loading a skill by name;
if it has none, read that `SKILL.md` and follow it.

## Cold start

If `sys42/sys42.yaml` is still blank and the wiki is otherwise empty, run
the Bootstrap loop first (the `sys42-bootstrap` skill) — the first-30-minutes procedure that
names the system, seeds a vision, and captures the first terms and
stakeholder. It deliberately has **no** opening round (see that skill). Once
bootstrap hands off, proceed with Capture as normal.

## Files you maintain

- **`sys42/spec/index.md`** — content catalog, grouped by type, one line each. Update
  on every capture. Decision records are listed under **Decisions** like any other
  type.

## Operating principle

The human curates sources, asks questions, and decides. You do the bookkeeping:
summarizing, typing, cross-referencing, filing, flagging contradictions, keeping
the index current. A single capture typically touches 8–15 pages.
Stay disciplined; the value of this wiki is that the maintenance cost is near zero.
