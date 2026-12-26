"""The launcher, dashboard.sh (FR-042). No pytest.

Runs the real script in a throwaway wiki with stub `docker`, `curl` and
`open` on PATH: no container is started and no network is used.

Run from the dashboard dir:
    .venv/bin/python tests/test_launcher.py
"""
import os
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
LAUNCHER = _REPO / "sys42" / "dashboard.sh"


def _wiki(tmp, yaml):
    root = Path(tmp) / "mywiki"
    (root / "sys42").mkdir(parents=True)
    (root / "sys42" / "sys42.yaml").write_text(yaml, encoding="utf-8")
    (root / "sys42" / "dashboard.sh").write_text(LAUNCHER.read_text(encoding="utf-8"), encoding="utf-8")
    return root


def _stubs(tmp, release_json='{"tag_name": "v1.2.0", "name": "1.2.0"}'):
    """`docker` logs its arguments and says the container runs. `curl` answers
    the release question and every other request with success."""
    bin_dir = Path(tmp) / "bin"
    bin_dir.mkdir()
    log = Path(tmp) / "docker.log"
    scripts = {
        "docker": f'#!/bin/sh\necho "$@" >> "{log}"\ncase "$1" in inspect) echo true;; esac\nexit 0\n',
        "curl": f"#!/bin/sh\ncase \"$*\" in *releases/latest*) echo '{release_json}';; esac\nexit 0\n",
        "open": "#!/bin/sh\nexit 0\n",
    }
    for name, body in scripts.items():
        f = bin_dir / name
        f.write_text(body, encoding="utf-8")
        f.chmod(f.stat().st_mode | stat.S_IXUSR)
    return bin_dir, log


def _run(root, bin_dir, *args):
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}/usr/bin:/bin", "DASH_NO_BROWSER": "1"}
    env.pop("DASH_PORT", None)
    env.pop("DASH_PUBLIC_URL", None)
    return subprocess.run(["bash", str(root / "sys42" / "dashboard.sh"), *args], env=env, capture_output=True, text=True)


def test_it_starts_the_release_the_wiki_names_with_one_mount_of_sys42():
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, 'system_name: "X"\ndashboard_version: "0.9.0"  # quoted\n')
        bin_dir, log = _stubs(tmp)
        run = _run(root, bin_dir)
        assert run.returncode == 0, run.stderr
        called = log.read_text(encoding="utf-8")
        start = [l for l in called.splitlines() if l.startswith("run ")]
        assert len(start) == 1, called
        assert start[0].endswith("ghcr.io/systems42-org/dashboard:0.9.0"), start[0]
        assert f"-v {root}/sys42:/repo/sys42:ro" in start[0], "the dashboard reads nothing outside sys42/"
        assert start[0].count(" -v ") == 1, start[0]
        assert f"--user {os.getuid()}:{os.getgid()}" in start[0], "the container must not run as root"
        assert "--name systems42-dashboard-mywiki" in start[0], start[0]
        assert "build" not in called, called
        # the dashboard writes nothing, so the launcher creates no settings file (FR-046)
        assert sorted(p.name for p in (root / "sys42").iterdir()) == ["dashboard.sh", "sys42.yaml"]
        assert "Dashboard 0.9.0 running" in run.stdout, run.stdout


