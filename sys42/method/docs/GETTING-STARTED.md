# Getting Started — Capturing Requirements

A practical guide for a product owner who wants to start turning raw material —
interview notes, transcripts, specs, tickets — into a structured, living
requirements wiki. You curate and ask; the AI does the filing.

## The idea in one paragraph

You drop sources into a folder. You tell the AI to "capture" them. It reads each
one and builds interlinked pages — domain terms, stakeholders, functional
requirements (including use cases), quality requirements, constraints — and flags every open
question as an **Issue**. Nothing is re-derived from scratch later: the knowledge
is compiled once and kept current as you add more. You browse it in Obsidian:
"Obsidian is the IDE; the LLM is the programmer; the wiki is the codebase"
([Karpathy, *LLM Wiki*](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)).

## One-time setup (~5 minutes)

1. **Clone or download this repo.** You get one folder — the repo root — that is
   *both* your knowledge base and the AI's workspace.
2. **Open it in Obsidian** (Open folder as vault → pick the repo root). No
   plugins to install — you navigate with the built-in file list and **graph view**.
   The hidden `.agents/` and `.claude/` folders won't show up in Obsidian.
3. **Point your AI agent at the same folder.** Launched there, any harness that
   follows the open conventions reads `AGENTS.md` and finds the skills in
   `.agents/skills/` — OpenCode, Codex and GitHub Copilot do this directly.
   Claude Code gets the same files through `CLAUDE.md` (which imports
   `AGENTS.md`) and the links in `.claude/skills/`.

4. **Run the bootstrap workflow once.** Tell the agent: **"Run the bootstrap
   workflow."** It names the vault (the shipped name is `Systems42`, the starter's
   own — replace it with yours), captures your vision as `GOAL-001`, and takes
   down the first domain terms and your first stakeholder. Takes about 30
   minutes and gives the dashboard something to show.

That's it. You won't hand-write wiki pages beyond that, and there is nothing else
to configure — the AI creates and maintains every page itself.

## Your daily loop

### 1. Capture a source
Save anything worth keeping into the `sys42/spec/raw/` folder: a meeting transcript, a
stakeholder email, a draft spec, a screenshot. (The Obsidian **Web Clipper**
extension saves web pages straight there.) These files are never edited — they're
your source of truth.

### 2. Capture it
Tell the agent: **"Capture the new file in sys42/spec/raw/."**
It will read the source, talk through the key takeaways with you, then write or
update pages across the wiki — typically 8–15 of them — and raise Issues for
anything unclear. Watch it happen live in Obsidian's file list and graph view.

### 3. Review what it built
Open `sys42/spec/index.md` for the catalog, or use the **graph view** to see how everything
connects. Follow the links. If something's off, just tell the agent. Prefer a browser
to Obsidian? Run `./sys42/dashboard.sh` for a live, read-only view of the wiki —
handy for a quick check or for showing someone else without installing anything.
(That path needs Docker. Without Docker, run `./sys42/dashboard.sh uv`: it needs
only [uv](https://docs.astral.sh/uv/), which fetches Python itself. Both run the
dashboard release that `dashboard_version:` in `sys42/sys42.yaml` names;
`./sys42/dashboard.sh update` names the newest.) In the dashboard, <kbd>⌘K</kbd>
(<kbd>Ctrl K</kbd> on Windows/Linux) jumps to search from any page. The dashboard follows the Systems42 sections
model: Requirements and Architecture as two areas, plus the Commons they share.
The ≡ menu holds Configure, Theme, Who's here, Help, Reload and Disconnect all;
Configure (facilitator only) hides sections you do not need for the
session. Hidden sections stay reachable by URL and search.

### 4. Check what's still unknown
Ask **"Report open issues."** The AI reads the `sys42/spec/wiki/issues/` folder and gives you
the current list of open questions, contradictions, and gaps — always up to date,
since it's generated fresh each time. This is your "what do we still need to nail
down?" view. **The AI never silently resolves an ambiguity — it asks you.** (You can
also just browse the `sys42/spec/wiki/issues/` folder directly.)

