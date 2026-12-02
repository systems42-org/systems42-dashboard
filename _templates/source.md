---
id: SRC-NNN
type: source
title: <Source title>
status: ingested
created: {{date}}
updated: {{date}}
tags: [source]
source-type: document   # interview | transcript | document | spec | email | ticket | diagram | observation
origin: <raw/<file> for documents, or author / system / URL>
captured: {{date}}
sha256: <body hash for drift detection (shasum -a 256); n/a if no file>
ingested-pages: []      # [[...]] wiki pages this source touched
---

# {{title}}

<!-- Slim provenance record: frontmatter + ONE summary line, in raw/sources/.
     No Summary/Key-takeaways/Provenance prose. The two lists below hold what the
     human answered and decided during the capture (capture.md, step 6), one line
     each. Leave a list out when it is empty. -->
<One-line summary of what this source is.>

## Closing round
1. <question> → <answer> (or: open, see [[ISS-NNN]])

## Decisions while grilling
- <decision by the human>
