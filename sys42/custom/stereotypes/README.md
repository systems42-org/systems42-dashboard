# Project-specific stereotypes

A project's own stereotypes live here, one page each (FR-023, DR-044).
`sys42/custom/` holds what a project customizes, outside the product files in
`sys42/method/`. Only a type whose page says `stereotypes-open: true` takes project
stereotypes; today that is the functional requirement.

A project stereotype has the same form as a shipped one. Start from a copy of
one in `sys42/method/metamodel/stereotypes/` and change it:

- the page here, `stereotype.<type>.<name>.md`, with `type: metamodel`,
  `construct: stereotype`, `name`, `extends`, `fields`, and for a functional
  requirement `levels`, `anchors`, `implementable-levels`; its body explains
  how to write such a page;
- its template in `sys42/custom/templates/<language>/template.<type>.<name>.md`,
  with the keys of its fields as frontmatter and the page body, cut into
  blocks by `<!-- levels: … -->` markers.

The name must not clash with a shipped stereotype.
`python3 sys42/method/scripts/metamodel-lint.py` checks both files, and
`python3 sys42/method/scripts/new-page.py` assembles pages from them.

To make a stereotype the default for new pages of its type, set
`default_stereotypes: {functional-requirement: <name>}` in `sys42/sys42.yaml`;
unset, the type's own default applies (`agile`).

A sync refreshes only this README and never overwrites, adds or deletes a
stereotype here; a harvest never carries these files back to Systems42.
