---
id: SRC-070
type: source
title: See the use case diagram
status: captured
created: 2026-12-23
updated: 2026-12-23
tags: [source]
source-type: document
origin: archive/captured/see-the-use-case-diagram.md
captured: 2026-12-23
sha256: 725bfd310ebeaf0a80c33666dd475431525f325880a7211aac4a789cc444dada
captured-pages: ["[[FR-081-see-the-requirements-as-a-whole]]", "[[FR-082-see-the-use-case-diagram]]", "[[FR-017-browse-by-area-and-section]]", "[[FR-036-goal-coverage-matrix]]", "[[FR-047-see-the-requirements-as-a-story-map]]", "[[FR-074-see-the-backlog-ranked-by-roadmap-release]]", "[[BB-001-python-dashboard]]"]
---

# See the use case diagram

GitHub issue [systems42-dashboard#228](https://github.com/systems42-org/systems42-dashboard/issues/228) with a proposal for the dashboard: where the use case diagram appears and how it looks.

## Closing round
- Q1: Does the "Agreed only" filter apply to the diagram in [[FR-082-see-the-use-case-diagram]]? → Yes, on the functional requirements page. The diagram on the context page ignores the filter.
- Q2: In which order do the folded building blocks follow? → By ID.
- Q3: What is the success metric of [[FR-081-see-the-requirements-as-a-whole]]? → A reader can answer from the views alone which goals a requirement serves, which requirements refine it, who uses the system for what, and what is planned first.
- Q4: Does [[FR-081-see-the-requirements-as-a-whole]] join the `drivers:` of [[BB-001-python-dashboard]]? → Yes.

## Decisions in the opening round
- What the diagram contains is defined by Systems42 in its [FR-069](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/functional-requirements/FR-069-see-who-uses-a-system-and-for-what-in-a-use-case-diagram.md) and [FR-068](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/functional-requirements/FR-068-name-the-actors-and-the-scope-of-a-use-case-in-fields.md). Both are newer than the source: a kite is left out only where a use case below it is shown in the same diagram, and a primary actor can also be an external system or a building block.
- An actor with both roles in one diagram is drawn once, on the left.
- On the functional requirements page, the diagram of the whole system is open and those of the building blocks are folded, each as one line with its name and its number of use cases. Without a diagram of the whole system, the first building block is open.
- A new epic, [[FR-081-see-the-requirements-as-a-whole]], holds the diagram. [[FR-036-goal-coverage-matrix]], [[FR-047-see-the-requirements-as-a-story-map]] and [[FR-074-see-the-backlog-ranked-by-roadmap-release]] move there from [[FR-017-browse-by-area-and-section]], which is about navigation.
