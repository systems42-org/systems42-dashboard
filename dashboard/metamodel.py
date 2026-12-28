"""Reader for `sys42/method/metamodel/` (meta DR-035) — the explicit metamodel the
`/metamodel` help page explains.

Pure and Flask-free, like `catalog.py`: it parses the markdown pages (YAML
frontmatter = the contract, body = the explanation) into plain dicts and adds
nothing of its own. What the dashboard shows on top — colours, example pages
from the live wiki, the graph — is built in `app.py`.

The folder is listed on every call, but a page is parsed again only when its
file changes (`_CACHE`): the issue views ask it once per issue.
"""
from __future__ import annotations

import os
import re
import threading
from pathlib import Path

import yaml

import inputs

# The metamodel of the repository the dashboard runs on (CON-006): its own
# variable, else `sys42/method/metamodel/` under REPO_DIR (the one mount, FR-042),
# else next to this file's repository for a local run.
_env = os.environ.get("METAMODEL_DIR")
_repo = os.environ.get("REPO_DIR")
METAMODEL_DIR = (Path(_env) if _env
                 else Path(_repo) / "sys42" / "method" / "metamodel" if _repo
                 else Path(__file__).resolve().parents[1] / "sys42" / "method" / "metamodel")
# A project's own stereotypes (meta DR-044 point 12): its own variable, else
# `sys42/custom/stereotypes/` of the repository. Their templates sit next to it in
# `custom/templates/<language>/`. Resolved on every read by
# own_stereotypes_dir(), so that a sync while the dashboard runs is picked up.
_env_s = os.environ.get("STEREOTYPES_DIR")
STEREOTYPES_DIR: Path | None = Path(_env_s) if _env_s else None


def own_stereotypes_dir() -> Path:
    """`sys42/custom/stereotypes/` next to `sys42/method/`, or STEREOTYPES_DIR."""
    if STEREOTYPES_DIR is not None:
        return STEREOTYPES_DIR
    return METAMODEL_DIR.parent.parent / "custom" / "stereotypes"


def template_dirs(language: str = "en") -> list[Path]:
    """Where the templates of `language` live, product first: `sys42/method/templates/<language>/`
    and the project's `custom/templates/<language>/` (meta DR-044 point 4, 12).
    English follows as the fallback for a language without a folder."""
    product = METAMODEL_DIR.parent / "templates"
    own = own_stereotypes_dir().parent / "templates"
    langs = [language] if language == "en" else [language, "en"]
    return [base / lang for lang in langs for base in (product, own)]

_FM = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)
_H1 = re.compile(r"^#\s+.*$", re.MULTILINE)
_H2 = re.compile(r"^##\s+(.*)$", re.MULTILINE)
# A stereotype template is cut into blocks by `<!-- levels: a, b -->` markers
# (meta DR-044 point 14); a block is named by its first `## heading` or `**Label.**`.
_LEVELS = re.compile(r"^<!--\s*levels:\s*(.*?)\s*-->\s*$", re.MULTILINE)
_BLOCK_NAME = re.compile(r"^(?:##\s+(.+?)|\*\*(.+?)\*\*.*)$", re.MULTILINE)

# Framework order on the page and in the graph: the problem space first, then
# what both peaks share, then the planned solution space.
_FRAMEWORK_ORDER = ["req42", "commons", "arc42"]

# The dashboard area each framework's sections belong to. The area is the
# dashboard's presentation, not the metamodel's: frameworks carry no `area:`
# since metamodel 0.6 (meta#140). A framework not named here has no area, and
# its sections are left out of the navigation.
FRAMEWORK_AREAS: dict[str, str] = {"req42": "requirements", "arc42": "architecture",
                                   "commons": "commons"}


# (path, parser) -> ((mtime_ns, size), parsed page or None). The dashboard
# asks the metamodel per issue on every page view (FR-027), so a parse is kept
# until its file changes, like the wiki pages in app.py's _PARSE_CACHE.
_CACHE: dict[tuple[Path, object], tuple[tuple[int, int], dict | None]] = {}
# Guards _CACHE and _ANCHOR_CACHE against gunicorn's request threads. Parsing
# runs outside it: a duplicate parse is harmless, a torn update is not.
_LOCK = threading.Lock()


