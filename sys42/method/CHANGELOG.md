# Changelog

What changed in the Systems42 **product** — the method files a project ships
with: `AGENTS.md`, templates, anchors, skills, dashboard, docs. One
entry per user-visible change, newest first. Decisions behind the changes are
decision records in the Systems42 meta repository's `sys42/spec/wiki/decisions/` (cited
here as DR-NNN; they do not ship); day-to-day operations on *this* wiki's content are in
the git history, not here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Unreleased changes sit at the top until the next Starter Kit release.

## [Unreleased]

## [0.9.0] - 2026-12-29

### Added
- **Use cases name all their actors in fields.** The optional
  `supporting-actors:` lists the actors that take part besides the primary
  one. Both actor fields take a stakeholder, an external interface or a
  building block. A supporting actor acts in a step of the use case. Capture
  fills in both fields in every use case it writes or changes. `update` does
  not fill them in existing use cases: Inspect compares the text with the
  fields and proposes the changes.
- **The metamodel defines the use case diagram** as a projection: one diagram
  per scope, with the use cases inside the boundary and the actors from the
  two fields outside. A stored diagram page must not draw it. Dashboard 0.33.0
  draws it.
- **The lint checks a use case's actors and scope:** exactly one primary actor,
  exactly one scope, `supporting-actors:` as a list of links, and no building
  block as an actor that is the scope, lies inside it or contains it. A
  stakeholder or external interface that a step links must be in one of the two
  actor fields, and so must a building block outside the block that is the
  scope. An existing wiki may show new findings.

### Changed
- **The rules for writing a page reach the agent when it needs them.**
  `new-page.py` prints them from the type and stereotype page, and the lint
  names these pages below its findings. The rules on use case actors and
  extensions moved from the Capture skill to the use case stereotype.
- **`scope-building-block:` is now `use-case-scope:` (metamodel 10).**
  **Breaking:** `update` renames the field in every use case with the step
  `9-to-10` and lists what it leaves to you. In a project without an installed
  kit, run `install.py migrate` before you sync; `sync` refuses a project that
  still has the old field. An implemented use case keeps its delivery status.
- **One link connects a requirement and a building block (metamodel 11).**
  **Breaking:** `building-blocks:` on a functional requirement is now
  `implemented-by:`. It names the building blocks that implement the
  requirement or are to implement it. `drivers:` on a building block takes only
  quality requirements and constraints; the lint reports a requirement or goal
  there. The page of the building block lists its requirements as a projection
  (DR-057). `update` merges both links with the step `10-to-11`, removes goals
  that a requirement of the same building block names, and lists what it leaves
  to you. In a project without an installed kit, run `install.py migrate`
  before you sync.
- **The story map is now the requirements map (metamodel 11).** **Breaking** for
  tools that read `projection.story-map`: `projection.requirements-map` shows
  all functional requirements in one map, whatever their stereotype. Columns
  follow from `parent:`, rows from the roadmap entries of kind `release`. A
  requirement with nothing below it stays visible as "not broken down yet".
  `update` rewrites links to the old name.
- **A rename by a migration no longer makes a requirement outdated.**
  `delivery.py` compares renamed fields and links to renamed metamodel files
  under their new names. Where a step adds a building block to an implemented
  requirement, you confirm it once.
- **Implement starts from `implemented-by:` and `use-case-scope:`.** From a
  building block, `candidates.py` no longer reads `drivers:`.
- **A released migration step can be corrected when a later step cannot help**
  (DR-053): it stops your update, or it destroys content that a later step
  cannot restore. A patch release can then fix it. A later step fixes every
  other mistake.
- **The writing guide says which scope a Kite takes:** normally the whole
  system, a building block only if it has several user goals of its own.
- **The method is under CC BY-SA 4.0, and your content is yours.** What
  you write with Systems42, also from its templates, carries no conditions, and
  neither do `sys42/spec/` and your own files in `sys42/custom/`. You may change
  the method inside your organisation without publishing anything. If you pass a
  changed method on to others, name Systems42 and use the same licence. Scripts
  stay MIT (DR-056).
- **The Starter Kit carries its licence** in `sys42/method/LICENSE`. The setup
  skill's ZIP holds a copy, and `install.py` holds the MIT text.
- **The req42 and arc42 anchors no longer repeat the metamodel.** The framework
  pages in `sys42/method/metamodel/frameworks/` alone hold the sections, their
  titles and content types; the type pages say how to write each page. Where
  they differ from the original req42 or arc42, Systems42 applies.
- **Bootstrap asks and waits.** It addresses the user rather than a workshop
  group, reads no source from the inbox, marks its own additions and asks for
  the requirements notation.
- **Capture checks more before it commits.** It walks each use case's main
  flow for extensions, marks its own additions, stays in the user's language
  and runs `metamodel-lint.py` until its pages are clean.
- **The lint reports a `sources:` entry that is no wikilink,** such as a bare
  `SRC-001`.
- **Wiki pages cite only stable targets.** A page never cites an inbox file:
  capture it first, or link a permalink pinned to a commit. The lint reports
  such citations and every wikilink that resolves to no file, so an existing
  wiki may show new findings.
- **The lint reports a template placeholder left on a wiki page:** a
  placeholder link such as `[[FR-...]]` or `[[STK-…]]`, and a `{…}` text in
  the body. The Bootstrap quality bar names placeholder links too. Code spans
  and fenced blocks stay literal text, and the templates keep theirs.
- **Template citations stand on their own line** in the quality requirement
  and agile story templates.
- **Installed scripts stay executable.** The Starter Kit keeps the
  executable bit Git records, so `metamodel-lint.py` and `new-page.py` are
  executable after an install or update, as in a synced project.
- **After installing, start a new agent session.** The installer, the
  `sys42-install` and `sys42-new-project` skills and Getting Started say so,
  so that the agent finds the new skills.
- **New projects start on dashboard 0.35.0.** It reads metamodel 11, draws the
  use case diagrams and shows all requirements in one map. The page of a
  building block lists the requirements it implements. Its Roadmap page shows a
  card per entry with how many of its requirements are implemented and what is
  left. The launcher names the dashboard that already uses the port, and reads
  its settings from an optional `.env` in the repository's root. In an existing
  project, run `./sys42/dashboard.sh update` and commit.

### Removed
- **The six bundled Obsidian themes are gone.** The Starter Kit ships none
  and a new vault uses Obsidian's default theme. Existing projects keep their
  copies in `sys42/.obsidian/themes/`, because `update` leaves
  `sys42/.obsidian/` alone. `make sync` keeps them too, but sets the vault back
  to the default theme. Delete the folder if you do not use it.

### Fixed
- **A moved folder in a link is no longer drift** (FR-032). `delivery.py`
  compares a link to a file in `sys42/spec/` by file name and anchor, so the
  migration to metamodel 9 marks no requirement `outdated` for its rewritten
  links. If the migration lists a page under "To decide" because its links
  changed and `delivery.py` reports `OK`, nothing is left to confirm.
- **An `outdated` requirement without drift is reported** as `REVIEW`, with
  exit code 1, instead of `OK`. A human can confirm the earlier delivery
  value. The check never restores it.
- **A migration no longer stops on `.DS_Store` or `Thumbs.db`** under
  `sys42/spec/`. `update` and `migrate` delete these files first when Git
  ignores them. Finder and Explorer create them again; a folder's view
  settings may reset.

## [0.8.0] - 2026-12-20

### Added
- **`install.py migrate` moves a project without an installed kit to the
  current layout.** It runs the migration step from the Systems42 checkout it
  is started from, with the same commits and rollback as `update`, and leaves
  the Systems42 files to `make sync`. `sync` refuses a project that still has
  `sys42/spec/raw/` and names this command.
- **`update` runs migration steps when the metamodel version rises** (FR-066).
  A release ships one frozen step per version step in
  `sys42/method/migrations/`; `update` runs them in order before it updates
  the Systems42 files, commits moves and rewrites separately, lists what needs
  a human decision, and resets the project if a step fails.