def test_a_wiki_in_the_old_layout_is_told_to_move():
    """Before Systems42 0.8 the wiki sat in _system/, wiki/ and raw/ (meta DR-049).
    The launcher says how to move it and starts nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, "")
        (root / "sys42" / "sys42.yaml").unlink()
        (root / "_system").mkdir()
        (root / "_system" / "wiki.yaml").write_text('dashboard_version: "0.9.0"\n', encoding="utf-8")
        bin_dir, log = _stubs(tmp)
        run = _run(root, bin_dir)
        assert run.returncode == 1 and "migrate-layout" in run.stderr, run.stderr
        assert not log.exists() or "run " not in log.read_text(encoding="utf-8")


def test_dash_no_shutdown_reaches_the_container_only_when_set():
    """FR-050: the switch for the automatic stop is read inside the container,
    so the launcher has to hand it on."""
    for value, expected in ((None, False), ("1", True)):
        with tempfile.TemporaryDirectory() as tmp:
            root = _wiki(tmp, 'dashboard_version: "0.9.0"\n')
            bin_dir, log = _stubs(tmp)
            env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}/usr/bin:/bin", "DASH_NO_BROWSER": "1"}
            for key in ("DASH_PORT", "DASH_PUBLIC_URL", "DASH_NO_SHUTDOWN"):
                env.pop(key, None)
            if value is not None:
                env["DASH_NO_SHUTDOWN"] = value
            run = subprocess.run(["bash", str(root / "sys42" / "dashboard.sh")], env=env, capture_output=True, text=True)
            assert run.returncode == 0, run.stderr
            start = [l for l in log.read_text(encoding="utf-8").splitlines() if l.startswith("run ")]
            assert len(start) == 1, start
            assert ("-e DASH_NO_SHUTDOWN=1" in start[0]) is expected, start[0]
            assert ("DASH_NO_SHUTDOWN" in start[0]) is expected, start[0]
            assert start[0].endswith("ghcr.io/systems42-org/dashboard:0.9.0"), start[0]


def test_an_unquoted_version_is_read_too():
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, "dashboard_version: 0.9.0\n")
        bin_dir, log = _stubs(tmp)
        assert _run(root, bin_dir).returncode == 0
        assert "ghcr.io/systems42-org/dashboard:0.9.0" in log.read_text(encoding="utf-8")


def test_a_wiki_that_names_no_release_is_told_what_to_do():
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, 'system_name: "X"\n# dashboard_version: "0.9.0"\n')
        bin_dir, log = _stubs(tmp)
        run = _run(root, bin_dir)
        assert run.returncode == 1, run.returncode
        assert "names no dashboard release" in run.stderr and "update" in run.stderr, run.stderr
        assert not log.exists() or "run " not in log.read_text(encoding="utf-8")


def test_local_needs_the_dashboard_code():
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, "dashboard_version: local\n")
        bin_dir, log = _stubs(tmp)
        run = _run(root, bin_dir)
        assert run.returncode == 1 and "code in dashboard/" in run.stderr, run.stderr
        (root / "dashboard").mkdir()
        (root / "dashboard" / "Dockerfile").write_text("FROM scratch\n", encoding="utf-8")
        run = _run(root, bin_dir)
        assert run.returncode == 0, run.stderr
        called = log.read_text(encoding="utf-8")
        assert "build -q -t systems42-dashboard:local" in called, called
        assert "ghcr.io" not in called, called


def _engines_run(*args, dash_engine=None, extra="", **engines):
    """Run the launcher with stubs for the given engines, e.g. docker="off",
    podman="on". "off" is installed but does not answer. This wiki's container
    runs until `rm`, and again after `run`. `extra` is shell code each stub
    runs first, with its name in $me. Returns the run and the lines the
    engines logged, each starting with the engine's name."""
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, 'dashboard_version: "0.9.0"\n')
        bin_dir, _ = _stubs(tmp)
        (bin_dir / "docker").unlink()
        log = Path(tmp) / "engines.log"
        for name, state in engines.items():
            f = bin_dir / name
            version = "podman version 6.2.0" if state.endswith("podman") or name == "podman" else "Docker version 29"
            off = f'case "$1" in --version) ;; *) echo "{name}: cannot connect" >&2; exit 125;; esac\n'
            f.write_text(f'#!/bin/sh\n[ "$1" = --version ] && echo "{version}"\n'
                         + (off if state == "off" else "")
                         + f'echo "{name} $@ userns=$PODMAN_USERNS" >> "{log}"\n'
                         + ('[ "$1" = info ] && echo "true pasta false"\n' if state == "rootless" else "")
                         + f'me={name}; gone="{tmp}/{name}.gone"\n{extra}\n'
                         + 'case "$1" in rm) : > "$gone";; run) rm -f "$gone";;\n'
                         + 'inspect) [ ! -e "$gone" ] || exit 1; echo true;; esac\nexit 0\n', encoding="utf-8")
            f.chmod(f.stat().st_mode | stat.S_IXUSR)
        # only what the launcher needs: the real /usr/bin may hold a docker or podman
        tools = Path(tmp) / "tools"
        tools.mkdir()
        for tool in ("bash", "sh", "sed", "awk", "head", "tail", "cut", "tr", "cksum", "basename", "dirname",
                     "id", "readlink", "sleep", "cat", "grep", "find", "rm"):
            found = shutil.which(tool, path="/usr/bin:/bin")
            if found:
                (tools / tool).symlink_to(found)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("DASH_", "PODMAN_"))}
        env.update(PATH=f"{bin_dir}{os.pathsep}{tools}", DASH_NO_BROWSER="1")
        if dash_engine:
            env["DASH_ENGINE"] = dash_engine
        run = subprocess.run(["bash", str(root / "sys42" / "dashboard.sh"), *args], env=env, capture_output=True, text=True)
        return run, log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def test_it_finds_the_engine():
    """FR-077: the installed one. With both, the one that answers, Docker first."""
    for engines, named, expected in (
        ({"docker": "on"}, None, "docker"),
        ({"podman": "on"}, None, "podman"),
        ({"docker": "on", "podman": "on"}, None, "docker"),
        ({"docker": "off", "podman": "on"}, None, "podman"),
        ({"docker": "on", "podman": "off"}, None, "docker"),
        ({"docker": "on", "podman": "on"}, "podman", "podman"),
    ):
        run, _ = _engines_run("engine", dash_engine=named, **engines)
        assert (run.returncode, run.stdout.strip()) == (0, expected), (engines, named, run.stdout, run.stderr)
        run, called = _engines_run("up", dash_engine=named, **engines)
        assert run.returncode == 0, (engines, run.stderr)
        starts = [l.split()[0] for l in called if l.split()[1] == "run"]
        assert starts == [expected], (engines, named, called)


