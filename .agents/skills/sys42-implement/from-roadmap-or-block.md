# Start from a roadmap entry or building block

The human selects a roadmap entry (`RDM-NNN`) or a building block (`BB-NNN`)
instead of a requirement (FR-059). Propose what to build from its links, then
continue the loop with what the human confirms. Change no deliverable before
the human has confirmed the scope and approved the plan.

## 1. Collect

```
python3 sys42/method/scripts/candidates.py <ID>
```

It reads the links, children and lower blocks, and lists only directly
implementable requirements. Do not collect them by hand, and add none the
script did not find unless the human asks.

For a use case with `delivery: partial`, read which slices are already built
from the commit trailers on the current branch and propose only the others.
If the trailers do not say, ask.

```
git log --format='%h %B' --grep='Implements: FR-NNN'
```

A trailer stays in the history when its change is reverted later. The list you
confirm therefore shows what was left out.

The script sees only the checked-out pages. For every open requirement, also
look for work that is not merged (`git log --all --grep 'Implements: FR-NNN'`
and the open pull requests), and name the branch or pull request with the
requirement, so the human does not have it built twice. Unmerged work does not
count as built.

## 2. Check readiness

Do step 2 of the loop for every open requirement. For one that an open Issue
blocks, name it and the Issue and route the Issue to Resolve. Ask the human to
remove the requirement from the scope; once confirmed, the rest goes on.

## 3. Confirm the scope

Show, before any plan:

- every open requirement and slice, with its `status` and the link through
  which it was found. No status excludes it;
- the readiness result: open Issues, constraints and quality requirements,
  each marked blocking or not;
- what is listed as done, and what is not proposed and why;
- every slice left out as already built, with the commit that says so;
- the features and epics with nothing to implement below them, and the
  script's warnings.

The human may remove requirements. Wait for the confirmation. If too few
candidates are left to define what to build, ask the human to clarify the
intended scope.

## 4. Build the confirmed scope

The loop continues with one plan, one branch and one pull request:

- Plan and check every requirement criterion by criterion, and record
  `delivery` on each one separately (step 6).
- The branch is `implement/<RDM-or-BB-ID>-<slug>`. Each commit keeps
  `Implement: FR-NNN <title>` as subject and `Implements: FR-NNN` as trailer,
  for the requirements it carries. A use-case slice keeps its name in the
  trailer (step 4).
- The PR title names the roadmap entry or building block, and its description
  lists the confirmed requirements.
- Before merge, run `delivery.py` for every one of them (step 8).
