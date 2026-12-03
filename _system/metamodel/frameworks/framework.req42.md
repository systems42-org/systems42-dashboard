---
type: metamodel
construct: framework
name: req42
aliases: [fw-req42]
area: requirements
links:
  site: https://req42.de/en
  overview: https://req42.de/en/req42-at-a-glance
  docs: https://docs.req42.de/category_a/   # tips per section, anchors #1 to #12
  template: https://github.com/Hruschka/req42-framework
  download: https://req42.de/en/download
blocks:
  - {id: R1, number: "01", title: "Vision & Goals", title_de: "Visionen und Ziele", types: [goal], scope: in, docs: ["https://docs.req42.de/category_a/#1"]}
  - {id: R2, number: "04", title: "Functional Requirements", title_de: "Funktionale Anforderungen", types: [functional-requirement], scope: in, note: "called Product Backlog until the 2026 edition", docs: ["https://docs.req42.de/category_a/#4"]}
  - {id: R3, number: "05", title: "Supporting Models", title_de: "Modelle zur Unterstützung", types: [diagram], projections: [entity-diagram], scope: in, docs: ["https://docs.req42.de/category_a/#5"]}
  - {id: R4, number: "09", title: "Resources & Team(s)", title_de: "Ressourcen und Team(s)", types: [], scope: out, note: "includes req42 block 10, Team Structure", docs: ["https://docs.req42.de/category_a/#9", "https://docs.req42.de/category_a/#10"]}
  - {id: R5, number: "11", title: "Roadmap", title_de: "Roadmaps", types: [], scope: out, docs: ["https://docs.req42.de/category_a/#11"]}
---

# Framework: req42

The requirements cabinet (Hruschka & Meuten, CC BY-SA 4.0; umbrella anchor
[[req42]]). Its blocks 03, 06, 07, 08 and 12 are shared with arc42 and live in
[[framework.commons]]; the five here are req42-only. Blocks 09–11 are project management
and deliberately not captured. Block 10, Team Structure, is part of R4.
R2 and arc42's A2 hold the central section of each side.
