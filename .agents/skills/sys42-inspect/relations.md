# Relationship inspection  (the graph / link linter)

Keep the **edge graph** complete, so the wiki navigates both ways and
every projection (context diagram, coverage matrices, requirements map) rests on
real edges. This is the structural counterpart to the checks in [SKILL.md](SKILL.md), which check page
*content*; this one checks whether the right *edges between* pages exist. Run it
periodically, after a batch capture, or on request.

## What it looks for — by tier (confidence drives the action)

Findings are ranked by how mechanical/certain they are. Confidence decides whether a
finding is **auto-fixed** or **queued for the human** — never silently rewrite a
judgment call (same stance as the other Inspect checks).

1. **Concept identity across types (≈100 % — auto-fix).** Pages of different types that
   share the same kebab slug-suffix (or an identical `title:`) denote the *same domain
   concept* — e.g. `DT-010-entity-c` ⇄ `BB-003-entity-c`. They must be reciprocally
   linked in `related:`. Add the missing back-link on whichever side omits it.
2. **Entity ⇄ import-format / boundary-owner (medium — candidate).** A data entity marked
   *configuration* (loaded from a file — body says "loaded via CSV/file", or a
   `sys42/spec/inbox/drafts/*-format-proposal.md` shares its slug) should link the boundary node that
   owns its format: `FR-006` for config bootstrap, the relevant `EIF-` for an external
   feed — and that node should list the entities it governs. Suggest; let the
   human confirm. Also flag a **raw-path string** (e.g. `` `sys42/spec/inbox/drafts/…-format-vorschlag.md` ``)
   used where a wikilink to a boundary owner belongs.
3. **Unlinked mentions (low–medium — candidate).** Prose names a *defined* domain term
   (its `title:` or an `aliases:` entry) without wrapping it in a wikilink. Inverse of
   Inspect's "missing pages" check. Higher false-positive rate ⇒ suggest only, with a
   high threshold (skip incidental/self mentions).

**Not a finding: a one-sided link.** Outside Tier 1, A may list B in `related:` while B
omits A. The reverse is a projection, as for `parent:` (Children) and `goal:`
(Goal-coverage). Never add it. The reverse of `sources:` is the source's
`captured-pages:`, which capture writes (step 5); this audit never repairs it.

## How to run it — deterministic first, LLM only for the fuzzy tier

1. **Build the edge index.** For every page collect: `id`, `type`, `title`, slug-suffix,
   the `related:` / `parent:` / `sources:` / `goal:` frontmatter lists, and the set of
   `[[…]]` wikilinks in the body. Mostly grep-able; no LLM needed.
2. **Tiers 1–2 are computed, not judged.** Cluster by slug-suffix/title for Tier 1; scan
   config/import markers plus `*-format-vorschlag.md` drafts for Tier 2. Tier 1 is
   implemented deterministically in **`sys42/method/scripts/concept-cluster-audit.py`**
   (`python3 sys42/method/scripts/concept-cluster-audit.py` from the repo root, using the dashboard’s PyYAML dependency) — act on its
   `GAPS` list. The same script prints each cluster's definition-leads side by side, which
   feeds the *content*-drift review owned by the other Inspect checks (conflicting canonical meanings →
   `ISS-NNN`, never auto-merge).
3. **Tier 3 is the only LLM pass.** Scan prose for domain term titles/aliases that appear
   without a wikilink and decide whether each mention is referential or incidental.
4. **Classify & act.** Auto-apply Tier-1 `related:` back-links; route everything
   judgmental to a candidate list / `ISS-NNN`.

## Output
1. A **relationship report** in chat, grouped by tier and confidence, each candidate
   stating the exact edge proposed (e.g. "add `[[BB-003-entity-c]]` to `DT-010`
   `related:`").
2. **Auto-fix** only Tier-1 reciprocal `related:` back-links. Bump `updated:`
   on every page you touch.
3. New/updated `ISS-NNN` for every candidate worth tracking (Tier 2/3, directional
   oddities).
4. Commit as `Relations: <scope> (<fixed> fixed, <candidates> candidates)`,
   naming the Issues raised.

## Prevention (so this stays cleanup, not a treadmill)
Tier 1 is cheap to prevent at write time: Capture (step 5 of the `sys42-capture` skill) adds the reciprocal
concept-identity link the moment a same-slug pair is created. The relationship inspection then
only mops up history and the fuzzier tiers.
