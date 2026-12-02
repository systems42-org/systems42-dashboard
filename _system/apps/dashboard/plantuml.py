"""PlantUML diagrams, rendered on the server (meta#102, #250).

A fenced ```plantuml block in a wiki page becomes an SVG. PlantUML runs as a
Java process, so it renders only where Java and the PlantUML jar are there:
in the container image, which installs both (Dockerfile). Without them, a
block stays as source with a note, the same as in the Go version.

Every call runs under PlantUML's SANDBOX security profile, which refuses
`!include` of files and URLs: a wiki page cannot read the container's files
or make the dashboard fetch from anywhere (QR-004). A call that runs longer
than TIMEOUT seconds is killed, and a source larger than MAX_SOURCE is not
rendered. The Smetana layout, built into PlantUML, lays out the diagrams, so
Graphviz is not needed.

The SVG comes from wiki content. render.py embeds it as an image
(`<img src="data:image/svg+xml;base64,…">`), where it runs no script and
loads nothing. A rendered diagram is kept in memory, keyed by its source,
its theme and the PlantUML jar, up to CACHE_BYTES.

Settings from the environment: PLANTUML_JAR (default
/opt/plantuml/plantuml.jar), DASH_PLANTUML=off turns rendering off (the
parity test compares the Python and the Go version that way).
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import threading
from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path

DEFAULT_JAR = "/opt/plantuml/plantuml.jar"
TIMEOUT = 10.0                      # seconds per diagram
MAX_SOURCE = 64 * 1024              # bytes of source
CACHE_BYTES = 32 * 1024 * 1024      # rendered SVGs kept in memory

# What PlantUML writes to stderr for an error in the piped source:
#   ERROR / <0-based line> / <message> / Error line <n> in standard input
_ERROR_LINE_RE = re.compile(r"Error line (\d+)")


@dataclass(frozen=True)
class Result:
    """One rendered diagram: the SVG, or the error and the line of the
    source it is in (1 = the @startuml line)."""
    svg: bytes | None = None
    error: str = ""
    line: int | None = None


def jar() -> Path:
    return Path(os.environ.get("PLANTUML_JAR") or DEFAULT_JAR)


def java() -> str | None:
    return shutil.which("java")


def enabled() -> bool:
    """Whether PlantUML renders here: Java and the jar are there, and
    rendering is not turned off."""
    if os.environ.get("DASH_PLANTUML", "").lower() == "off":
        return False
    try:
        return bool(java()) and jar().is_file()
    except OSError:          # a jar the dashboard's user may not read
        return False


def _command(dark: bool) -> list[str]:
    cmd = [java() or "java", "-Djava.awt.headless=true", "-DPLANTUML_SECURITY_PROFILE=SANDBOX",
           "-jar", str(jar()), "--svg", "--pipe", "--no-error-image", "--disable-metadata",
           "-P", "layout=smetana"]
    return cmd + ["--dark-mode"] if dark else cmd


def _error(stderr: str) -> Result:
    """The message and the line of a PlantUML error, from its stderr."""
    lines = [l.strip() for l in stderr.splitlines() if l.strip()]
    m = next((_ERROR_LINE_RE.search(l) for l in lines if _ERROR_LINE_RE.search(l)), None)
    if lines[:1] == ["ERROR"] and len(lines) >= 3:
        message = lines[2]
    else:
        message = next((l for l in lines if not _ERROR_LINE_RE.search(l) and l != "ERROR"),
                       "PlantUML could not render the diagram.")
    return Result(error=message, line=int(m.group(1)) if m else None)


def _start(dark: bool) -> subprocess.Popen:
    return subprocess.Popen(_command(dark), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, cwd="/", env={**os.environ, "LANG": "C.UTF-8"})


def _finish(proc: subprocess.Popen, source: str) -> Result:
    try:
        out, err = proc.communicate(source.encode("utf-8"), timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        return Result(error=f"the diagram took longer than {TIMEOUT:g} s to render.")
    text = err.decode("utf-8", "replace")
    if proc.returncode != 0 or not out.lstrip().startswith(b"<"):
        return _error(text)
    return Result(svg=out)


_cache: OrderedDict[str, Result] = OrderedDict()
_cache_size = 0
_lock = threading.Lock()


def _key(source: str, dark: bool) -> str:
    j = jar()
    try:
        st = j.stat()
        version = f"{j.name}:{st.st_size}:{st.st_mtime_ns}"
    except OSError:
        version = j.name
    return hashlib.sha256(f"{version}\0{'dark' if dark else 'light'}\0{source}".encode()).hexdigest()


def _cached(key: str) -> Result | None:
    with _lock:
        hit = _cache.get(key)
        if hit is not None:
            _cache.move_to_end(key)
        return hit


def _store(key: str, result: Result) -> None:
    global _cache_size
    size = len(result.svg or b"") + len(result.error)
    if size > CACHE_BYTES:
        return
    with _lock:
        if key in _cache:
            return
        _cache[key] = result
        _cache_size += size
        while _cache_size > CACHE_BYTES:
            _, old = _cache.popitem(last=False)
            _cache_size -= len(old.svg or b"") + len(old.error)


def clear_cache() -> None:
    global _cache_size
    with _lock:
        _cache.clear()
        _cache_size = 0


def render(source: str) -> tuple[Result, Result]:
    """The diagram in the light and in the dark theme. The two renders run
    at the same time. A source larger than MAX_SOURCE is not rendered."""
    if len(source.encode("utf-8")) > MAX_SOURCE:
        too_big = Result(error=f"the diagram is larger than {MAX_SOURCE // 1024} KB.")
        return too_big, too_big
    keys = [_key(source, dark) for dark in (False, True)]
    results: list[Result | None] = [_cached(k) for k in keys]
    procs = {i: _start(dark) for i, dark in enumerate((False, True)) if results[i] is None}
    for i, proc in procs.items():
        results[i] = _finish(proc, source)
        _store(keys[i], results[i])
    return results[0], results[1]


def check(source: str) -> Result:
    """Whether the diagram renders: a Result with the error and its line,
    or with the SVG. For check_diagrams.py, which agents run before a commit."""
    if len(source.encode("utf-8")) > MAX_SOURCE:
        return Result(error=f"the diagram is larger than {MAX_SOURCE // 1024} KB.")
    key = _key(source, False)
    hit = _cached(key)
    if hit is None:
        hit = _finish(_start(False), source)
        _store(key, hit)
    return hit
