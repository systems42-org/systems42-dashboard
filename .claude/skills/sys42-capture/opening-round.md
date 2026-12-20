# The opening round

The first of Capture's two questioning passes: before any page is written, you
question the human about the source until you share a precise understanding of
it. The [sys42-capture](SKILL.md) skill runs it as its gate.

Walk down each branch of the source's decision tree, resolving dependencies
between decisions one by one. Ask the questions **one at a time**, and wait for
the answer before the next. Give your recommended answer with every question.

If the wiki, the `sys42/spec/inbox/` sources or the repository can answer a question, look
it up instead of asking.

## What this round does not do

It writes no page and files no Issue. Capture does both once the round is
over: it writes the pages in step 5 and asks what is still open in the closing
round (step 6). Keep each answer for the source record, where step 6 records
the decisions the human took. A question the human cannot or does not want to
answer now goes into the closing round.

## Orient first

Capture has already read `AGENTS.md` and the index. Note the
`sys42/method/anchors/` standards in play (SMART, PAM, user-story-format, INVEST,
MoSCoW). The wiki is your source of truth.

## Questioning techniques

### Challenge against the domain terminology
When the human uses a term that conflicts with `sys42/spec/wiki/domain-terms/`, call it
out immediately. "Your glossary defines *cancellation* as X, but you seem to
mean Y — which is it?" If a needed term has no definition yet, propose one.
Propose extending an existing term with a stereotype and attributes when the
domain needs that structure.

### Sharpen fuzzy language
When the human is vague or overloaded, propose a precise canonical term. "You
say *account* — do you mean the [[STK-...]] Customer or the User? Those are
different." Drive toward the ubiquitous language.

### Probe with concrete scenarios
Stress-test relationships and flows with specific, edge-case scenarios that
force precision about boundaries — exactly the cases a use case's alternate
flows or a data model's invariants must cover.

### Apply the anchors as a precision lens
- Goals: push for [[PAM]] (purpose/advantage/metric) or full [[SMART]]. "What's
  the metric that tells us this worked?"
- Stories: test against [[user-story-format]] and [[INVEST]] — real role?
  genuine benefit? testable? small enough?
- Quality requirements: demand a quantified measure — no measure means
  untestable.
- Priorities: challenge every `Must` against [[MoSCoW]]. "Does the release
  truly fail without this, or is it a Should?"

### Cross-reference against the wiki
When the human states how something works, check whether existing pages or
`sys42/spec/inbox/` sources agree. On a contradiction, put both sides to the human as a
question and do not pick a winner. "UC-007 says partial cancellation is
allowed, but you just said all-or-nothing — which is right?"

### Decision records
When an answer looks like a decision record, check it against the three tests
of the **Decisions** convention in `AGENTS.md` before you propose one. When
unsure, ask.
