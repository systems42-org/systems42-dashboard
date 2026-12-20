"""Install a Starter Kit release only after verifying both downloads."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.error import HTTPError
from urllib.request import Request, urlopen

REPO = "systems42-org/systems42"
ASSETS = ("install.py", "systems42-starter-kit.zip")


def download(url):
    with urlopen(Request(url, headers={"User-Agent": "Systems42 setup skill"}), timeout=30) as reply:
        return reply.read()


def install(target, tag, fetch=download):
    if not tag:
        tag = json.loads(fetch(f"https://api.github.com/repos/{REPO}/releases/latest"))["tag_name"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", tag):
        raise ValueError(f"Invalid release tag: {tag!r}")
    base = f"https://github.com/{REPO}/releases/download/{tag}"
    sums = {}
    for line in fetch(f"{base}/SHA256SUMS").decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9._-]+)", line)
        if not match or match[2] in sums:
            raise ValueError("Invalid or duplicate release checksum")
        sums[match[2]] = match[1]
    with tempfile.TemporaryDirectory(prefix="sys42-setup-") as work:
        paths = []
        for name in ASSETS:
            data = fetch(f"{base}/{name}")
            if hashlib.sha256(data).hexdigest() != sums.get(name):
                raise ValueError(f"Missing or mismatched checksum for {name}")
            path = Path(work) / name
            path.write_bytes(data)
            paths.append(path)
        subprocess.run(
            [sys.executable, str(paths[0]), "install", "--zip", str(paths[1]),
             "--expect-release", tag, "--target", str(target)],
            check=True,
        )


def main():
    if sys.version_info < (3, 12):
        sys.exit("Systems42 setup requires Python 3.12 or newer.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=Path.cwd())
    parser.add_argument("--release")
    args = parser.parse_args()
    try:
        install(args.target, args.release)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        if isinstance(exc, HTTPError) and exc.code == 404:
            release = f"release {args.release!r}" if args.release else "the latest stable release"
            parser.exit(1, f"Systems42 setup: Could not find the Starter Kit for {release} (HTTP 404). "
                        "Check GitHub Releases, or use sys42-new-project from a Systems42 checkout.\n")
        parser.exit(1, f"Systems42 setup: {exc}\n")


if __name__ == "__main__":
    main()
