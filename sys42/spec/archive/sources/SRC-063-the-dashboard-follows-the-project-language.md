---
id: SRC-063
type: source
title: The dashboard follows the project language
status: captured
created: 2026-12-08
updated: 2026-12-08
tags: [source]
source-type: document
origin: archive/captured/the-dashboard-follows-the-project-language.md
captured: 2026-12-08
sha256: 51b16ca26653e33241362dbc472f464b16363c056250224267532bb0423880e5
captured-pages: ["[[FR-075-the-dashboard-follows-the-project-language]]", "[[QR-007-the-interface-can-be-translated]]", "[[FR-029-the-dashboard-as-a-product]]", "[[FR-068-read-the-metamodel-as-a-reference]]"]
---

# The dashboard follows the project language

Decisions of Peter Gerstbach, 2026-12-08: the dashboard is English by default and follows `language:`, as one feature now (issue #273 first) and one quality target for a translatable interface.

## Closing round

1. Meta DR-045 says the dashboard shows the title in the project language, else English; grilling decision 1 had put the translation beside the English title. Adjust DR-045 or the requirement? → Follow DR-045; FR-075 shows the title in the project language, else English. Replaces grilling decision 1.
2. Widen issue #273 or open another one for the rest of FR-075? → Neither. Implement works from FR-075, and its PR closes #273.
3. Which goal does FR-075 serve? → GOAL-008 only.
4. With titles replaced, where do translated titles appear? → Everywhere a type or section title appears, navigation and home tiles included. Replaces grilling decision 2.

## Decisions while grilling

- Replace or add: does a translated title replace the English one or stand beside it? → Beside it (replaced by closing round 1). English titles are the terms used in IDs, folders, `type:` and instructions. Meta DR-045's "shows the title in the project language" is read as "shows it as well".
- Framework section titles: where are their translations shown? → Only on the reference views (metamodel page, its graph, help), as for types. Navigation and home tiles stay English; they belong to the interface (QR-007). (Replaced by closing round 4.)
- Place and weight of the feature? → Feature under FR-029, Should, role STK-010, FR-068 related.
- The quality requirement? → QR-007, flexible, could, testable; measure: one translated file per language, no code change, same text in both implementations, English fallback.
- Does DR-001 change? → No. FR-075 and QR-007 link it and QR-007 states why there is no conflict.
