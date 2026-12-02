"""The metamodel (DR-035) and its consumers — templates, wiki folders,
anchors — must agree. `_system/scripts/metamodel-lint.py`
diffs them; this test just runs it so the drift shows up with the other
contract tests. No pytest dependency.

Run from the repository root:
    python3 _system/scripts/tests/test_metamodel_lint.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LINT = Path("_system") / "scripts" / "metamodel-lint.py"


def test_metamodel_lint_passes():
    r = subprocess.run([sys.executable, str(REPO / LINT)],
                       capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stdout + r.stderr
    print(r.stdout.strip())


def test_broken_input_is_a_finding_not_a_crash():
    # a copy of the files the lint reads, then broken on purpose: a template
    # without frontmatter, no wiki/, no Agile notation, a block declared twice
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for rel in ("_system/metamodel", "_system/anchors", "_templates"):
            shutil.copytree(REPO / rel, root / rel)
        for rel in (LINT, LINT.with_name("fr_hierarchy.py")):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / rel, root / rel)
        (root / "_templates" / "goal.md").write_text("# no frontmatter\n", encoding="utf-8")
        (root / "_system" / "metamodel" / "notations" / "notation-agile.md").unlink()
        fw = root / "_system" / "metamodel" / "frameworks" / "fw-commons.md"
        fw.write_text(fw.read_text(encoding="utf-8").replace(
            "blocks:\n", "blocks:\n  - {id: R3, title: Functional Requirements, types: [], scope: in}\n", 1),
            encoding="utf-8")
        r = subprocess.run([sys.executable, str(root / LINT)], capture_output=True, text=True, cwd=root)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "Traceback" not in r.stderr, r.stderr
    assert "_templates/goal.md has no frontmatter" in r.stdout, r.stdout
    assert "block R3 is declared by both" in r.stdout, r.stdout


def _lint_copy(setup) -> subprocess.CompletedProcess:
    """Run the lint on a copy of the schema plus whatever `setup(root)` adds."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for rel in ("_system/metamodel", "_system/anchors", "_templates"):
            shutil.copytree(REPO / rel, root / rel)
        for rel in (LINT, LINT.with_name("fr_hierarchy.py")):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / rel, root / rel)
        (root / "wiki" / "functional-requirements").mkdir(parents=True)
        (root / "custom" / "notations").mkdir(parents=True)
        setup(root)
        return subprocess.run([sys.executable, str(root / LINT)], capture_output=True, text=True, cwd=root)


def _fr(root: Path, name: str, extra: str) -> None:
    (root / "wiki" / "functional-requirements" / f"{name}.md").write_text(
        f"---\nid: {name[:6]}\ntype: functional-requirement\ntitle: x\n{extra}---\n", encoding="utf-8")


def test_fr_pages_need_notation_level_and_filled_required_fields():
    def setup(root):
        _fr(root, "FR-001-no-notation", "level: story\n")
        _fr(root, "FR-002-empty-actor",
            "notation: use-case\nlevel: sea\nprimary-actor:\nscope-building-block: \"[[BB-001-x]]\"\n")
        _fr(root, "FR-003-actor-on-agile", "notation: agile\nlevel: story\nprimary-actor: \"[[STK-001-x]]\"\n")
        _fr(root, "FR-004-ok", "notation: use-case\nlevel: sea\nprimary-actor: \"[[STK-001-x]]\"\n"
                               "scope-building-block: \"[[BB-001-x]]\"\nbuilding-blocks: [\"[[BB-002-y]]\"]\n")
        # `aliases` is an optional universal field: allowed on any page.
        _fr(root, "FR-005-aliases-ok", "notation: agile\nlevel: story\naliases: [Old title]\n")
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    out = r.stdout
    assert "FR-001-no-notation.md: notation (missing) is not a notation" in out, out
    assert "FR-002-empty-actor.md: required field primary-actor is missing or empty" in out, out
    assert "FR-003-actor-on-agile.md: field primary-actor is not declared" in out, out
    assert "FR-004-ok" not in out, out
    assert "FR-005-aliases-ok" not in out, out


