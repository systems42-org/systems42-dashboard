---
name: sys42-bootstrap
description: >
  Run the Bootstrap loop on a new, empty Systems42 wiki in the first 30 minutes
  of a workshop: name the system, confirm the project language, seed the vision
  as GOAL-001, and capture the first domain terms and stakeholder. Use when the
  user runs `/sys42-bootstrap`, when `sys42/sys42.yaml` is still blank and the
  wiki is otherwise empty, or when the user asks to bootstrap or set up the
  first pages of a new wiki. Not for creating the project folder
  (sys42-new-project) or for capturing a source (sys42-capture).
---

# Bootstrap

Turn a naked vault into a working one in the first 30 minutes of a workshop.
Run this once, at the very start, before there is any real source to capture.

## No opening round

Capture's opening round (the `sys42-capture` skill) applies to **capturing
sources** — it questions new material against a wiki that already has some
shared vocabulary to push against. A cold-start vault has none yet. Gating the
very first page behind an opening round would stall the workshop before it
began, so bootstrap **skips the gate**. The opening round applies as normal
from the first real capture onward.

## How to run it

- **Ask, then wait.** Put the questions of steps 1–5 to the user (in a
  workshop, the group) and write nothing until they are answered. Guess
  nothing. An unanswered question stays open.
- **Read no sources.** Leave the inbox `sys42/spec/inbox/` alone. Capture reads it.
- **Write only what was said.** Anything you add yourself goes into a
  `> [!assumption]` block, or is left out. Leave optional fields empty.
- **Talk in the user's language**, also between tool calls.

## Steps

Use Python 3.12 or newer with PyYAML. In the commands below, use `py -3`
or `python` on Windows if that is how the installed Python is invoked.

1. **Name the system.** The vault ships named `Systems42` — this starter's own name.
   Ask the user for a working name for *their* system and a one-line tagline,
   then **replace** `system_name:` and fill in `tagline:` in `sys42/sys42.yaml`.
   The dashboard reads this file live — the group sees the re-brand on its next
   refresh, no restart needed. (The shipped mark is Systems42's own and stays;
   only the wordmark changes. When the group has its own mark, put it in a
   brand folder and name it in `brand:` in `sys42/sys42.yaml`.)
2. **Confirm the project language.** Ask which language the user will
   capture requirements in. `new` wrote `language: en` into
   `sys42/sys42.yaml` unless told otherwise; set it to that language's
   two-letter code (ISO 639-1) and record the choice as a Constraint
   (`CON-NNN`, organizational) that names the setting. Every page from here on
   is written in that language (the **Language** convention in `AGENTS.md`),
   from the templates in `sys42/method/templates/<language>/`, or the English ones
   where the product ships none.
3. **Capture the vision as `GOAL-001`.** Create it with
   `python3 sys42/method/scripts/new-page.py goal --stereotype vision --title "…"`, following the Geoffrey Moore frame: *for [target group]
   who [need], [system] is a [category] that [key benefit]*. This is the one
   goal page with no `parent:`; every objective captured later points at it.
4. **Capture the first domain terms.** Ask: "what's a word you've
   already disagreed about?" Write a `DT-NNN` page per term with
   `python3 sys42/method/scripts/new-page.py domain-term --title "…"`, even if `agreed: false` for now — a contested
   definition captured is worth more than a polished one deferred.
5. **Capture the first stakeholder.** At least one `STK-NNN`, created with
   `python3 sys42/method/scripts/new-page.py stakeholder --title "…"` — the person in the conversation, or whoever they most
   often argue on behalf of.
6. **Ask for the notation.** Ask how functional requirements should be
   written, for example agile stories or Cockburn use cases. Set the answer as
   `default_stereotypes` in `sys42/sys42.yaml`. It is a setting of the method,
   so create no Constraint for it.
7. **Update the bookkeeping.** Add every page created above to
   `sys42/spec/index.md` under its type heading, and commit them as
   `Bootstrap: <system name> (GOAL-001, …)`.
8. **Hand off to Capture.** Once the vault has a name, a vision, a handful
   of terms, and a stakeholder, bootstrap is done. Point the group at their
   first real source — a live interview or a dropped-in document — and proceed with
   a normal capture with the `sys42-capture` skill, opening round included.

## Quality bar
Bootstrap is complete when `sys42/sys42.yaml` names the group's own system
(not the shipped `Systems42`), `GOAL-001` exists
and reads as a vision (not yet as a SMART objective — that comes later),
at least one domain term and one stakeholder exist, no template placeholder
is left on a new page (neither a `{…}` text nor a placeholder link such as
`[[FR-...]]`: link a real page or drop the line; `metamodel-lint.py` reports
both), and `sys42/spec/index.md`
lists all of it. If any of those five are still missing, the
group is not ready to capture.
