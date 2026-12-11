"""CON-008: builds are pinned and the container runs unprivileged. Every
external base image is pinned by digest, every file the build downloads is
checked against its SHA-256, the shipped stage runs as a non-root user, every
Python library is pinned to an exact version, and no launcher starts a
privileged container. Debian packages in the image follow the pinned base
image and are not checked here. No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_build_hardening.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent
DOCKERFILE = (HERE / "Dockerfile").read_text(encoding="utf-8")


def _instructions() -> list[str]:
    """The Dockerfile's instructions, one per entry, with continuation lines
    joined and comments left out."""
    out, cur = [], ""
    for line in DOCKERFILE.splitlines():
        if not cur and line.lstrip().startswith("#"):
            continue
        cur += line.rstrip("\\").strip() + " "
        if not line.rstrip().endswith("\\"):
            if cur.strip():
                out.append(cur.strip())
            cur = ""
    return out


def test_every_base_image_is_pinned_by_digest():
    stages: set[str] = set()
    froms = [i for i in _instructions() if i.upper().startswith("FROM ")]
    assert froms, "no FROM in the Dockerfile"
    for i in froms:
        parts = i.split()
        image = next(p for p in parts[1:] if not p.startswith("--"))
        if image not in stages:            # a stage of this Dockerfile needs no digest
            assert "@sha256:" in image, i
        m = re.search(r"\bAS\s+(\S+)", i, re.IGNORECASE)
        if m:
            stages.add(m.group(1))


def test_every_download_is_checked():
    adds = [i for i in _instructions() if i.upper().startswith("ADD ")]
    for i in adds:
        if re.search(r"https?://", i):
            assert re.search(r"--checksum=sha256:[0-9a-f]{64}\b", i), i


def test_the_shipped_stage_runs_as_another_user():
    last = DOCKERFILE[[m.start() for m in re.finditer(r"(?m)^FROM ", DOCKERFILE)][-1]:]
    users = re.findall(r"(?m)^USER\s+(\S+)", last)
    assert users, "the shipped stage sets no USER"
    assert users[-1] not in ("root", "0", "0:0"), users[-1]


def test_every_python_library_is_pinned():
    for name in ("requirements.txt", "requirements-dev.txt"):
        for line in (HERE / name).read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip()
            if not line or line.startswith("-r "):
                continue
            assert re.fullmatch(r"[A-Za-z0-9_.\[\],-]+==[0-9][\w.]*", line), (name, line)


def test_no_launcher_starts_a_privileged_container():
    for path in (REPO / "sys42" / "dashboard.sh", HERE / "dev.sh"):
        text = path.read_text(encoding="utf-8")
        assert "--privileged" not in text, path
        assert not re.search(r"--user[= ](root|0)\b", text), path


if __name__ == "__main__":
    test_every_base_image_is_pinned_by_digest()
    test_every_download_is_checked()
    test_the_shipped_stage_runs_as_another_user()
    test_every_python_library_is_pinned()
    test_no_launcher_starts_a_privileged_container()
    print("OK: build hardening (CON-008)")