### 5. When you're unsure, write it down and capture it
A half-formed idea goes into `sys42/spec/raw/` like any other source: a few lines are enough.
Capture starts with an **opening round**: a focused interview, one question at a
time, each with its recommended answer, that challenges your wording against the
agreed vocabulary, pokes at edge cases, and pushes every goal toward a measurable
form and every "must-have" toward an honest priority. Only then does the AI write
the pages, and it asks what is still open in a closing round before anything
becomes an Issue. For an open question already in the wiki, say
**"Resolve ISS-012"** instead.

### 6. Periodically, tidy up
Say **"Inspect the wiki."** It checks for contradictions, stale claims, orphaned
pages, broken links, untestable quality requirements, and goals or stories that
don't meet the quality bar — and queues anything needing your judgment as an Issue.

### 7. Report when you need a view
Ask for what you need, e.g.:
- *"Report open issues by severity."*
- *"Show requirements coverage"* (which Agile features lack stories and which use-case requirements lack an acceptance path).
- *"Give me the stakeholder matrix."*
- *"Trace this stakeholder's goals down to the user stories."*

## What gets captured (the content types)

| Type | What it holds |
|------|---------------|
| **Domain terms** | One meaning per term. Structured terms can have attributes and UML relationships. |
| **Stakeholder** | A simplified persona: goals, concerns, influence/interest. |
| **Activity model** | A process: trigger → steps → outcome. |
| **Functional requirement** | One req42 type with `stereotype:` and stereotype-specific `level:`; Agile defaults to Epic → Feature → Story, and Cockburn use cases are FRs too. |
| **Quality requirement** | A measurable target (performance, security, …). |
| **Constraint** | A fixed limit on the solution. |
| **Issue** | An open question, contradiction, or gap — tracked until resolved. |

## A few good habits

- **Capture one source at a time** when starting out, and stay in the loop — you'll
  learn what the AI emphasizes and can steer it.
- **Don't pre-organize your sources.** Drop them in raw; let the AI do the filing.
- **Treat Issues as your to-do list.** When the open-issues board is empty, your
  requirements are as settled as your current sources allow.
- **It's just a git repo of markdown.** Commit often; you get full history and can
  branch for free.
- **Pick a way of working that fits.** An issue thread, a workshop, an interview, a
  dictation, reading existing code, or a plain conversation with the agent can all
  produce the source. [`sys42/method/docs/patterns/`](patterns/README.md) describes each one; none
  of them is required.

## Where things live

```
.                       ← your repository; point your AI agent at this folder
├── sys42/              ← everything Systems42 adds; open this folder in Obsidian (the vault)
│   ├── spec/           ← the specification: what this project knows
│   │   ├── wiki/       ← the AI-maintained requirements (one folder per type)
│   │   ├── raw/        ← you drop sources here (AI never edits these)
│   │   └── index.md    ← catalog of every page, grouped by type
│   ├── method/         ← the method: schema (AGENTS.md), metamodel, templates, anchors,
│   │                     scripts, this guide; replaced as a whole on every sync
│   ├── custom/         ← your own stereotypes, templates and conventions; never synced
│   ├── sys42.yaml      ← project identity (system name, tagline, language, dashboard release)
│   └── dashboard.sh    ← starts the live, browsable dashboard release (Docker)
├── .agents/skills/     ← the AI skills, one per loop: sys42-capture, sys42-inspect,
│                         sys42-resolve, … (hidden in Obsidian)
├── .claude/skills/     ← links to the same skills, for Claude Code
├── AGENTS.md           ← your repository's agent file; a marked block points to sys42/method/AGENTS.md
├── CLAUDE.md           ← one line: imports AGENTS.md for Claude Code
└── README.md           ← the project's own
```

Most of these are de-emphasized in Obsidian (see "Keeping the vault clean" below), so
day to day you mostly see `spec/wiki/` and `spec/raw/`.

