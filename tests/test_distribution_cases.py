"""Keep selection growth bounded without dropping original coverage."""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from test_distribution import isolated_env, selection_cases
from validate_skills import LEGACY_SKILLS, QDRANT_SKILLS, SKILLS


def test_selection_coverage():
    cases = selection_cases()
    assert len(cases) == len(set(cases))
    assert len(cases) == 15 + 2 + len(LEGACY_SKILLS)
    assert all((name,) in cases for name in SKILLS)
    assert QDRANT_SKILLS in cases
    assert SKILLS in cases
    for size in range(1, len(LEGACY_SKILLS) + 1):
        assert all(case in cases for case in itertools.combinations(LEGACY_SKILLS, size))


def test_isolated_git_global_config_is_an_absolute_empty_file(tmp_path, monkeypatch):
    """A relative value such as Windows "nul" is re-resolved against the CLI's cwd."""
    monkeypatch.chdir(tmp_path)
    config = Path(isolated_env(Path("home"))["GIT_CONFIG_GLOBAL"])
    assert config.is_absolute()
    assert config.is_file()
    assert config.read_bytes() == b""


def test_isolated_git_excludes_system_config_and_host_tokens(tmp_path, monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "must-not-forward")
    env = isolated_env(tmp_path / "home")
    assert env["GIT_CONFIG_NOSYSTEM"] == "1"
    assert "GITHUB_TOKEN" not in env
