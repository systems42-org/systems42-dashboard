"""`_system/scripts/stereotype_migration.py` and the old-name rewrite in
`metamodel.py` (DR-044), unit by unit. The end-to-end migration runs in
`test-new-project.sh`. No pytest dependency.

Run from the repository root:
    python3 _system/scripts/tests/test_stereotype_migration.py
"""
import os
import stat
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "_system" / "scripts"))
import metamodel as mm  # noqa: E402
import stereotype_migration as sm  # noqa: E402

def test_old_metamodel_names_are_rewritten_and_other_links_left_alone():
    cases = {
        "[[type-goal]] and types/type-goal.md": "[[type.goal]] and types/type.goal.md",
        "[[rel-goal|goal]]": "[[relation.goal|goal]]",
        "notations/notation-agile.md": "stereotypes/stereotype.functional-requirement.agile.md",
        "_templates/goal.md": "_system/templates/en/template.goal.md",
        "[guide](docs/shall.md) and [[my-type-goal]]": "[guide](docs/shall.md) and [[my-type-goal]]",
    }
    for old, want in cases.items():
        assert mm.rewrite_old_names(old) == want, (old, mm.rewrite_old_names(old))


def test_a_rewritten_file_keeps_its_permissions():
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.md"
        page.write_text("old", encoding="utf-8")
        os.chmod(page, 0o640)
        sm._write(page, "new")
        assert page.read_text(encoding="utf-8") == "new"
        assert stat.S_IMODE(page.stat().st_mode) == 0o640, oct(page.stat().st_mode)
        fresh = Path(tmp) / "sub" / "fresh.md"
        sm._write(fresh, "new page")
        umask = os.umask(0)
        os.umask(umask)
        assert stat.S_IMODE(fresh.stat().st_mode) == 0o666 & ~umask, oct(fresh.stat().st_mode)


def test_a_write_target_must_stay_inside_the_project():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "project"
        (root / "custom").mkdir(parents=True)
        assert sm._inside(root, root / "custom" / "templates" / "en" / "t.md")
        assert not sm._inside(root, root / "custom" / "templates" / ".." / ".." / ".." / "t.md")
        assert not sm._inside(root, Path(tmp) / "elsewhere.md")
        (root / "custom" / "link").symlink_to(Path(tmp))
        assert not sm._inside(root, root / "custom" / "link" / "t.md")


def test_migration_refuses_to_write_an_undefined_alias():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        page = root / sm.FR_FOLDER / "FR-001-example.md"
        page.parent.mkdir(parents=True)
        original = "---\ntype: functional-requirement\n&legacy notation: ears\ntitle: *legacy\n---\n"
        page.write_text(original, encoding="utf-8")
        try:
            sm.migrate(root, REPO)
        except SystemExit as exc:
            assert "renaming notation would produce invalid YAML" in str(exc), exc
            assert "undefined alias" in str(exc), exc
        else:
            raise AssertionError("migration accepted an undefined alias")
        assert page.read_text(encoding="utf-8") == original


if __name__ == "__main__":
    test_old_metamodel_names_are_rewritten_and_other_links_left_alone()
    test_a_rewritten_file_keeps_its_permissions()
    test_a_write_target_must_stay_inside_the_project()
    test_migration_refuses_to_write_an_undefined_alias()
    print("ALL PASSED")
