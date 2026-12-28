# Story: Export a wiki to the root of a site

Written by Claude on 2026-12-28 at Gernot Starke's request, for Capture. Based on https://github.com/systems42-org/systems42-dashboard/issues/334 and FR-088, which needs a story to carry a delivery status.

Parent: FR-088. Priority: Should.

As a person who sets up a project wiki I want to export my wiki as static files for the root of an address, so that I can publish it with any static host.

## Acceptance criteria

1. Given a wiki, when the person exports it as a site of its own, then its start page is `index.html` in the output folder, without the dashboard's website and the demos.
2. Given the export, when someone looks through it, then nothing points to `/demo/`, no page has a demo bar, and every footer says "Static · read-only".
3. Given the export is served at the root of an address, when a reader uses search, issue filters, a clickable diagram or the brand's intro, then it works as in the demo.
4. Given a missing required page, a broken link, a call to a running dashboard or a broken issue filter, when the export runs, then it fails and names the fault.
5. Given the person asked to stop on a version mismatch, when the release does not fit the wiki, then the export fails.
6. Given the person did not ask for a site of its own, when the build runs, then it produces the dashboard's website and demos as before.

Out of scope: hosting, address, redirects, search engines and additions to the pages, as in FR-088.
