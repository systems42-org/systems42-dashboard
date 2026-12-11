---
id: SRC-064
type: source
title: Dropping the Go and macOS apps
status: ingested
created: 2026-12-10
updated: 2026-12-11
tags: [source]
source-type: interview
origin: "Gernot Starke, chat message of 2026-12-10"
captured: 2026-12-10
sha256: n/a (no file, the decision was given in chat)
ingested-pages: ["[[BB-001-python-dashboard]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]", "[[CON-007-the-python-dashboard-is-the-reference-for-the-other-implementations]]", "[[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]]", "[[DR-009-pages-are-rendered-on-the-server-from-html-templates]]", "[[DT-001-dashboard]]", "[[DT-013-reference-implementation]]", "[[FR-029-the-dashboard-as-a-product]]", "[[FR-054-a-start-without-a-container-engine]]", "[[FR-063-manage-development-with-make]]", "[[FR-069-area-colours-show-where-a-section-belongs]]", "[[FR-070-browse-project-resources-and-teams]]", "[[FR-071-browse-roadmap-entries-in-delivery-order]]", "[[FR-072-show-and-sort-releases-from-the-roadmap]]", "[[FR-073-group-the-story-map-by-roadmap-release]]", "[[FR-074-see-the-backlog-ranked-by-roadmap-release]]", "[[FR-075-the-dashboard-follows-the-project-language]]", "[[QR-004-the-wikis-content-stays-on-the-machine]]", "[[QR-007-the-interface-can-be-translated]]", "[[SOL-002-three-ways-to-run-the-dashboard]]", "[[SOL-003-read-only-projections-over-markdown-files]]", "[[SOL-004-the-metamodel-drives-the-dashboard]]", "[[SOL-005-local-and-offline-execution]]", "[[STK-010-operators]]"]
---

# Dropping the Go and macOS apps

Gernot Starke removed the macOS app and the Go app completely: "Currently, we stick to the python app as only version." Their code and their requirements go. Every mention of them is removed.

## Closing round
1. FR-070 to FR-073 lost the Go building block, FR-075 its criterion that the Python and the Go dashboard show the same titles. Did their meaning stay the same? → Yes. They keep `delivery: implemented`.
2. Retitle [[CON-007-the-python-dashboard-is-the-reference-for-the-other-implementations]], which names "other implementations" that no longer exist? → Yes: "The Python dashboard is the reference implementation". The file name stays.
3. A note in [[DR-007-the-dashboard-gets-a-uv-start-and-a-second-implementation-in-go]] or a decision record of its own? → The note is enough, as for the Swift app on 2026-12-01.
4. Older source records list the deleted pages in `ingested-pages:`. Remove those entries? → No. They record what each capture wrote at the time.
5. Close GitHub issue #80, the plan of the Go app? → Yes, as not planned.
6. The repository `systems42-org/homebrew-tap`, the `.dmg` and Go files on past releases, and the unused `APPLE_*` signing secrets? → Archive the tap, delete the release files and the secrets.

## Decisions in the opening round
- The start with uv stays. Docker and uv are the two ways to run the Python dashboard.
- [[CON-007-the-python-dashboard-is-the-reference-for-the-other-implementations]] stays. The requirement and building-block pages of the Go app, the macOS app, the Homebrew install and the Mac-native app, and the term Parity, are deleted: FR-055, FR-064, FR-065, BB-003, BB-004, BB-007 and DT-014. Their IDs are not reused.