- **`install.py update` moves an installed kit to another release** (FR-064).
  It uses the installed manifest as its baseline, replaces Systems42 files you
  have not edited, adds new ones and removes retired ones, and never touches
  your spec, `sys42/custom/` or project settings. If an edited file is also
  changed by the release, it lists every conflict and writes nothing. A
  dashboard version you set yourself is kept unless you add
  `--reset-dashboard`. It needs a clean working tree, so Git undoes a
  failed update.

### Changed
- **Getting Started says that the dashboard is not yet supported on
  Windows.** `uv` cannot start it there, and Docker Desktop is untested.
  Installing and updating Systems42 work on Windows.
- **The metamodel version is a whole number from 9 on** (DR-055). It counts
  revisions, as a database counts its schema versions: 8, 9, 10. Every
  revision ships a migration step, which may be empty. After 0.8 comes 9,
  with the step `0.8-to-9`. Systems42 itself follows semantic versioning, and
  the release notes name the metamodel version.
- **The inbox and the archive replace `raw/`** (metamodel 9, DR-054).
  Sources that await Capture go into `sys42/spec/inbox/`. Captured originals
  sit in `sys42/spec/archive/captured/`, source records in
  `sys42/spec/archive/sources/`. `raw/assets/` is gone: a logo or other file
  is captured like any source. Links to a source record name the file alone.
  The step `0.8-to-9` moves an existing project and lists what it leaves to
  you, such as `raw/` in running text and in `sys42/custom/`. It needs a
  dashboard release that reads the new layout. The capture skill still
  understands "raw" as the inbox until the second Starter Kit release.
- **The method is under CC BY 4.0 instead of CC BY-SA 4.0.** You may publish a
  changed version under a licence of your choice, as long as you give credit.
  Material adapted from req42 and arc42 stays CC BY-SA 4.0; `LICENSE` and
  `ABOUT-SYSTEMS42.md` name the files. What you create with Systems42,
  including templates you fill in, belongs to you. Scripts stay MIT.
- **`SHA256SUMS` lists the setup skill too.** A release's checksum file now
  covers `sys42-install.zip` next to `install.py` and the Starter Kit ZIP, so
  all three downloads can be checked.
- **The installer explains a bad target.** A truncated path is now refused for
  every route (`--zip` and `--release` too, not only `--source`), and a target
  that is not a Git repository says to run `git init` or add `--init` instead
  of showing a raw `git rev-parse` error. The Getting Started guide now says
  that `install` only installs, so a second `install` after Bootstrap stops
  with `Installation conflict: sys42/sys42.yaml`; use `update` instead.
