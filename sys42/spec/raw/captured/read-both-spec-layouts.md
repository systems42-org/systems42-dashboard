# Read both spec layouts: raw/ and inbox/ with archive/ (metamodel 0.8 and 0.9)

GitHub issue https://github.com/systems42-org/systems42-dashboard/issues/305
by Gernot Starke, 2026-12-19, copied on 2026-12-19.

Systems42 moves its spec layout with metamodel 0.9 ([DR-054](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/decisions/DR-054-the-inbox-holds-pending-sources-the-archive-holds-captured-o.md), systems42-org/systems42#213):

| 0.8 | 0.9 |
|---|---|
| `sys42/spec/raw/` | `sys42/spec/inbox/` |
| `sys42/spec/raw/captured/` | `sys42/spec/archive/captured/` |
| `sys42/spec/raw/sources/` | `sys42/spec/archive/sources/` |

Dashboard 0.27.2 does not start on a migrated wiki. A release that reads both layouts is the first step of [RDM-003](https://github.com/systems42-org/systems42/blob/main/sys42/spec/wiki/roadmap/RDM-003-inbox-and-archive-layout.md) and blocks the method change.

**Needed**

- Accept metamodel 0.8 and 0.9 (`SUPPORTED_VERSIONS`).
- Read source records from `archive/sources/`, else from `raw/sources/` (`SOURCES_DIR` in `dashboard/wiki.py`).
- The startup check accepts `inbox/` or `raw/` (`REQUIRED` in `dashboard/preflight.py`).
- Resolve links to source records by file name, with or without a `raw/` or `archive/` path.
- The help page treats folders under `archive/` like those under `raw/` (`dashboard/web/help.py`).

**Done when** the same release starts and shows all source records on a wiki in the 0.8 layout and on one in the 0.9 layout.
