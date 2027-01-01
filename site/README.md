# Public website (`dashboard.systems42.org`)

Static showcase, documentation, downloads and interactive `/demo/` and `/demo-*/` exports for the Systems42 Dashboard, deployed directly from `site/_site/` via GitHub Actions (no `gh-pages` branch).

## How the site is built

The site has its own build, `site/build.py`. It is a Python script, and it uses no site generator. `make site` runs it in the dashboard's container image (`site/build.sh`), so it needs Docker or Podman and no local Python. The script does five things, in this order:

1. **Demos.** It loads the dashboard's own code (`dashboard/app.py`) on the demo wiki and asks it for every page, starting from a list of routes and following the links it finds. Each page is saved as a file under `/demo/`, with its links rewritten and everything removed that needs a running dashboard (joining, connected tabs, View dialog, Reload). The dashboard filters its issue list on the server, so the exported list holds every issue and `site/demo/issue-filters.js` filters it in the browser from the address. The same then happens for each further wiki in `site/demos.txt`, each in its own process and folder.
2. **Files.** It copies the site's stylesheet, the marks of the `systems42` brand, `dashboard.sh` and `CNAME`, and works out the SHA-256 checksum of `dashboard.sh`.
3. **Pages.** It renders the pages of the site from the Jinja templates in `site/templates/`: overview, downloads, docs and imprint. The release number comes from `dashboard/VERSION`, the changelog excerpt from `CHANGELOG.md`.
4. **Guides.** It renders three Markdown files from `docs/` as pages under `/docs/`: `INSTALL.md` and `prompts/brand-mark-and-intro.md`, plus `sys42/method/docs/GETTING-STARTED.md`.
5. **Checks.** It fails when a required page is missing, when a link inside the site leads nowhere, when a demo page still calls a running dashboard, when a demo script navigates outside its demo's folder, when a demo page links into another demo's pages, when a further demo's wiki brings a file that is not an image or text, or when the demo's issue list cannot filter in the browser. With `SITE_FAIL_ON_VERSION_MISMATCH=1` it also fails on a version mismatch, before step 1 writes a page (see below).

The result is the folder `site/_site/`. The `site` workflow (`.github/workflows/site.yml`) runs the same `make site` and hands that folder to GitHub Pages as it is. GitHub does no build of its own.

The workflow publishes the site on every push to `main` and once more after every release, when the downloads of the new release exist. On a pull request it builds the site and runs the checks, without publishing.

To put a new guide on the site, add its Markdown file to `docs/`, add one `write_page(...)` call in `build_site()` and link it from `site/templates/docs.html`.

## Build and preview locally

Build into `site/_site/` (gitignored, runs in a container):

```sh
make site
```

Preview locally in a container (no local Python required; builds first if needed and opens your browser):

```sh
make site-show
make site-down
```

Set `SITE_PORT=8091` if port `8090` is already in use. Nothing in `sys42/` or `docs/` is modified.

## Switching the demo wiki (for example to `isaqb-atrium`)

By default `make site` exports this repository's own wiki under `/demo/`. To export another Systems42 wiki instead:

```sh
make site DEMO_WIKI=/path/to/isaqb-atrium
```

In GitHub Actions (`.github/workflows/site.yml`), set the repository variable `SITE_DEMO_WIKI_REPO` (or pass `demo_wiki_repo` on manual dispatch, for example `systems42-org/isaqb-atrium`) to switch the live demo on `dashboard.systems42.org`.

## Publishing a wiki of your own (`SITE_WIKI_ONLY=1`)

A project that publishes its own specification needs the wiki at the root of its site, and nothing of this website. Set `SITE_WIKI_ONLY=1`:

```sh
SITE_WIKI_ONLY=1 DEMO_WIKI=/path/to/wiki SITE_OUT=/path/to/output site/build.sh
```

- The wiki's start page is `index.html` in the output folder. A build empties that folder first.
- Overview, `/docs/`, `/downloads/`, `/imprint/`, `/assets/`, `CNAME` and the further demos are left out. `.nojekyll` stays.
- The pages have no demo bar, and their label says "Static · read-only".
- The wiki may bring its own `intro.html` and other files that a further demo may not: it is the site's own content.
- The checks for broken links, for calls to a running dashboard and for the issue filters run as for the website.

Serve the folder at the root of an address, not in a subfolder. The switch works together with `SITE_FAIL_ON_VERSION_MISMATCH=1`. `site/build.py` takes it as `--wiki-only`. It is off by default.

## Failing on a version mismatch

The dashboard only notes in its footer when it does not support the demo wiki's metamodel version, or when it is not the release the wiki names in `dashboard_version:`. It still shows every page. So the build goes through, and every page under `/demo/` carries that notice.

To stop the build instead, set `SITE_FAIL_ON_VERSION_MISMATCH=1`:

```sh
make site DEMO_WIKI=/path/to/isaqb-atrium SITE_FAIL_ON_VERSION_MISMATCH=1
```

The build then stops before it writes a page and names both versions. `site/build.py` takes the same switch as `--fail-on-version-mismatch`. It is off by default.

## Further demos (`site/demos.txt`)

Beside `/demo/`, the site shows each wiki listed in `site/demos.txt`, one per line:

```
path | repository | branch or tag | label | note
```

The path starts with `demo-` and becomes the address, for example `dashboard.systems42.org/demo-shop/`. The label names the demo in the drop-down above every demo page, in the browser tab's title and, with the note, on the overview. The note also stands above the demo's start page. The drop-down leads to the same page of the other demo, or to its start page when that demo has no such page. To add or remove a demo, edit that file.

When a demo gets a new path, keep the former one in the same file, so that links to it still work:

```
old path -> path
```

The build then puts a small page under the former address for every page of the demo. It leads to the same page at the new address and keeps the query and the anchor. A former path that a demo uses again, or that leads to no demo in the list, fails the build.

- The repository must be public, and its owner must agree: the demo makes the whole wiki public. The clone uses no stored credentials, so a private repository fails to clone over HTTPS.
- Under `sys42/custom/` and in its brand folder, the wiki brings only images (PNG, JPEG, GIF, WebP, ICO), SVG without script, event handlers or outside links, and Markdown, text or YAML files. So it has no `intro.html` of its own. GitHub Pages sends no header that would keep another file inert, so the build fails.
- `site/build.sh` clones each branch afresh, so `make site` needs network access. A repository or branch that cannot be cloned fails the build, and the published site stays as it is. `SITE_DEMOS=/dev/null make site` builds without the further demos.
- A change in such a wiki does not start a build. It appears with the next build of the site: a push to `main`, a release, or a manual start:

```sh
gh workflow run site.yml --repo systems42-org/systems42-dashboard
```

## GitHub Pages & DNS setup

1. In GitHub repository **Settings → Pages**, set **Source** to **GitHub Actions**.
2. Set **Custom domain** to `dashboard.systems42.org` and enable **Enforce HTTPS** once the certificate is issued.
3. At Namecheap (**Advanced DNS** for `systems42.org`), add a `CNAME Record` with Host `dashboard` pointing to `systems42-org.github.io.`.
4. Merging to `main` (or triggering the `site` workflow manually) builds `site/_site/` and deploys it to GitHub Pages.
