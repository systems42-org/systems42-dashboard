# Static site build: export a project's own wiki to the root, without /demo/ and the demo bar

Source: GitHub issue https://github.com/systems42-org/systems42-dashboard/issues/334, by gernotstarke, 2026-12-26. Title and body copied unchanged on 2026-12-27. The issue had no comments.

---

`site/build.sh` can only export a wiki to `/demo/`, as part of the dashboard.systems42.org website. A project that publishes its own wiki needs it at the root of the site, without the product pages and without the word "demo".

## Who needs it

iSAQB atrium publishes its specification with this build. Its address is https://isaqb-atrium.netlify.app/demo/, although it is the real specification and not a demo. The atrium workflow copies `demo/` out of the build, redirects `/` to it and patches the links in the demo bar: [assemble-demo-site.sh](https://github.com/isaqb-org/atrium/blob/main/.github/scripts/assemble-demo-site.sh).

## Proposal

A switch, off by default: `SITE_WIKI_ONLY=1` for `site/build.sh`, `--wiki-only` for `site/build.py` (the names are suggestions). With it:

- The wiki in `DEMO_WIKI` is exported to the root of `SITE_OUT`: `index.html`, `search.json`, `static/`, `issues/index.html` and so on.
- The product website is left out: overview, `/docs/`, `/downloads/`, `/imprint/`, `assets/` and `CNAME`. `.nojekyll` can stay.
- The further demos in `site/demos.txt` are neither cloned nor exported.
- The pages have no demo bar, and the label "Static demo · read-only" becomes "Static · read-only".

Without the switch, the output stays as it is.

## Instructions

An empty prefix instead of `/demo` is the obvious way, but the code does not support it yet. Line numbers are those of commit d7715ea.

1. **[`demo_url`](https://github.com/systems42-org/systems42-dashboard/blob/d7715ea309564e2c03f376d584e24335ec9dd4db/site/build.py#L258)**: with an empty prefix, `raw.startswith(prefix + "/")` is true for every path, so it returns every path unchanged. Skip that early return for an empty prefix. The rest then adds the trailing slash as it does today.
2. **[`transform_demo_html`](https://github.com/systems42-org/systems42-dashboard/blob/d7715ea309564e2c03f376d584e24335ec9dd4db/site/build.py#L277)**: skip step 10 (demo bar and its CSS), and use the neutral label in step 4.
3. **[`export_demo`](https://github.com/systems42-org/systems42-dashboard/blob/d7715ea309564e2c03f376d584e24335ec9dd4db/site/build.py#L422)**: `prefix != DEMO_PREFIX` currently means "a further demo". It turns on `check_inert`, the demo's label as the name, and the changed tab title. None of these should apply to a wiki at the root, so this needs a condition of its own.
4. **[`build_site`](https://github.com/systems42-org/systems42-dashboard/blob/d7715ea309564e2c03f376d584e24335ec9dd4db/site/build.py#L757)**: with the switch, export the one wiki, skip steps 2, 3 and 5 and the `CNAME`, then run the checks.
5. **[`verify_output`](https://github.com/systems42-org/systems42-dashboard/blob/d7715ea309564e2c03f376d584e24335ec9dd4db/site/build.py#L671)**: three things break or stop checking with an empty prefix.
   - The list of required files names the product pages. With the switch, it should be `index.html`, `search/index.html` and `search.json`.
   - `f"{f}/{rel}"` becomes `/index.html`, and `out_dir / "/index.html"` is the root of the file system.
   - `own` is the first folder of a page's path, so no page counts as part of the wiki, and the check for live-server scripts is skipped without a word.
6. **`site/build.sh`**: pass the switch on, also into the container, and skip the loop that clones the further demos.
7. **`site/README.md`**: describe the switch next to "Switching the demo wiki".
8. **Requirement**: [FR-058](https://github.com/systems42-org/systems42-dashboard/blob/main/sys42/spec/wiki/functional-requirements/FR-058-a-demo-to-try-without-installing.md) covers only the demo on the product website. Publishing a project's own wiki needs a requirement of its own.

I derived this from reading the code. Nothing of it has been built or tested yet.

## Done when

- [ ] `SITE_WIKI_ONLY=1 DEMO_WIKI=<wiki> SITE_OUT=<folder> site/build.sh` puts the wiki's start page at `<folder>/index.html`
- [ ] No link, script, search result or diagram in the output points to `/demo/`, and no page shows the demo bar or the word "demo" from the exporter
- [ ] Search (popup and results page), issue filters, clickable diagrams and the brand intro work when the folder is served from the root
- [ ] The checks for broken links, live-server scripts and issue filters run on this output, and a test shows that each still fails when it should
- [ ] The switch works together with `SITE_FAIL_ON_VERSION_MISMATCH=1`
- [ ] The build without the switch gives the same output as before
- [ ] The switch is part of a dashboard release, because atrium builds with a released version

## Afterwards in atrium

Set the switch in the workflow, raise `dashboard_version`, simplify `assemble-demo-site.sh`, and redirect `/demo/*` to `/:splat` so that existing links keep working.