def _key_path(key) -> Path:
    """The file of a cache key: _CACHE keys are (path, parser), others a path."""
    return key[0] if isinstance(key, tuple) else key


def _forget_missing(cache: dict, folder: Path, present: list[Path]) -> None:
    """Drop the entries of files in `folder` that are no longer listed there."""
    keep = set(present)
    with _LOCK:
        for key in [k for k in cache
                    if _key_path(k).parent == folder and _key_path(k) not in keep]:
            del cache[key]


def _read(path: Path, parse=None) -> dict | None:
    """One metamodel page as a dict (a fresh shallow copy, callers may add
    keys), or None. Parsed again only when the file's mtime or size changes.
    `parse` defaults to `_parse`, the reader for metamodel pages."""
    parse = parse or _parse
    key = (path, parse)
    try:
        st = path.stat()
    except OSError:
        with _LOCK:
            _CACHE.pop(key, None)
        return None
    stamp = (st.st_mtime_ns, st.st_size)
    with _LOCK:
        hit = _CACHE.get(key)
    if hit is None or hit[0] != stamp:
        hit = (stamp, parse(path))
        with _LOCK:
            _CACHE[key] = hit
    return dict(hit[1]) if hit[1] is not None else None


def _parse(path: Path) -> dict | None:
    try:
        text = inputs.read_text(path)
    except OSError:
        return None
    if text is None:
        return None
    m = _FM.match(text)
    if not m:
        return None
    meta = inputs.load_yaml(path, m.group(1))
    if not isinstance(meta, dict) or meta.get("type") != "metamodel":
        return None
    body = m.group(2).strip()
    meta["_body"] = body
    meta["_summary"] = summary_of(body)
    meta["_file"] = path.name
    return meta


# --- metamodel version (FR-043) -----------------------------------------------

# The metamodel versions this dashboard release supports, compared as text.
# The version goes up one step whenever a dashboard has to react to an added,
# removed or renamed type, field, relation, section or projection (ISS-004,
# meta's `metamodel-version.md`). 0.8 is a hard cut: the sys42/ layout and
# captured-pages (meta DR-049). A wiki on 0.7 or older keeps its older release
# until it has moved with migrate-layout.py. 0.9 moves sys42/spec/raw/ to
# sys42/spec/inbox/ and sys42/spec/archive/ (meta DR-054). From 9 on the
# version is a whole number (meta DR-055): 9 is 0.9 renumbered, and 0.9 stays
# until no wiki synced from Systems42 main still declares it. Dropping 0.8 drops
# the raw/ fallbacks too: wiki.sources_dir() and inbox_folder(). 10 renames a
# use case's scope-building-block: to use-case-scope: and names its actors in
# fields (meta FR-068). 11 links a requirement to its building blocks in
# implemented-by: instead of the block's drivers: (meta DR-057).
SUPPORTED_VERSIONS: tuple[str, ...] = ("0.8", "0.9", "9", "10", "11")

# Where the repository declares its metamodel version: `metamodel-version.md`
# (ISS-004), else the meta-metamodel page of a wiki from before 0.2. The first file that exists decides.
VERSION_FILES = ("metamodel-version.md", "meta-metamodel.md")


def _parse_version(path: Path) -> dict | None:
    """`version:` from a file's frontmatter, as written: every value is read
    as text, so `0.10` stays `0.10`. The file needs no `type: metamodel`."""
    try:
        text = inputs.read_text(path)
    except OSError:
        return None
    if text is None:                          # not UTF-8: it declares no version
        return {"version": ""}
    m = _FM.match(text)
    if not m:
        return {"version": ""}
    try:
        meta = yaml.load(m.group(1), Loader=yaml.BaseLoader) or {}
    except yaml.YAMLError:
        return {"version": ""}
    v = meta.get("version") if isinstance(meta, dict) else None
    return {"version": v.strip() if isinstance(v, str) else ""}


