"""`sys42/method/templates/` and `app.py` are two halves of one contract — no pytest.

Frontmatter keys, `TYPE-NNN` ID prefixes and body-structure markers are shared
between the template the agent writes from and the parser the dashboard reads
with. When they drift, nothing raises: Jinja renders Undefined as "", a regex
that matches nothing returns [], and the page comes up looking merely empty.
Three instances of exactly that were found in this repo:

  * `tile_claim:` was read by app.py and declared by no template, so the Vision
    tile's claim line was permanently blank;
  * `_templates/data-model.md` prescribed `- <name> : <type>` while the parser
    required the name in backticks, so /entity-diagram's Attributes column was `—`
    for every entity while the cards below it showed them;
  * `_templates/activity-model.md` emits `ACT-NNN` while app.py's type maps
    said `AM`, so the relations panel showed the raw code `ACT` as a group
    heading and the `AM` entries were dead code.

This suite diffs the two halves instead of trusting a reader to notice. Since
metamodel 0.5 (meta DR-044) a template holds only the page: `id: {{id}}` is
filled by `sys42/method/scripts/new-page.py`, so a type template's prefix is its
type page's `prefix:`.

Run from the dashboard dir:
    .venv/bin/python tests/test_template_contract.py
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
TEMPLATES = REPO / "sys42" / "method" / "templates" / "en"
NEW_PAGE = REPO / "sys42" / "method" / "scripts" / "new-page.py"
ROADMAP_FIXTURE = Path(__file__).resolve().parent / "fixtures/roadmap-07"

WIKI_FOLDERS = [
    "domain-terms", "goals", "stakeholders", "context", "external-interfaces",
    "activity-models", "functional-requirements",
    "quality-requirements", "constraints", "issues",
]

_tmp = Path(tempfile.mkdtemp())
_wiki = _tmp / "wiki"
for _f in WIKI_FOLDERS:
    (_wiki / _f).mkdir(parents=True)
os.environ["WIKI_DIR"] = str(_wiki)
os.environ["WIKI_CONFIG"] = str(_tmp / "wiki.yaml")
os.environ["DASH_STARTUP_GRACE"] = "3600"
os.environ["DASH_HEARTBEAT_GRACE"] = "3600"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # import app.py

import app  # noqa: E402
import links  # noqa: E402
import render  # noqa: E402
import project.goals  # noqa: E402

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_KEY_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9_-]*)\s*:", re.MULTILINE)

# `SRC-` records live in raw/sources/, not in the wiki layer, so they carry no
# entry in the wiki type maps (DR-006).
NON_WIKI_PREFIXES = {"SRC"}


def _templates() -> list[Path]:
    files = sorted(TEMPLATES.glob("template.*.md"))
    assert files, f"no templates found under {TEMPLATES}"
    return files


def _type_templates() -> list[Path]:
    """The templates of the types, `template.<type>.md`, without the
    stereotypes' `template.<type>.<stereotype>.md`."""
    return [f for f in _templates() if f.name.count(".") == 2]


def _frontmatter(path: Path) -> str:
    """The frontmatter of a template, "" for a stereotype template that adds
    no keys of its own."""
    m = _FRONTMATTER_RE.match(path.read_text(encoding="utf-8"))
    return m.group(1) if m else ""


def _prefix(path: Path) -> str:
    """The ID prefix a type template's pages get: its type page's `prefix:`."""
    m = re.search(r"^type:\s*([a-z-]+)", _frontmatter(path), re.MULTILINE)
    assert m, f"{path.name} declares no `type:`"
    decl = {d["name"]: d for d in app.catalog.metamodel.type_decls()}.get(m.group(1))
    assert decl and decl["prefix"], f"{path.name}: the metamodel has no prefix for {m.group(1)}"
    return decl["prefix"]


def test_every_key_app_reads_is_declared_in_a_supported_version():
    """The `tile_claim` failure class: app.py reads a key no template mentions,
    AGENTS.md forbids the agent from inventing fields, so the read is dead."""
    declared: set[str] = set()
    for f in _templates():
        declared |= set(_KEY_RE.findall(_frontmatter(f)))
    # The checked-in templates are 0.7. Preserve the declarations read
    # for 0.6 wikis, particularly the legacy release key.
    legacy = ROADMAP_FIXTURE / "legacy-0.6-functional-requirement.md"
    definition = yaml.safe_load(_frontmatter(legacy))
    declared.update(field["name"] for field in definition["fields"])
    # app.py and the modules its code moved into (issue #185)
    here = Path(__file__).resolve().parent.parent
    source = "".join(f.read_text(encoding="utf-8")
                     for f in [*sorted(here.glob("*.py")), *sorted(here.glob("project/*.py")),
                               *sorted(here.glob("web/*.py"))])
    read = set(re.findall(r'\.meta\.get\(\s*"([^"]+)"', source))
    assert read, "found no .meta.get() reads — did app.py move?"
    # optional universal fields: any page may carry them, a template need not (meta#143)
    undeclared = sorted(read - declared - {"translations"})
    assert not undeclared, \
        f"dashboard reads frontmatter keys no supported template or type declares: {undeclared}"


