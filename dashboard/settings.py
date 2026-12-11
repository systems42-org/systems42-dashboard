"""The settings of one dashboard: `sys42/sys42.yaml`, the brand and the view.

Owns `wiki_config()` and its warnings, the about page and the files under
`sys42/custom/` (CUSTOM_DIR), the brand folders and their files, the path of `help.md`,
and what the view hides (`dashboard_config()`, `is_hidden()`, the visible
areas and sections).
A problem in sys42.yaml is logged once per process on the logger
`systems42.settings`.

May import `wiki`, `catalog`, `metamodel`, `inputs` and `session`. No Flask
import and no import of `app` here (tests/test_module_imports.py).
"""
from __future__ import annotations

import logging
import os
import re
import zlib
from pathlib import Path

import catalog  # the section catalog
import session  # presence, the Keyholder role, the view and the lifecycle
import wiki  # paths, pages, parse cache and loaders

log = logging.getLogger("systems42.settings")


def dashboard_config() -> dict:
    """`hidden`: the view's area keys / section IDs, in catalog order."""
    return {"hidden": list(session._view_hidden)}


def is_hidden(key_or_id: str) -> bool:
    hidden = set(dashboard_config()["hidden"])
    if key_or_id in hidden:
        return True
    s = catalog.SECTION_BY_ID.get(key_or_id)
    return bool(s and s["area"] in hidden)


def visible_areas() -> list[dict]:
    return [a for a in catalog.AREAS if not is_hidden(a["key"])]


def visible_sections(area_key: str) -> list[dict]:
    return [s for s in catalog.sections_of(area_key) if not is_hidden(s["id"])]


DEFAULT_SYSTEM_NAME = "Requirements Wiki"

# Brands: marks, favicon and an optional intro (contract: brands/README.md).
# One brand ships in brands/; a wiki may name its own folder instead.
BRANDS_DIR = Path(__file__).resolve().parent / "brands"
EXAMPLE_BRANDS = ("systems42",)
DEFAULT_BRAND = "systems42"
BRAND_MARKS = ("mark-dark.svg", "mark-light.svg", "favicon.svg")
BRAND_INTRO = "intro.html"


def _intro_on(value) -> bool:
    """`intro:` in sys42.yaml. YAML reads a bare `off` as False, a quoted one
    as a string, so both count. Missing or anything else means on."""
    if value is False:
        return False
    return str(value).strip().lower() not in ("off", "false", "no", "0")

def wiki_config() -> dict:
    """Project identity from `sys42/sys42.yaml`.

    Returns `system_name` (never empty — falls back to DEFAULT_SYSTEM_NAME),
    `system_name_set` (False while the vault is still unnamed) and `tagline`.
    A missing, empty or malformed file yields the defaults rather than an
    error: an unnamed vault is the normal state on day one.

    The vault ships named `Systems42` and that is a real name, not a
    placeholder — renaming it is the first step of the sys42-bootstrap skill,
    which asks for it. The dashboard does not second-guess the configured name.
    """
    data = wiki._config_data()
    name = str(data.get("system_name") or "").strip()
    about = about_doc(data.get("about"))
    version = data.get("dashboard_version")
    if version is not None and not isinstance(version, str):
        # unquoted, YAML reads 1.10 as the float 1.1
        _config_warning(f"dashboard_version: {version!r} is not text, quote it, e.g. \"1.10.0\"")
    brand = data.get("brand")
    if brand is not None and not isinstance(brand, str):
        _config_warning(f"brand: {brand!r}: brand must be a name or a folder path, showing {DEFAULT_BRAND}")
        brand = None
    return {
        "brand": (brand or "").strip() or DEFAULT_BRAND,
        "intro": _intro_on(data.get("intro")),
        "dashboard_version": "" if version is None else str(version).strip(),
        "system_name": name or DEFAULT_SYSTEM_NAME,
        "system_name_set": bool(name),
        "tagline": str(data.get("tagline") or "").strip(),
        # /about exists only while `about:` names a readable file under sys42/custom/
        "about_href": "/about" if about else "",
        "about_label": str(data.get("about_label") or "").strip()
                       or f"About {name or DEFAULT_SYSTEM_NAME}",
        # the stereotype new pages of a type get (meta FR-004, DR-044 point 11), per
        # type; a type missing here falls back to its page's `default-stereotype`
        "default_stereotypes": _default_stereotypes(data.get("default_stereotypes")),
        # the language of the templates (meta DR-044 point 4); en when unset
        "language": _language(data.get("language")),
    }


