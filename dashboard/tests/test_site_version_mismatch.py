"""The static site build can fail on a version mismatch (dashboard#286). No pytest.

The dashboard only notes in its footer when it does not support the wiki's
metamodel version, or when it is not the release the wiki names, and shows
every page (FR-043). A published site should not carry that notice. With
`--fail-on-version-mismatch` (`SITE_FAIL_ON_VERSION_MISMATCH=1` for
site/build.sh) the build stops instead. Without the switch nothing changes.
Skips where the repository's site/ folder is not present.

Run from the dashboard dir:
    .venv/bin/python tests/test_site_version_mismatch.py
"""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_DASH = Path(__file__).resolve().parents[1]
_REPO = _DASH.parent
BUILD = _REPO / "site" / "build.py"
if not BUILD.is_file():
    print("skip: no site/build.py beside this dashboard")
    sys.exit(77)

_REAL = _REPO / "sys42" / "method" / "metamodel"
_tmp = Path(tempfile.mkdtemp())
_wiki = _tmp / "repo"
(_wiki / "sys42" / "spec" / "wiki").mkdir(parents=True)
(_wiki / "sys42" / "method").mkdir()
_cfg = _wiki / "sys42" / "sys42.yaml"
_cfg.write_text("system_name: Version fixture\n", encoding="utf-8")

# the wiki is the fixture's own, the method comes from this repository
os.environ["REPO_DIR"] = str(_wiki)
os.environ["METAMODEL_DIR"] = str(_REAL)
os.environ.update(DASH_STARTUP_GRACE="3600", DASH_HEARTBEAT_GRACE="3600")
sys.path.insert(0, str(_DASH))

import app  # noqa: E402,F401  (imported after REPO_DIR is set, as export_demo does)
import metamodel  # noqa: E402

spec = importlib.util.spec_from_file_location("site_build", BUILD)
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


def metamodel_declaring(version: str | None) -> Path:
    """A copy of the real metamodel that declares `version`. None: it declares no version."""
    folder = Path(tempfile.mkdtemp()) / "metamodel"
    shutil.copytree(_REAL, folder)
    declared = folder / "metamodel-version.md"
    if version is None:
        declared.unlink()
    else:
        declared.write_text(re.sub(r'^version:.*$', f'version: "{version}"',
                                   declared.read_text(encoding="utf-8"), count=1, flags=re.MULTILINE),
                            encoding="utf-8")
    return folder


def use(version: str | None = "real", dashboard_version: str = "") -> None:
    """Set what the wiki declares: its metamodel version ("real": the one this
    release supports) and the dashboard release it asks for ("": none)."""
    metamodel.METAMODEL_DIR = _REAL if version == "real" else metamodel_declaring(version)
    _cfg.write_text("system_name: Version fixture\n"
                    + (f'dashboard_version: "{dashboard_version}"\n' if dashboard_version else ""),
                    encoding="utf-8")


def export(**options) -> Path:
    out = Path(tempfile.mkdtemp())
    build.export_demo(_REPO, _wiki, out, **options)
    return out


def refusal(**options) -> str:
    """The message the export stops with, or "" when it does not stop."""
    try:
        export(**options)
    except RuntimeError as stopped:
        return str(stopped)
    return ""


def test_a_wiki_the_release_supports_builds_with_the_switch():
    use()
    out = export(fail_on_version_mismatch=True)
    assert (out / "demo" / "index.html").is_file()


def test_an_unsupported_metamodel_version_stops_the_build():
    use(version="0.1")
    message = refusal(fail_on_version_mismatch=True)
    assert "metamodel is version 0.1" in message, message
    for supported in metamodel.SUPPORTED_VERSIONS:
        assert supported in message, message


def test_a_metamodel_without_a_version_stops_the_build():
    use(version=None)
    message = refusal(fail_on_version_mismatch=True)
    assert "metamodel declares no version" in message, message


def test_another_dashboard_release_than_the_wiki_names_stops_the_build():
    use(dashboard_version="0.0.1")
    message = refusal(fail_on_version_mismatch=True)
    assert "asks for dashboard 0.0.1" in message, message


def test_both_mismatches_are_named_together():
    use(version="0.1", dashboard_version="0.0.1")
    message = refusal(fail_on_version_mismatch=True)
    assert "metamodel is version 0.1" in message and "asks for dashboard 0.0.1" in message, message


def test_without_the_switch_the_build_goes_through_and_the_page_carries_the_notice():
    """Off by default: the dashboard notes a mismatch and never refuses (FR-043)."""
    use(version="0.1")
    out = export()
    assert 'class="metamodel-mismatch"' in (out / "demo" / "index.html").read_text(encoding="utf-8")


def _run(command: list[str], **env: str) -> subprocess.CompletedProcess:
    """`command` as its own process, on a wiki whose metamodel is version 0.1.
    `python3` on its PATH is the one running this test. Without the further demos,
    which site/build.sh would clone from GitHub."""
    path = f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"
    inherited = {k: v for k, v in os.environ.items() if k != "SITE_FAIL_ON_VERSION_MISMATCH"}
    return subprocess.run(command, capture_output=True, text=True, timeout=300,
                          env={**inherited, "PATH": path, "METAMODEL_DIR": str(metamodel_declaring("0.1")),
                               "SITE_DEMOS": os.devnull, **env})


def test_the_command_line_switch_stops_the_build():
    out = Path(tempfile.mkdtemp())
    done = _run([sys.executable, str(BUILD), "--repo", str(_REPO), "--demo-wiki", str(_wiki),
                 "--out", str(out), "--fail-on-version-mismatch"])
    assert done.returncode != 0, done.stdout
    assert "metamodel is version 0.1" in done.stderr, done.stderr
    assert not (out / "demo" / "index.html").exists(), "the build stopped only after exporting"


def test_build_sh_takes_the_switch_from_the_environment():
    if not shutil.which("bash"):
        return
    out = Path(tempfile.mkdtemp())
    done = _run([str(_REPO / "site" / "build.sh")], SITE_NO_DOCKER="1", SITE_FAIL_ON_VERSION_MISMATCH="1",
                DEMO_WIKI=str(_wiki), SITE_OUT=str(out))
    assert done.returncode != 0, done.stdout
    assert "metamodel is version 0.1" in done.stderr, done.stderr


def test_build_sh_without_the_switch_builds_the_site():
    if not shutil.which("bash"):
        return
    out = Path(tempfile.mkdtemp())
    done = _run([str(_REPO / "site" / "build.sh")], SITE_NO_DOCKER="1", DEMO_WIKI=str(_wiki), SITE_OUT=str(out))
    assert done.returncode == 0, done.stderr
    assert 'class="metamodel-mismatch"' in (out / "demo" / "index.html").read_text(encoding="utf-8")


if __name__ == "__main__":
    test_a_wiki_the_release_supports_builds_with_the_switch()
    test_an_unsupported_metamodel_version_stops_the_build()
    test_a_metamodel_without_a_version_stops_the_build()
    test_another_dashboard_release_than_the_wiki_names_stops_the_build()
    test_both_mismatches_are_named_together()
    test_without_the_switch_the_build_goes_through_and_the_page_carries_the_notice()
    test_the_command_line_switch_stops_the_build()
    test_build_sh_takes_the_switch_from_the_environment()
    test_build_sh_without_the_switch_builds_the_site()
    print("ok")
