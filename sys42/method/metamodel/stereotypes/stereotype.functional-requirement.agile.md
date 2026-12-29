---
type: metamodel
construct: stereotype
name: agile
aliases: [Agile]
title: Agile
summary: "Planning units for a team: epics and features name an outcome, stories are user stories with acceptance criteria. The default stereotype when nothing else is chosen."
extends: functional-requirement
levels: [epic, feature, story]
implementable-levels: [story]
delivery-states: [implemented, outdated, removed]
fields: []
anchors:
  - user-story-format
  - {name: INVEST, levels: [story]}
  - {name: acceptance-criteria, levels: [story]}
---

# Stereotype: Agile

Planning units for a team: epics and features name an outcome, stories are user stories with acceptance criteria. The default stereotype when nothing else is chosen.

## Writing a page

- Title: verb plus object on every level, e.g. "Prepare the season" (epic), "Map the stories" (feature), "Rank the backlog" (story).

Title grammar ([[story-mapping]]): epic, feature and story = verb + object ("Prepare the season", "Cancel Entity"). The title says what a person does or gets. The requirements map is a projection over these pages.