def test_custom_notation_with_level_scoped_anchors():
    custom = """---
type: metamodel
construct: notation
name: custom-theme-story
title: Theme and story
extends: functional-requirement
levels: [theme, story]
fields: []
anchors:
  - user-story-format
  - {name: INVEST, levels: [story]}
  - {name: acceptance-criteria, levels: [epic]}
---

# {{title}}

<!-- levels: theme, story -->
## Story

<!-- levels: feature -->
**Scope.**
"""

    def setup(root):
        (root / "custom" / "notations" / "custom-theme-story.md").write_text(custom, encoding="utf-8")
        _fr(root, "FR-001-story-under-theme", "notation: custom-theme-story\nlevel: story\n")
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    assert "anchor acceptance-criteria names unknown level epic" in r.stdout, r.stdout
    assert "body marker names unknown level feature" in r.stdout, r.stdout
    assert "FR-001-story-under-theme" not in r.stdout, r.stdout


def test_notations_left_in_the_old_folder_are_flagged():
    def setup(root):
        (root / "_system" / "notations").mkdir()
        (root / "_system" / "notations" / "README.md").write_text("old readme\n", encoding="utf-8")
        (root / "_system" / "notations" / "shall.md").write_text("---\n---\n", encoding="utf-8")
    r = _lint_copy(setup)
    assert r.returncode != 0, r.stdout
    assert "_system/notations/shall.md: project notations live in custom/notations/" in r.stdout, r.stdout
    assert "README.md" not in r.stdout, r.stdout


def test_domain_terms_enforce_the_structure_contract():
    def setup(root):
        folder = root / "wiki/domain-terms"
        folder.mkdir()
        for name, fields in {
            "DT-003-self": 'stereotype: entity\nrelationships: [{to: "[[DT-003-self]]", kind: generalization}]\n',
            "DT-001-plain": "attributes: [{name: key}]\n",
            "DT-002-model": 'stereotype: value-object\nparent: ["[[DT-001-plain]]"]\n'
                            'attributes: [{name: key, identifier: true}]\n'
                            'relationships: [{to: "[[DT-001-plain]]", kind: generalization, multiplicity: "1"}]\n',
        }.items():
            (folder / f"{name}.md").write_text(
                f"---\nid: {name[:6]}\ntype: domain-term\ntitle: {name}\n{fields}---\n", encoding="utf-8")

    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    for message in ("structured fields require a stereotype",
                    "only entities can have identifier attributes",
                    "relationship target must resolve to a structured domain term",
                    "parent must resolve to another domain term with stereotype sum-type",
                    "a term cannot generalize itself",
                    "generalization does not carry multiplicity"):
        assert message in r.stdout, r.stdout


def test_delivery_states_per_notation_and_strict_timestamps():
    ok = "delivery-checked: 2026-10-28T10:00:00+01:00\n"
    def setup(root):
        _fr(root, "FR-001-partial-story", "notation: agile\nlevel: story\ndelivery: partial\n" + ok)
        _fr(root, "FR-002-partial-use-case", "notation: use-case\nlevel: sea\nprimary-actor: \"[[STK-001-x]]\"\n"
                                            "scope-building-block: \"[[BB-001-x]]\"\ndelivery: partial\n" + ok)
        _fr(root, "FR-003-date-only", "notation: agile\nlevel: story\ndelivery: implemented\n"
                                     "delivery-checked: 2026-10-28\n")
        _fr(root, "FR-004-no-zone", "notation: agile\nlevel: story\ndelivery: implemented\n"
                                   "delivery-checked: 2026-10-28T12:00:00\n")
        _fr(root, "FR-005-epic", "notation: agile\nlevel: epic\ndelivery: implemented\n" + ok)
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    out = r.stdout
    assert "FR-001-partial-story.md: delivery partial is not allowed in notation agile" in out, out
    assert "FR-002-partial-use-case" not in out, out
    assert "FR-003-date-only.md: delivery-checked must be an ISO 8601 timestamp with time and timezone" in out, out
    assert "FR-004-no-zone.md: delivery-checked must be an ISO 8601 timestamp with time and timezone" in out, out
    assert "FR-005-epic.md: delivery is not allowed at agile level epic" in out, out