def test_without_a_running_engine_it_says_what_to_do():
    run, _ = _engines_run("up")
    assert run.returncode == 1
    for word in ("Docker", "Podman", "uv"):
        assert word in run.stderr, run.stderr
    run, called = _engines_run("up", docker="off", podman="off")
    assert run.returncode == 1 and "neither answers" in run.stderr, run.stderr
    assert "docker: cannot connect" in run.stderr and "podman: cannot connect" in run.stderr, run.stderr
    assert not [l for l in called if " run " in l], called
    run, _ = _engines_run("up", podman="off")
    assert run.returncode == 1 and "podman machine start" in run.stderr, run.stderr
    assert "podman: cannot connect" in run.stderr, "the engine's own message must show"
    run, _ = _engines_run("up", dash_engine="nosuch", docker="on")
    assert run.returncode == 1 and "DASH_ENGINE names nosuch" in run.stderr, run.stderr


def test_podman_gets_what_it_needs_on_linux_and_docker_does_not():
    """Also under the name `docker`, as podman-docker installs it."""
    for engines, podman in (({"podman": "on"}, True), ({"docker": "podman"}, True), ({"docker": "on"}, False)):
        for command in ("up", "check-diagrams"):
            run, called = _engines_run(command, **engines)
            start = [l for l in called if l.split()[1] == "run"]
            assert run.returncode == 0 and len(start) == 1, (engines, command, run.stderr, called)
            assert ("--security-opt label=disable" in start[0]) is podman, start
            assert ("userns=keep-id" in start[0]) is podman, start


def test_podman_without_root_on_linux_takes_ipv4_only():
    """Its network program resets IPv6 connections, and `localhost` is IPv6
    first on Linux. Elsewhere, as in the machine on macOS, nothing is set."""
    for state, expected in (("rootless", True), ("on", False)):
        run, called = _engines_run("up", podman=state)
        start = [l for l in called if l.split()[1] == "run"]
        assert run.returncode == 0 and len(start) == 1, (run.stderr, called)
        assert ("--network pasta:-4" in start[0]) is expected, start
    _, called = _engines_run("check-diagrams", podman="rootless")
    start = [l for l in called if l.split()[1] == "run"]
    assert "pasta" not in start[0] and "--network none" in start[0], start


def test_down_also_removes_a_container_the_other_engine_holds():
    """Started with Podman while Docker was off, stopped while Docker runs."""
    run, called = _engines_run("down", docker="on", podman="on")
    assert run.returncode == 0, run.stderr
    assert {l.split()[0] for l in called if " rm -f systems42-dashboard-mywiki-" in l} == {"docker", "podman"}, called


