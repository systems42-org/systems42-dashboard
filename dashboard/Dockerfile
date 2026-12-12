# Three stages: `base` holds Python and the requirements, `test` adds what the
# test scripts call (make, node, Playwright with Chromium), and the last,
# unnamed stage is the image that ships. `docker build .` and compose build
# the last stage.
#
# The base image is named by digest, so every build starts from the same
# files. To move to a newer python:3.12-slim, take the digest from
#   docker buildx imagetools inspect python:3.12-slim
# (the index digest, which covers amd64 and arm64).
FROM python:3.12-slim@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# PlantUML renders the ```plantuml blocks of wiki pages on the server (#250,
# meta#102): a headless Java runtime and one pinned PlantUML release (the
# MIT-licensed build), checked against its SHA-256. It lays out diagrams with
# its built-in Smetana layout, so Graphviz is not needed. Java measures the
# diagram text with fontconfig, HarfBuzz and one font (DejaVu). Both the shipped image
# and the test stage get it.
RUN apt-get update \
    && apt-get install -y --no-install-recommends default-jre-headless fontconfig fonts-dejavu-core libharfbuzz0b \
    && rm -rf /var/lib/apt/lists/*
ADD --chmod=644 \
    --checksum=sha256:30a66b81a16127fd3ec560992f31964fe9ae3f1233c614ef4558a4558a21489e \
    https://github.com/plantuml/plantuml/releases/download/v1.2026.10/plantuml-mit-1.2026.10.jar \
    /opt/plantuml/plantuml.jar
# ADD creates the folder for root only; the dashboard runs as another user
RUN chmod 755 /opt/plantuml
ENV PLANTUML_JAR=/opt/plantuml/plantuml.jar

# `make test` (sys42/dashboard.sh test) runs the test scripts in this stage, with
# the repository mounted. It holds no dashboard code and does not set
# REPO_DIR, so the tests see the code as it is in the repository, on the
# Python and the libraries of the shipped image.
FROM base AS test

RUN apt-get update \
    && apt-get install -y --no-install-recommends make nodejs git \
    && rm -rf /var/lib/apt/lists/*

# The browser test (tests/test_mermaid_browser.py) needs Playwright and its
# Chromium. requirements-dev.txt pins Playwright, and each Playwright release
# pins its own Chromium build. --with-deps adds the system libraries Chromium
# needs, --only-shell takes the headless shell only, which is all the test uses.
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt \
    && python -m playwright install --with-deps --only-shell chromium \
    && rm -rf /var/lib/apt/lists/*

FROM base

# One mount (FR-042): the launcher mounts the wiki's sys42/ read-only at
# /repo/sys42 (meta DR-049). The dashboard writes nothing there. It finds
# every folder below /repo/sys42 by convention (CON-005).
ENV REPO_DIR=/repo

COPY app.py .
COPY catalog.py .
COPY inputs.py .
COPY metamodel.py .
COPY wiki.py .
COPY links.py .
COPY render.py .
COPY plantuml.py .
COPY check_diagrams.py .
COPY search.py .
COPY project ./project
COPY web ./web
COPY session.py .
COPY settings.py .
COPY preflight.py .
COPY gunicorn.conf.py .
COPY help.md .
COPY VERSION .
COPY templates ./templates
COPY static ./static
COPY brands ./brands

# The dashboard does not run as root. The launcher starts the container as
# the user who called it (`--user`), who can read the mounted repository.
# Started without `--user`, the container runs as this user.
RUN useradd --system --uid 10001 --no-create-home dashboard
USER 10001

EXPOSE 8000

# One worker keeps the lifecycle state (last-seen timestamp, watchdog) coherent
# in a single process. A few threads handle a page render and the occasional
# lightweight /ping heartbeat concurrently. No request is held open anymore
# (the heartbeat replaced the SSE /events stream), so a small pool suffices and
# can never be starved — /stop is always serviceable.
# --no-control-socket: newer gunicorn (26 here) opens a Unix control socket by default;
# nothing here uses it, so it stays off, as it was under gunicorn 23.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", \
     "--worker-class", "gthread", "--workers", "1", "--threads", "4", \
     "--no-control-socket", \
     "app:app"]
