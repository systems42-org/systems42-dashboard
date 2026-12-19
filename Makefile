# The dashboard repository's own Makefile; a Systems42 wiki ships none (meta DR-049).
# The first targets wrap sys42/dashboard.sh, the launcher: `make dev` instead of
# `./sys42/dashboard.sh up`. `./sys42/dashboard.sh logs|update` have no target here; call
# the script directly. The others need the dashboard code
# (`./sys42/dashboard.sh rebuild|local|test|version|publish`, see dashboard/dev.sh).

.DEFAULT_GOAL := help

.PHONY: help dev uv down clean test site site-show site-down version publish

help::
	@echo "Start and stop (in any wiki: ./sys42/dashboard.sh up|uv|down|clean):"
	@echo "  make dev        start the dashboard release this wiki names (Docker or Podman), opens your browser"
	@echo "  make uv         start the same release with uv, without a container; Ctrl+C stops it"
	@echo "  make down       stop the dashboard"
	@echo "  make clean      remove what can be rebuilt (container, caches); never content"
	@echo ""
	@echo "Dashboard development:"
	@echo "  make test       run the dashboard's test scripts (Docker or Podman)"
	@echo "  make site       build the static dashboard.systems42.org site into site/_site/ (Docker or Podman)"
	@echo "  make site-show  serve site/_site/ in a container and open your browser (builds first if missing)"
	@echo "  make site-down  stop the local site preview container"
	@echo "  make version V=1.2.3  raise the dashboard's version, as a pull request"
	@echo "  make publish    publish the release that main names, after that pull request is merged"

dev:
	./sys42/dashboard.sh up

uv:
	./sys42/dashboard.sh uv

down:
	./sys42/dashboard.sh down

clean:
	./sys42/dashboard.sh clean

test:
	./sys42/dashboard.sh test

site:
	./site/build.sh

site-show:
	./site/serve.sh up

site-down:
	./site/serve.sh down

version:
	./sys42/dashboard.sh version $(V)

publish:
	./sys42/dashboard.sh publish

-include meta.mk