def test_down_reports_only_a_stop_that_happened():
    """#324: another wiki's dashboard keeps running, so do not say it stopped."""
    run, _ = _engines_run("down", podman="on")
    assert run.returncode == 0 and "Dashboard stopped" in run.stdout, (run.stdout, run.stderr)
    # none there, and one that stopped by itself (FR-050) and is still there
    for inspect in ("exit 1", "echo false; exit 0"):
        run, called = _engines_run("down", podman="on", extra=f'[ "$1" = inspect ] && {{ {inspect}; }}')
        assert run.returncode == 0, run.stderr
        assert "No dashboard was running for this wiki" in run.stdout and "stopped" not in run.stdout, run.stdout
        assert [l for l in called if " rm -f " in l], "a stopped container must go too"
    # held by the second engine only
    run, _ = _engines_run("down", docker="on", podman="on", extra='[ "$me $1" = "docker inspect" ] && exit 1')
    assert "Dashboard stopped" in run.stdout, run.stdout
    # not removed, and the engine may not answer a question about it afterwards
    lost = ('[ "$1" = rm ] && { : > "$gone.lost"; echo "connection lost" >&2; exit 125; }\n'
            '[ -e "$gone.lost" ] && exit 125')
    for extra in ('[ "$1" = rm ] && { echo "connection lost" >&2; exit 1; }', lost):
        run, _ = _engines_run("down", podman="on", extra=extra)
        assert run.returncode == 1 and "stopped." not in run.stdout, (run.stdout, run.stderr)
        assert "could not be stopped" in run.stderr and "connection lost" in run.stderr, run.stderr


_BUSY = (
    "Error: rootlessport listen tcp :8080: bind: address already in use",
    "Error: pasta failed with exit code 1: Failed to bind port 8080 (Address already in use)",
    "docker: Error response from daemon: Bind for 0.0.0.0:8080 failed: port is already allocated.",
    "Error: something went wrong with the request: proxy already running for tcp on :8080",
    "docker: Error response from daemon: ports are not available: exposing port TCP 0.0.0.0:8080 -> 127.0.0.1:0: "
    "listen tcp 0.0.0.0:8080: bind: address already in use",
)


def test_a_busy_port_is_explained():
    """#324: with Docker and Podman as with uv, instead of the engine's raw error."""
    for error in _BUSY:
        run, called = _engines_run("up", podman="on", extra=f'[ "$1" = run ] && {{ echo "{error}" >&2; exit 126; }}')
        assert run.returncode == 1, run.returncode
        assert "Port 8080 is already in use" in run.stderr and "DASH_PORT" in run.stderr, run.stderr
        assert error not in run.stderr and "running at" not in run.stdout, (run.stdout, run.stderr)
        after = called[[l.split()[1] for l in called].index("run"):]
        assert [l for l in after if " rm -f " in l], "the container that did not start must go"


def test_a_busy_port_names_the_dashboard_that_holds_it():
    ps = ("other 0.0.0.0:8080->53/udp\nsystems42-dashboard-far-1 0.0.0.0:18080->8000/tcp\n"
          "systems42-dashboard-shop-2 0.0.0.0:8080->8000/tcp, [::]:8080->8000/tcp")
    fail = f'[ "$1" = run ] && {{ echo "{_BUSY[0]}" >&2; exit 126; }}\n'
    run, _ = _engines_run("up", podman="on", extra=fail + f'[ "$1" = ps ] && echo "{ps}"')
    assert "container systems42-dashboard-shop-2." in run.stderr, run.stderr
    assert "podman stop systems42-dashboard-shop-2" in run.stderr and "DASH_PORT" in run.stderr, run.stderr
    # the holder may run in the second engine
    run, _ = _engines_run("up", docker="on", podman="on", extra=fail + f'[ "$me $1" = "podman ps" ] && echo "{ps}"')
    assert "podman stop systems42-dashboard-shop-2" in run.stderr, run.stderr
    # a container that is no dashboard is not called one
    run, _ = _engines_run("up", podman="on", extra=fail + '[ "$1" = ps ] && echo "other 0.0.0.0:8080->80/tcp"')
    assert "already in use by the container other." in run.stderr and "wiki" not in run.stderr, run.stderr


