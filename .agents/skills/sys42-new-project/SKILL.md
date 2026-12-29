---
name: sys42-new-project
description: >
  Use when the user runs `/sys42-new-project`, says "start a new project",
  "create a fresh wiki", "set up a validation project", "spawn a new vault from
  this one", wants to "sync the method" / "pull the latest templates" into a
  project that was created from this one, or wants to "bring method changes
  back" / "harvest the project" from one. Creates a fresh Systems42 requirements
  wiki that carries the product (schema, templates, anchors, skills, dashboard,
  docs) but none of this project's own requirements, or refreshes those product
  files in an existing one. Not for bootstrapping (naming, vision, first terms)
  — that happens inside the new project afterwards.
argument-hint: "[new <target-dir> | sync <target-dir>]"
---

# /sys42-new-project — spawn or refresh a Systems42 wiki

## Which mode

- **`new`** installs a fresh Starter Kit from the current checkout.
- **`sync`** and **`harvest`** are maintainer workflows using the Bash script
  described below.

## `new` — install from this checkout

1. **Confirm the full target path before writing.** If the user gave a path
   inline in a sentence without quotes or backticks, ask them to send the
   complete path in backticks. Do this even if part of the text looks like an
   existing repository. For example, in “install into ../target project”,
   do not interpret `../target` as the destination or try installing there.
   Ask for the full path and end the turn. Do not initialize a directory or
   run the installer while waiting.

   Once confirmed, keep the full path, quote it in every command, and check
   it read-only. If the user described an existing directory or repository
   and that exact path does not exist, ask instead of creating it. For an
   existing repository, use the Git root.
2. Run the Python installer from the checkout root. On Windows use
   `py -3` or `python` in place of `python3`.

   ```text
   python3 sys42/method/scripts/install.py install --source . --target "<target-dir>"
   ```

   Add `--init` only after confirming the exact target and its intended Git
   initialization. For a nonexistent directory, the user must have asked to
   create a new directory at that exact path.
   If the installer reports an ambiguous checkout target, ask for the full
   path and stop. Do not retry with another candidate while waiting.
   Read any conflicts back to the user. Do not copy around conflicts or run the
   old Bash creation path as a fallback.
3. On success, tell the user to start a new agent session in the target
   repository and run `sys42-bootstrap` there. Bootstrap confirms the system name and project
   language and creates the first pages.

## `sync` — refresh method files in an existing project

1. **Confirm the target** was created from this repository (it has
   `sys42/sys42.yaml`). The script refuses anything else. It also refuses a
   project still in the old root layout (`_system/`, `wiki/` and `raw/` at the
   top, before metamodel 0.8): run `sys42/method/scripts/migrate-layout.py
   <target-dir>` from this repository, have the user commit the moves, run it
   a second time for the rewrites, and have the user commit again. If it
   lists steps left to do by hand (a brand folder or About page to move into
   `sys42/custom/`), do them with the user and commit, then sync.
   It refuses a project whose metamodel is older than 0.7; such a project
   first takes the migrations of the last root-layout release (the script
   names the commit), then this one.
   It also refuses a project whose files still need a migration step, and names
   the command: `python3 sys42/method/scripts/install.py migrate --target
   <target-dir>`. Tell the user what it will do: it commits in the project and
   needs a clean working tree. Run it once they agree. If it stops and names
   pages, propose a correction for each, and commit and rerun once the user has
   decided. When it is done, go through every "To decide" line with the user,
   change what they decide, and let them commit. Then sync.
   A project keeps its own rules in `sys42/custom/conventions.md`; the root
   `AGENTS.md` belongs to the project, sync only renews the Systems42 block
   in it. Sync also stops until `sys42/sys42.yaml` names the project
   language (`language: <code>`); take it from the project's language
   Constraint or rule, and ask the user if there is none.
   If a write fails, correct the reported problem and rerun the same command.
   It resumes the saved plan and checks for intervening edits before applying
   each remaining change.
