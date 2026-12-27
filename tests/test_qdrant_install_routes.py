"""Prevent the distributed qdrant-memory skill from drifting across install paths."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_skills import validate_skill  # noqa: E402


def test_qdrant_memory_skill_structure_and_links_validate():
    skill = ROOT / "qdrant-memory"
    assert skill.is_dir()
    assert validate_skill(skill) == []


def test_install_existing_backend_and_daily_use_are_the_first_routes():
    text = (ROOT / "qdrant-memory/SKILL.md").read_text(encoding="utf-8")
    assert text.index("## First choose:") < text.index(
        "## Choose the detailed workflow"
    )
    first = text.split("## Choose the detailed workflow", 1)[0]
    for phrase in ("First install", "Connect an existing backend", "Daily use"):
        assert phrase in first
    assert "hermes-plugin-qdrant-memory/blob/main/INSTALL.md" in first
    assert "qdrant-memory-mcp/blob/main/docs/quickstart.md" in first
    assert "read-only first" in first
    assert "does not authorize provider switching" in first
    assert "leave the current provider and data in place" in first
    assert "do not run Hermes memory" in first
    assert "or request its credentials" in first


def test_hermes_native_is_first_and_catalog_lag_is_explicit():
    text = (ROOT / "qdrant-memory/SKILL.md").read_text(encoding="utf-8")
    hermes = text.split("## Hermes interface choice", 1)[1]
    assert hermes.index("hermes plugins list") < hermes.index("register this skill's")
    assert "Runtime installation guide" in hermes
    assert "hermes-plugin-qdrant-memory/blob/main/INSTALL.md" in hermes
    assert "stop before `hermes memory setup`" in hermes
    assert "Do not request Qdrant credentials just to install" in hermes
    assert "The Catalog uses its own" in hermes
    assert "immutable source pin and can lag PyPI" in hermes
    assert "INSTALL.md" in hermes
    assert (ROOT / "qdrant-memory/scripts/install_runtime.py").exists()
    assert (ROOT / "qdrant-memory/references/migration.md").exists()
    assert (ROOT / "qdrant-memory/references/maintenance.md").exists()


def test_dsh_public_prerelease_and_acceptance_are_separate():
    text = (ROOT / "qdrant-memory/references/dsh.md").read_text(encoding="utf-8")
    skill = (ROOT / "qdrant-memory/SKILL.md").read_text(encoding="utf-8")
    for page in (skill, text):
        normalized = " ".join(page.split())
        assert (
            "Do not install, update to, or enable the published npm Bundle "
            "`@cnkang/qdrant-memory-dsh-bundle@0.2.0-rc.6`"
        ) in normalized
        assert "native/index.js" in normalized
        assert "Python/uvx overlay" in normalized
        assert "npm prerelease is installable" not in normalized
    assert "#qdrant-native" in text
    assert "before mode selection" in text
    assert "Do not downgrade" in text
    assert "Roll back to public Bundle" not in text
    assert "#alternative-pythonuvx-overlay" in text
    assert "#备选pythonuvx-overlay" in text
    assert "`0.1.0-rc.18`, which provisions Runtime 0.8.1" in text
    assert "requires Node.js `^24.22.3 || >=26.13.1`" in text
    assert (
        "dsh plugin --profile PROFILE add @cnkang/qdrant-memory-dsh-bundle@0.2.0-rc.10"
        in text
    )
    assert "real-model" in text
    assert "protected Cloud" in text
    for page in (skill, text):
        normalized = " ".join(page.split())
        assert "DSH `0.3.0-rc.3` and `0.3.0-rc.4` only" in normalized
        assert "overlay still requires DSH `0.3.0-rc.3`" in normalized
        assert "0.2.x" in normalized
        assert "rc.7" not in normalized
    assert "versioned npm package" in text
    assert "qdrant-memory-dsh-bundle/v/0.2.0-rc.10" in text
    assert "isolated install, rollback and removal passed" in text.lower()
    for name in ("README.md", "README_zh-CN.md"):
        readme = (ROOT / name).read_text(encoding="utf-8")
        assert "releases/tag/dsh-bundle-v0.2.0-rc.10" in readme
        assert "0.3.0-rc.4" in readme
    assert "dsh --version" in text
    # Older snapshots document hosts that are no longer supported.
    assert "8e4931465acd3ec2d5a8e09284847d4276ebaf74" not in text
    # Native rollback differs from Bundle removal; link its own guide.
    assert (
        "integrations/dsh/native/README.md#migration-rollback-and-troubleshooting"
        in text
    )
    assert "Desktop GUI acceptance remain unverified" in text
    assert "source candidate is not a published" not in text
    assert "currently published Bundle remains 0.1.6" not in text
    assert re.search(r"0\.2\.0-rc\.1(?!\d)", text) is None