def test_a_port_that_a_container_holds_is_not_tried():
    """On macOS a `podman run` with keep-id that fails on the port takes the port
    forward of the container that holds it: the other dashboard is cut off."""
    for name in ("systems42-dashboard-shop-2", "other"):
        run, called = _engines_run("up", podman="on", extra=f'[ "$1" = ps ] && echo "{name} 0.0.0.0:8080->8000/tcp"')
        assert run.returncode == 1 and name in run.stderr, (run.returncode, run.stderr)
        assert not [l for l in called if l.split()[1] == "run"], called
    # another port, and UDP on the same one, are no conflict
    for ports in ("0.0.0.0:18080->8000/tcp", "0.0.0.0:8080->53/udp, 0.0.0.0:9090->80/tcp", ""):
        run, _ = _engines_run("up", podman="on", extra=f'[ "$1" = ps ] && echo "other {ports}"')
        assert run.returncode == 0, (ports, run.stderr)
    # the second engine may run on another host: only a start that fails tells
    held = '[ "$me $1" = "podman ps" ] && echo "systems42-dashboard-shop-2 0.0.0.0:8080->8000/tcp"'
    run, _ = _engines_run("up", docker="on", podman="on", extra=held)
    assert run.returncode == 0, run.stderr


def test_a_start_that_lost_a_race_leaves_the_other_container_alone():
    """Two starts of one wiki at once: the container under the name is the other one's."""
    error = "Error: the container name is already in use"
    run, called = _engines_run("up", podman="on", extra=f'[ "$1" = run ] && {{ echo "{error}" >&2; exit 125; }}')
    assert run.returncode == 125 and error in run.stderr, (run.returncode, run.stderr)
    assert [l.split()[1] for l in called].count("rm") == 1, ("only the removal before the start", called)


def test_what_the_engine_says_otherwise_still_shows():
    run, _ = _engines_run("up", podman="on", extra='[ "$1" = run ] && { echo "Error: no space left" >&2; exit 125; }')
    assert run.returncode == 125 and "no space left" in run.stderr, (run.returncode, run.stderr)
    assert "already in use" not in run.stderr, run.stderr
    run, _ = _engines_run("up", podman="on", extra='[ "$1" = run ] && echo "WARNING: platform" >&2')
    assert run.returncode == 0 and "WARNING: platform" in run.stderr, run.stderr


def test_the_engine_command_hands_its_arguments_on():
    run, called = _engines_run("engine", "build", "-t", "x", "a b", podman="on")
    assert run.returncode == 0, run.stderr
    assert any(l.startswith("podman build -t x a b") for l in called), called
    # make test runs as root in its container: keep-id would take that away
    run, called = _engines_run("engine", "run", "--rm", "x", podman="on")
    assert [l for l in called if " run " in l] == ["podman run --security-opt label=disable --rm x userns="], called


def _uv_run(yaml, uv_script='#!/bin/sh\necho "$@" >> "$UV_LOG"\nexit 0\n',
            curl_script="#!/bin/sh\nexit 7\n", **extra_env):
    """`./dashboard.sh uv` with a stub `uv` that logs its arguments, and a
    `curl` that finds nothing on the port (unless `curl_script` says
    otherwise). Returns the run, the uv log and the docker log."""
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, yaml)
        bin_dir, docker_log = _stubs(tmp)
        (bin_dir / "curl").write_text(curl_script, encoding="utf-8")
        if uv_script:
            f = bin_dir / "uv"
            f.write_text(uv_script, encoding="utf-8")
            f.chmod(f.stat().st_mode | stat.S_IXUSR)
        uv_log = Path(tmp) / "uv.log"
        env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}/usr/bin:/bin", "DASH_NO_BROWSER": "1",
               "UV_LOG": str(uv_log), **extra_env}
        for key in ("DASH_PORT", "DASH_PUBLIC_URL"):
            env.pop(key, None)
        if "DASH_WHEEL" not in extra_env:
            env.pop("DASH_WHEEL", None)
        run = subprocess.run(["bash", str(root / "sys42" / "dashboard.sh"), "uv"], env=env, capture_output=True, text=True)
        called = uv_log.read_text(encoding="utf-8") if uv_log.exists() else ""
        return run, called, docker_log.exists()


def test_uv_starts_the_wheel_of_the_release_the_wiki_names():
    """FR-054: the same pin as the container start, and no Docker."""
    run, called, docker_used = _uv_run('dashboard_version: "0.13.0"\n')
    assert run.returncode == 0, run.stderr
    wheel = ("https://github.com/systems42-org/systems42-dashboard/releases/download/"
             "v0.13.0/systems42_dashboard-0.13.0-py3-none-any.whl")
    start = called.splitlines()[-1]
    assert start.startswith("tool run ") and start.endswith(f"--from {wheel} systems42-dashboard"), called
    assert "--offline" in start, "a release fetched before must start without network"
    assert not docker_used, "the uv start must not call docker"