_LANGUAGE_RE = re.compile(r"^[a-z]{2,3}(?:-[a-z0-9]{2,8})?$")


def _language(value) -> str:
    """`language:` as a code such as `de` or `pt-br`: it names a folder under
    `sys42/method/templates/`, so anything else falls back to `en`, with a warning."""
    text = str(value or "").strip().lower()
    if not text:
        return "en"
    if not _LANGUAGE_RE.match(text):
        _config_warning(f"language: {value!r} is no language code such as de, using en")
        return "en"
    return text


def _default_stereotypes(value) -> dict[str, str]:
    """`default_stereotypes:` as {type: stereotype}, lower case. Anything but
    a mapping of names to names is left out, with a warning."""
    if value is None:
        return {}
    if not isinstance(value, dict):
        _config_warning(f"default_stereotypes: {value!r}: must map a type to a stereotype, ignoring it")
        return {}
    out = {}
    for k, v in value.items():
        if isinstance(v, str) and v.strip():
            out[str(k).strip().lower()] = v.strip().lower()
    return out


# The project's own additions (`sys42/custom/`), mounted read-only. Only
# `/about` reads files here: the page `about:` in sys42.yaml names, plus the
# files that page links to (meta DR-049: nothing outside sys42/).
_env_custom = os.environ.get("CUSTOM_DIR")
CUSTOM_DIR = Path(_env_custom) if _env_custom else wiki.SYS42_DIR / "custom"


def about_doc(value) -> Path | None:
    """The markdown file `about:` names (`custom/...`, relative to sys42/), or None.

    Anything outside sys42/custom/, missing, or not markdown yields None, so a
    wrong entry hides the About link instead of breaking the home page."""
    rel = str(value or "").strip().lstrip("/")
    if not rel.startswith("custom/") or not rel.endswith(".md"):
        if rel:
            _config_warning(f"about: {value!r} must name a .md file in sys42/custom/, "
                            "e.g. custom/about/README.md; hiding the About link")
        return None
    return custom_file(rel[len("custom/"):])


def custom_file(rel: str) -> Path | None:
    """`rel` (relative to sys42/custom/) as a file inside it, or None.

    Resolved before the check, so neither `..` nor a symlink pointing out of
    sys42/custom/ gets past it."""
    root = CUSTOM_DIR.resolve()
    path = (root / rel).resolve()
    return path if root in path.parents and path.is_file() else None


_config_warned: set[str] = set()


def _config_warning(message: str) -> None:
    """Log a sys42.yaml problem once per process, not on every request."""
    if message not in _config_warned:
        _config_warned.add(message)
        log.warning(message)


def brand_dir(value: str) -> Path:
    """The folder of the brand `brand:` names, resolved and checked.

    The shipped brand name wins, anything else is a folder relative to
    sys42/ (meta DR-049), such as custom/brand/. A folder that leaves the root (`..`, an absolute
    path, a symlink) or lacks one of the three marks yields the default
    brand and a log warning. The folder is only ever read (CON-002)."""
    default = BRANDS_DIR / DEFAULT_BRAND
    name = str(value or "").strip() or DEFAULT_BRAND
    if name in EXAMPLE_BRANDS:
        return BRANDS_DIR / name
    root = wiki.SYS42_DIR.resolve()
    path = (root / name).resolve()
    if not wiki._inside(root, path):
        _config_warning(f"brand: {name!r} is outside sys42/, showing {DEFAULT_BRAND}")
        return default
    if not path.is_dir():
        _config_warning(f"brand: {name!r} is no folder in sys42/, showing {DEFAULT_BRAND}")
        return default
    missing = [f for f in BRAND_MARKS if _brand_file(path, f) is None]
    if missing:
        _config_warning(f"brand: {name!r} lacks {', '.join(missing)}, showing {DEFAULT_BRAND}")
        return default
    return path


def _brand_file(folder: Path, name: str) -> Path | None:
    """`folder/name` if it is a file that stays inside `folder`, else None."""
    path = (folder / name).resolve()
    return path if path.parent == folder.resolve() and path.is_file() else None


def _brand_checksum(path: Path | None) -> str:
    try:
        return f"{zlib.crc32(path.read_bytes()):08x}"
    except (OSError, AttributeError):
        return ""


HELP_PATH = Path(__file__).resolve().parent / "help.md"
