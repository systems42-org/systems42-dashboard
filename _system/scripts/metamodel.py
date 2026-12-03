"""Read the metamodel: types, stereotypes and the templates that go with them.

Shared by metamodel-lint.py, new-page.py, delivery.py and the
migrate-stereotypes migration, so they agree on where the files are and which
fields a page of a given type and stereotype carries (DR-044).

File names follow `<construct>.<name>.md`, and a stereotype's
`stereotype.<type>.<name>.md`. Templates live in
`_system/templates/<language>/template.<type>.md` and
`template.<type>.<stereotype>.md`; a project's own stereotypes and their
templates in `custom/stereotypes/` and `custom/templates/<language>/`.
Requires PyYAML, except for the old-name table and `split`.
"""
from __future__ import annotations

import re
from pathlib import Path

try:
    import yaml
except ImportError:  # the light checks (old names, reasons) run without it
    yaml = None

FM = re.compile(r"^---[ \t]*\n(.*?)\n?---[ \t]*(?:\n|$)", re.DOTALL)
KEY = re.compile(r"^([a-zA-Z][a-zA-Z0-9_-]*)\s*:", re.MULTILINE)
LEVEL_MARK = re.compile(r"^<!--\s*levels:\s*(.*?)\s*-->\s*$", re.M)
SUPER_MARK = "<!-- super -->"
DEFAULT_LANGUAGE = "en"

# Construct folder and file prefix under _system/metamodel/.
CONSTRUCTS = {
    "type": "types",
    "relation": "relations",
    "framework": "frameworks",
    "projection": "projections",
    "rule": "rules",
    "stereotype": "stereotypes",
}

# Metamodel file names before DR-044 (metamodel 0.5) and after. The migration
# rewrites links with this table, and the check reports links still using an
# old name. Notations became stereotypes of functional-requirement.
_OLD = {
    "fw": ("framework", ["arc42", "commons", "req42"]),
    "notation": ("stereotype.functional-requirement", ["agile", "ears", "prose", "use-case"]),
    "proj": ("projection", ["addressed-by", "backlog-ranking", "bb-tree", "concepts-applied",
                            "context-diagram", "deployment-diagram", "entity-diagram",
                            "goal-coverage", "goal-tree", "sequence-diagram", "story-map",
                            "terminology-graph", "whitebox"]),
    "rel": ("relation", ["amends", "applies-to", "beneficiary", "concerns", "connects", "drivers",
                         "goal", "hosts", "ingested-pages", "owner", "parent", "primary-actor",
                         "raised-by", "realizes", "related", "relationships",
                         "scope-building-block", "shaped-by", "shows", "sources", "steps",
                         "superseded-by", "uses"]),
    "rule": ("rule", ["fr-traces-to-goal", "one-term-per-meaning", "related-reciprocal",
                      "runtime-matches-uses", "same-slug-same-concept",
                      "structure-needs-stereotype"]),
    "type": ("type", ["building-block", "constraint", "context", "crosscutting-concept",
                      "decision-record", "deployment-node", "diagram", "domain-term",
                      "external-interface", "functional-requirement", "goal", "issue",
                      "quality-requirement", "runtime-scenario", "solution-strategy", "source",
                      "stakeholder"]),
}
OLD_NAMES: dict[str, str] = {
    f"{old}-{name}": f"{new}.{name}" for old, (new, names) in _OLD.items() for name in names
}
OLD_FOLDERS = {"notations": "stereotypes"}  # _system/metamodel/notations/ → stereotypes/


def old_name_pattern() -> re.Pattern:
    """Matches an old metamodel file name used as a link target or a path:
    `[[type-goal]]`, `[[rel-goal|goal]]`, `types/type-goal.md`, and the same
    inside a URL. Group `dir` is an optional `notations/` before it."""
    names = "|".join(re.escape(n) for n in sorted(OLD_NAMES, key=len, reverse=True))
    return re.compile(rf"(?<![\w.-])(?P<dir>notations/)?(?P<stem>{names})(?=\.md\b|\]\]|\||#)")


def rewrite_old_names(text: str) -> str:
    """Rewrite links and paths that use an old metamodel file name, and
    `_templates/<type>.md` paths, to the DR-044 names."""
    text = old_name_pattern().sub(lambda m: ("stereotypes/" if m["dir"] else "") + OLD_NAMES[m["stem"]], text)
    return re.sub(r"(?<![\w.-])_templates/([a-z0-9-]+)\.md\b",
                  lambda m: f"_system/templates/{DEFAULT_LANGUAGE}/template.{m[1]}.md", text)


def split(text: str) -> tuple[str, str]:
    """Frontmatter text and body; ("", text) when there is no frontmatter."""
    m = FM.match(text)
    return (m.group(1), text[m.end():]) if m else ("", text)


def load_yaml(text: str) -> dict:
    fm, _ = split(text)
    data = yaml.safe_load(fm) if fm else {}
    return data if isinstance(data, dict) else {}


def template_keys(path: Path) -> list[str]:
    fm, _ = split(path.read_text(encoding="utf-8"))
    return KEY.findall(fm)


