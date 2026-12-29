# Getting Started — Capturing Requirements

A practical guide for a product owner who wants to start turning raw material —
interview notes, transcripts, specs, tickets — into a structured, living
specification wiki. You curate and ask; the AI does the filing.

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
   `AGENTS.md`) and the generated copies in `.claude/skills/`.

4. **Run the bootstrap workflow once.** Tell the agent: **"Run the bootstrap
   workflow."** It names the vault (the shipped name is `Systems42`, the starter's
   own — replace it with yours), captures your vision as `GOAL-001`, and takes
   down the first domain terms and your first stakeholder. Takes about 30
   minutes and gives the dashboard something to show.

That's it. You won't hand-write wiki pages beyond that, and there is nothing else
to configure — the AI creates and maintains every page itself.

## Your daily loop

### 1. Capture a source
Save anything worth keeping into the `sys42/spec/inbox/` folder: a meeting transcript, a
stakeholder email, a draft spec, a screenshot. (The Obsidian **Web Clipper**
extension saves web pages straight there.) These files are never edited — they're
your source of truth.

### 2. Capture it
Tell the agent: **"Capture the new file in sys42/spec/inbox/."**
It will read the source, talk through the key takeaways with you, then write or
update pages across the wiki — typically 8–15 of them — and raise Issues for
anything unclear. Watch it happen live in Obsidian's file list and graph view.

