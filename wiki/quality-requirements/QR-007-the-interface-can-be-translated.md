---
id: QR-007
type: quality-requirement
title: The interface can be translated
status: draft
created: 2026-12-08
updated: 2026-12-08
sources: ["[[SRC-063-the-dashboard-follows-the-project-language]]"]
related: ["[[FR-075-the-dashboard-follows-the-project-language]]", "[[CON-007-the-python-dashboard-is-the-reference-for-the-other-implementations]]", "[[DR-001-english-brief-plain-writing]]"]
tags: [quality-requirement]
dimensions: [flexible]
priority: could
testable: true
---

# The interface can be translated

**Q42 dimensions.** Flexible. The dashboard's own interface text (menus, buttons, headings, help) can be shown in the project language. English is the default and the fallback.

**Scenario (Q42 quality scenario).** > follows [[Q42]]

- **Source.** A translator.
- **Stimulus.** They add a language to the dashboard's interface.
- **Environment.** The dashboard as shipped in English, in both implementations.
- **Response.** Once a project selects the added language, the dashboard shows its interface text in that language, and in English wherever the translation has no text.
- **Measure.** Adding the language takes one translated file. No Python, Go or JavaScript code changes, and both implementations show the same text.

**Applies to.** The whole dashboard interface. [[FR-075-the-dashboard-follows-the-project-language]] picks the language.
**Tensions.** Both implementations must show the same translated text ([[CON-007-the-python-dashboard-is-the-reference-for-the-other-implementations]]). [[DR-001-english-brief-plain-writing]] stays: it sets the language this wiki and the code are written in, not the language the dashboard shows another project; English remains the default.

> [!note] Target
> Could: implemented once a project needs a translated interface. Until then, new interface text is not tied deeper into the code ([[SRC-063-the-dashboard-follows-the-project-language]]).