def version_check() -> dict:
    """The repository's metamodel version against this release:

      version     the declared version as text, "" when none is declared
      file        the file it was read from, "" when neither file exists
      supported   the versions this release supports
      state       "supported", "unsupported" or "missing"
      older       True when the version is below every supported one: the
                  wiki predates this release and migrates (meta#140)
    """
    version, file = "", ""
    for name in VERSION_FILES:
        path = METAMODEL_DIR / name
        if path.is_file():
            file = name
            version = (_read(path, _parse_version) or {}).get("version", "")
            break
    state = ("missing" if not version
             else "supported" if version in SUPPORTED_VERSIONS else "unsupported")
    return {"version": version, "file": file,
            "supported": list(SUPPORTED_VERSIONS), "state": state,
            "older": state == "unsupported" and _older(version)}


def _version_key(v: str) -> tuple[int, ...] | None:
    try:
        return tuple(int(x) for x in v.split("."))
    except ValueError:
        return None


def at_least(number: int) -> bool:
    """The wiki declares a supported metamodel version from `number` on."""
    check = version_check()
    key = _version_key(check["version"])
    return check["state"] == "supported" and key is not None and key >= (number,)


def _older(version: str) -> bool:
    """`version` is below every supported version, compared as numbers."""
    k = _version_key(version)
    keys = [x for x in (_version_key(s) for s in SUPPORTED_VERSIONS) if x is not None]
    return k is not None and bool(keys) and k < min(keys)


def inbox_folder() -> str:
    """Where a new source goes, for the hints that name it: `sys42/spec/inbox/`
    from metamodel 0.9 on, else `sys42/spec/raw/`. Read from the declared
    version, not from the folder, because Git keeps no empty inbox."""
    k = _version_key(version_check()["version"])
    return "sys42/spec/inbox/" if k is not None and k >= (0, 9) else "sys42/spec/raw/"


def summary_of(body: str) -> str:
    """The first paragraph of a page body, heading dropped, as one line of
    markdown — the 'definition' column of the type table."""
    text = _H1.sub("", body, count=1).strip()
    head = re.split(r"\n\s*\n", text, maxsplit=1)[0]
    # a body that opens with a list has no lead paragraph; show nothing then
    if head.lstrip().startswith(("-", "*", "|", "#")):
        return ""
    return " ".join(line.strip() for line in head.splitlines())


def template_sections(body: str) -> list[dict]:
    """The level-marked blocks of a stereotype template, in order: `{heading,
    levels}`. Text before the first marker (the title, `<!-- super -->`)
    belongs to every level and is not a section."""
    marks = list(_LEVELS.finditer(body))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        name = _BLOCK_NAME.search(body, m.end(), end)
        heading = (name.group(1) or name.group(2)).strip().rstrip(".") if name else ""
        out.append({"heading": heading,
                    "levels": [s.strip() for s in m.group(1).split(",") if s.strip()]})
    return out


def template_path(type_name: str, stereotype: str = "", language: str = "en") -> Path | None:
    """The template of a type, or of one of its stereotypes:
    `template.<type>[.<stereotype>].md` in the first template folder that has
    it (`template_dirs`), or None. The names come from the wiki, so one with a
    path separator names no template, and a template that resolves outside its
    folder (a symlink, of the file or of its language folder) is not read."""
    if any(c in f"{type_name}{stereotype}" for c in "/\\\0"):
        return None
    name = f"template.{type_name}.{stereotype}.md" if stereotype else f"template.{type_name}.md"
    for d in template_dirs(language):
        path = d / name
        if path.is_file() and _inside(d.parent, path):
            return path
    return None


def _inside(folder: Path, path: Path) -> bool:
    """`path` resolves to a file in `folder` (both with symlinks resolved)."""
    try:
        root = folder.resolve(strict=True)
        return root in path.resolve(strict=True).parents
    except (OSError, RuntimeError):
        return False