You only ever *touch* `sys42/spec/raw/`. Everything in `sys42/spec/wiki/` is the AI's job.

## Keeping the vault clean

The vault ships with an Obsidian setting (in `sys42/.obsidian/app.json`) that **excludes**
the machinery — `method/` and `custom/` — from
graph view, search, quick-switcher, and link autocomplete. So when you browse or
graph, you see requirements content, not bookkeeping. The `.agents/` and `.claude/`
skills folders are hidden automatically (dot-folders).

These files still appear, greyed, in the left file-tree pane — Obsidian can't fully
hide them there without a plugin, and the repo deliberately uses none. If you want a
spotless tree, the community plugin *File Hider* will do it; otherwise the `_` prefix
keeps the machinery sorted together and out of your way.

To adjust what's excluded: Settings → Files and links → Excluded files.

## Starting another project (or starting over)

Don't wipe a vault to reuse it — spawn a fresh one next to it:

```
sys42/method/scripts/new-project.sh new ../foo-shop --name "Foo Shop" --tagline "Buy foo, fast."
```

(or tell the agent: *"start a new project"*). Run this and the `sync` and
`harvest` commands below in the Systems42 meta repository, the source of the
method. The new folder gets every method file — the schema, templates,
anchors, skills, the dashboard launcher, this guide — and an empty
`sys42/spec/wiki/` and `sys42/spec/raw/`, with its own name and language in
`sys42/sys42.yaml` (`--language de` for German; default `en`) and an initial
git commit. It inherits no decision records: decisions are content, so
`sys42/spec/wiki/decisions/` starts empty and the project's own decisions start at
`DR-001`. The method files state their rules themselves; the reasons behind
them stay with the vault you spawned from. Open it in Obsidian and in your
agentic harness and run the bootstrap workflow there. The vault you spawned it from is
untouched.

When you later fix a template or skill in the original, push the fix into
the spawned project with `sys42/method/scripts/new-project.sh sync ../foo-shop`.
Sync refreshes method files only; it never touches the project's pages
(decision records included), sources, identity or `sys42/custom/`. Treat
method files in a spawned project as read-only: fix at the source, then sync.

Sync requires PyYAML in the environment used by `python3`. Install it in that
environment with `python3 -m pip install PyYAML`.

A project from before metamodel 0.8 still has `_system/`, `wiki/` and `raw/`
at its top level, so sync refuses it. If its metamodel is older than 0.7
(`_system/metamodel/metamodel-version.md`), bring it to 0.7 first: in a checkout
of this repository at commit `38a597f`, the last method in the old layout, run
`_system/scripts/new-project.sh sync ../foo-shop`, run each migration it names,
commit, and sync again until it goes through. Then run
`sys42/method/scripts/migrate-layout.py ../foo-shop` twice: the first run
moves the files into `sys42/`, the second rewrites paths and fields and lists
what is left to do by hand, such as moving a brand folder into `sys42/custom/`,
naming a dashboard release that reads `sys42/` (0.26.0 or newer) in
`dashboard_version:`, and the files that still name old paths. Commit in the
project after each run and after those steps, then sync: the sync installs the
launcher of that release.

**Bringing method changes back.** Sometimes the method has to grow inside a
project, because only real content shows what a new type or template should
look like. Do that work in the project in its own commits, message prefixed
`method:`, and bring it back with

```
sys42/method/scripts/new-project.sh harvest ../foo-shop
```

run in the original. It writes `harvest-foo-shop-<date>.patch` there with
every difference on the method paths, lists the project's new `sys42/spec/wiki/` folders
(a new content type needs its folder here, or the next `new` lacks it)
and the project's decision records with the next free `DR-` number here.
Review the patch, `git apply --3way` it, add the folders, re-record any method
decision as a decision record here with its project origin, open a PR, and after the merge
sync the project so both sides match again. Project pages never travel
this way; lessons that are not files go into the original's `sys42/spec/raw/` inbox as a
source.

For a *partial* undo — one bad page rather than the whole vault — use
`git checkout -- <path>`.