### 3. Review what it built
Open `sys42/spec/index.md` for the catalog, or use the **graph view** to see how everything
connects. Follow the links. If something's off, just tell the agent. Prefer a browser
to Obsidian? Run `./sys42/dashboard.sh` for a live, read-only view of the wiki —
handy for a quick check or for showing someone else without installing anything.
(That path needs Docker or Podman. Without either, on macOS and Linux, run `./sys42/dashboard.sh uv`: it needs
only [uv](https://docs.astral.sh/uv/), which fetches Python itself. Both run the
dashboard release that `dashboard_version:` in `sys42/sys42.yaml` names;
`./sys42/dashboard.sh update` names the newest.) The dashboard is not yet
supported on Windows: `uv` cannot start it there, and Docker Desktop is untested
([systems42-dashboard#314](https://github.com/systems42-org/systems42-dashboard/issues/314)).
In the dashboard, <kbd>⌘K</kbd>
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
A half-formed idea goes into `sys42/spec/inbox/` like any other source: a few lines are enough.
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
│   │   ├── inbox/      ← you drop sources here (AI never edits these)
│   │   ├── archive/    ← captured originals and the AI's source records
│   │   └── index.md    ← catalog of every page, grouped by type
│   ├── method/         ← the method: schema (AGENTS.md), metamodel, templates, anchors,
│   │                     scripts, this guide; replaced as a whole on every sync
│   ├── custom/         ← your own stereotypes, templates and conventions; never synced
│   ├── sys42.yaml      ← project identity (system name, tagline, language, dashboard release)
│   └── dashboard.sh    ← starts the live, browsable dashboard release (Docker or Podman)
├── .agents/skills/     ← the AI skills, one per loop: sys42-capture, sys42-inspect,
│                         sys42-resolve, … (hidden in Obsidian)
├── .claude/skills/     ← generated copies of the same skills, for Claude Code
├── AGENTS.md           ← your repository's agent file; a marked block points to sys42/method/AGENTS.md
├── CLAUDE.md           ← one line: imports AGENTS.md for Claude Code
└── README.md           ← the project's own
```

Most of these are de-emphasized in Obsidian (see "Keeping the vault clean" below), so
day to day you mostly see `spec/wiki/` and `spec/inbox/`.

You only ever *touch* `sys42/spec/inbox/`. Everything in `sys42/spec/wiki/` is the AI's job.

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

To create an empty wiki from this Systems42 checkout, run this from the
repository root. The target directory must be new or empty.

**macOS and Linux:**

```bash
python3 sys42/method/scripts/install.py install --source . --target "../foo-shop" --init
```

**Windows (PowerShell):**

```powershell
py -3 sys42/method/scripts/install.py install --source . --target "../foo-shop" --init
```

Alternatively, open this checkout in your agent and ask it to start a new
Systems42 project. The new folder is a Git repository with the method, skills,
dashboard launcher, and an empty wiki. Open the **target** in your agent and
start Bootstrap there to name the project, choose its language, and create
the first pages. For requirements and other installation options, see
[Installing a Starter Kit release](#installing-a-starter-kit-release).

**Legacy sync.** For projects managed by the old Bash workflow, use
`sys42/method/scripts/new-project.sh sync ../foo-shop` to send method fixes
from the source checkout. Sync leaves the project's pages, sources, identity,
and custom settings intact. Starter Kit projects keep a release manifest and
are refused by legacy sync.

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
project after each run and after those steps, then sync from a checkout at
metamodel 0.8, such as the tag `v0.1.0-rc.3`: the sync installs the launcher of
that release. Then continue with the next paragraph.

Sync refuses a project whose files are older than the metamodel. At 0.8 it
still has `sys42/spec/raw/`, which metamodel 9 replaced with the inbox
`sys42/spec/inbox/` and the archive `sys42/spec/archive/`. At 9 its use cases
may still name their scope in `scope-building-block:`, which metamodel 10 calls
`use-case-scope:`. At 10 its requirements may still have `building-blocks:`, and its
building blocks may name requirements and goals in `drivers:`. Metamodel 11 keeps one
link for both, `implemented-by:` on the requirement. Migrate the project from this checkout:

```
python3 sys42/method/scripts/install.py migrate --target ../foo-shop
```

It runs the steps the project still needs. It needs a clean working tree,
commits the moves and then the rewritten links and fields, and lists what it
leaves to you, such as an old name in running text or in `sys42/custom/`, or a goal
that only a building block names. It stops before any change and names the pages where
a link could get lost, such as one that has a field twice: correct them, commit, and
run it again. If anything fails, it resets the project to where it started.
Set `dashboard_version:` in `sys42/sys42.yaml` to a dashboard release that
supports metamodel 11, such as the one in this checkout's `sys42/sys42.yaml`,
work through the list, commit, and sync.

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
this way; lessons that are not files go into the original's inbox `sys42/spec/inbox/` as a
source.

For a *partial* undo — one bad page rather than the whole vault — use
`git checkout -- <path>`.

## Installing a Starter Kit release

Have Git and Python 3.12 or newer available. Install PyYAML into that Python
environment for Bootstrap (`python -m pip install PyYAML`, or use `py -3`
on Windows and `python3` on macOS and Linux). The installer itself uses
only the Python standard library.

- **From a checkout:** open the checkout in your agent and use
  `sys42-new-project`. It can install into an existing repository or
  initialize a new one.
- **From the ZIP:** extract `systems42-starter-kit.zip` into a new folder.
  In that folder run `git init`, then open the project in your agent.
- **From a setup skill:** extract `sys42-install.zip` from GitHub Releases.
  Place its `sys42-install/` folder under `.agents/skills/` for Codex or
  `.claude/skills/` for Claude Code. For user-wide use, place it under the same
  relative directory in your user home directory. Invoke `sys42-install`
  and specify the target repository. The skill verifies both release downloads
  before running the installer.
- **From the terminal:** download `install.py` from GitHub Releases. Run the
  command below from the root of your Git repository. It defaults to the latest
  stable kit. Add `--release vX.Y.Z` for a release tag, or
  `--zip /path/to/systems42-starter-kit.zip` for a local ZIP.

  ```text
  python3 /path/to/install.py install
  ```

  On Windows use `py -3` or `python` in place of `python3`.

The target must be the root of a Git repository (run `git init` first), or a
new or empty folder with `--init`. If the target path is a shortened form of
an existing sibling folder, such as `C:\work\my` next to `C:\work\my
project` (an unquoted path with spaces), the installer stops and lists both.

`install` only installs. Running it again in a project that has not changed
does nothing. Once Bootstrap has filled in `sys42/sys42.yaml`, a second run
stops with `Installation conflict: sys42/sys42.yaml` and writes nothing.

To move an installed kit to another release, run `update` from the root of
the repository. It takes the same `--release`, `--zip` and `--source` options:

```text
python3 /path/to/install.py update --release vX.Y.Z
```

`update` compares three states for every file: what the installed manifest
(`sys42/method/install-manifest.json`) recorded, what is in your repository
now, and what the new release ships. It replaces Systems42 files you have not
edited, adds new ones and removes retired ones. It leaves your spec
(`sys42/spec/`), your conventions (`sys42/custom/`), `sys42/sys42.yaml`,
`.gitignore` and `CLAUDE.md` alone, and in `AGENTS.md` changes only the
Systems42 block. Two exceptions, both described below: migration steps, and
`dashboard_version`. A Systems42 file you edited stays as it is when the
release leaves it alone.

If you edited a file that the release also changes, `update` lists every such
conflict, changes nothing and stops. Move your change to `sys42/custom/` or
undo it, then run `update` again.

`update` needs a clean working tree: commit or stash your work first. Then
`git diff` shows what the update of the Systems42 files changed, and if the
update fails, Git returns the project to the commit it started from. For the
same reason it refuses to change a Systems42 file that Git ignores.

`dashboard_version` in `sys42/sys42.yaml` moves to the dashboard the new
release was tested with. If you set another version yourself, `update` keeps
it and says so; add `--reset-dashboard` to switch to the tested one.

When the release raises the metamodel version and project files have to move
or change, `update` first runs the release's migration steps. Each step
commits its moves and its rewrites on its own, so Git keeps every file's
history. Anything a step cannot decide alone is listed in the output and in
the commit message. The update of the Systems42 files afterwards stays
uncommitted, as without migrations.

Start a new agent session in the installed repository and run Bootstrap
(`sys42-bootstrap`) there. The installer preserves existing
agent instructions. If your repository already has a `CLAUDE.md`, ensure it
directs Claude Code to the Systems42 instructions in `AGENTS.md`.

## What the licence means for your project

The method is under CC BY-SA 4.0, its scripts under the MIT License.

1. **Your content is yours**, also when it is written from our templates. You
   never have to publish it. We do not treat it as an adaptation.
2. **Change the method inside your organisation as you like.** Nothing has to
   be published.
3. **If you pass a changed method on to others**, name Systems42 and use the
   same licence.

A method file you copy into `sys42/custom/` keeps its licence there. What you
write in that folder yourself is yours. [`sys42/method/LICENSE`](../LICENSE)
says what to do when you pass files on.