def _parse_template(path: Path) -> dict | None:
    """A template's level-marked blocks, as `{"sections": [...]}`; cached by
    `_read` like a metamodel page."""
    try:
        text = inputs.read_text(path)
    except OSError:
        return None
    return {"sections": template_sections(text)} if text is not None else None


def stereotypes(language: str = "en") -> list[dict]:
    """Every stereotype (meta DR-044): the shipped ones in `stereotypes/` of
    the metamodel, then a project's own in `custom/stereotypes/`, sorted by
    the type they extend, then by name. Each has `name`, `extends` (a type
    name), `levels` (a list, empty unless the stereotype has levels), `_own`
    (a project's) and `_sections`: the level-marked blocks of its template."""
    out = [dict(n, _own=False) for n in _load("stereotypes", "stereotype")]
    own_dir = own_stereotypes_dir()
    own = sorted(own_dir.glob("*.md")) if own_dir.is_dir() else []
    _forget_missing(_CACHE, own_dir, own)
    for p in own:
        n = _read(p)
        if n and n.get("construct") == "stereotype":
            out.append(dict(n, _own=True))
    # a nameless page, or one that extends no type, defines nothing
    out = [n for n in out if str(n.get("name") or "").strip() and str(n.get("extends") or "").strip()]
    for n in out:
        n["name"] = str(n["name"]).strip()
        n["extends"] = str(n["extends"]).strip()
        levels = n.get("levels")
        n["levels"] = [str(v) for v in levels] if isinstance(levels, list) else []
        path = template_path(n["extends"], n["name"], language)
        n["_sections"] = ((_read(path, _parse_template) or {}).get("sections") or []) if path else []
    return sorted(out, key=lambda n: (n["extends"], n["name"].lower()))


def type_stereotypes(type_name: str, language: str = "en") -> list[dict]:
    """The stereotypes that extend one type, e.g. the functional requirement's
    agile, use-case, EARS and prose (meta DR-038, DR-044 point 8)."""
    return [n for n in stereotypes(language) if n["extends"] == type_name]


def _load(folder: str, construct: str) -> list[dict]:
    d = METAMODEL_DIR / folder
    paths = sorted(d.glob("*.md")) if d.is_dir() else []
    _forget_missing(_CACHE, d, paths)
    out = []
    for p in paths:
        fm = _read(p)
        if fm and fm.get("construct") == construct:
            out.append(fm)
    return out


def _declared_blocks(fw: dict) -> list[tuple[str, dict]]:
    """The sections a framework page declares in `sections:`, as (ID,
    section). An entry that is no mapping or has no ID declares no section.
    Each section keeps its own keys and gets `area` (`FRAMEWORK_AREAS`) and
    `scope`: "in" when it lists types, else "out" (meta#140)."""
    declared = fw.get("sections")
    out = []
    for b in declared if isinstance(declared, list) else []:
        if isinstance(b, dict) and str(b.get("id") or "").strip():
            out.append((str(b["id"]).strip(),
                        {**b, "area": FRAMEWORK_AREAS.get(str(fw.get("name") or "")),
                         "scope": "in" if _type_names(b) else "out"}))
    return out


def _type_names(block: dict) -> list[str]:
    """The type names a section lists in `types:`; one name alone counts as a
    list of one."""
    names = block.get("types") or []
    names = [names] if isinstance(names, str) else names if isinstance(names, list) else []
    return [str(n) for n in names if n is not None and str(n) != ""]


def translated(page: dict, base: str, language: str = "en") -> str:
    """`base`, a metamodel title in English, in the project language: the
    page's `translations:` entry for `language` when it has one, else `base`
    (FR-075, meta DR-045)."""
    if language == "en":
        return base
    tr = page.get("translations")
    text = tr.get(language) if isinstance(tr, dict) else None
    return text.strip() if isinstance(text, str) and text.strip() else base


def block_title(block: dict, language: str = "en") -> str:
    """The name a block shows under: its `title:` in the project language,
    else its ID. The section navigation and `/metamodel` both use it."""
    return translated(block, str(block.get("title") or block["id"]), language)


