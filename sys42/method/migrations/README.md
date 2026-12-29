# Migration steps

A release that changes the metamodel ships one migration step per version
step: `<from>-to-<to>.py`, for example `8-to-9.py`. The metamodel version is a
whole number from 9 on; the step from the last decimal version is `0.8-to-9.py`. `install.py update`
runs every step between the project's metamodel version and the release's, in
order, before it updates the Systems42 files. Every version step has a file,
also one that changes no project file; such a step returns an empty plan.

A step is frozen: it uses only the Python standard library and imports nothing
from `sys42/method/scripts/`, so it does the same thing years later. A released
step normally stays unchanged, and a later step fixes its mistakes. Correct the
released step only when a later step cannot help:

- **The step stops the update.** `update` resets the project and never gets to
  a later step.
- **The step destroys content that a later step cannot restore.** Projects that
  already ran it need the content back from their Git history. The release
  notes say how.

`update` takes the steps from the target release, so a patch release brings the
corrected step to every project that has not run it yet. Each correction comes
with a test that starts before the step and reproduces the mistake.

## Format

A step is a script with two commands. Both get the project root as their only
argument. A non-zero exit fails the step, and `update` resets the project to
where it started.

```text
python <step>.py plan <project>
python <step>.py rewrite <project>
```

`plan` changes nothing and prints one JSON object:

```json
{
  "moves": [["sys42/spec/old", "sys42/spec/new"]],
  "decide": ["What a human must decide, and where"],
  "blocked": []
}
```

- `moves`: files or folders to move, as repository-relative paths. `update`
  moves them with `git mv` and commits the moves on their own, so Git keeps
  each file's history. A destination must not exist yet.
- `decide`: everything the step leaves unchanged because it needs judgement.
  `update` prints the list and puts it into the step's commit message.
- `blocked`: reasons the step cannot run at all without a human. A non-empty
  list stops the update and resets the project.

- `pending` and `repair`, optional: whether `rewrite` would change a file, and
  the entries of `decide` a human must correct because a link would get lost
  otherwise. `install.py migrate` and `new-project.sh sync` read them from the
  step `10-to-11`, to tell whether a project without an installed kit still
  needs it. `update` ignores them, so each entry of `repair` is in `decide` too.

Missing keys count as empty lists. A step may only move project files: never
`.git`, `AGENTS.md`, `sys42/dashboard.sh`, `sys42/method/` or the skills.

`rewrite` runs after the moves are committed. It edits tracked project files
only (fields, links, `origin:`), never a file Git ignores, and exits 0.
Git undoes a failed update, and it cannot restore what it does not track. It never edits a captured raw source, whose
checksum a source record holds. A step never runs Git and never asks a
question; it gets no input.

## What `update` does with a step

`update` needs a clean working tree, so Git can undo a failure.

1. Plan the update of the Systems42 files; stop on a conflict before any step.
2. Per step: `plan`, the moves and a commit `Migrate: metamodel <from> to
   <to> (move)`, `rewrite` and a commit `(rewrite)` of everything it changed.
   A step with only `decide` items gets an empty commit `(decisions)`. An
   empty step commits nothing.
3. Update the Systems42 files, uncommitted, for review.

If anything fails, `update` resets the project to the commit it started from
and removes the untracked files it created (`git reset --hard`, `git clean
-d -f`; ignored files stay).
