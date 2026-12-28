# Help

## Reading this dashboard

**Three areas, two levels.** The home page shows **Requirements** and
**Architecture** side by side and **Commons** below, which both share.
The *middle column* between them shows what the agent did: the vault's state,
the latest changes, the open issues, and a link to the decisions. Click an area to open its page; each page shows that cabinet's
sections as tiles; a tile opens the section's list; a list opens the page.

**Tiles.** Each tile carries its section ID (R1…R5, A1…A5, C1…C7), a count, a
**Maturity** bar (draft → review → accepted → deprecated) and, where open
issues point at pages of that section, a flag with their number.

**Colours mean place, not action.** Green is requirements (req42's colour,
problem space), blue is architecture (arc42's colour, solution space), red is
organisation and project. The sections diagram below predates this choice and
still draws requirements in blue and architecture in green. A
section shared by two areas shows two colours. The thin bar under the top
row tells you which area you are in.

**Nav and search.** The top row leads to content: Requirements, Architecture,
Domain Terms, Decisions and Issues. ⌘K (Ctrl K) jumps to search.

**Menu (≡).** *View* opens the visibility dialog; *Theme* switches
light/dark for this browser; *Who's here* lists connected clients; *Reload*
re-reads the wiki from disk; *Disconnect all* (facilitator only) ends the
session for everyone.

**View.** Untick an area or a section to hide it from the home page,
the area pages and the nav. Hidden pages stay reachable by URL and in search.
Only the **facilitator** — the first connected client, "Yoda" (or, once Yoda
has left, whoever inherited the role under their own name) — can save. The
view lasts until the dashboard stops: after a restart everything shows again.
The dashboard writes no file, and the wiki is read-only here.

**Brand.** The mark, the favicon and the intro animation on the home page come
from `brand:` in `sys42/sys42.yaml`: `systems42` or a folder in
`sys42/custom/`, for example `custom/brand/`. `intro: off` turns the intro off. Edit the file and reload.

## The LLM wiki {: #llm-wiki }

The wiki behind this dashboard is written by an AI agent and curated by
humans. It has three layers:

- **`sys42/spec/inbox/`** and **`sys42/spec/archive/`** hold the sources: interview notes,
  transcripts, specs, tickets. New ones wait in the inbox; once captured, the original
  and its short record go to the archive. Humans own them and the agent never edits
  them. A wiki on metamodel 0.8 keeps all of this in `sys42/spec/raw/`.
- **`sys42/spec/wiki/`** holds the typed, interlinked pages the agent writes from those
  sources. Every page names its sources and carries a status.
- **The schema** (templates, anchors, the [metamodel](/metamodel)) tells the
  agent which kinds of pages exist and how they link.

The dashboard only reads, and only inside `sys42/`. To change a page, change the source or ask
the agent, then reload. You can start the dashboard in two ways: with Docker
(`./sys42/dashboard.sh`), or with uv (`./sys42/dashboard.sh uv`) where Docker cannot run.

## The Systems42 model in brief

{{DIAGRAM}}

**req42** (R1–R5) holds the requirements side: Vision & Goals, Functional
Requirements and Supporting Models are captured here; Resources & Team(s) and
Roadmap are deliberately left to the organisation.

**arc42** (A1–A5) holds the architecture side: Solution Strategy, Building
Block, Deployment and Runtime views and Crosscutting Concepts.

**Commons** (C1–C7) are the sections both sides depend on:
Scope & Context, Quality Requirements, Constraints, Stakeholders, Domain
Terms, Decisions, and Risks & Assumptions (the Issues). Architecture and
business decisions share one list there, filterable by kind.

## The metamodel

Which kinds of pages the wiki holds, which frontmatter fields link them, and
which views are only ever projected from them is declared in
`sys42/method/metamodel/`, one page per type, relation, framework section,
projection and rule. **[Metamodel](/metamodel)** shows it: the types as a
network grouped by section, with the relations as arrows, and tables with
each construct's definition, its fields and a live example page from this wiki.
It also lists the stereotypes: a stereotype extends one type with its own
fields and page sections, and a page names it in `stereotype:`. Every
functional requirement names its stereotype (Agile, use case, EARS, prose or a
project's own) and one of that stereotype's `level:` values; the sections of
each level come from the stereotype's template.

## From requirements to architecture

Decision records and building blocks name the requirements they rest on in
`drivers:`. A building block page lists them under **Drivers**, together with
the decisions that shaped it and the blocks that use it; a goal, use case,
functional or quality requirement or constraint shows under **Addressed by**
which decisions and architecture pages answer it. From metamodel 11 on, a
functional requirement names the building blocks that implement it in
`implemented-by:`, and the building block page lists these requirements under
**Implements**. **[Building Block View](/arc42/building-blocks)**
shows the levels; a block with parts shows its white box, drawn live from the
parts and their `uses:`.

The other architecture views work the same way. **[Solution Strategy](/arc42/strategy)**
lists the strategy pages, each with its drivers and the decisions it summarises.
**[Deployment View](/arc42/deployment)**
draws where blocks run, from each node's `parent:`, `hosts:` and `connects:`.
**[Runtime View](/arc42/runtime)** lists the scenarios; each scenario page draws
its sequence diagram from `steps:` and warns when a step between two blocks has
no `uses:` edge. A scenario names the functional requirement it carries out in
`realizes:` (in older wikis also an activity model); that page lists it under **Realized by**. **[Crosscutting Concepts](/arc42/concepts)** groups the rules
that several blocks or nodes follow.

Every architecture page carries a `state`: **outdated** (historical, no longer
in use), **current** (in use today), **planned** (decided, not built yet) or
**target** (the intended end state). The building-block and deployment views
draw all of them in one picture: current plain, planned and target dashed,
outdated or deprecated grey, a dotted arrow from a replaced element to its
successor. Decision records that were overruled show *Replaced by* as well. A replaced page
links its successor under **Replaced by**; the successor shows **Replaces**.

## Spawned from Systems42

A project wiki is created from the Systems42 repository with the
`/sys42-new-project` skill (or `sys42/method/scripts/new-project.sh new`). It
receives the method in `sys42/method/` — `AGENTS.md`, templates, anchors, the
metamodel, the docs — the `sys42-` skills and the launcher, and none of the
Systems42 repository's own content. **No decision records are taken over**:
decisions are content, so `sys42/spec/wiki/decisions/` starts empty and the
project's own decisions start at DR-001. The method files state their rules
themselves. A sync (the same skill, or `new-project.sh sync`) later refreshes
the method files and never touches `sys42/spec/` or `sys42/custom/`.

For the full method see `sys42/method/docs/GETTING-STARTED.md` in the
repository.
