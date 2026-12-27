"""Package invariants validated against isolated copies, not wording snapshots."""

import re
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_skills import SKILLS, files_under, validate_skill, validate_repository

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def skill(tmp_path):
    dest = tmp_path / SKILLS[0]
    shutil.copytree(
        ROOT / SKILLS[0], dest, ignore=shutil.ignore_patterns("__pycache__")
    )
    return dest


def test_independent_package_passes_without_siblings(skill):
    assert list(skill.parent.iterdir()) == [skill]
    assert validate_skill(skill) == []


def test_hidden_duplicate_is_rejected(skill):
    nested = skill / ".agents/skills" / skill.name
    nested.mkdir(parents=True)
    shutil.copyfile(skill / "SKILL.md", nested / "SKILL.md")
    assert any("duplicate" in error for error in validate_skill(skill))


def test_package_external_reference_is_rejected(skill):
    external = skill.parent / "sibling.md"
    external.write_text("outside package")
    with (skill / "SKILL.md").open("a") as stream:
        stream.write("\n[external](../sibling.md)\n")
    assert any("package-external" in error for error in validate_skill(skill))


def test_broken_resource_is_rejected(skill):
    (skill / "references/safety-gates.md").unlink()
    assert any("missing reference" in error for error in validate_skill(skill))


def test_invalid_frontmatter_is_rejected(skill):
    p = skill / "SKILL.md"
    p.write_text(re.sub(r'  version: "[^"]+"', "  version: 4", p.read_text(), count=1))
    assert any("metadata" in error for error in validate_skill(skill))


def test_python_syntax_failure_is_rejected(skill):
    (skill / "scripts/broken.py").write_text("def broken(\n")
    assert any("syntax error" in error for error in validate_skill(skill))


def test_repository_contains_controlled_entrypoints():
    assert validate_repository(ROOT) == []
    assert {p.parent.name for p in ROOT.glob("*/SKILL.md")} == set(SKILLS)


def test_installed_packages_exclude_development_tests():
    for name in SKILLS:
        offenders = [
            path.relative_to(ROOT / name).as_posix()
            for path in files_under(ROOT / name)
            if "tests" in path.relative_to(ROOT / name).parts
            or path.name.startswith("test_")
        ]
        assert offenders == [], f"{name} ships development tests: {offenders}"


@pytest.mark.parametrize("name", SKILLS)
def test_each_package_is_independent(tmp_path, name):
    dest = tmp_path / name
    shutil.copytree(ROOT / name, dest, ignore=shutil.ignore_patterns("__pycache__"))
    assert validate_skill(dest) == []


def test_qdrant_package_and_missing_resource(tmp_path):
    name = "qdrant-memory"
    dest = tmp_path / name
    shutil.copytree(ROOT / name, dest)
    assert (dest / "scripts/install_runtime.py").is_file()
    assert validate_skill(dest) == []
    next((dest / "references").glob("*.md")).unlink()
    assert any("missing reference" in error for error in validate_skill(dest))


def test_duplicate_name_is_rejected(skill):
    dest = skill.parent / "impostor"
    shutil.copytree(skill, dest)
    assert any("name must match" in error for error in validate_skill(dest))
    assert any("controlled" in error for error in validate_repository(skill.parent))


VERSION_SYNC_PATHS = (
    "README.md",
    "README_zh-CN.md",
    "CHANGELOG.md",
    "docs/qdrant-memory-compatibility.md",
    "integrations/workbuddy/README.md",
    ".github/workflows/validate.yml",
    ".github/requirements-current-runtime-ci.in",
    ".github/requirements-current-runtime-ci.txt",
    ".github/runtime-wheel-locks",
)


def copy_repository_fixture(tmp_path):
    for name in SKILLS:
        shutil.copytree(
            ROOT / name, tmp_path / name, ignore=shutil.ignore_patterns("__pycache__")
        )
    for relative in VERSION_SYNC_PATHS:
        source = ROOT / relative
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, destination)
        else:
            shutil.copyfile(source, destination)
    return tmp_path


def test_unlisted_and_nested_repository_entries_are_rejected(tmp_path):
    copy_repository_fixture(tmp_path)
    assert validate_repository(tmp_path) == []
    nested = tmp_path / ".hidden" / "fixture"
    nested.mkdir(parents=True)
    shutil.copyfile(tmp_path / SKILLS[0] / "SKILL.md", nested / "SKILL.md")
    assert any("controlled" in error for error in validate_repository(tmp_path))


def test_stale_readme_catalog_version_is_rejected(tmp_path):
    """Catch the historical drift where SKILL.md moved ahead of the README catalog."""
    copy_repository_fixture(tmp_path)
    readme = tmp_path / "README.md"
    readme.write_text(
        re.sub(
            r"(\[qdrant-memory\]\(qdrant-memory/SKILL.md\) \| )[0-9]+\.[0-9]+\.[0-9]+",
            r"\g<1>0.4.8",
            readme.read_text(encoding="utf-8"),
            count=1,
        ),
        encoding="utf-8",
    )
    errors = validate_repository(tmp_path)
    assert any(
        "README.md" in error
        and "qdrant-memory" in error
        and "0.4.8" in error
        and "SKILL.md" in error
        for error in errors
    ), errors


def test_stale_runtime_default_pin_is_rejected(tmp_path):
    """Catch a Runtime bump that updates the installer and leaves CI or README behind."""
    copy_repository_fixture(tmp_path)
    installer = tmp_path / "qdrant-memory/scripts/install_runtime.py"
    current = re.search(
        r'^VERSION = "([^"]+)"', installer.read_text(encoding="utf-8"), re.M
    ).group(1)
    bumped = current.rsplit(".", 1)[0] + "." + str(int(current.rsplit(".", 1)[1]) + 1)
    installer.write_text(
        installer.read_text(encoding="utf-8").replace(
            f'VERSION = "{current}"', f'VERSION = "{bumped}"', 1
        ),
        encoding="utf-8",
    )
    errors = validate_repository(tmp_path)
    assert any(bumped in error and "install_runtime.py" in error for error in errors), (
        errors
    )