class Metamodel:
    """The metamodel of one wiki, rooted at `root`."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.mm = self.root / "_system" / "metamodel"
        self.meta = load_yaml((self.mm / "meta-metamodel.md").read_text(encoding="utf-8")) \
            if (self.mm / "meta-metamodel.md").is_file() else {}
        self.universal = [f["name"] for f in self.meta.get("universal-fields", [])]
        self.optional_universal = {f["name"] for f in self.meta.get("universal-fields", [])
                                   if f.get("optional")}
        self.errors: list[str] = []
        self.types = self._load("type")
        self.stereotypes = self._load_stereotypes()
        self.config = self._wiki_yaml()

    # --- loading ---------------------------------------------------------
    def _page(self, path: Path) -> dict | None:
        try:
            data = load_yaml(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            self.errors.append(f"{self.rel(path)}: YAML error: {e}")
            return None
        data["_path"] = path
        return data

    def _load(self, construct: str) -> dict[str, dict]:
        out: dict[str, dict] = {}
        folder = self.mm / CONSTRUCTS[construct]
        for p in sorted(folder.glob("*.md")) if folder.is_dir() else []:
            data = self._page(p)
            if data is not None and data.get("name"):
                out[str(data["name"])] = data
        return out

    def _load_stereotypes(self) -> dict[tuple[str, str], dict]:
        """Product stereotypes, then a project's own under custom/stereotypes/."""
        out: dict[tuple[str, str], dict] = {}
        for folder, custom in ((self.mm / "stereotypes", False),
                               (self.root / "custom" / "stereotypes", True)):
            for p in sorted(folder.glob("*.md")) if folder.is_dir() else []:
                if p.name == "README.md":
                    continue
                data = self._page(p)
                if data is None:
                    continue
                data["_custom"] = custom
                key = (str(data.get("extends") or ""), str(data.get("name") or ""))
                if key in out:
                    self.errors.append(f"{self.rel(p)}: duplicate stereotype {key[1]} of {key[0]}")
                    continue
                out[key] = data
        return out

    def _wiki_yaml(self) -> dict:
        path = self.root / "_system" / "wiki.yaml"
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else {}
        except yaml.YAMLError:
            data = {}
        return data if isinstance(data, dict) else {}

    def rel(self, path: Path) -> str:
        try:
            return str(Path(path).relative_to(self.root))
        except ValueError:
            return str(path)

    # --- questions -------------------------------------------------------
    @property
    def language(self) -> str:
        return str(self.config.get("language") or DEFAULT_LANGUAGE)

    def stereotype_field(self, type_name: str) -> dict | None:
        t = self.types.get(type_name) or {}
        return next((f for f in t.get("fields", []) if f.get("name") == "stereotype"), None)

    def stereotype_values(self, type_name: str) -> list[str]:
        """The type's stereotypes: the `stereotype` field's values, plus a
        project's own on an open type."""
        field = self.stereotype_field(type_name) or {}
        values = [str(v) for v in field.get("values") or []]
        if (self.types.get(type_name) or {}).get("stereotypes-open"):
            values += [n for (t, n), s in self.stereotypes.items()
                       if t == type_name and s.get("_custom") and n not in values]
        return values

    def project_default_stereotype(self, type_name: str) -> str:
        """The project's default from `default_stereotypes` in wiki.yaml."""
        project = self.config.get("default_stereotypes") or {}
        return str(project.get(type_name) or "") if isinstance(project, dict) else ""

    def default_stereotype(self, type_name: str) -> str:
        """An explicit project default from wiki.yaml, else the type's."""
        return self.project_default_stereotype(type_name) or \
            str((self.types.get(type_name) or {}).get("default-stereotype") or "")

    def fields(self, type_name: str, stereotype: str = "") -> list[dict]:
        """The type's fields that apply to this stereotype, then the
        stereotype's own. A field with `stereotypes:` applies only to those."""
        t = self.types.get(type_name) or {}
        out = [f for f in t.get("fields", [])
               if not f.get("stereotypes") or stereotype in f["stereotypes"]]
        s = self.stereotypes.get((type_name, stereotype))
        if s:
            out += [f for f in s.get("fields") or [] if isinstance(f, dict)]
        return out

    def allowed_keys(self, type_name: str, stereotype: str = "") -> set[str]:
        keys = {str(f["name"]) for f in self.fields(type_name, stereotype)}
        if (self.types.get(type_name) or {}).get("universal", True):
            keys |= set(self.universal)
        return keys

    def all_type_keys(self, type_name: str) -> set[str]:
        """Every key a page of this type may carry under any stereotype."""
        keys = self.allowed_keys(type_name)
        t = self.types.get(type_name) or {}
        keys |= {str(f["name"]) for f in t.get("fields", [])}
        for (tn, _), s in self.stereotypes.items():
            if tn == type_name:
                keys |= {str(f["name"]) for f in s.get("fields") or [] if isinstance(f, dict)}
        return keys

    def template_dirs(self, language: str | None = None) -> list[Path]:
        lang = language or self.language
        # English is the fallback for a template the language lacks, as in the dashboard.
        return [self.root / base / "templates" / code for code in dict.fromkeys([lang, "en"])
                for base in ("_system", "custom")]

    def template(self, type_name: str, stereotype: str = "", language: str | None = None) -> Path | None:
        name = f"template.{type_name}.{stereotype}.md" if stereotype else f"template.{type_name}.md"
        for d in self.template_dirs(language):
            if (d / name).is_file():
                return d / name
        return None

    def languages(self) -> list[str]:
        base = self.root / "_system" / "templates"
        return sorted(p.name for p in base.iterdir() if p.is_dir()) if base.is_dir() else []
