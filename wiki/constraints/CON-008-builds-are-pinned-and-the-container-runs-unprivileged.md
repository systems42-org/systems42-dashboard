---
id: CON-008
type: constraint
title: Builds are pinned and the container runs unprivileged
status: draft
created: 2026-12-02
updated: 2026-12-02
sources: ["[[SRC-055-recovery-report-systems42-dashboard]]", "[[SRC-056-closing-round-on-recovery-report]]"]
related: ["[[ISS-010-are-build-hardening-rules-required]]", "[[QR-004-the-wikis-content-stays-on-the-machine]]", "[[CON-003-docker-is-the-supported-way-to-run-it]]"]
tags: [constraint]
category: technical
---

# Builds are pinned and the container runs unprivileged

**Constraint.** Every dashboard build uses fixed inputs, and the container never runs as root:
- Python libraries, direct and indirect, are pinned to exact versions (`requirements.txt`, `uv.lock`).
- The container base image is pinned by its digest (`FROM …@sha256:…`).
- A file downloaded during the build, such as the PlantUML jar, is checked against its SHA-256.
- The container runs as an unprivileged user (`USER 10001`, or the caller's user through `--user`).

Debian packages installed in the image (the Java runtime and fonts) come from the release of the pinned base image and are not pinned to versions, so they receive that release's security updates.

**Rationale / origin.** The recovery report found these practices in the code ([[SRC-055-recovery-report-systems42-dashboard|SRC-055]]), and the human made them required on 2026-12-02 ([[ISS-010-are-build-hardening-rules-required|ISS-010]]): they protect the supply chain at almost no cost, and as a constraint a later change cannot drop them by accident.

**Impact.** A new dependency, base image or download enters the build only pinned. A container run that needs root is ruled out. No test checks these rules yet. A test of the `Dockerfile` and `requirements.txt` follows with the next build change.