def test_every_template_id_prefix_is_known_to_the_type_maps():
    """The `ACT` vs `AM` failure class: the prefix the template emits must be
    the prefix the parser maps to a folder and a human label."""
    for f in _type_templates():
        prefix = _prefix(f)
        if prefix in NON_WIKI_PREFIXES:
            continue
        assert app.catalog.folder_for_prefix(prefix), \
            f"{f.name} emits {prefix}- but the catalog knows no folder for it"
        assert app.catalog.group_label(prefix) != prefix, \
            f"{f.name} emits {prefix}- but the catalog has no group label for it"
        assert prefix in app.catalog.prefix_order(), \
            f"{f.name} emits {prefix}- but the catalog's group order omits it"


def test_no_type_map_entry_is_dead():
    """The other half of the same check: a mapped prefix no template emits is a
    key that can never match a page."""
    emitted = {_prefix(f) for f in _type_templates()}
    for name, keys in (("the catalog's prefix lookup", set(app.catalog._TYPE_BY_PREFIX)),
                       ("the catalog's group order", set(app.catalog.prefix_order()))):
        # UC, ACT: old prefixes that migrated pages keep (meta DR-038, meta#102).
        # A default type this wiki's metamodel does not declare stands for
        # another metamodel version (`diagram` before meta#102,
        # `activity-model` after it): no template here emits its prefix.
        declared = {d["name"] for d in app.catalog.metamodel.type_decls()}
        other_versions = {t["prefix"] for n, t in app.catalog.TYPES.items() if n not in declared}
        dead = sorted(keys - emitted - set(app.catalog._LEGACY_PREFIXES) - other_versions)
        assert not dead, f"{name} maps prefixes no template emits: {dead}"



def test_goal_template_body_markers_are_extractable():
    """`## Vision` (vision) and the `- **Purpose.**` / `- **Advantage.**`
    bullets (objective) are parsed out of the goal body for /goals and the
    home hero."""
    def page(stereotype: str, title: str, pid: str) -> str:
        # assembled as an agent does (meta DR-044 point 5), placeholders filled in
        text = subprocess.run([sys.executable, str(NEW_PAGE), "goal", "--stereotype", stereotype,
                               "--title", title, "--stdout"], cwd=REPO, check=True,
                              capture_output=True, text=True).stdout
        text = re.sub(r"^id: .*$", f"id: {pid}", text, count=1, flags=re.MULTILINE)
        for placeholder, value in (("{target group}", "Role B"), ("{need or problem}", "need Entity A handled"),
                                   ("{system}", "System X"), ("{category}", "platform"),
                                   ("{key benefit}", "does the bookkeeping"),
                                   ("{the outcome sought}", "The outcome."),
                                   ("{for whom, what concrete benefit}", "Role B saves time.")):
            text = text.replace(placeholder, value)
        return re.sub(r"\{the one indicator[^}]*\}", "Indicator A.", text)
    vision = page("vision", "System X Runs Itself", "GOAL-001")
    objective = page("objective", "Objective A", "GOAL-002")
    vp = _wiki / "goals" / "GOAL-001-system-x.md"
    op = _wiki / "goals" / "GOAL-002-objective-a.md"
    vp.write_text(vision, encoding="utf-8")
    op.write_text(objective, encoding="utf-8")
    try:
        with app.app.app_context():
            data = project.goals.load_goals()
            titles = links.title_index()
            assert data["vision"] is not None, "the template's vision is not recognised"
            para = " ".join(project.goals._vision_paragraphs(data["vision"], titles))
            assert "System X" in para, f"`## Vision` did not parse: {para!r}"
            sentence = project.goals.vision_sentence(data["vision"], titles)
            assert sentence == ("For Role B who need Entity A handled, System X is a "
                                "platform that does the bookkeeping."), sentence
            obj = data["objectives"][0]
            for label in ("Purpose", "Advantage", "Metric"):
                got = render.extract_pam_bullet(obj, label, titles)
                assert got.strip(), f"`- **{label}.**` did not parse from the template"
    finally:
        vp.unlink()
        op.unlink()


if __name__ == "__main__":
    test_every_key_app_reads_is_declared_in_a_supported_version()
    test_every_template_id_prefix_is_known_to_the_type_maps()
    test_no_type_map_entry_is_dead()
    test_goal_template_body_markers_are_extractable()
    print(f"OK: {len(_templates())} templates match the parser contract")
