# sys42/method

The Systems42 method: the machinery of the wiki, not its content. Every sync
replaces this folder as a whole; a project keeps its own rules, stereotypes and
templates in `sys42/custom/`.

- `AGENTS.md` — the schema the agent follows. The repository's root `AGENTS.md`
  points here from a marked block.

- `writing-style.md` — writing guidance for new and changed text.
- `LICENSE` — the licence of the method and its scripts, and what it means for a
  project's own content.
- The operating procedures the agent follows are not here: each loop is a skill in
  `.agents/skills/sys42-<loop>/` (bootstrap, capture, implement, inspect with its
  relations check, recover, report, resolve). `AGENTS.md` lists them.
- `metamodel/` — the explicit metamodel: `meta-metamodel.md` is the
  framework-agnostic language (type, relation, framework, projection, anchor,
  stereotype, rule); `types/`, `stereotypes/`, `relations/`, `frameworks/`,
  `projections/`, `rules/` are the req42 instances. `scripts/metamodel-lint.py`
  keeps templates, wiki folders and anchors in agreement with it.
- `templates/<language>/` — what ends up on a new page, one file per type and
  per stereotype that brings fields or a body. `scripts/new-page.py`
  assembles a page from them; agents always use it.
- `anchors/` — reusable methodological standards (SMART, PAM, user-story-format,
  INVEST, MoSCoW) cited across content types. Method, not domain knowledge; see its
  own README.
- `scripts/` — standalone maintenance scripts: `new-project.sh` (create a fresh
  wiki from this one, refresh its method files, or harvest method changes made
  there back here as a patch), `migrate-layout.py` (moves a project from before
  metamodel 0.8 into `sys42/`) and `concept-cluster-audit.py` (deterministic
  support for the relations check, `.agents/skills/sys42-inspect/relations.md`).
- `docs/` — the human guides; `brand/` — the Systems42 brand the dashboard
  falls back to when `sys42/custom/brand/` holds none.
- Project identity lives one level up, in `sys42/sys42.yaml`. The dashboard is
  not in this repository: `sys42/dashboard.sh` starts the published release
  that `dashboard_version:` there names, read-only over the wiki. Its code
  lives in systems42-org/systems42-dashboard.
