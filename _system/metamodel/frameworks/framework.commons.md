---
type: metamodel
construct: framework
name: commons
aliases: [fw-commons]
area: commons
blocks:
  - {id: C1, number: "03", title: "Scope & Context", title_de: "Scope und Kontext", types: [context, external-interface], scope: in, docs: ["https://docs.req42.de/category_a/#3", "https://docs.arc42.org/section-3/"]}
  - {id: C2, number: "06", title: "Quality Requirements", title_de: "Qualitätsanforderungen", types: [quality-requirement], scope: in, docs: ["https://docs.req42.de/category_a/#6", "https://docs.arc42.org/section-10/", "https://quality.arc42.org"]}
  - {id: C3, number: "07", title: "Constraints", title_de: "Randbedingungen", types: [constraint], scope: in, docs: ["https://docs.req42.de/category_a/#7", "https://docs.arc42.org/section-2/"]}
  - {id: C4, number: "02", title: "Stakeholders", title_de: "Stakeholder", types: [stakeholder], scope: in, docs: ["https://docs.req42.de/category_a/#2", "https://docs.arc42.org/section-1/"]}
  - {id: C5, number: "08", title: "Domain Terms", title_de: "Domänenterminologie", types: [domain-term], scope: in, docs: ["https://docs.req42.de/category_a/#8", "https://docs.arc42.org/section-12/"]}
  - {id: C6, title: "Decisions", title_de: "Entscheidungen", types: [decision-record], scope: in, note: "decision records of kind architecture, business or undefined; arc42 section 9 is their architecture slice", docs: ["https://docs.arc42.org/section-9/"]}
  - {id: C7, number: "12", title: "Risks & Assumptions", title_de: "Risiken und Annahmen", types: [issue], scope: in, note: "Issues, especially kind: risk, plus [!assumption] markers", docs: ["https://docs.req42.de/category_a/#12", "https://docs.arc42.org/section-11/"]}
---

# Framework: commons

The drawers req42 and arc42 **share** ("some drawers are managed jointly" —
Hruschka). `number` is the req42 block number; the arc42 counterpart sections are
1 (goals/constraints/quality), 2 (constraints), 3 (context), 10 (quality), 11
(risks), 12 (glossary).