- **A `related:` link may be one-sided.** Inspect no longer adds the missing
  back-link, and the metamodel rule `related-reciprocal` is gone. Only pages
  about the same concept, such as a domain term and the building block of the
  same name, still link each other (`same-slug-same-concept`). The dashboard
  shows the reverse side under "Linked from". Back-links already in a
  wiki can stay
  ([#217](https://github.com/systems42-org/systems42/issues/217)).
- **New projects start on dashboard 0.30.0.** This wiki, and so every project
  created from it, names `dashboard_version: "0.30.0"` instead of
  0.26.0. The dashboard now starts with Docker or Podman, without any setting,
  reads a wiki in the `raw/` layout as well as in `inbox/` and `archive/`, and
  supports metamodel 9.
  The newer releases also make every link readable in dark mode and leave no
  dead link on the About page. In an existing project, run
  `./sys42/dashboard.sh update` and commit, then sync: the sync brings the
  launcher `sys42/dashboard.sh` that finds Podman.
- **Capture takes a source from outside the inbox.** "Capture GitHub issue #1",
  a pull request, a URL, pasted text or a conversation is shown to you in the
  chat as the raw file it would be. Only once you approve it is the file
  created, committed as `Source: <title>`, before the opening round. For
  comments Capture asks whether they go in. You can also ask only for the file
  ("put a proposal for X into `raw/`") and capture it later. The Systems42
  block in a project's root `AGENTS.md` now states the approval rule too.

### Removed
- **The migrations from before metamodel 0.7.** `new-project.sh` no longer
  has `migrate-decisions`, `migrate-requirements`, `migrate-domain-terms`,
  `migrate-stereotypes`, `migrate-keys` or `migrate-roadmap`. A project
  older than 0.7 first takes them from the last root-layout method (commit
  38a597f of systems42-org/systems42), then `migrate-layout.py`.
- **No Makefile ships.** Start the dashboard with `./sys42/dashboard.sh`.
  A project keeps a Makefile it already has; the method no longer adds one.
- **`_system/dashboard.yaml`, `_system/log.md` and `_system/workflows/`.**
  The dashboard keeps hidden sections for the session, the git history is
  the log, and the loops are skills. `migrate-layout.py` deletes them.

### Added
- **Install Systems42 as a Starter Kit on Windows, macOS and Linux.** Use a
  source checkout, a release ZIP, the `sys42-install` setup skill, or the Python
  installer. Each route installs the same method for a given release, including
  generated Claude skill copies and an install manifest. New projects start
  with an empty wiki. Legacy sync refuses projects with that manifest. See
  [Getting Started](docs/GETTING-STARTED.md#installing-a-starter-kit-release).
- **Sync says when the project names another dashboard release.** At its end
  `new-project.sh sync` compares the project's `dashboard_version:` with the
  one of the repository it syncs from. If the project's is older or missing,
  it says which one to set.
- **Implement starts from a roadmap entry or a building block.** It proposes
  the open requirements behind it, from the new script `candidates.py`, and
  builds what you confirm in one pull request.
- **`migrate-layout.py` lists files that still name old paths.** Among the
  steps left to do by hand it names the tracked files outside the method and
  the raw sources that still mention `_system/`, `raw/ingested/` or
  `./dashboard.sh`, with line numbers: a project README, a Makefile, a page.
  Changelogs and links pinned to a commit stay out; they tell history. It
  also points the `dashboard_version:` comment in `sys42/sys42.yaml` at
  `./sys42/dashboard.sh`.
- **Sync removes skills the product no longer ships.** Folders and links in
  `.agents/skills/` and `.claude/skills/` under a retired name (`capture`,
  `implement`, `requirements-wiki` and the other names before `sys42-*`) go;
  the project's own skills stay.
- **GETTING-STARTED names the uv start and the way from before 0.7.** Without
  Docker, `./sys42/dashboard.sh uv` starts the dashboard. A project older than
  metamodel 0.7 first syncs from commit `38a597f`, then moves.
- **A new functional requirement inherits from its parent.**
  `new-page.py --parent FR-NNN` (repeatable) writes `parent:` and takes the
  parents' stereotype and the level directly below the deepest parent, unless
  `--stereotype` or `--level` is given. It stops and asks when the parents'
  stereotypes differ, when an explicit stereotype differs from the parents'
  and no level is given, and when a parent is at its lowest level. The new
  rule `use-case-child-below-parent` makes the lint report a use case on the
  same or a higher level than a use-case parent; skipping a level stays
  allowed. Mixing stereotypes across `parent:` is now allowed (DR-038
  amendment).
- **Metamodel 0.7 brings R4 (Resources & Teams) into scope.** The `resource`
  type uses `RES-NNN` IDs and `wiki/resources/`. Teams can link to existing
  stakeholders with the `members` relation. Dashboard 0.23.0 shows a version
  warning until a dashboard release supports 0.7.
- **Metamodel 0.7 adds R5 (Roadmap).** `roadmap-entry` pages use `RDM-NNN` IDs
  in `wiki/roadmap/`. `roadmap-targets` links the planned work, `responsible`
  links the person or team, and `uses` links resources. The optional
  stereotype `slice-format` identifies supported use-case slices.

### Changed
- **Everything Systems42 adds to a repository sits in `sys42/` (DR-049).**
  `sys42/method/` holds the method and is replaced as a whole on every sync:
  the schema (`sys42/method/AGENTS.md`), metamodel, templates, anchors,
  scripts, docs and brand. `sys42/spec/` holds the specification: `wiki/`,
  `raw/` and `index.md`. `sys42/custom/` keeps the project's own conventions,
  stereotypes, templates and brand, and `sys42/sys42.yaml` (formerly
  `_system/wiki.yaml`) its identity. The launcher is `sys42/dashboard.sh`, and
  Obsidian opens `sys42/` as the vault. Paths in `sys42/sys42.yaml` are
  relative to `sys42/`, and the dashboard reads nothing outside it: a
  project's brand folder and its `about:` page live in `sys42/custom/`.
  `migrate-layout.py` leaves those in place and says how to move them. The root `AGENTS.md` belongs to the project; Systems42 keeps only a marked block in it that points to the
  schema. To move a project, run `sys42/method/scripts/migrate-layout.py
  <project>` twice from a method checkout and commit after each run: the
  first run only moves files, so Git keeps their history; the second
  rewrites paths, index links and source fields. It also lists what is left
  to do by hand, such as naming dashboard 0.26.0 or newer in
  `dashboard_version:`, the first release that reads `sys42/`. Then sync.
- **Metamodel 0.8: a captured source is `captured`.** Source records say
  `status: captured` and `captured-pages:` instead of `ingested` and
  `ingested-pages:`, and the archived originals sit in
  `sys42/spec/raw/captured/` instead of `raw/ingested/`. `migrate-layout.py`
  rewrites existing records. The dashboard reads 0.8 from release 0.26.0 on;
  this wiki uses 0.26.0.
- **Pages state the capability, not their history.** The
  functional-requirement templates and stereotypes no longer have a History
  section, and `_system/writing-style.md` says that who said what and when
  belongs in the source record and the commit, a former title in `aliases:`.
  The functional-requirement type adds two rules for every stereotype: a
  title says what a person does or gets, not a thing, solution or folder, and
  a problem statement describes the users' problem, not the state of the
  spec. The Open points placeholders say what belongs there: only what is
  unresolved, undated; the block stays and says "None." when nothing is
  open, and an `accepted` page should say "None.". Before a page is
  proposed for `accepted`, the agent names its open points to the human and
  never deletes one to make the page ready. Implement lists the page's
  open points in its readiness check and settles a blocking one with the
  human. Capture writes no dated notes, and Inspect reports page history and
  open points on `accepted` pages. Existing pages keep their text until
  someone edits them.
- **The wiki is a specification wiki.** `AGENTS.md` calls the wiki a
  specification wiki holding specification knowledge, and Capture extracts
  every piece of knowledge, not only requirements knowledge. The living spec
  holds requirements and architecture knowledge, including the decisions
  behind them ([meta#166](https://github.com/systems42-org/meta/issues/166)).
- **Breaking: every loop is a skill, prefixed `sys42-`**
  ([meta#191](https://github.com/systems42-org/meta/issues/191), FR-049).
  Each loop's procedure moved from `_system/workflows/` into its own skill in
  `.agents/skills/`: `sys42-bootstrap`, `sys42-capture`, `sys42-implement`,
  `sys42-inspect`, `sys42-recover`, `sys42-report`, `sys42-resolve`, and
  `new-project` became `sys42-new-project`. Long parts are reference files in
  the skill folder: Capture's opening round (`opening-round.md`) and
  Inspect's relations check (`relations.md`; run it alone with
  `/sys42-inspect relations`). `_system/workflows/` is gone, and so are the
  umbrella skill `requirements-wiki` and `grill-requirements`, whose
  questioning pass is now Capture's opening round. **Retired:** pressure-testing
  an idea outside a capture ("grill me on this") is no longer part of the
  method: put the idea into `raw/` and capture it, or resolve an open Issue.
  Slash commands now need the full name (`/sys42-capture`); plain requests
  such as "capture raw/interview.md" work as before. DR-037 still holds; only
  its list of skills changed. **For existing projects:** `sync` adds the new
  skills but removes neither `_system/workflows/` nor the retired skills.
  Delete `_system/workflows/`, `.agents/skills/` and `.claude/skills/` entries
  `requirements-wiki`, `grill-requirements`, `grilling`, `capture`,
  `implement`, `new-project` and `recover` by hand after the sync, and fix
  links to workflow paths in the project's own pages. Clean a project up
  before you harvest from it, or the harvest brings the retired skills back.
- **The questioning pass before writing is the opening round** (meta#191). It
  pairs with the closing round and replaces "grilling" in `AGENTS.md`
  ("Opening round before capture"), the skills and the docs. The source
  template's heading "Decisions while grilling" is now "Decisions in the
  opening round"; existing source records keep theirs.
- `AGENTS.md` states the **Delivery drift** rule once, for every loop that
  edits functional requirements; Capture and Resolve point to it. Its
  contradiction rule now asks first, like "Issues are first-class, but ask
  before you file": a contradiction becomes an Issue only when the human
  leaves it unanswered.
- `sync` requires PyYAML in the Python environment that runs it. If PyYAML
  is missing, `sync` stops with an installation command.
- **Breaking in metamodel 0.7:** the Story Map and backlog ranking use R5
  release assignments. The FR `release` field is retired. Run
  `new-project.sh migrate-roadmap <project> --preview`, review the plan,
  then migrate and commit before `sync`. Empty fields and the exact values
  `backlog` and `unscheduled` stay unplanned. Keep the Starter Kit release on
  hold until the pinned dashboard release reads the new grouping.
- **The project language is a setting** (DR-045,
  [meta#65](https://github.com/systems42-org/meta/issues/65)).
  `language:` in `_system/wiki.yaml` names it as an ISO 639-1 code; pages are
  captured in it, from `_system/templates/<language>/`. `new` writes it
  (`--language`, `make new … LANGUAGE=de`; default `en`). **Breaking for
  existing projects:** `sync` stops until `wiki.yaml` has `language:`. Take
  it from the project's language Constraint, and move a language rule kept
  in `AGENTS.md` to `custom/conventions.md`. `AGENTS.md`, the capture and
  bootstrap workflows and the skills now say "the project language" instead
  of "English"; bootstrap sets the setting instead of writing a convention.
- The metamodel check rejects a missing or unknown project language and any
  `translations:` key that is not an ISO 639-1 code (`zz` failed to fail).
  An unquoted `no` (Norwegian), which YAML reads as false, gets a hint to
  quote it.
- Titles of Agile functional requirements are verb plus object on every
  level. Epics and features no longer take noun phrases: "Story map" becomes
  "Map the stories". The `level:` field carries the granularity. Changed in
  the Agile stereotype and the story-mapping anchor. The check stays
  advisory: Inspect reports a noun title, and no project has to react.
  Metamodel version stays 0.7
  ([meta#158](https://github.com/systems42-org/meta/issues/158)).
- A projection's `output` names the shape of what it shows (`list`,
  `nested-list`, `table`, `matrix`, `tree`, `graph`, `diagram`), never a
  format: `mermaid` becomes `diagram` or `tree`, `tree + diagram` becomes
  `tree`. How a tool draws a shape is the tool's business. The lint checks
  the value. Metamodel version stays 0.6: no dashboard or project has to
  react ([meta#97](https://github.com/systems42-org/meta/issues/97)).
- **Metamodel version 0.6: keys that misled or followed from others**
  ([meta#140](https://github.com/systems42-org/meta/issues/140)). The
  metamodel says what holds, once; what follows from other keys is derived.
  Breaking for projects and the dashboard (needs dashboard 0.23.0):
  - Framework `blocks:` are `sections:`. A type no longer names its section
    (`block`), its projections (`projections`) or its title rule
    (`naming`): the section lists its types, a projection's `reads` name the
    types it reads, and the title rule is the first line of the type page's
    *Writing a page*, with an example.
  - Gone because they followed from other keys or belong to the dashboard:
    `area` (framework), `scope` (section; a section with types is captured),
    `stored` and `implemented` (projection), `reciprocity`,
    `inverse_stored` and `inverse_field` (relation).
  - Renamed: a rule's `source` is `derived-from`; `label_de` and `title_de`
    are `translations: {de: …}`; snake_case keys are kebab-case
    (`applies-to`, `old-prefixes`, `implementable-levels`,
    `delivery-states`, `universal-fields`, `field-kinds`).
  - On pages: `short_title` is `short-title`, `context_role` is
    `context-role`, and the vision's `tile_claim` is gone (no dashboard
    showed it any more).
  - Shipped metamodel pages cite no `DR-NNN` or `FR-NNN` of meta: a project
    numbers its own. The metamodel README points to meta's decision records
    once. The lint checks both, and names every key from before 0.6.
  - `new-project.sh migrate-keys` migrates a project's pages and pins
    dashboard 0.23.0; sync refuses a project that still needs it.
- `new` and `sync` take the launcher `dashboard.sh` from the dashboard
  release the project pins, no longer from an outdated copy here. Without
  network, `sync` keeps the project's launcher and `new` copies this one, with
  a warning. `Makefile` and `.gitignore` belong to the project like
  `README.md`: `new` writes them once, `sync` only adds a missing one
  ([meta#132](https://github.com/systems42-org/meta/issues/132)).
- **Types and stereotypes, metamodel version 0.5** (DR-044,
  [meta#77](https://github.com/systems42-org/meta/issues/77)). Every type
  that has sub-kinds now has stereotypes in one form: a stereotype extends a
  type and adds its own fields, rules, guidance and template. The FR
  notations (agile, use case, EARS, prose) are the functional requirement's
  stereotypes, so FR pages carry `stereotype:` instead of `notation:`; goal
  (vision, objective) and domain term (entity, value-object, sum-type) have
  stereotype pages too, and the deployment node's values stay a
  classification. Breaking for projects and the dashboard:
  - Metamodel files are named `<construct>.<name>.md` (`type.goal.md`,
    `relation.parent.md`, `stereotype.goal.vision.md`), and
    `_system/metamodel/notations/` is now `stereotypes/`.
  - Templates move from `_templates/` to
    `_system/templates/<language>/template.<type>[.<stereotype>].md`. They
    hold only the page, with `{…}` placeholders and the variables `{{id}}`,
    `{{title}}` and `{{date}}`; the explanations moved to the type and
    stereotype pages. A template the project's language lacks comes from
    `en`. Type pages lose `template:`; a field may name the
    `stereotypes:` it applies to; types gain `default-stereotype` and
    `stereotypes-open`.
  - `_system/scripts/new-page.py` assembles every new page from the
    templates; agents always use it.
  - `default_notation` in `wiki.yaml` becomes `default_stereotypes:` per
    type; the optional `language:` picks the template folder (default `en`).
  - A project's own stereotypes live under `custom/stereotypes/` with
    templates under `custom/templates/<language>/`. `migrate-stereotypes`
    does not convert old project notations (no project had one); it stops
    and names them.
  - `metamodel-lint.py` checks the stereotypes and templates (DR-044 points
    20 to 27), fields outside a page's stereotype on goal, domain-term and FR
    pages, links to old metamodel names and template variables left on a
    page.
  - Run `new-project.sh migrate-stereotypes <project>` before the next sync;
    sync refuses a project that still needs it. `delivery.py` compares a
    delivered FR with its baseline as the migration would have rewritten it,
    so the migration is no drift.
  - Needs a dashboard release that supports 0.5.
- This wiki uses dashboard 0.21.0. It supports metamodel versions 0.3 and
  0.4, which main declares since meta#133 and meta#146, shows the
  crosscutting concepts on block and node pages under "Concepts applied"
  (meta#106), and shows a page's `translations:` and finds the page by them
  ([meta#143](https://github.com/systems42-org/meta/issues/143)).
- A project keeps its own rules for agents in `custom/conventions.md`.
  `AGENTS.md` tells agents to read it, its rules add to `AGENTS.md` and win
  where they contradict it, and `sync` never touches it. Bootstrap writes a
  non-English project language there instead of editing `AGENTS.md`, which
  the next sync overwrote
  ([meta#142](https://github.com/systems42-org/meta/issues/142)).
- **Translations, metamodel version 0.4**
  ([meta#143](https://github.com/systems42-org/meta/issues/143)). Any page may
  carry `translations:`, its title in other languages keyed by ISO 639-1 code,
  e.g. `translations: {de: Schulungsanbieter}`. It stays apart from
  `aliases:`, which holds other names in the wiki's own language. The
  domain-term and stakeholder templates show it. The new field kind `map`
  carries it, and `metamodel-lint.py` checks codes and text. A project that
  added a field for one language, such as atrium's `german:`, rewrites it as
  `translations: {de: …}`. Needs a dashboard release that supports 0.4.
- A project's `README.md` and `CHANGELOG.md` are its own. `new` starts the
  README as a copy of this one and writes a fresh, empty changelog, no longer
  this repository's history. `sync` and `harvest` leave both alone. Before,
  every sync replaced a project's changelog with this one
  ([meta#141](https://github.com/systems42-org/meta/issues/141)).
- **The deployment node is cleaned up, metamodel version 0.3**
  ([meta#106](https://github.com/systems42-org/meta/issues/106)):
  - The four stereotypes say what they mean. environment groups nodes and runs
    nothing, host is a machine with its own operating system, container runs
    building blocks on a host, and service is infrastructure that someone else
    runs for you.
  - `technology` is one line, product and version (`PostgreSQL 16`). Sizing
    goes in the body.
  - A node no longer has `drivers:`, and rel-drivers loses its two edges from
    deployment nodes. Why a node exists runs through `decisions:`, and the
    decision record names the requirements.
  - The projection `governed-by` is renamed `concepts-applied`. On a block or
    node page it lists the crosscutting concepts that apply to it. The
    dashboard heading is "Concepts applied".
  - Type pages no longer carry a `stereotypes:` list. The values of the
    `stereotype` field are the only list, and the lint reads them.
  - DR-040 notes the change.
- This wiki uses dashboard 0.19.0. It knows the `diagram` type and renders
  PlantUML and Mermaid (systems42-dashboard#250), shows the diagrams that show
  a page, and supports metamodel version 0.2 (meta#39).
- The metamodel declares its version in
  `_system/metamodel/metamodel-version.md`, no longer in `meta-metamodel.md`,
  together with the rule for when it goes up: whenever a dashboard or a synced
  project has to react to an added, removed or renamed type, field, relation,
  framework block or projection. The version moves to 0.2 for the renumbered
  sections and the `diagram` type
  ([meta#39](https://github.com/systems42-org/meta/issues/39)).
- Shipped projection pages no longer name decision records (`decision:`),
  and the lint rejects the field. A derived project has its own decisions, so
  the references pointed at pages it does not have. `proj-goal-coverage`
  states the gap rule as decided: an objective is a gap only when no
  requirement serves it at all. Its `implemented:` names the goal-coverage
  matrix ([meta#37](https://github.com/systems42-org/meta/issues/37)).
- Quality requirements name one or more Q42 dimensions in `dimensions:`
  (reliable, flexible, maintainable, efficient, usable, safe, secure,
  suitable, operable) instead of one ISO 25010 `attribute:`, and their
  scenario is a Q42 quality scenario. New anchor `_system/anchors/q42.md`. The
  template, the type page, AGENTS.md and the req42 anchor follow. The lint
  checks the dimensions, and `sync` refuses a project whose quality
  requirements still use `attribute:`. meta's nine quality requirements are
  migrated (DR-043, [meta#35](https://github.com/systems42-org/meta/issues/35)).
- **Diagrams reach other pages through `shows:`** (meta#102, decision 13). A
  diagram lives only on a diagram page. An FR or any other page gets its
  diagram through the diagram's `shows:`, and the dashboard draws it there
  under "Shown in". Inspect reports a PlantUML or Mermaid block in the body
  of any other page
  ([systems42-dashboard#250](https://github.com/systems42-org/systems42-dashboard/issues/250)).
- **Diagrams replace activity models** (DR-042, meta#102). The new type
  `diagram` (prefix `DIA`, folder `wiki/diagrams/`, R3) holds one diagram in a
  text syntax: exactly one fenced ` ```plantuml ` or ` ```mermaid ` block,
  with `diagram-type` and `syntax` as closed lists. `shows:` names the pages a
  diagram shows, and capture, resolve and implement update those diagrams in
  the same commit. Inspect reports stale diagrams and diagrams that duplicate
  a projection. `metamodel-lint.py` checks the structure of every diagram
  page. The type `activity-model`, its template and the relation `actors` are
  gone, and `realizes:` names only the FR. `sync` refuses a project that still
  has pages in `wiki/activity-models/` and removes the folder when it is
  empty. Move each page to `wiki/diagrams/` under the same name first. Needs a
  dashboard release that knows `diagram`
  ([systems42-dashboard#250](https://github.com/systems42-org/systems42-dashboard/issues/250)).
- Framework pages carry URLs, so agents can look up req42 and arc42. Each
  framework has `links:` (site, docs, examples, template, …), and each block
  has `docs:` where the method documents it: the arc42 section page, the req42
  tips for its section number, or both for a commons block. `metamodel-lint.py`
  checks that they are `https://` URLs. (meta#98)
- **No operations log** (DR-041, meta#95, meta#94). New projects no longer get
  `_system/log.md`, and no workflow or skill writes to it. Each run is one
  commit with the subject `<Operation>: <subject> (<main IDs>)`, for example
  `Capture: the systems42 logo (SRC-040, CON-006)`. The source template gains
  **Closing round** and **Decisions while grilling**, which hold the human's
  answers from a capture. Capture finds the next free ID, retired ones
  included, in the git history. An existing project may delete its log. `sync`
  leaves it alone.
- The req42 and commons section IDs are renumbered. req42: R1 Vision &
  Goals, R2 Functional Requirements, R3 Supporting Models, R4 Resources &
  Team(s), R5 Roadmap. Functional Requirements is R2, matching arc42's A2.
  Team Structure (old R5) is part of R4, which was "Resources & Staff". commons
  follows the reading order of the sections graphic: C1 Scope & Context, C2
  Quality Requirements, C3 Constraints, C4 Stakeholders, C5 Domain Terms, C6
  Decisions, C7 Risks & Assumptions. The `block:` of eight type pages, the
  arc42 anchor and `AGENTS.md` follow. Meanings are unchanged. The dashboard
  shows the new IDs from release 0.17.0 on, which this wiki now uses.
  Earlier releases show the wrong views for the renumbered sections.
  (meta#114)
- R4's German title is "Ressourcen und Team(s)", matching the English title
  and the planned type `resource` (meta#100). (meta#114)
- `docs/sections/` holds the sections graphic (SVG and PNG) and its
  generator, which checks every section against the framework pages.
  (meta#99)
- The third loop, Clarify, is renamed to **Resolve** ("Inspect finds,
  Resolve decides"). `_system/workflows/clarify.md` becomes `resolve.md`, and
  its log entries use the prefix `resolve`. A stub `clarify.md` points to
  `resolve.md` for one release, so links in a project keep working until the
  project renames them. It is removed in the release after that. `capture.md`,
  `inspect.md`, `implement.md`, `_system/README.md` and the
  `requirements-wiki` skill use the new name. (ISS-022, meta#75)
- A project's own requirement notations move from `_system/notations/` to
  `custom/notations/`, so that what a project customizes sits outside the
  product files in `_system/`. `make sync` moves an existing project's
  notations there unchanged and refuses if a name is in both folders;
  `metamodel-lint.py` reads `custom/notations/` and flags notations left in the
  old folder. The dashboard reads the new folder from release 0.16.0 on, and
  the old one as a fallback. (FR-023, meta#96)
- `recover.md` and the `recover` skill compare the pinned revision with the
  default branch before reading the code. If it is behind, the agent says by
  how many commits, how many touch the scope, and asks whether to update. The
  report records the result, or "not compared" when there is no remote.
  (FR-036)
- `implement.md` and the `implement` skill gain a **verify run** for stories
  that are already built: the human selects the stories, every criterion is
  checked, the human confirms the result table, and the delivery is committed
  to `main` without a plan, branch or build. It also serves as the recheck of
  an `outdated` story whose code has not changed. A story with `not verified`
  but no failed criteria is `implemented` only on the human's explicit
  acceptance. A code review counts as evidence when it names the place in the
  code. `capture.md` offers a verify run for a recovery report's delivery
  candidates, and `recover.md` calls it a verify run instead of a backfill run.
  (FR-039)
- `capture.md` guards a capture against overreach: a source that names a
  revision or date is checked against the current wiki and code first; an
  answer changes only what it settles and keeps the existing wording; an Issue
  is resolved only when an answer settles its question and the human confirms
  in the closing round. Prompted by the capture of the dashboard recovery
  report (meta#59).

### Fixed
- `metamodel-lint` prints its paths with forward slashes on Windows too, as
  on macOS and Linux (`sys42/method/...`, not `sys42\method\...`).
- `sync` distinguishes failed legacy migration checks from pending migrations.
  The domain term and stereotype checks recognize quoted YAML keys.
- `metamodel-lint` fails when two pages in `wiki/` or `raw/sources/` share an
  ID, which parallel branches can cause without a Git conflict (ISS-017).
  Two titles with an unquoted colon, in DR-041 and SRC-012, are quoted, so
  their frontmatter parses.
- `new-project.sh new`: the comment of `dashboard_version:` in the new wiki's
  `_system/wiki.yaml` ran `./dashboard.sh update` instead of naming it. It
  wrote the command's output into the comment and bumped the *source*
  repository's `dashboard_version`. Now the comment is plain text, and the test
  checks that `new` leaves the source's `wiki.yaml` alone.

### Added
- The lint checks link targets
  ([meta#154](https://github.com/systems42-org/meta/issues/154)). A relation's
  `edges` are now a rule for every page: a link in a relation field must point
  at a page of a type the edges allow, so a stakeholder in `goal:` is a
  finding. The check reads link fields and the `from` and `to` of structured
  lists, and it skips broken links. After a sync a project may see findings:
  correct the link, or report a missing pairing to the method.
  `metamodel-lint.py --no-targets` turns the check off for a project that
  repairs its links in a second step.
- Licences: code under MIT (`LICENSE-MIT`), the method and the wiki under
  CC BY-SA 4.0 (`LICENSE-CC-BY-SA-4.0`), with the split by folder in
  `LICENSE`. `new` gives a project `ABOUT-SYSTEMS42.md`, the method's
  attribution in the style of arc42's "About arc42", and `sync` adds it when
  it is missing, never overwriting it
  ([meta#85](https://github.com/systems42-org/meta/issues/85)).
- A short writing guide in `_system/writing-style.md` applies to new and
  changed text. New projects and method syncs receive the guide.
- **Recover**, the fifth loop (alias archeology): `_system/workflows/recover.md`
  and the `recover` skill. It reads existing code at a fixed revision, top-down
  to level 1 (one level deeper only for a named feature or building block),
  and writes a report of abstractions, evidence labels, checks, resolved
  requirement IDs and gaps to the `raw/` inbox. The run ends with a closing
  round that asks one gap at a time (open questions for intent, options only
  for choices), and the answers go into the report; Capture then asks the open gaps.
  Recover writes no wiki pages. `capture.md` step 6 says how a recovery
  report's open gaps are handled.
- README and Getting Started name Obsidian's role with Karpathy's words from
  the [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) gist: "Obsidian is the IDE; the LLM is the programmer;
  the wiki is the codebase". Obsidian stays recommended, not required.
- Four arc42 content types complete the architecture cabinet (meta issue #57,
  DR-040): `solution-strategy` (SOL, section 4), `runtime-scenario` (RS,
  section 6), `deployment-node` (DN, section 7) and `crosscutting-concept`
  (CC, section 8), with templates and wiki folders, following the field
  structure of isaqb-atrium's DR-010 that systems42-dashboard already renders.
  Every architecture page, building blocks included, gains optional
  `state: outdated | current | planned | target` and `superseded-by:`. New
  relations `steps`, `realizes`, `hosts`, `connects`, `applies-to`; new
  projections deployment diagram, sequence diagram and governed-by; new rule
  runtime-matches-uses; "addressed by" also lists solution strategies,
  deployment nodes and crosscutting concepts.
- `new-project.sh sync` creates the wiki folder of every content type that is
  missing in the project, so a sync that brings new types keeps lint passing.
- `AGENTS.md` convention: agents link every reference in what they write to
  the human (chat, reports, GitHub issues, PRs and comments). Wiki pages and
  repo files link to the file (a full GitHub URL in GitHub-rendered text);
  GitHub issues and PRs link to their URL, never a bare `#55` or `meta#55`.
  Wikilinks inside wiki pages are unchanged.
- Issues carry two optional fields (meta issue #53): `category:` (the part of
  the work an issue touches: `requirements`, `architecture`, `commons`,
  `content`, `orga` or `method`) and `owner:` (the stakeholder the question is
  addressed to, a `[[STK-...]]` link only; a new relation `rel-owner`). Both
  are optional, so existing issues stay valid. No due dates: the wiki is not a
  project management tool. Projects that already used `category: systems42`
  rename it to `method`.
- `docs/patterns/`: working patterns that describe how a source comes about
  before it is captured — issue discussion, workshop, interview or transcript,
  dictation, code archaeology, conversation. They describe, they do not
  prescribe; `GETTING-STARTED.md` links them.
- Implement loop v1: the harness-neutral `implement` skill and
  `_system/workflows/implement.md`, Git-based delivery drift checker, delivery
  fields, and warnings in Capture/Clarify (FR-029–FR-033). The delivery status
  badge and filter belong to systems42-dashboard (its FR-048).

### Removed
- `docs/req42/` (the req42 reading copy and the German req42 framework
  text). Agents read the `req42` anchor; the full text is upstream,
  <https://github.com/Hruschka/req42-framework>. Existing projects keep their
  copy as a file of their own; `sync` names it, delete it if nobody reads it.
- The dashboard's requirements left this wiki; they live in
  [systems42-dashboard](https://github.com/systems42-org/systems42-dashboard)
  (meta issue #49). Retired IDs, never reused: FR-011, FR-012, FR-013, FR-034,
  QR-004, DR-022, DR-023, DR-025, DR-032, DR-033. FR-010 stays as the
  product-level statement and the driver of BB-001. DR-024 stays: it is a
  method decision, not a dashboard one.


### Changed
- Dashboard release 0.14.3 (`dashboard_version:` in `_system/wiki.yaml`; was
  0.13.0). It shows the arc42 sections 4, 6, 7 and 8 of DR-040 (`/arc42/strategy`,
  `/arc42/runtime`, `/arc42/deployment`, `/arc42/concepts`) and no longer reads
  wikis on the old schema: `/adrs`, `/glossary`, `/data-model` and the other old
  redirects answer 404. A use case lists its features and stories as *Refined by*.
- Dashboard release 0.13.0 (`dashboard_version:` in `_system/wiki.yaml`; was
  0.11.3, skipping 0.11.4 and 0.12.0). The dashboard reads the sections from the
  wiki's own metamodel and checks its version; the vision is on the first page,
  section tiles show counts, `/method` explains the method, every page fits a
  320 px phone screen, and the View dialog lives in the running dashboard. It
  starts with uv, without Docker, too. The views for the arc42 types of DR-040
  come with the next release.
- Dashboard release 0.11.3 (`dashboard_version:` in `_system/wiki.yaml`;
  0.11.2 only changed how the dashboard repository makes releases). The
  systems42 brand has a new intro: the systems42 logo builds itself, then the
  letters of the wordmark "systems42" fly in, spinning, and land; about 2 s.
  The earlier Peaks intro is kept in the dashboard as
  `brands/systems42/intro-peaks.html`.
- Dashboard release 0.11.1 (`dashboard_version:` in `_system/wiki.yaml`). It
  hardens the dashboard (systems42-dashboard issue #34): a brand's
  `intro.html` runs in a sandboxed frame, pages carry a Content Security
  Policy and load nothing from outside, and wiki content keeps an image only
  when its `src` is a path of the dashboard. `dashboard.sh` starts the
  container as the calling user, not as root.
- The dashboard code left this repository. `dashboard.sh` is now the launcher
  of systems42-dashboard: it starts the published image
  `ghcr.io/systems42-org/dashboard:<version>` that `dashboard_version:` in
  `_system/wiki.yaml` names, here `0.11.0`. `./dashboard.sh update` names the
  newest release. `_system/apps/` is deleted and no longer ships to projects;
  `new-project.sh new` writes this repository's `dashboard_version:` into the
  new project. The method tests that lived beside the dashboard (skill
  contract, metamodel lint, domain-term migration) moved to
  `_system/scripts/tests/`. `metamodel-lint.py` no longer compares the
  framework blocks with the dashboard's catalog (#40).

### Security
- Dashboard dependencies updated past published advisories: Markdown 3.7 →
  3.11.2 (CVE-2025-69534, parser crash on malformed HTML-like input), Flask
  3.0.3 → 3.1.3 (CVE-2026-27205; the dashboard does not use `session`, so not
  exploitable here), vendored mermaid 11.15.0 → 11.17.2 (five advisories fixed
  in 11.16.1: CSS injection, prototype pollution, XY/radar DoS; bundled
  DOMPurify 3.4.0 → 3.4.12). Also PyYAML 6.0.2 → 6.0.3 and gunicorn 23.0.0 →
  26.2.0 (no advisories; the container now passes `--no-control-socket`).
- Dashboard: wiki content can no longer run script in a viewer's browser.
  Rendered markdown and snippets go through an allow-list sanitizer (new
  dependency `nh3`), wikilink labels and plain-text frontmatter values are
  escaped. Tables, footnotes, `<kbd>` and mermaid blocks render as before;
  HTML comments and unknown tags (e.g. a bare `<open>` placeholder, which the
  browser already hid) are dropped. `id` and `class` keep only the values the
  dashboard's own markup emits (footnote anchors, wikilinks, code blocks), so a
  page cannot take over the settings dialog or filter buttons. A new test
  renders every route against a vault whose every text field is hostile.
- Dashboard: `/page/<folder>/<stem>` only serves the wiki's own content
  folders; `..` or `.` as folder used to reach a markdown file beside wiki/.

### Changed
- Domain-term routes now use "/domain-terms", "/graph/domain-terms" and
  "/entity-diagram". The previous URLs redirect with HTTP 301 and preserve
  query parameters. This brings the route rename forward from the later
  dashboard work proposed in meta #36, as requested during implementation.
- Domain terms replace glossary terms and data-model pages (DR-039, #36).
  New terms use `DT-`. C5 shows the terminology graph and R4 shows the entity
  diagram. Use `make migrate-domain-terms TARGET=<dir>` before syncing a
  project that still uses the former types.
- The Makefile that ships to project wikis has four targets: `help`, `dev`,
  `down`, `clean`. `new`, `sync`, `harvest` and the two `migrate-` targets
  moved to `meta.mk`, which only the meta repository has, so a project no
  longer offers commands that only make sense in the meta repository.
  `rebuild`, `logs` and `local` lost their make targets; call
  `./dashboard.sh rebuild|logs|local`.
- `sync` refuses when a file it would overwrite or delete has uncommitted
  changes or is ignored by git (inside a submodule too), or when it would
  change any file in a project that is not a git repository, and stops when
  one of these checks cannot be completed; it names the files and points to `harvest`. Files sync keeps (a
  project's own docs and skills, `docs/superpowers/`) never block it. `--force`
  (`make sync FORCE=1`) overwrites anyway. `harvest` checks the `--out` directory up front, no
  longer mistakes a failed write for "differences found", and removes its
  scratch copy when it stops early.
- An Agile feature or story may name a use case (level `sea` or `fish`) as
  `parent:`. The Functional Requirements page shows such use cases as roots
  beside the epics, a use case's page lists what realizes it, and the children
  are no longer reported as orphans. Epics never name a use case; kite-level
  use cases take no Agile children. (DR-038 amendment, from isaqb-atrium's
  DR-011.)
- `aliases` is an optional universal field: any page may carry it, and the
  stricter FR lint no longer rejects it. Projects that list alternative names on
  every page (e.g. a former English title) stay lint-clean; templates need not
  carry it.
- Functional requirements now use one `notation:` + `level:` model; use cases
  are FRs written in Cockburn notation. The Agile story map remains a projection
  over Agile FRs. Delivery tracking is optional and applies only to levels a
  notation marks as directly implementable (`implementable_levels`), with the
  values it allows (`delivery_states`; `partial` only for use cases).
  A use case refined by Agile features or stories is `implemented` only when
  all refining stories are; an `outdated` refining story flags the use case
  for a recheck.
  (`delivery`, `delivery-checked` with time and timezone; DR-038.)
- Each requirement notation is one file, definition and page template at once:
  `_system/metamodel/notations/` ships Agile, Cockburn use case, EARS and prose;
  a project adds its own in `_system/notations/`, which `make sync` never
  overwrites and `make harvest` never carries back. `default_notation` in
  `wiki.yaml` sets the notation for new requirements (default `agile`).
- New FR field `building-blocks` (the `concerns` relation, FR-005); use cases
  carry `primary-actor` and exactly one `scope-building-block`: either a
  building block or the context for a whole-system use case (DR-038).
- New-project indexes include a **Building blocks** heading.
- `make migrate-requirements TARGET=<dir>` upgrades an older project's FRs and
  use cases to `notation:` + `level:`; `make sync` refuses until it has run.
- req42 block 04 is now named **Functional Requirements** everywhere (the 2026
  edition of req42 renamed it from "Product Backlog"; "backlog" is reserved for
  a ranked projection over the hierarchy, never stored). Touches `CLAUDE.md`,
  the FR template (`release:` default `unscheduled`), anchors, workflows, the
  `requirements-wiki` skill, docs and the dashboard: nav label "Functional
  Reqs", route `/req42/functional-requirements` with a 301 from `/req42/backlog`,
  page and breadcrumb titles, Python and CSS identifiers, tests. Stale type
  lists in `capture.md` and the skill (user story / feature as separate types)
  corrected to the one-type model. (Harvested from isaqb-atrium.)

### Added
- `make clean` (`./dashboard.sh clean`) removes what can be rebuilt: this wiki's
  dashboard container and image, `.venv`, `__pycache__` and `.DS_Store`. It never
  touches `wiki/`, `raw/`, `docs/`, `sandbox/`, settings or harvest patches.
  (Harvested from isaqb-atrium.)
- Dashboard browser test `tests/test_mermaid_browser.py`: checks in headless
  Chromium that the vendored mermaid draws the context diagram and fenced
  blocks, re-renders on a theme switch without JavaScript errors, and matches
  the version in `static/vendor/README.md`. Its Playwright dependency is in the
  new development-only `requirements-dev.txt`; without it the test skips.
- arc42 Building Block View (A2): content type **building block** (`BB`,
  `wiki/building-blocks/`, `_templates/building-block.md`) — one page per block,
  levels via `parent:`, dependencies via `uses:`, `decisions:`, `location`;
  `/arc42/building-blocks` with the level tree and the level-1 white box; block
  pages with their projected white box. New `arc42` anchor. (DR-036; from isaqb-atrium)
- `drivers:` on decision records and building blocks: the goals, use cases, FRs,
  QRs and constraints they rest on; requirement pages show the inverse as
  **Addressed by**. Metamodel relations `drivers`, `uses`, `shaped-by`;
  projections `bb-tree`, `whitebox`, `addressed-by`. Building blocks are a
  layer in the glossary term network.
- `_system/metamodel/`: the wiki's metamodel made explicit (DR-035). A
  framework-agnostic meta-meta language (`meta-metamodel.md`: type, relation,
  framework, projection, anchor, notation, rule) and its instances as one
  markdown page each with machine-readable frontmatter: 14 types, 12 relations,
  3 frameworks (req42 / arc42 / commons, 18 sections), 6 projections, an
  altitude scale that records the open use-case ↔ epic question, 3 rules.
  `_system/scripts/metamodel-lint.py` diffs it against `_templates/`, the wiki
  folders, the anchors and the dashboard catalog; shipped as a product path.
  (Harvested from isaqb-atrium.)
- Dashboard `/metamodel` (menu, footer, `/help`): the metamodel explained — the
  types as a cytoscape network grouped by section with the relations as
  labelled arrows, and tables for types (definition, fields, a live example page
  from the vault), relations, projections, the granularity scale with its open
  use-case ↔ epic question, rules and the meta-meta language. Read live from
  `_system/metamodel/` (`metamodel.py`); mounted into the container. Colour
  tokens for the types the term network has none for. (Harvested from
  isaqb-atrium.)
- `new-project.sh migrate-decisions` / `make migrate-decisions TARGET=<dir>`:
  moves an older project's own ADRs from `_system/adr/` to
  `wiki/decisions/DR-NNN` (same number, `aliases: [ADR-NNNN]`, MADR sections),
  drops the inherited ADR-0001 to 0003, rewrites links and the index, and
  removes `_system/adr/`, uncommitted for review. `sync` refuses a project
  that still has `_system/adr/` and names the command. (DR-034)
- Decision records as a content type: `wiki/decisions/`, IDs `DR-NNN`,
  template `_templates/decision-record.md`, shape per the new `[[MADR]]` anchor
  (`_system/anchors/madr.md`). Fields `kind` (architecture | business |
  undefined), `decided`, optional `decision-makers` / `consulted` / `informed`,
  `amends`, `superseded-by`. (FR-009, DR-034)
- `CLAUDE.md` convention **Decisions**: a record qualifies only if it is
  cross-cutting, expensive to reverse and a real choice among named
  alternatives; standing rules are requirements, field additions and renames
  are changelog entries. Replaces "never invent fields without an ADR". (DR-034)
- Dashboard: section C7 *Decisions* in Commons at `/decisions`, filterable by
  kind and searchable by former ADR number. (FR-009)
- Dashboard: an optional `/about` page. `about:` in `_system/wiki.yaml` names a
  markdown page under `docs/` (e.g. a brand guide); the hero mark and a text
  link under the tagline lead there, and the files it links to under `docs/`
  (`../` included) are served with it. `about_label:` sets the link text.
  `docs/` is mounted read-only; paths leading out of it, by `..` or by symlink,
  are refused. Harvested from isaqb-atrium.
- `new-project.sh harvest` / `make harvest TARGET=<dir>`: the way back from a
  spawned project. Diffs the product paths into a git-applicable patch here,
  lists the project's new `wiki/` folders and its own ADRs with the next free
  number; writes nothing else. Documented in the skill, the guide and the
  READMEs (DR-031 amendment).
- `_system/scripts/new-project.sh` and the `new-project` skill: create a fresh
  wiki from this one (`new`) carrying the method files and none of the content,
  or refresh those method files in a wiki created that way (`sync`). ADRs are
  inherited on creation and never synced. Tested by
  `_system/scripts/test-new-project.sh`. (DR-031, resolves ISS-006)
- `make new TARGET=<dir> NAME="<System>" [TAGLINE="..."]` and
  `make sync TARGET=<dir>`, wrapping the script.
- `CHANGELOG.md` (this file), shipped with every project.
- Dashboard: Configure dialog (facilitator only) writes a hide list to
  `_system/dashboard.yaml`, which is hand-editable; hidden sections keep their
  routes and search hits. `make new` creates the file, `make sync` leaves it
  alone. The dashboard is no longer strictly read-only: this is the one file it
  writes. (DR-033)

### Changed
- Domain terms replace glossary terms and data-model pages (DR-039, #36).
  New terms use `DT-`. C5 shows the terminology graph and R4 shows the entity
  diagram. Use `make migrate-domain-terms TARGET=<dir>` before syncing a
  project that still uses the former types.
- The schema is `AGENTS.md`, read by OpenCode, Codex and GitHub Copilot;
  `CLAUDE.md` is now the one line `@AGENTS.md`, so Claude Code reads the same
  file. References to the schema across workflows, skills, templates and docs
  name `AGENTS.md`. (DR-037)
- Skills live once, in `.agents/skills/<name>/`; `.claude/skills/<name>` is a
  symlink to each, for Claude Code. `new-project.sh` ships both, and `sync`
  turns a project's old real skill folders in `.claude/skills/` into the links.
  `harvest` now diffs staged copies with `git diff --no-index`, so a link stays
  a link in the patch: a skill edit appears once, through `.agents/skills/`, and
  a new skill's `.claude/skills` link comes through as a symlink. Before, the
  patch carried every skill edit twice and `git apply` refused it. (DR-037)
- Skill and workflow wording is harness-neutral: no Claude Code tool names
  ("call the Skill tool"); `$ARGUMENTS` named as Claude Code's form of
  the user's argument; sub-agent lookups fall back to a direct lookup. (DR-037)
- Capture: the closing round that asks the human before any Issue is filed is
  written into `capture.md` step 6 (numbered questions, each with a recommended
  answer; dependent questions wait for the next round), instead of delegating
  to the vendored `grilling` skill. (DR-037)
- The skill contract test checks discoverability, not mere presence: every
  skill in `.agents/skills/` with a resolving `.claude/skills` link, valid
  lowercase-hyphen names matching the directory, a description, skill-to-skill
  references, and the `CLAUDE.md` import. (DR-037)
- Dashboard: each vault runs its own Compose project,
  `systems42-<folder>-<hash>` (before: the fixed `tsu-demo`, shared by every
  spawned project, so bringing one vault's dashboard up recreated another's
  container). No fixed `container_name` any more; `DASH_PROJECT` overrides the
  project name, `DASH_PORT` the host port (default 8080), so two dashboards can
  run side by side. A container left over under the old name has to be removed
  once: `docker compose -p tsu-demo down`.
- Dashboard: the remaining `etsu` names are now `systems42`: browser keys
  `systems42-theme` and `systems42-client-id` (the saved theme choice resets
  once), class `systems42-disconnected`, hook `SYSTEMS42_RERENDER_MERMAID`.
- A spawned project inherits no decision records (before: ADR-0001 to 0003);
  `wiki/decisions/` starts empty, `make sync` and `make harvest` no longer
  handle `_system/adr/`, and harvest lists the project's decision records
  instead. Shipped Markdown no longer cites decisions by number and states its
  rules in place; `test-new-project.sh` checks that. (DR-034, amends DR-031)
- Dashboard: A6 *Architecture Decisions* leaves the Architecture area (now
  A1-A5); `/adrs` and `/page/adr/<stem>` redirect to `/decisions` and to the
  record that kept the ADR's number.
- Recorded here instead of as decisions (former ADRs re-filed under DR-034):
  the stakeholder template's optional `aliases:` field (ADR-0010); the
  functional-requirement `lane:` field, backbone | platform | display
  (ADR-0017); the rename of the ingest loop to **capture** and of the audit
  loop to **inspect**, storage names such as `raw/ingested/` unchanged
  (ADR-0029, ADR-0030).
- Dashboard term network (DR-023 amendment): nodes are card-coloured boxes
  with a thick type-coloured frame, styled from the theme tokens in both
  themes; neighbour labels show ID plus a clipped title with the full title on
  hover; no overlapping boxes after expanding a layer.

### Fixed
- `dashboard.sh local` installs the requirements again whenever
  `requirements.txt` changed, not only when it creates `.venv/` — an existing
  venv would otherwise start the dashboard without a new dependency (`nh3`).
- `dashboard.sh local`: Ctrl+C now stops the server too (it kept running in the
  background, kept alive by any open tab), and a port already in use is
  reported as an error instead of "✓ Dashboard … on http://localhost:8000"
  for a server that never started.
- Dashboard: one broken page no longer takes every page down with a 500.
  Frontmatter that is not a mapping counts as empty, a blank `title:` falls
  back to the file name, a single value where a list belongs (`tags: x`,
  `parent: 7`, `beneficiary: "[[STK-001]]"`) is a one-item list, and bytes that are not UTF-8 render as
  U+FFFD.
- Dashboard tests: `test_presence.py` no longer sends a real SIGTERM to its
  parent process (under pytest or CI, the runner). `tests/conftest.py` stops
  pytest from running several test scripts in one process, which only ever
  tested the first script's vault.
- Dashboard: the data-model class diagram drew a title with an umlaut as a
  broken identifier (`Durchführungsart` → `DurchfHrungsart`). Identifiers are
  now transliterated (ä→ae, ö→oe, ü→ue, ß→ss, other diacritics stripped) and
  every class whose identifier differs from its title carries the title as a
  mermaid class label, so multi-word titles read as written too. Harvested
  from isaqb-atrium.
- The Obsidian vault settings (`.obsidian/`, excluded files and themes) now
  ship with a spawned project; the guide had relied on them without the
  allow-list carrying them.

### Changed
- Domain terms replace glossary terms and data-model pages (DR-039, #36).
  New terms use `DT-`. C5 shows the terminology graph and R4 shows the entity
  diagram. Use `make migrate-domain-terms TARGET=<dir>` before syncing a
  project that still uses the former types.
- Dashboard follows the Systems42 sections diagram: one section catalog with
  three areas (Requirements, Architecture, Commons) and eighteen sections
  replaces the eleven req42-ordered home tiles. (DR-033)
- Dashboard: two-level navigation. Home shows Requirements and Architecture as
  two peaks, a valley with vault status, latest changes, open issues and ADRs,
  and Commons underneath; `/req42`, `/arc42` and `/commons` are area pages and
  breadcrumbs gain the area level. Section routes are unchanged; `/req42` is now
  the Requirements area page, not the reading-order overview. (DR-033)
- Dashboard: Architecture ships visible and empty ("not captured yet"). (DR-033)
- Dashboard: the hamburger menu (Configure, Theme, Who's here, Help, Reload,
  Disconnect all) replaces the footer buttons; new `/help` page explains the
  dashboard and the sections model. (DR-033)
- Dashboard: area colours (green Requirements, blue Architecture, red
  organisation) on tile eyebrows, area headings and a thin bar under the topbar.
  (DR-033)
- Dashboard: the Systems42 mark replaces the placeholder eye artwork in the
  hero, the topbar and the favicon (`static/systems42-logo.svg`,
  `static/systems42-favicon.png`).
- Dashboard: the topbar brand is omitted on the home page, where the hero
  already shows mark and name. (DR-032)
- Dashboard: the nav drops from nine entries to five — Goals · Stakeholders ·
  Backlog · Quality · Issues. Scope, Glossary, ADRs and the req42 reading-order
  page stay on the home tiles and gain a footer link row. (DR-032;
  superseded by DR-033)
- Dashboard: ⌘K (Ctrl K on Windows/Linux) focuses search; `/` no longer does.
  (DR-032)
- `docs/GETTING-STARTED.md`: "Starting over" now describes spawning a fresh
  project instead of the removed `reset.sh`; file tree updated.

### Removed
- The vendored mattpocock/skills skills `grilling`, `grill-me` and
  `grill-with-docs`. `grilling` sat where Claude Code never looked, so every
  capture closed in plain chat anyway; its round format now lives in
  `capture.md`. `grill-with-docs` called a `domain-modeling` skill that was
  never vendored, and `grill-requirements` replaces it. Anyone who wants them
  can install them in their personal skills folder. (DR-037)
- `_system/adr/` and its Nygard template: the records moved to
  `wiki/decisions/` with their numbers (ADR-NNNN → DR-NNN, `aliases:
  [ADR-NNNN]`). (DR-034)
- Dashboard placeholder artwork `etsu-logo.png` and `etsu-favicon.png`.
