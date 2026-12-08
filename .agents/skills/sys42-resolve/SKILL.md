---
name: sys42-resolve
description: >
  Run the Resolve loop: decide an open Issue with the human and update the
  affected pages, warning before a change to a requirement with an active
  delivery record. Use when the user runs `/sys42-resolve`, names an ISS-NNN to
  resolve or decide, or asks to work through the open Issues.
argument-hint: "<ISS-NNN or Issue title>"
---

# Resolve

Resolve an open Issue with the human and update the affected requirements.

1. Read the Issue and every linked page, then summarize the unresolved choice
   and its consequences.
2. Ask the human for the decision. Do not choose a side or edit pages before
   the human answers.
3. Identify which requirement pages the answer changes. Before changing any FR
   with `delivery: implemented` or `partial`, follow the **Delivery drift**
   convention in `AGENTS.md`.
4. Update the affected page(s), set `updated:` to today and link the decision
   rationale where appropriate. Update the diagrams that show a changed page
   (`shows:`) in the same commit, as in step 5 of the `sys42-capture` skill, or ask the human
   when the change to a diagram is unclear.
5. Resolve the Issue (`resolved` or `wontfix`) only when the answer is applied.
   If the decision changes functional-requirement content, Inspect's
   `delivery.py` check marks any checked implementation `outdated`.
6. Commit as `Resolve: <issue title> (ISS-NNN)` and
   report the changed pages and remaining open questions.
