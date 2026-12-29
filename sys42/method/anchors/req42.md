---
type: anchor
title: req42
aliases: [req42, req42-framework]
tags: [anchor, framework, requirements]
applies-to: [whole-vault taxonomy, requirements coverage]
---

# req42

The pragmatic, agile, *just-in-time* framework for requirements documentation and
communication, by **Dr. Peter Hruschka & Markus Meuten** (CC BY-SA 4.0). It is the
**umbrella methodical reference for this vault**: our content types are essentially
req42's sections, and the smaller anchors ([[SMART]], [[PAM]], [[INVEST]],
[[MoSCoW]], [[user-story-format]]) are standards req42 uses *inside* those sections.
The original and its full text: <https://github.com/Hruschka/req42-framework>.

Guiding stance (Hruschka): a **"Schrank" (cabinet) of ordered knowledge, not a
document** — drawers are always open; put what you learn in the right one. Key
principles: **"Ziele sind Anforderungen"** (goals are the requirements that shouldn't
keep changing within their period); functional requirements form a **hierarchy
(Epic → Feature → Story)**, *not* a flat backlog, shown as a map ([[story-mapping]]) — the *backlog* is a ranked projection over that hierarchy, not a drawer;
*"Never work without explicit goals or visions."*

## Sections

The sections, with their titles and content types, are on
[[framework.req42]] and, where shared with arc42, on [[framework.commons]].
Systems42 defines them. Where it differs from the original req42, Systems42 applies.

## Checklist (Capture and Inspect: coverage)
- [ ] Goals are explicit and framed ([[PAM]]/[[SMART]]) — no silent work without goals.
- [ ] Stakeholders, domain terms, constraints and quality requirements each have at least the obvious entries.
- [ ] Functional requirements (stories/features) trace to a goal and a stakeholder.
- [ ] Supporting models exist where a flow/structure is non-trivial; linked both ways.
- [ ] Risks & assumptions are captured as Issues / `[!assumption]`, not left implicit.

A systematically empty section (e.g. no quality requirements at all) → raise an `ISS-NNN`.

> Cite as `[[req42]]`. Adapted under CC BY-SA 4.0 from the req42 framework
> (Hruschka & Meuten); the explanatory framing above is distilled from **Dr. Peter
> Hruschka's req42 chapter** (© author; the original is not shipped with this
> starter; see `sys42/method/anchors/README.md` on the method layer). See the
> original above for the full text.
