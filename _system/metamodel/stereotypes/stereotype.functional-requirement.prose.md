---
type: metamodel
construct: stereotype
name: prose
aliases: [Prose]
title: Prose with acceptance criteria
summary: "Rules with exceptions or context that do not fit one EARS sentence, written as prose followed by acceptance criteria."
extends: functional-requirement
levels: [feature, requirement]
implementable_levels: [requirement]
delivery_states: [implemented, outdated, removed]
fields: []
anchors:
  - {name: acceptance-criteria, levels: [requirement]}
---

# Stereotype: Prose with acceptance criteria

Rules with exceptions or context that do not fit one EARS sentence, written as prose followed by acceptance criteria.

## Writing a page

Acceptance criteria are a checklist or Given/When/Then scenarios with concrete example data (FR-026). Prefer EARS where a rule fits one sentence.

History is optional and always last.
