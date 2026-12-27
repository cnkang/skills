"""Regression tests for Qdrant Memory distribution documentation and setup guidance."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_distribution_docs import check_distribution_docs  # noqa: E402


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    """Copy the current documentation and installer into an isolated repository."""
    shutil.copytree(
        ROOT / "qdrant-memory",
        tmp_path / "qdrant-memory",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    for name in (
        "README.md",
        "README_zh-CN.md",
        "CHANGELOG.md",
        "docs/qdrant-memory-compatibility.md",
        "integrations/workbuddy/README.md",
    ):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    return tmp_path


def _replace(root: Path, name: str, old: str, new: str) -> None:
    """Replace an existing documentation fragment and fail if the fixture is stale."""
    path = root / name
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{name}: missing fixture text {old!r}"
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_current_distribution_documentation_is_consistent(repository: Path) -> None:
    """Accept the current documentation with its retained historical examples."""
    assert check_distribution_docs(repository) == []


@pytest.mark.parametrize(
    ("name", "old", "new", "expected"),
    [
        (
            "qdrant-memory/scripts/install_runtime.py",
            'VERSION = "0.8.1"',
            'VERSION = "0.8.0"',
            "must agree",
        ),
        (
            "README.md",
            "hermes-plugin-qdrant-memory[mcp]==0.8.1",
            "hermes-plugin-qdrant-memory[mcp]==0.8.0",
            "install pin",
        ),
        (
            "qdrant-memory/references/dsh.md",
            "dsh plugin --profile PROFILE add @cnkang/qdrant-memory-dsh-bundle@0.2.0-rc.10",
            "dsh plugin --profile PROFILE add @cnkang/qdrant-memory-dsh-bundle@0.2.0-rc.6",
            "install pin",
        ),
        (
            "qdrant-memory/references/mcp.md",
            "MCP 0.4.0 independently pins Runtime 0.8.0.",
            "MCP 0.4.0 independently pins Runtime 0.8.1.",
            "must document its Runtime",
        ),
        (
            "qdrant-memory/SKILL.md",
            "7d015a3892fa865d9c0e22700c8576e9575681c3",
            "62cf418f3de3ab59dd93989eb5f5c40131317605",
            "expected 7d015a3892fa865d9c0e22700c8576e9575681c3",
        ),
        (
            "qdrant-memory/references/distribution.md",
            "Launcher 0.1.0-rc.18; Runtime 0.8.1 |",
            "Launcher 0.1.0-rc.16; Runtime 0.8.1 |",
            "DSH Bundle, Launcher and Runtime dependencies disagree",
        ),
        (
            "integrations/workbuddy/README.md",
            "0.4.11",
            "0.4.9",
            "expected 0.4.11",
        ),
        (
            "README_zh-CN.md",
            "| Python MCP 发行包 | 0.4.0 |",
            "| Python MCP 发行包 | 0.3.7 |",
            "distribution table versions differ",
        ),
        (
            "README_zh-CN.md",
            "hermes plugins install qdrant-memory --no-enable",
            "hermes plugins install qdrant-memory",
            "installation or usage examples differ",
        ),
        (
            "CHANGELOG.md",
            "## skills-20261220.1 — 2026-12-20 (UTC)",
            "## Previous snapshot",
            "missing published snapshot",
        ),
        (
            "README.md",
            "Current source; not yet in a published Skills snapshot.",
            "Current source; published Skills snapshot.",
            "must be identified as unpublished",
        ),
        (
            "README.md",
            "| Draft, no public release;",
            "| Published release;",
            "must remain identified as a draft",
        ),
    ],
)
def test_distribution_documentation_drift_is_rejected(
    repository: Path, name: str, old: str, new: str, expected: str
) -> None:
    """Reject drift in installation pins, dependencies, translations and release state."""
    _replace(repository, name, old, new)
    errors = check_distribution_docs(repository)
    assert any(expected in error for error in errors), errors


@pytest.mark.parametrize(
    "statement",
    [
        "Runtime 0.8.1 is an unpublished candidate.",
        "DSH Bundle rc.10 is pending publication.",
        "Runtime 0.8.1 尚未发布。",
    ],
)
def test_published_version_cannot_be_described_as_pending(
    repository: Path, statement: str
) -> None:
    """Reject stale publication claims about versions that are already public."""
    path = repository / "qdrant-memory/references/runtime.md"
    path.write_text(
        path.read_text(encoding="utf-8") + "\n" + statement + "\n", encoding="utf-8"
    )
    errors = check_distribution_docs(repository)
    assert any("described as unpublished or candidate" in error for error in errors), (
        errors
    )


def test_historical_release_notes_remain_outside_current_checks(
    repository: Path,
) -> None:
    """Preserve historical changelog statements without treating them as current guidance."""
    path = repository / "CHANGELOG.md"
    path.write_text(
        path.read_text(encoding="utf-8")
        + "\n## Historical record\n\nRuntime 0.8.1 is an unpublished candidate.\n",
        encoding="utf-8",
    )
    assert check_distribution_docs(repository) == []


def test_missing_distribution_source_is_reported(repository: Path) -> None:
    """Report a missing distribution source instead of silently skipping validation."""
    (repository / "qdrant-memory/references/distribution.md").unlink()
    errors = check_distribution_docs(repository)
    assert any("distribution.md: missing" in error for error in errors), errors


def test_hermes_setup_starts_with_catalog_and_preserves_single_interface() -> None:
    """Keep Hermes installation on the official catalog and separate from duplicate MCP."""
    skill = (ROOT / "qdrant-memory/SKILL.md").read_text(encoding="utf-8")
    first = skill.split("## Choose the detailed workflow", 1)[0]
    assert "official native\n  Hermes Plugin Catalog" in first
    hermes = " ".join(skill.split("## Hermes interface choice", 1)[1].split())
    catalog = hermes.index("hermes plugins install qdrant-memory --no-enable")
    alternative = hermes.index(
        "hermes plugins install https://github.com/cnkang/hermes-plugin-qdrant-memory"
    )
    assert catalog < alternative
    assert (
        "Never enable the Native Provider and a duplicate Qdrant MCP registration"
        in hermes
    )
    assert "references/preflight.md" in skill
    for name in ("README.md", "README_zh-CN.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert text.index(
            "hermes plugins install qdrant-memory --no-enable"
        ) < text.index("hermes-plugin-qdrant-memory[mcp]==0.8.1")


def test_preflight_covers_installation_decisions() -> None:
    """Ensure setup guidance covers discovery, authorization, migration and verification."""
    text = (ROOT / "qdrant-memory/references/preflight.md").read_text(encoding="utf-8")
    for phrase in (
        "hermes config path",
        "hermes memory status",
        "hermes mcp list",
        "Hermes Native",
        "Other memory plugins",
        "Existing data",
        "## Decide whether migration is needed",
        "## Check permission",
        "## Verify success",
    ):
        assert phrase in text


def test_codex_plugin_remains_separate_from_experimental_hooks() -> None:
    """Keep the official Codex plugin distinct from the experimental lifecycle adapter."""
    text = " ".join(
        (ROOT / "qdrant-memory/references/codex.md").read_text(encoding="utf-8").split()
    )
    assert "118543bdb760d88ca0cf687c85bac032f29f68a3" in text
    assert "`NOT_SUBMITTED`" in text
    assert "contains no lifecycle hooks" in text
    assert "experimental Codex lifecycle adapter" in text
    assert "0.2.2 is a manually installed preview" in text