2. **Warn once** that legacy `sync` overwrites `CLAUDE.md`, the whole of
   `sys42/method/` and the product's skills, including generated Claude
   skill copies. Use it only with projects managed by the legacy workflow.
   It replaces `sys42/dashboard.sh` with the
   launcher of the dashboard release the target pins (meta#132). Of `sys42/custom/stereotypes/` and `sys42/custom/templates/`
   only the READMEs are refreshed; the project's own stereotypes and templates there are never touched. Skills and docs the project added are
   kept; its `sys42/spec/wiki/` (decision records included), `sys42/spec/inbox/`, `sys42/sys42.yaml`,
   `sys42/spec/index.md`, `README.md`, `CHANGELOG.md`, `.gitignore`, the root
   `AGENTS.md` outside its Systems42 block and `sys42/custom/conventions.md` are never touched. If the user edited any of the overwritten
   files in the target, those edits are lost — the fix belongs here, then sync.
   The script therefore refuses when a file it would overwrite or delete has
   uncommitted changes in the target, or when it would change any file in a
   target that is not a git repository (files it keeps, such as the project's
   own docs, never block it): have the user commit there (and `harvest` first if the edits are method changes
   worth keeping). Pass `--force` only when
   the user says to overwrite them.
3. **Run** `sys42/method/scripts/new-project.sh sync <target-dir>`.
4. **Tell the user to review and commit in the target**:
   `git -C <target-dir> status`. Do not commit there on their behalf.
   If the output ends with a hint about the dashboard release, pass it on:
   the release the target names may not support the synced method.
5. **Suggest the commit message** for the target:
   `Sync: method from Systems42 <commit>`.

## Bringing method changes back (`harvest`)

Method work often has to happen *in* a project, where real content shows what
a new template or content type should look like. `harvest` is the way back.

1. **In the project, keep method work in its own commits**, message prefixed
   `method:` (a template, an anchor, a skill, a
   new `sys42/spec/wiki/<type>/` folder). Project pages never travel; only the product
   paths of the allow-list do.
2. **Run here** `sys42/method/scripts/new-project.sh harvest <target-dir>`. It writes `harvest-<project>-<date>.patch`
   into this repository (git-ignored) with every difference on the product
   paths, and prints two lists: `sys42/spec/wiki/` folders the project has and this
   repository lacks, and the project's decision records with this
   repository's next free `DR-` number. It changes nothing else.
3. **Review the patch with the user** — a project README or changelog line
   that is project-specific does not belong here; drop those hunks. Then
   `git apply --3way <patch>`. Regenerate Claude skill copies with
   `python3 maintainer/sync-claude-skills.py` after applying canonical skill changes.
4. **Complete what a patch cannot carry**: `mkdir -p sys42/spec/wiki/<type> && touch
   sys42/spec/wiki/<type>/.gitkeep` for each new content type, its row in the
   `AGENTS.md` type table, its type page and template
   if the patch did not bring them (the dashboard is changed in systems42-dashboard); re-record each *method* decision among the
   project's decision records here as a `DR-` under the next free number,
   citing the project record it came from (decisions about the project's own
   system stay there).
5. **Record the decision, open a PR** (`AGENTS.md` commit policy: schema changes go
   via PR), and after the merge **`sync` the project** so both sides match.
6. **The PR records it**: its description names the target, the patch and
   what was taken.

## Rules

- **Method files are read-only in a spawned project — except as method work.**
  A quick fix to a template or skill goes into the source project and
  `sync`s forward. Deliberate method development in a project (new content
  types, dashboard changes) is kept in `method:` commits and comes back with
  `harvest`; anything else drifts, and the Starter Kit never learns.
- **Findings about the method travel back as sources.** Friction met in a
  spawned project is raw material for *this* wiki: a notes file dropped into
  this repository's inbox `sys42/spec/inbox/` and captured like any other source.
  `harvest` carries files; sources carry the reasoning.
- **A project's own rules for agents stay local.** They go in
  `sys42/custom/conventions.md`, which `AGENTS.md` tells agents to read and which
  neither `sync` nor `harvest` touches. Never edit a project's `AGENTS.md`
  for them: the next sync overwrites it.
- **Project-specific FR stereotypes stay local.** Put them in
  `sys42/custom/stereotypes/` and their templates in `sys42/custom/templates/<language>/`;
  `sync` preserves them, while `harvest` carries only the product READMEs,
  never project-specific stereotype files.
- **Never widen the allow-list ad hoc.** It lives at the top of
  `new-project.sh`.
  Shipping a new path amends the export decision; record it, don't just edit.