def load(language: str = "en") -> dict:
    """Everything the page needs, as plain dicts:

      meta         the meta-metamodel page (universal fields, lifecycles, constructs)
      frameworks   in display order, each with its `sections`
      blocks       the sections, flat, in framework order, each with
                   `framework`, `area` and `scope` added and `title` as shown
                   (`block_title`); entries `blocks()` leaves out are left out
                   here too
      types        in section order (then page order); `block` (the section
                   whose `types` lists it), `block_title` and `block_area` added
      relations    page order; `edges` as declared
      stereotypes  shipped and project-specific stereotypes (meta DR-044),
                   each with `extends`
      projections  page order
      rules        page order
      present      False when the folder is missing or empty
    """
    meta = _read(METAMODEL_DIR / "meta-metamodel.md") or {}
    frameworks = _load("frameworks", "framework")
    frameworks.sort(key=lambda f: (_FRAMEWORK_ORDER.index(f["name"])
                                   if f.get("name") in _FRAMEWORK_ORDER else 99))
    blocks: list[dict] = []
    for fw in frameworks:
        for bid, b in _declared_blocks(fw):
            blocks.append({**b, "id": bid, "title": block_title({**b, "id": bid}, language),
                           "framework": fw.get("name")})
    block_pos = {b["id"]: i for i, b in enumerate(blocks)}
    # a type's section is the first one whose `types` lists it (meta#140)
    block_of: dict[str, dict] = {}
    for b in blocks:
        for name in _type_names(b):
            block_of.setdefault(name, b)

    stereos = stereotypes(language)
    types = _load("types", "type")
    for t in types:
        t["label"] = translated(t, str(t.get("label") or "").strip(), language)
        b = block_of.get(str(t.get("name") or ""))
        t["block"] = b["id"] if b else ""
        t["block_title"] = b["title"] if b else ""
        t["block_area"] = b["area"] if b else None
        # the stereotype field's values are the list (meta#106, DR-044 point 18);
        # an open type adds the project's own stereotypes (point 12)
        names = [str(v) for v in next((f.get("values") or [] for f in t.get("fields") or []
                                       if isinstance(f, dict) and f.get("name") == "stereotype"), [])]
        if t.get("stereotypes-open") is True:
            names += [n["name"] for n in stereos if n["extends"] == t.get("name") and n["name"] not in names]
        t["stereotypes"] = names
    types.sort(key=lambda t: (block_pos.get(t.get("block"), len(blocks)), t.get("name", "")))

    return {
        "meta": meta,
        "frameworks": frameworks,
        "blocks": blocks,
        "types": types,
        "stereotypes": stereos,
        "relations": _load("relations", "relation"),
        "projections": _load("projections", "projection"),
        "rules": _load("rules", "rule"),
        "present": bool(types),
    }


def blocks() -> list[dict]:
    """Every framework section, the source of the dashboard's sections
    (FR-044). Frameworks by file name, sections in file order. Each keeps its
    own keys and gets `framework`, `area` (`FRAMEWORK_AREAS`), `scope` and
    `folders`: the wiki folder of each type it lists, from the type page's
    `folder:`. A type without a page adds no folder."""
    folder_of = {str(t.get("name")): Path(str(t.get("folder") or "")).name
                 for t in _load("types", "type") if t.get("folder")}
    out: list[dict] = []
    for fw in _load("frameworks", "framework"):
        for bid, b in _declared_blocks(fw):
            folders = [folder_of[n] for n in _type_names(b) if n in folder_of]
            out.append({**b, "id": bid, "framework": fw.get("name"), "folders": folders})
    return out


def type_decls(language: str = "en") -> list[dict]:
    """What each type page declares about its place in the wiki: `name`,
    `folder` (the folder under `wiki/`, "" for a type kept elsewhere, such as
    sources), `prefix` and `label` (in the project language), in file order. The catalog builds its
    type lookups from this (CON-006)."""
    out: list[dict] = []
    for t in _load("types", "type"):
        name = str(t.get("name") or "").strip()
        if not name:
            continue
        path = Path(str(t.get("folder") or ""))
        folder = path.name if path.parent.name in ("wiki", "") else ""
        out.append({"name": name, "folder": folder,
                    "prefix": str(t.get("prefix") or "").strip(),
                    "label": translated(t, str(t.get("label") or "").strip(), language)})
    return out


