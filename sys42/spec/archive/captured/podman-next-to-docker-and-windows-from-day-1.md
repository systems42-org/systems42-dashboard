# Podman next to Docker, and Windows from day 1

GitHub issue systems42-dashboard#297 by Gernot Starke, 2026-12-18, and his
answers in a chat with Claude on the same day.

## The issue

> allow for podman as drop-in replacement for docker
>
> as some projects using systems42 will run on docker-less infrastructure
> (aka podman), we should support podman from day 1.
>
> Therefore, we need do:
> 1.) develop a concept so that running the dashboard is seamlessly possible
>     for both docker and podman
> 2.) make developer and team effort running the dashboard as low as possible
>
> at best, our makefiles or scripts handle all the groundwork, so that the
> start-command(s) for the dashboard are simple and don't require
> configuration, so we have to find out whether podman or docker is installed
> (if that's possible).

## Decided in the chat

- Docker-less means that no Docker is installed. A person needs one of
  Docker, Podman or uv, and the documentation says so.
- macOS and Windows have priority 1, Linux priority 2. On Linux some
  configuration is acceptable if it is documented.
- Windows must be supported from day 1. CON-003 and the pages that rule
  Windows out change.
- Day 1 is the first release of the Systems42 starter kit. Both are wanted
  as soon as possible: Podman lands in the next dashboard release, Windows
  in the one after.
- All existing make targets work as before, with either engine.
- The launcher finds the engine itself: `DASH_ENGINE` if set, else the
  installed one. If both are installed, it takes the one that answers,
  Docker first. The other scripts ask the launcher.
- Order of work: Podman next to Docker first, Windows second.

## Test run by Claude on 2026-12-18

macOS on arm64, Podman 6.2, the Podman machine rootful and rootless. The
unchanged launcher with `DASH_ENGINE=podman` starts and stops the dashboard
and checks the diagrams. `make test` passes 110 of 110 scripts. The site
builds and previews when `docker` is redirected to `podman`. Not tested:
Linux and Windows.
