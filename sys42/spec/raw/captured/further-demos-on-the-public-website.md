# Further demos on the public website

Author: Peter Gerstbach

Decisions of Peter Gerstbach, 2026-12-13, in a Claude Code session. Written down by Claude for Capture.

1. The website shows more than one demo. Beside the demo of the dashboard's own wiki (`/demo/`, unchanged) it shows other Systems42 wikis, and a visitor can choose between them.
2. The first two are both from `shop-example`: its `main` branch under `/demo-shop/`, and under `/demo-shop-mistral/` the branch `demo/mistral-large-4`, a test run with Mistral Large 4. The test run is labelled as such and stays unedited, open gaps included.
3. Which demos there are is listed in one file, `site/demos.txt`: path, repository, branch or tag, name, short description.
4. A demo shows only a public repository. It makes the whole wiki public. `shop-example` is to become public for this.
5. Every demo page offers the choice as a drop-down. A further demo carries its own name in the browser tab's title, so that two demos of one system can be told apart. The start page of a further demo says what the demo shows, for example that the wiki was made with Mistral Large 4.
6. A change in another wiki does not publish the site by itself. It appears with the next build: a change on `main` of the dashboard repository, a release, or a start by hand.

## Changes to existing requirements

- **FR-056:** the scope excludes "publishing any other wiki as a static site". This no longer holds for the wikis listed as demos.
- **FR-058:** "Which wiki" and "out: publishing any other wiki" no longer hold. The demo of the dashboard's own wiki stays.
- **FR-062:** "A change on `main` publishes the site" means the dashboard repository, not the wikis of further demos. The build now also fails when a demo page links into another demo.

## Open

- Gernot Starke decided on 2026-11-21 that the site shows only the dashboard's own wiki (FR-056, FR-058). His agreement to this change is not recorded yet.
- The code is on the branch `site/shop-demos` and not yet merged.