def type_title(type_name: str, base: str, language: str = "en") -> str:
    """`base`, the dashboard's own short English name for a type (the term
    network's "Term"), or the type's translation into `language` (FR-075)."""
    return translated(_type_page(type_name), base, language)


def _type_page(type_name: str) -> dict:
    return next((t for t in _load("types", "type") if t.get("name") == type_name), {})


def field_values(type_name: str, field: str) -> list[str]:
    """The closed list of values a type's enum field allows, or []."""
    for f in _type_page(type_name).get("fields") or []:
        if isinstance(f, dict) and f.get("name") == field:
            return [str(v) for v in f.get("values") or []]
    return []


def relation_targets(field: str) -> list[str]:
    """The types a link field may point at: the `to` of every edge of the
    relation pages that declare `field:`, in edge order. [] when no relation
    page declares the field."""
    out: list[str] = []
    for rel in _load("relations", "relation"):
        if str(rel.get("field") or "") != field:
            continue
        for e in rel.get("edges") or []:
            to = str(e.get("to") or "").strip() if isinstance(e, dict) else ""
            if to and to not in out:
                out.append(to)
    return out


def lifecycle(type_name: str) -> list[str]:
    """The status values a type's lifecycle allows, or []."""
    meta = _read(METAMODEL_DIR / "meta-metamodel.md") or {}
    name = _type_page(type_name).get("lifecycle")
    return [str(v) for v in (meta.get("lifecycles") or {}).get(name) or []]


def type_for_folder(folder: str) -> str | None:
    """The type whose pages live in `wiki/<folder>`, or None."""
    for t in _load("types", "type"):
        if Path(str(t.get("folder", ""))).name == folder:
            return str(t.get("name"))
    return None


# --- method anchors (meta-metamodel section 5) -------------------------------
#
# The anchors are a metamodel construct whose pages live in `sys42/method/anchors/`
# (frontmatter `type: anchor`), not in this folder. The dashboard shows them on
# /metamodel and links every `[[MADR]]` there (FR-035); it adds nothing to
# them (CON-004).

# The anchors sit next to the metamodel folder (`sys42/method/anchors/`), so the
# default is worked out from METAMODEL_DIR, never from this file's own place.
_aenv = os.environ.get("ANCHORS_DIR")
ANCHORS_DIR = Path(_aenv) if _aenv else METAMODEL_DIR.parent / "anchors"

_URL = re.compile(r"https?://[^\s<>()\]]+")
_SLUG = re.compile(r"[^a-z0-9]+")
# path -> ((mtime_ns, size), parsed anchor or None), like _CACHE
_ANCHOR_CACHE: dict[Path, tuple[tuple[int, int], dict | None]] = {}


def _parse_anchor(path: Path) -> dict | None:
    try:
        text = inputs.read_text(path)
    except OSError:
        return None
    if text is None:
        return None
    m = _FM.match(text)
    if not m:
        return None
    meta = inputs.load_yaml(path, m.group(1))
    if not isinstance(meta, dict) or meta.get("type") != "anchor":
        return None
    body = _H1.sub("", m.group(2).strip(), count=1).strip()
    slug = _SLUG.sub("-", path.stem.lower()).strip("-")
    url = _URL.search(body)
    applies = meta.get("applies-to") or []
    return {
        "name": str(meta.get("title") or path.stem),
        "slug": slug,
        "id": f"anchor-{slug}",
        "aliases": [str(a) for a in meta.get("aliases") or [] if a],
        "applies_to": [str(a) for a in (applies if isinstance(applies, list) else [applies]) if a],
        "definition": _definition(body),
        "reference": url.group(0).rstrip(".,;:") if url else "",
        "file": path.name,
    }