def test_use_case_implemented_only_with_its_refining_stories():
    ok = "delivery-checked: 2026-10-28T10:00:00+01:00\n"
    uc = ("notation: use-case\nlevel: sea\nprimary-actor: \"[[STK-001-x]]\"\n"
          "scope-building-block: \"[[BB-001-x]]\"\n")
    def setup(root):
        _fr(root, "UC-001-done", uc + "delivery: implemented\n" + ok)
        _fr(root, "FR-001-story-done", "notation: agile\nlevel: story\nparent: [\"[[UC-001-done]]\"]\n"
                                      "delivery: implemented\n" + ok)
        _fr(root, "UC-002-claims-done", uc + "delivery: implemented\n" + ok)
        _fr(root, "FR-002-story-unchecked", "notation: agile\nlevel: story\nparent: [\"[[UC-002-claims-done]]\"]\n")
        _fr(root, "FR-003-feature-empty", "notation: agile\nlevel: feature\nparent: [\"[[UC-002-claims-done]]\"]\n")
        _fr(root, "UC-003-partial", uc + "delivery: partial\n" + ok)
        _fr(root, "FR-004-story-open", "notation: agile\nlevel: story\nparent: [\"[[UC-003-partial]]\"]\n")
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    out = r.stdout
    assert "UC-001-done" not in out, out
    assert "UC-002-claims-done.md: delivery implemented, but refining story FR-002-story-unchecked is without delivery" in out, out
    assert "UC-002-claims-done.md: delivery implemented, but refining FR-003-feature-empty has no stories" in out, out
    assert "UC-003-partial" not in out, out


def test_use_case_delivery_ignores_withdrawn_stories_and_resolves_path_links():
    ok = "delivery-checked: 2026-10-28T10:00:00+01:00\n"
    uc = ("notation: use-case\nlevel: sea\nprimary-actor: \"[[STK-001-x]]\"\n"
          "scope-building-block: \"[[BB-001-x]]\"\n")
    def setup(root):
        _fr(root, "UC-001-done", uc + "delivery: implemented\n" + ok)
        _fr(root, "FR-001-story-done", "notation: agile\nlevel: story\nparent: [\"[[UC-001-done]]\"]\n"
                                      "delivery: implemented\n" + ok)
        _fr(root, "FR-002-story-withdrawn", "notation: agile\nlevel: story\nstatus: deprecated\n"
                                          "parent: [\"[[UC-001-done]]\"]\ndelivery: removed\n" + ok)
        _fr(root, "UC-003-live-removed", uc + "delivery: implemented\n" + ok)
        _fr(root, "FR-004-story-removed-but-valid", "notation: agile\nlevel: story\nstatus: accepted\n"
                                                    "parent: [\"[[UC-003-live-removed]]\"]\ndelivery: removed\n" + ok)
        _fr(root, "UC-002-pathy", uc + "delivery: implemented\n" + ok)
        _fr(root, "FR-003-story-unchecked", "notation: agile\nlevel: story\n"
                                           "parent: [\"[[wiki/functional-requirements/UC-002-pathy|x]]\"]\n")
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    assert "UC-001-done" not in r.stdout, r.stdout
    assert "UC-003-live-removed.md: delivery implemented, but refining story FR-004-story-removed-but-valid is removed" in r.stdout, r.stdout
    assert "UC-002-pathy.md: delivery implemented, but refining story FR-003-story-unchecked" in r.stdout, r.stdout


if __name__ == "__main__":
    test_domain_terms_enforce_the_structure_contract()
    test_metamodel_lint_passes()
    test_broken_input_is_a_finding_not_a_crash()
    test_fr_pages_need_notation_level_and_filled_required_fields()
    test_custom_notation_with_level_scoped_anchors()
    test_notations_left_in_the_old_folder_are_flagged()
    test_delivery_states_per_notation_and_strict_timestamps()
    test_use_case_implemented_only_with_its_refining_stories()
    test_use_case_delivery_ignores_withdrawn_stories_and_resolves_path_links()
    print("ALL PASSED")