def test_uv_takes_a_wheel_from_a_file():
    run, called, _ = _uv_run('dashboard_version: "0.13.0"\n', DASH_WHEEL="/tmp/some.whl")
    assert run.returncode == 0, run.stderr
    assert "--from /tmp/some.whl systems42-dashboard" in called and "github.com" not in called, called


def test_uv_missing_is_said():
    run, called, _ = _uv_run('dashboard_version: "0.13.0"\n', uv_script=None)
    assert run.returncode == 1 and "uv is not installed" in run.stderr, run.stderr


def test_uv_says_what_to_do_when_the_release_has_no_wheel():
    run, _, _ = _uv_run('dashboard_version: "0.9.0"\n', uv_script="#!/bin/sh\nexit 1\n")
    assert run.returncode == 1, run.returncode
    assert "could not fetch dashboard 0.9.0" in run.stderr and "update" in run.stderr, run.stderr


def test_uv_with_local_needs_the_dashboard_code():
    run, called, _ = _uv_run("dashboard_version: local\n")
    assert run.returncode == 1 and "code in dashboard/" in run.stderr, run.stderr
    assert called == "", called


def test_uv_on_a_busy_port_says_how_to_stop_a_uv_start():
    """A machine that runs the uv start often has no Docker, so the hint
    must not name only ./sys42/dashboard.sh down."""
    run, called, _ = _uv_run('dashboard_version: "0.13.0"\n', curl_script="#!/bin/sh\nexit 0\n")
    assert run.returncode == 1 and "already in use" in run.stderr, run.stderr
    assert "Ctrl+C" in run.stderr, run.stderr
    assert "systems42-dashboard\n" not in called, "it must not start a second server"


def test_a_folder_that_is_no_wiki_is_refused():
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, "")
        (root / "sys42" / "sys42.yaml").unlink()
        bin_dir, _ = _stubs(tmp)
        run = _run(root, bin_dir)
        assert run.returncode == 1 and "not a Systems42 wiki" in run.stderr, run.stderr


def _updated(yaml):
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, yaml)
        bin_dir, log = _stubs(tmp)
        run = _run(root, bin_dir, "update")
        assert run.returncode == 0, run.stderr
        assert not log.exists(), "update must not start anything"
        return (root / "sys42" / "sys42.yaml").read_text(encoding="utf-8"), run.stdout


def test_update_names_the_newest_release():
    text, out = _updated('system_name: "X"\ndashboard_version: "0.9.0"  # old\nintro: on\n')
    lines = text.splitlines()
    assert lines[0] == 'system_name: "X"' and lines[2] == "intro: on", text
    assert lines[1].startswith('dashboard_version: "1.2.0"'), text
    assert "1.2.0" in out and "0.9.0" in out, out


def test_update_fills_in_a_commented_or_missing_line():
    text, _ = _updated('system_name: "X"\n# dashboard_version: "0.9.0"  # example\n')
    assert text.count("dashboard_version") == 1 and '\ndashboard_version: "1.2.0"' in text, text
    text, _ = _updated('system_name: "X"\n')
    assert text.startswith('system_name: "X"\n') and 'dashboard_version: "1.2.0"' in text, text


def test_update_leaves_a_current_wiki_alone():
    yaml = 'dashboard_version: "1.2.0"  # mine\n'
    text, out = _updated(yaml)
    assert text == yaml and "already" in out, (text, out)


def test_an_unknown_command_is_refused_where_no_dashboard_code_is():
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, 'dashboard_version: "0.9.0"\n')
        bin_dir, _ = _stubs(tmp)
        run = _run(root, bin_dir, "test")
        assert run.returncode == 2 and "Usage" in run.stderr, run.stderr


def test_the_dashboard_repository_hands_other_commands_to_dev_sh():
    dev = (_REPO / "dashboard" / "dev.sh")
    assert os.access(dev, os.X_OK), "dev.sh must be executable"
    text = dev.read_text(encoding="utf-8")
    for cmd in ("rebuild)", "local)", "test)"):
        assert cmd in text, cmd


