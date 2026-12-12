# The dashboard follows the project language

Author: Peter Gerstbach

Decisions of Peter Gerstbach, 2026-12-08, in a Claude Code session in the Systems42 meta repository.

1. The language question concerns the whole dashboard, not only the `/metamodel` page from issue #273.
2. The dashboard is English by default and follows the project language: `language:` in the wiki's `_system/wiki.yaml`, a two-letter ISO 639-1 code. When a wiki has no `language:`, the dashboard uses `en`.
3. This becomes two requirements:
   - **A functional requirement:** what the content brings follows the project language. Titles the metamodel translates (`translations:` on type pages and framework sections, metamodel 0.6) are shown in the project language. When the project language is English, or the metamodel has no translation for it, nothing extra is shown and no stray separator is left. This applies wherever the dashboard shows these titles: the metamodel page, its graph and the help. The page's `<html lang>` names the project language instead of a fixed `en`. Issue #273 is the first part of it.
   - **A quality requirement:** the dashboard's own interface text (menus, buttons, headings, help) can be translated. English stays the default and the fallback. A new language is a translated file; no code changes.
4. The functional requirement is to be implemented now. The quality requirement is a target. It is implemented once a project actually needs a translated interface. Until then, new interface text must not be tied deeper into the code.

## Facts found in the code (main, 2026-12-08)

- `internal/web/metamodel.go` and `web/help.py` fill `label_de` with the German translation, whatever the project language.
- `templates/metamodel.html` prints `{{ t.label_de }} · ` without a check; `static/metamodel-graph.js` adds `label_de` to the node label.
- `<html lang="en">` is fixed in `templates/base.html`, `web/brand.py` and `internal/web/server.go`.
- The interface text is English in code, in both the Python and the Go implementation. There is no translation layer. `tests/test_parity.py` checks that both produce the same pages.

## Not affected

The `translations:` on a wiki's own pages stay as they are. isaqb-atrium is English-only but shows each domain term's German title under it, and search finds pages by them.

## Open

- Whether the framework sections graphic shows the translated section titles the same way (from #273).
- DR-001 gives "one language everywhere, from the dashboard's interface to its code" as its reason. A translatable interface with English as default does not contradict it, but DR-001 may need a reference to meta's DR-045.
- Where the functional requirement sits in the hierarchy. Proposed: under FR-029 (the dashboard as a product).

## Sources

- https://github.com/systems42-org/systems42-dashboard/issues/273
- https://github.com/systems42-org/meta/blob/main/wiki/decisions/DR-045-the-product-is-multilingual-the-project-language-selects.md
- https://github.com/systems42-org/meta/blob/main/wiki/quality-requirements/QR-009-translatable.md
- https://github.com/systems42-org/meta/issues/65
