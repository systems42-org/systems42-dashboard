---
version: "11"
---

# Metamodel version

The version of this metamodel: a whole number that counts revisions, as a
database counts its schema versions. Versions up to 0.8 had a decimal point.
The next one is 9. A dashboard release lists the versions it supports
and warns when the wiki's version is not among them.

**When the version goes up.** One step whenever a dashboard or a synced
project has to react: a type, field, relation, framework section or projection
is added, removed or renamed, or the meaning of a projection changes. Wording, examples and documentation do not
change the version. Each step gets an entry in `CHANGELOG.md` that names what
changed, and a frozen migration step that `update` runs in order. A step that
has no project files to rebuild, such as an added type, is empty.

**History.**
- 11 (2026-12-28): one link connects a functional requirement and a building
  block. `building-blocks:` on the requirement is now `implemented-by:`, and
  `drivers:` on a building block names only quality requirements and
  constraints. The relation `concerns` becomes `implemented-by`, and the
  projection `implements` shows its inverse. The projection `story-map` becomes
  `requirements-map`: one map of all functional requirements, whatever their
  stereotype. **Breaking:** migrate with the step `10-to-11`, through
  `install.py update` or, for a project without an installed kit,
  `install.py migrate`.
- 10 (2026-12-23): the actors and the scope of a use case are fields a view can
  read. `scope-building-block:` is now `use-case-scope:`, `primary-actor:` also
  takes an external interface or a building block, and the optional
  `supporting-actors:` lists the other actors. Adds the `use-case-diagram`
  projection and the rule `use-case-actor-outside-scope`. **Breaking:** migrate
  with the step `9-to-10`, through `install.py update` or, for a project
  without an installed kit, `install.py migrate`.
- 9 (2026-12-19): the inbox and the archive replace `raw/`.
  Pending sources sit in `spec/inbox/`, captured originals in
  `spec/archive/captured/`, source records in `spec/archive/sources/` (the
  Source type's folder). `raw/assets/` is gone. Links to a source record name
  the file alone. **Breaking:** migrate with the step `0.8-to-9`, through
  `install.py update` or, for a project without an installed kit,
  `install.py migrate`.
- 0.8 (2026-12-11): the `sys42/` layout. Paths are relative to the
  vault: the metamodel and templates in `method/`, page folders in `spec/`,
  the config in `sys42.yaml`. **Breaking:** the source relation
  `ingested-pages` becomes `captured-pages`, the source status `ingested`
  becomes `captured`, and captured sources move to `raw/captured/`. Migrate
  with `migrate-layout.py`.
- 0.7 (2026-12-06): R4 (Resources & Teams) adds the `resource` type (`RES-NNN`,
  `wiki/resources/`) and the `members` relation. R5 (Roadmap) adds `roadmap-entry`
  (`RDM-NNN`, `wiki/roadmap/`), `roadmap-targets`, `responsible`, a `uses` edge to
  resources, and the optional `slice-format` on stereotypes. **Breaking:**
  remove the FR `release` field and derive release grouping from roadmap
  entries in both Story Map and backlog ranking. Migrate existing projects.
- 0.6 (2026-12-03): keys whose names misled, or that followed from other
  keys (meta#140). Framework `blocks:` become `sections:`; types lose
  `block`, `naming` and `projections`; frameworks lose `area`; sections lose
  `scope`; projections lose `stored` and `implemented`; relations lose
  `reciprocity`, `inverse_stored` and `inverse_field`; a rule's `source` is
  `derived-from`; `label_de` and `title_de` become `translations`; snake_case
  keys become kebab-case (`applies-to`, `old-prefixes`,
  `implementable-levels`, `delivery-states`, `universal-fields`,
  `field-kinds`, and on pages `short-title` and `context-role`); the vision's
  `tile_claim` goes. Shipped metamodel pages cite no `DR-NNN` or `FR-NNN`.
- 0.5 (2026-12-03): types and stereotypes (meta#77). Notations
  become functional-requirement stereotypes (`stereotype:` replaces
  `notation:` on FR pages); goal and domain term get stereotype pages; file
  names `<construct>.<name>.md`; templates in `_system/templates/<language>/`;
  `template:` leaves the type pages; `stereotypes:` on fields,
  `default-stereotype` and `stereotypes-open` on types.
- 0.4 (2026-12-02): the optional universal field `translations` and the field
  kind `map` (meta#143).
- 0.3 (2026-12-02): `stereotypes:` leaves the type pages (the `stereotype`
  field's values are the list), the deployment node loses `drivers:`, and the
  projection `governed-by` is renamed `concepts-applied` (meta#106).
- 0.2 (2026-12-02): sections renumbered (meta#114), `diagram` replaces
  `activity-model`, `shows` replaces `actors` (meta#102), `old_prefixes` on type
  pages, `links` and `docs` on framework pages, Q42 `dimensions` replace the
  ISO 25010 `attribute` on quality requirements (meta#35).
- 0.1: the first explicit metamodel.