def test_diagram_pages_hold_one_block_in_their_syntax():
    def page(root, name, fields, body):
        (root / "wiki" / "diagrams" / f"{name}.md").write_text(
            f"---\nid: {name[:7]}\ntype: diagram\ntitle: x\n{fields}---\n\n# x\n\n{body}", encoding="utf-8")

    uml = "```plantuml\n@startuml\nstart\nstop\n@enduml\n```\n"
    mmd = "```mermaid\nflowchart LR\n  a --> b\n```\n"

    def setup(root):
        (root / "wiki" / "diagrams").mkdir(parents=True)
        (root / "wiki" / "stakeholders").mkdir(parents=True)
        (root / "wiki" / "stakeholders" / "STK-001-x.md").write_text("---\nid: STK-001\n---\n", encoding="utf-8")
        ok = 'diagram-type: activity\nsyntax: plantuml\nshows: ["[[STK-001-x]]"]\n'
        page(root, "DIA-001-ok", ok, uml)
        page(root, "ACT-001-old-prefix", ok, "Some text.\n\n" + uml + "\n```yaml\nnot: a diagram\n```\n")
        page(root, "DIA-002-two-blocks", ok, uml + mmd)
        page(root, "DIA-003-wrong-language", ok, mmd)
        page(root, "DIA-004-no-block", ok, "Only prose.\n")
        page(root, "DIA-005-bad-values", "diagram-type: picture\nsyntax: svg\n", uml)
        page(root, "DIA-006-missing-target", 'diagram-type: state\nsyntax: plantuml\nshows: ["[[FR-999-gone]]"]\n', uml)
        page(root, "DIA-007-actors", ok + "actors: []\n", uml)
        page(root, "XYZ-001-wrong-prefix", ok, uml)
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    out = r.stdout
    assert "DIA-001-ok" not in out, out
    assert "ACT-001-old-prefix" not in out, out
    assert "DIA-002-two-blocks.md: needs exactly one diagram block (plantuml or mermaid), found 2" in out, out
    assert "DIA-003-wrong-language.md: the diagram block is mermaid, but syntax says plantuml" in out, out
    assert "DIA-004-no-block.md: needs exactly one diagram block (plantuml or mermaid), found 0" in out, out
    assert "DIA-005-bad-values.md: diagram-type picture is not one of" in out, out
    assert "DIA-005-bad-values.md: syntax svg is not one of plantuml, mermaid" in out, out
    assert "DIA-006-missing-target.md: shows FR-999-gone, which is no page" in out, out
    assert "DIA-007-actors.md: field actors is not declared by diagram" in out, out
    assert "XYZ-001-wrong-prefix.md: ID and filename must use the prefix DIA or ACT" in out, out


def test_shipped_projections_cite_no_decision_records():
    """Shipped metamodel pages cite no decision records: a derived project has
    its own (systems42-dashboard ISS-003, meta#37)."""
    def setup(root):
        p = root / "_system" / "metamodel" / "projections" / "proj-goal-tree.md"
        p.write_text(p.read_text(encoding="utf-8").replace(
            "stored: false\n", "stored: false\ndecision: DR-016-goals-content-type\n", 1), encoding="utf-8")
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    assert "proj-goal-tree.md: shipped metamodel pages cite no decision records" in r.stdout, r.stdout


def test_quality_requirements_name_q42_dimensions():
    """meta#35: Q42 dimensions, one or more, replace the ISO 25010 attribute."""
    def setup(root):
        qr = root / "wiki" / "quality-requirements"
        qr.mkdir(parents=True)
        head = "---\nid: {id}\ntype: quality-requirement\ntitle: x\n{extra}---\n"
        (qr / "QR-001-ok.md").write_text(head.format(id="QR-001", extra="dimensions: [usable, secure]\n"), encoding="utf-8")
        (qr / "QR-002-iso.md").write_text(head.format(id="QR-002", extra="attribute: usability\n"), encoding="utf-8")
        (qr / "QR-003-unknown.md").write_text(head.format(id="QR-003", extra="dimensions: [fast]\n"), encoding="utf-8")
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    out = r.stdout
    assert "QR-002-iso.md: attribute is replaced by dimensions (Q42)" in out, out
    assert "QR-002-iso.md: dimensions must name one or more Q42 dimensions" in out, out
    assert "QR-003-unknown.md: dimension fast is not one of reliable" in out, out
    assert "QR-001-ok" not in out, out


def test_two_pages_never_share_an_id():
    """ISS-017: parallel branches can take the same number under different
    slugs. Git stays silent, the lint does not."""
    def setup(root):
        _fr(root, "FR-001-checkout", "notation: agile\nlevel: story\n")
        _fr(root, "FR-001-living-spec", "notation: agile\nlevel: story\n")
        _fr(root, "FR-002-ok", "notation: agile\nlevel: story\n")
    r = _lint_copy(setup)
    assert "Traceback" not in r.stderr, r.stderr
    assert ("FR-001-living-spec.md: duplicate ID FR-001, also "
            "wiki/functional-requirements/FR-001-checkout.md") in r.stdout, r.stdout
    assert "FR-002-ok" not in r.stdout, r.stdout

