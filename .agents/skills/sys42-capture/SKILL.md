---
name: sys42-capture
description: >
  Use it to turn a source into wiki pages: when the user runs `/sys42-capture`, has
  put a new file into the inbox `sys42/spec/inbox/`, or asks to capture something, such
  as a GitHub issue or pull request, a URL, pasted text or what was just discussed.
  Load it too before you write a file into that inbox that is only to be captured
  later ("put X into the inbox", "save this in raw/ for later"): the human approves its
  text first (Recover reports are exempt). Not for inspecting, reporting or
  bootstrapping.
argument-hint: "[inbox file, GitHub issue or PR, URL, or empty to pick one]"
---

# Capture

Turn one raw source into typed, interlinked wiki knowledge. This loop was
called **ingest** until 2026-10; "capture" is the Systems42 name for the same
loop (see [[DT-003-capture]] and [[ACT-001-capture]]).

## Resolve the source

The argument the user gave (`$ARGUMENTS` in Claude Code) names the source.
Accept a path, a bare filename, or a distinctive fragment of the filename; match
it against the files in the inbox, `sys42/spec/inbox/`, not against the
archive (`sys42/spec/archive/captured/`, `sys42/spec/archive/sources/`). A human
who says "raw" or `raw/` means the inbox: that was its name before metamodel
9, and the word stays understood until the second Starter Kit release
([systems42#231](https://github.com/systems42-org/systems42/issues/231)).

| Argument | Do |
|---|---|
| names a GitHub issue or pull request, a URL, pasted text or the conversation | follow [outside-the-inbox.md](outside-the-inbox.md) first: show the text in the chat, create the file only once the human approves it |
| asks only for a file in the inbox, to capture later | follow [outside-the-inbox.md](outside-the-inbox.md) and stop once the file is committed |
| matches exactly one inbox file | capture it |
| matches several | list the matches, ask which one |
| matches none / empty | list the inbox, ask which one — or, if there is exactly one file, propose it |
| names a file in `sys42/spec/archive/captured/` | stop: already captured; point at its `SRC-NNN` record |

Capture one source per run. If the human names several, run the loop once per
source, in the order given, with one commit each.

Read the vault's `AGENTS.md` (schema, conventions, ID scheme) and skim
`sys42/spec/index.md`, so you extend existing pages instead of duplicating.

## The loop in one breath

> Humans provide raw input and trigger the AI to fill the spec.
> 1. The input is transformed into clean, uniform markdown so the AI can process it.
> 2a. Input that fits one or more spec chapters is put into those sections and cross-linked.
> 2b. Input that does not fit becomes questions or Issues for a human to answer (→ resolve).

Steps 1–2 below realise loop step 1, steps 3–5 realise 2a, step 6 realises 2b.
Steps 7–9 are the bookkeeping that keeps the wiki navigable.

## Before you capture — mandatory: the opening round

Every capture is **gated by an opening round.** Before writing any page from a
new source, follow [opening-round.md](opening-round.md): question the human
about the material, one question at a time, against the existing wiki —
sharpen the ubiquitous language, expose contradictions and gaps, and let
decisions crystallise. The opening round writes no page and files no Issue;
the steps below do both. Only once it has settled the shared understanding do
you proceed. Do not skip this gate, even for sources that look obvious.

**Two passes, and they are not the same one.** The **opening round** (this
gate) asks one question at a time before you write any wiki page. The **closing
round** (step 6) asks the questions that survive the writing, as one numbered
batch. The first gates starting a capture; the second gates filing an Issue.

**Language:** Ask and narrate in the user's language, and in no other, also
between tool calls. Every page you write below is captured **in the project language**, `language:` in
`sys42/sys42.yaml` (see the **Language** convention in `AGENTS.md`).

**Read a page's rules before you write it.** They stand on its type page in
`sys42/method/metamodel/types/` and its stereotype page in
`sys42/method/metamodel/stereotypes/` (or `sys42/custom/stereotypes/`):

- Before you propose use cases, or write or change one, read
  `sys42/method/metamodel/stereotypes/stereotype.functional-requirement.use-case.md`.
- Before you change any other page, read the page of its type and stereotype.
- For a new page, `new-page.py` prints the rules. Follow them.

## Steps

1. **Capture provenance.** Confirm the human's source file is in the **inbox** `sys42/spec/inbox/`
   (top level). Create a **slim** `SRC-NNN` provenance record with
   `python3 sys42/method/scripts/new-page.py source --title "…"` — only frontmatter plus a one-line summary — in **`sys42/spec/archive/sources/`**. Compute
   a body sha256 for drift detection (`shasum -a 256 <file>`); record it in frontmatter.
   The record holds no narrative. Step 6 adds the closing round and the
   opening-round decisions to it.
2. **Normalise to clean markdown.** If the input is not already clean, uniform
   markdown — slides, audio, PDF, images, chat exports, mixed-language notes —
   transcribe it into plain markdown first so the extraction below works on text.
   The *original* stays untouched and is what the sha256 in step 1 hashes; the
   derived markdown is working material. Where a derived copy is kept is not yet
   decided — ask before inventing a location. Already-clean markdown: no-op.
3. **Read & discuss.** Read the source fully. Surface the key takeaways to the
   human *before* writing pages. Agree on emphasis.

   A source that names a revision or a date, such as a recovery report,
   describes that state. Before using a finding, check it against the current
   wiki and, if the code has changed since, against the current code. Tell the
   human which findings no longer hold before asking about them.
4. **Extract by type.** For each piece of knowledge, decide its type
   (domain-term / goal / stakeholder / context / external-interface /
   diagram / functional-requirement with `stereotype:` and `level:` /
   quality-requirement / constraint / resource / roadmap-entry / building-block /
   solution-strategy / runtime-scenario / deployment-node / crosscutting-concept).
   Prefer extending an existing page over creating a near-duplicate — check
   `sys42/spec/index.md` first.
5. **Write / update pages.** Create every new page with
   `python3 sys42/method/scripts/new-page.py <type> --title "…" [--stereotype <s>] [--level <l>] [--parent <ID>]…`;
   never assemble one by hand. For a functional requirement, decide its
   parents first and pass each with `--parent`. It assembles the type's and stereotype's
   templates, keeps the blocks of the page's level and takes the next free
   `TYPE-NNN`: one above the highest ID ever used, never a retired one of this
   wiki (it asks Git for retired pages too). Then replace or delete every
   `{…}` placeholder on the page. Wikilink every cross-reference, but never
   cite another inbox file, by link or by path (**Cite only stable targets** in
   `AGENTS.md`). Write what
   is required, not how the page came about: no dates, no "the human said",
   no History section; a former title goes into `aliases:`
   (`sys42/method/writing-style.md`). Add a stereotype and structure to an
   existing domain term when needed. Keep one term page per meaning and context. If the page is the *same domain concept*
   as an existing page of another type (same slug/title — e.g. a building block that implements an
   existing domain term), add the reciprocal `related:` link on **both** pages now
   (Tier 1 of the relations check in the `sys42-inspect` skill, so the relationship inspection stays cleanup). Link the source
   in `sources:` and add the page to the source's `captured-pages:`. Apply the relevant
   `sys42/method/anchors/` standard (goal frame, story format/quality, priority) and
   cite it; flag conformance gaps as Issues per step 6.
   **Diagrams follow their pages.** For every page you change, find the
   diagrams that show it (`shows:` on `sys42/spec/wiki/diagrams/` pages) and update them
   in the same commit, or put the change to the human in the closing round
   when it is unclear. A new diagram never draws what a projection already
   shows (context diagram, entity diagram, white box, sequence diagram,
   deployment diagram, goal tree, use case diagram). Before the commit, run the dashboard's
   diagram check
   ([systems42-dashboard#250](https://github.com/systems42-org/systems42-dashboard/issues/250))
   on every diagram you wrote or changed.
   A **functional requirement** takes its stereotype in this order: one the human
   chose explicitly for it; else its parents' stereotype; else
   `default_stereotypes` in `sys42/sys42.yaml`; else the type's
   `default-stereotype`, `agile` (FR-004, FR-019, FR-023). Pass `--stereotype`
   only for the human's explicit choice; `new-page.py` takes the rest from the
   parents, with the level directly below the deepest parent. It stops in
   three cases. Ask the human and run it again with the answer. The parents'
   stereotypes differ: pass the chosen one as `--stereotype` (the level
   follows from the parents that share it). The chosen stereotype is none of
   the parents': pass `--level` too. A parent is at its stereotype's lowest
   level: pass another `--stereotype` with `--level`, or pick another parent.
   Mixing stereotypes across `parent:` is allowed but unusual. A
   use case sits strictly below each use-case parent and may skip a level.
   The stereotype lands in `stereotype:`, and you never change it later
   without asking. Set
   `implemented-by:` to the building blocks that implement the requirement or are
   to implement it (FR-005). When you create a building block, add it to
   `implemented-by:` on the requirements it implements.
   Before changing an FR with `delivery: implemented` or `partial`, follow the
   **Delivery drift** convention in `AGENTS.md`.
   **Mark your own additions.** A statement that neither the source nor an
   answer supports goes into a `> [!assumption]` block, or is left out.
6. **Ask first, then flag.** Every contradiction with existing content, gap,
   ambiguity, untestable quality goal or missing stakeholder is a **question
   before it is an Issue.** Collect them all and put them to the human in a
   **closing round**:

   - **One message, every question that can be asked now.** Number them. Each
     names the page or claim it concerns, lays out the options where there
     are any, and ends with the answer you recommend and why.
   - **Hold back what depends on another open answer.** A question that only
     makes sense once a different one is settled waits for the next round;
     asking it now forces the human to guess.
   - **Look facts up yourself.** Anything the wiki, the sources or the
     repository can answer is not a question. Finding facts is your job;
     deciding is the human's.
   - **Then wait, and go again.** Settled answers often unlock new questions;
     ask those in the next round. Stop when nothing is left to ask.

   A round looks like this:

   ```
   **Q1 — <short title>** (<page or claim>)
   <the question, with the options if there are any>
   → Recommended: <answer>, because <reason>.

   **Q2 — …**
   ```

   Write whatever the human settles straight into the pages, and only that.
   When a human answer adds or changes a requirement, link from the affected
   passage to the recorded answer in the source record. Record every question
   with its answer there, under **Closing round**, and every decision the human
   took in the opening round under **Decisions in the opening round**: one line each, in
   words a colleague understands. The pages get the content of an answer,
   never a dated note about it.
   Keep the existing wording wherever the answer does not change it; add to a
   page rather than rephrase it, above all on a page someone else wrote. Before
   finishing this step, read the diff of every page and remove what no answer
   asked for, including outdated text you restored.

   **Closing an Issue.** A capture may resolve an open Issue only when an
   answer settles the question the Issue asks. A related answer is not enough,
   and neither is a page or workflow that now exists. Name the Issue in the
   closing round and ask whether the answer closes it. Resolve it only on the
   human's yes, and cite the answer in its resolution. Otherwise leave it open
   and link the new evidence.

   Whatever the human declines, defers, or cannot answer becomes an `ISS-NNN`
   linking both sides. **The gate is *try*, not *succeed*:** one round the human
   leaves unanswered is enough to fall back to Issues, so a capture never
   blocks on an open question.

   A **recovery report** from [[ACT-005-recover|Recover]] arrives with its gaps
   marked answered or open. Ask its open gaps in this round, or file them as
   Issues; the report itself is not edited. At the end of the capture, name
   the report's delivery candidates whose stories exist and offer a verify
   run of [[ACT-004-implement|Implement]] for them. Do not start it: the
   human selects the stories.

   Never silently overwrite a conflicting claim, and never pick a side on your
   own. An answered question is the human deciding; an unasked one is you
   guessing.
7. **Update index.** Add/adjust entries in `sys42/spec/index.md` under the right type heading.
   A decision record the session produced goes under **Decisions** like any other type.
   When a source gives the *reason* for a decision, fill its
   `drivers:` with the goals, use cases, FRs, QRs or constraints named — linked,
   not restated. On a building block, `drivers:` takes only QRs and constraints. Building blocks follow [[arc42]] section 5: one page per block,
   `parent:` for the level, `uses:` for dependencies.
8. **Archive the source.** Move the captured original from the inbox `sys42/spec/inbox/`
   to **`sys42/spec/archive/captured/`** and update the `SRC-NNN` `origin:` to its new path. This keeps
   the inbox to *un-captured* sources only; the file's content (and thus its sha256) is
   unchanged, so drift detection still resolves it via `origin:`. Sources with no file
   (e.g. a verbal interview) skip this.
9. **Lint, then commit.** Run `python3 sys42/method/scripts/metamodel-lint.py`
   and fix every finding on the pages of this run. Run it again until none is
   left, and tell the user about any finding you cannot fix. Then make one
   commit for the capture, the archiving included, subject
   `Capture: <source title> (<SRC-NNN>, <main IDs>)`. The body, if any, lists the
   pages created or updated and the Issues raised.

## Quality bar
A single capture commonly touches 8–15 pages. If it touched only the source record,
you under-extracted. If you created duplicates, you skipped step 4. If every open
question became an Issue without the human ever being asked, you skipped step 6.

## Done means

The source has a `SRC-NNN` in `sys42/spec/archive/sources/` with a sha256, the original is moved to
`sys42/spec/archive/captured/` with `origin:` updated, every page created or touched is in
`sys42/spec/index.md`, the source record holds the closing round and the opening-round
decisions, and one commit `Capture: <title> (…)` holds the run.

Then report to the human, keeping these apart — never lump them under "still open":

- **Created** and **updated** pages.
- **Open decisions** — Issues with `status: open` this capture raised or touched.
  They are recorded; what is missing is the decision. Name who decides.
- **Parked follow-ups** — work deliberately deferred (e.g. schema changes waiting
  for an Issue), and the page where it is noted.
- **Not yet captured** — other sources still in the inbox `sys42/spec/inbox/`. Nothing about
  them is recorded yet; each needs its own capture run.

Say explicitly when the human answered every closing-round question, so no
Issues were needed.