def _started_with(env_file, *args, **env):
    """The engine's `run` line of a start in a wiki with this .env, and what the
    launcher printed. `env` is what the person set in the shell."""
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, 'dashboard_version: "0.9.0"\n')
        (root / ".env").write_bytes(env_file.encode("utf-8"))
        bin_dir, log = _stubs(tmp)
        clean = {k: v for k, v in os.environ.items() if not k.startswith("DASH_")}
        run = subprocess.run(["bash", str(root / "sys42" / "dashboard.sh"), *args], capture_output=True, text=True,
                             env={**clean, "PATH": f"{bin_dir}{os.pathsep}/usr/bin:/bin", "DASH_NO_BROWSER": "1", **env})
        assert run.returncode == 0, run.stderr
        assert not (root / "ran").exists(), "the launcher executed something in .env"
        start = [l for l in log.read_text(encoding="utf-8").splitlines() if l.startswith("run ")]
        assert len(start) == 1, start
        return start[0], run.stdout


def test_an_env_file_beside_sys42_sets_the_launchers_variables():
    """#316: comments, blank lines, Windows line ends, quotes, and a last line
    without a line end."""
    for text in ("DASH_PORT=8090", "# port\n\nDASH_PORT=8090\n# end", "DASH_PORT=8090\r\nOTHER=1\r\n",
                 'DASH_PORT="8090"\n', "DASH_PORT='8090'\n"):
        start, out = _started_with(text)
        assert "-p 8090:8000" in start and "http://localhost:8090" in out, (text, start, out)
    start, _ = _started_with("DASH_PUBLIC_URL=https://example.org/?a=b\nDASH_NO_SHUTDOWN=1\n")
    assert "DASH_PUBLIC_URL=https://example.org/?a=b" in start and "-e DASH_NO_SHUTDOWN=1" in start, start


def test_a_variable_set_in_the_shell_wins_over_the_env_file():
    start, _ = _started_with("DASH_PORT=8090\nDASH_NO_SHUTDOWN=1\n", DASH_PORT="8091", DASH_NO_SHUTDOWN="")
    assert "-p 8091:8000" in start and "DASH_NO_SHUTDOWN" not in start, start


def test_the_env_file_is_read_not_executed_and_only_for_dash_variables():
    """The file may belong to another service of the repository."""
    start, _ = _started_with("PATH=/nowhere\nROOT=/nowhere\nTZ=Mars/Base\nexport X=1\n"
                             "DASH_PUBLIC_URL=$(touch ran)`touch ran`\nDASH_a[$(touch ran)]=1\ntouch ran\n", TZ="UTC")
    assert "TZ=UTC" in start and "/nowhere" not in start, start
    assert "DASH_PUBLIC_URL=$(touch ran)`touch ran`" in start, start


def test_the_env_file_reaches_a_start_with_uv():
    """The dashboard itself reads DASH_NO_SHUTDOWN there, from its environment."""
    with tempfile.TemporaryDirectory() as tmp:
        root = _wiki(tmp, 'dashboard_version: "0.9.0"\n')
        (root / ".env").write_text("DASH_PORT=8090\nDASH_NO_SHUTDOWN=1\nSECRET=x\n", encoding="utf-8")
        bin_dir, _ = _stubs(tmp)
        uv, curl = bin_dir / "uv", bin_dir / "curl"
        uv.write_text('#!/bin/sh\ncase "$*" in *--version) exit 0;; esac\nenv\n', encoding="utf-8")
        uv.chmod(0o755)
        # The port is free before the start (curl -s), then the server answers (curl -sf).
        curl.write_text('#!/bin/sh\n[ "$1" = -sf ]\n', encoding="utf-8")
        clean = {k: v for k, v in os.environ.items() if not k.startswith("DASH_") and k != "SECRET"}
        run = subprocess.run(["bash", str(root / "sys42" / "dashboard.sh"), "uv"], capture_output=True, text=True,
                             env={**clean, "PATH": f"{bin_dir}{os.pathsep}/usr/bin:/bin", "DASH_NO_BROWSER": "1"})
        assert run.returncode == 0, run.stderr
        got = run.stdout.splitlines()
        assert "DASH_PORT=8090" in got and "DASH_NO_SHUTDOWN=1" in got, run.stdout
        assert "SECRET=x" not in got, run.stdout


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("OK: launcher")
