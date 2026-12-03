---
type: metamodel
construct: framework
name: arc42
aliases: [fw-arc42]
area: architecture
links:
  site: https://arc42.org
  docs: https://docs.arc42.org
  examples: https://arc42.org/examples
  template: https://github.com/arc42/arc42-template
  faq: https://faq.arc42.org
blocks:
  - {id: A1, title: "Solution Strategy", title_de: "Lösungsstrategie", types: [solution-strategy], scope: in, docs: ["https://docs.arc42.org/section-4/"]}
  - {id: A2, title: "Building Block View", title_de: "Bausteinsicht", types: [building-block], scope: in, docs: ["https://docs.arc42.org/section-5/"]}
  - {id: A3, title: "Deployment View", title_de: "Verteilungssicht", types: [deployment-node], projections: [deployment-diagram], scope: in, docs: ["https://docs.arc42.org/section-7/"]}
  - {id: A4, title: "Runtime View", title_de: "Laufzeitsicht", types: [runtime-scenario], scope: in, docs: ["https://docs.arc42.org/section-6/"]}
  - {id: A5, title: "Crosscutting Concepts", title_de: "Querschnittliche Konzepte", types: [crosscutting-concept], scope: in, docs: ["https://docs.arc42.org/section-8/"]}
---

# Framework: arc42

The architecture cabinet: A1 [[type.solution-strategy]], A2 [[type.building-block]],
A3 [[type.deployment-node]], A4 [[type.runtime-scenario]], A5
[[type.crosscutting-concept]]. Section 9 (decisions) lives in commons C6.
