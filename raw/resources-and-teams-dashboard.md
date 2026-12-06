# Resources & Teams and Roadmap in the dashboard

## R4 (Resources & Teams)

A reader can open R4 (Resources & Teams) in the dashboard and browse the
resource pages through the ordinary section list. For example, after Team
Alpha is recorded in the wiki, a reader can find it in that list and open
its page.

## R5 (Roadmap) in the dashboard

A reader can open R5 (Roadmap) from the dashboard's requirements area and browse its roadmap entries. The list sorts entries by the start of their delivery period and displays each date at the recorded precision. For equal start dates, coarser periods come first, then entries sort by ID. Entries with open timing come last, ordered by ID. Readers can open an entry and follow its available links to the planned work, the responsible stakeholder or team, and the resources it uses.

## Release information for metamodel 0.7

The existing release column, release sorting and release badges use assignments from release entries in R5 (Roadmap). Release sorting follows the order of the roadmap list. A requirement with multiple assigned releases sorts by the earliest of them. Requirements with no assignment sort last.

The flat requirements list keeps one row per requirement. The release column and badges use the same labels. A whole requirement shows its release name, such as `June`. A slice assignment shows the release name and slice identifier, such as `June (main)`. If slices are assigned to different releases, all assignments are shown, for example `June (main), July (1a)`. A requirement with no assignment has an empty release cell and no release badge.

## Follow-up views

Release-grouped Story Map and Backlog Ranking are separate requirements. In a release-grouped view, a requirement with assigned slices appears under each release that contains one of its slices, with the corresponding slice identifiers shown there.

## Sources

- https://github.com/systems42-org/meta/issues/100
- https://github.com/systems42-org/meta/issues/100#issuecomment-7343809925
- https://github.com/systems42-org/meta/blob/main/wiki/functional-requirements/FR-048-record-roadmap-entries.md
- https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-046-roadmap-owns-release-assignments.md
