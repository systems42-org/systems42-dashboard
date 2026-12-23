# Dashboard notes: visualization of the roadmap

> Written by Claude Code on 2026-12-23 from a conversation with Gernot Starke
> about https://github.com/systems42-org/systems42/issues/257.
> First step built in https://github.com/systems42-org/systems42-dashboard/pull/319
> (open when this note was written).

## Need

The roadmap should have a visual option apart from the table.

## Chosen first step: cards

The Roadmap page shows one card per roadmap entry above the table, in the
same order. The table stays.

- A card shows the target date, who is responsible, the targets, and how many
  of the targeted requirements are implemented, as a bar and in words.
- Open work comes first. Implemented requirements are folded away.
- Only requirements that can carry a delivery state count. Building blocks
  and epics are listed without progress.
- A use-case slice counts only once its whole requirement is implemented,
  because delivery is not recorded per slice.
- A missing delivery record reads "No delivery record", not "not
  implemented". A wiki without any delivery records gets cards without
  progress.
- Deprecated entries appear only in the table.
- A target whose page is missing is shown by name and flagged.

Gernot Starke chose the cards. The counting and display rules are Claude's
proposals, still to be confirmed.

## Other options considered

- **Gantt chart:** entries have a target date, but no start date, duration
  or structured dependencies.
- **Period board:** cards grouped by period. Useful once entries have dates.
- **Dependency graph:** shows what must come first. Needs a new relation in
  the metamodel, such as `depends-on`.
- **Milestone timeline:** suits presentations. Needs dates and gets crowded.
- **Matrix of goals or teams by release:** pays off only with many entries
  and well-filled fields.

## Open questions

- Who mainly reads the roadmap, and what should they be able to tell from it?
- Should the period board or the dependency graph follow, and in which order?
- Is this a new requirement, or an extension of FR-071 (Browse roadmap
  entries in delivery order)?
