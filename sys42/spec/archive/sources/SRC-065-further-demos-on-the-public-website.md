---
id: SRC-065
type: source
title: Further demos on the public website
status: captured
created: 2026-12-13
updated: 2026-12-13
tags: [source]
source-type: document
origin: archive/captured/further-demos-on-the-public-website.md
captured: 2026-12-13
sha256: da863745ce3fc3ac11a4c7c7cf34100502cf933cbd473d0423d37b87127f2b38
captured-pages: ["[[FR-056-a-public-website-for-the-dashboard]]", "[[FR-058-a-demo-to-try-without-installing]]", "[[FR-062-the-website-is-built-and-published-from-the-repository]]", "[[FR-076-demos-of-other-wikis-on-the-website]]", "[[BB-006-public-website-builder]]"]
---

# Further demos on the public website

Decisions of Peter Gerstbach, 2026-12-13: the website shows further demos of other public wikis beside the demo of the dashboard's own wiki, first two of `shop-example`.

## Closing round
1. The built site lists the further demos on the overview and in the footer, which the source does not mention. Does FR-076 require it? → The overview lists every further demo with name, description and link. The footer is not specified.

## Decisions in the opening round
- Gernot Starke's agreement comes through the pull request. The pages assume it, and no Issue is filed.
- The new rules are a feature of their own, FR-076. FR-058 stays the demo of the dashboard's own wiki.
- A further demo needs a public repository whose owner agrees, as FR-058 already asks of another wiki.
- "The site is in English" applies to the site's own pages and the demo bar. A demo shows its wiki in that wiki's language.
- A repository or branch that cannot be cloned fails the build, and the published site stays as it is.
- FR-076 has priority Should.