def _definition(body: str) -> str:
    """The first prose paragraph: a note (`> …`), a list, a table or a heading
    before it is not the definition."""
    for para in re.split(r"\n\s*\n", body):
        head = para.lstrip()
        if head and not head.startswith((">", "-", "*", "|", "#", "<!--")):
            return " ".join(line.strip() for line in para.strip().splitlines())
    return ""


def method_anchors() -> list[dict]:
    """Every anchor page, by name: `name`, `slug`, `id` (`anchor-<slug>`, the
    entry's id on /metamodel), `aliases`, `applies_to` (as written),
    `definition` (markdown, first prose paragraph) and `reference` (the first
    outside URL, or ""). Parsed again only when a file changes."""
    paths = sorted(ANCHORS_DIR.glob("*.md")) if ANCHORS_DIR.is_dir() else []
    _forget_missing(_ANCHOR_CACHE, ANCHORS_DIR, paths)
    out = []
    for p in paths:
        try:
            st = p.stat()
        except OSError:
            with _LOCK:
                _ANCHOR_CACHE.pop(p, None)
            continue
        stamp = (st.st_mtime_ns, st.st_size)
        with _LOCK:
            hit = _ANCHOR_CACHE.get(p)
        if hit is None or hit[0] != stamp:
            hit = (stamp, _parse_anchor(p))
            with _LOCK:
                _ANCHOR_CACHE[p] = hit
        if hit[1] is not None:
            out.append(dict(hit[1]))
    return sorted(out, key=lambda a: a["name"].lower())


def clear_caches() -> None:
    """Forget every parsed metamodel and anchor page, so the next call reads
    them from disk again. The dashboard's POST /reload calls this."""
    with _LOCK:
        _CACHE.clear()
        _ANCHOR_CACHE.clear()


def anchor_index(found: list[dict]) -> dict[str, dict]:
    """Lower-cased title, aliases and file name → the anchor, so `[[madr]]`
    and `[[MADR]]` find the same entry."""
    idx: dict[str, dict] = {}
    for a in found:
        for key in (a["name"], a["slug"], *a["aliases"]):
            idx.setdefault(str(key).strip().lower(), a)
    return idx


def stereotype_anchor(n: dict) -> str:
    """The in-page anchor of a stereotype on /metamodel: by type and name,
    because two types may have stereotypes of the same name."""
    return f"stereotype-{n['extends']}-{n['name']}"


def anchors(mm: dict) -> dict[str, str]:
    """Every page name, alias and file name → the in-page anchor id the
    `/metamodel` page gives that construct (`type-goal`, `rel-goal`, `proj-…`,
    `rule-…`, `fw-…`, `stereotype-goal-vision`), for resolving the
    `[[wikilinks]]` metamodel pages use among themselves, such as
    `[[relation.parent]]` or `[[stereotype.goal.vision|vision]]` (meta DR-044
    point 15). Prefixed, because a type and a relation may share a name."""
    out: dict[str, str] = {}
    # types last, so a bare `[[goal]]` means the type, not the relation
    for key, prefix in (("relations", "rel-"), ("frameworks", "fw-"), ("projections", "proj-"),
                        ("rules", "rule-"), ("stereotypes", None), ("types", "type-")):
        for p in mm[key]:
            anchor = stereotype_anchor(p) if prefix is None else prefix + str(p["name"])
            out[str(p["name"])] = anchor
            for a in p.get("aliases") or []:
                out[str(a)] = anchor
    # file names last: unique, so they win over a name or alias they repeat
    for key in ("relations", "frameworks", "projections", "rules", "stereotypes", "types"):
        for p in mm[key]:
            stem = str(p.get("_file") or "").removesuffix(".md")
            if stem:
                out[stem] = (stereotype_anchor(p) if key == "stereotypes"
                             else {"relations": "rel-", "frameworks": "fw-", "projections": "proj-",
                                   "rules": "rule-", "types": "type-"}[key] + str(p["name"]))
    return out
