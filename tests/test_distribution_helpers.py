"""Unit coverage for the distribution harness helpers."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import test_distribution as distribution


def _write_skill(root: Path, name: str) -> Path:
    folder = root / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "SKILL.md").write_text(name, encoding="utf-8")
    return folder


def test_distribution_path_helpers(tmp_path):
    home = tmp_path / "home"
    state = tmp_path / "state"
    cwd = tmp_path / "project"
    env = {"HOME": str(home), "XDG_STATE_HOME": str(state)}
    assert distribution._host_folder((".agents/skills", ".hermes/skills"), False, cwd, env) == cwd / ".agents/skills"
    assert distribution._host_folder((".agents/skills", ".hermes/skills"), True, cwd, env) == home / ".hermes/skills"
    assert distribution._host_folder((".qwen/skills", ".qwen/skills"), True, cwd, env) == home / ".qwen/skills"
    assert distribution._installed_folder(cwd, env, "project") == cwd / ".agents/skills"
    assert distribution._installed_folder(cwd, env, "global") == home / ".agents/skills"
    assert distribution._lock_path(cwd, env, "project") == cwd / "skills-lock.json"
    assert distribution._lock_path(cwd, env, "global") == state / "skills/.skill-lock.json"


@pytest.mark.parametrize("windows", [False, True])
@pytest.mark.parametrize("version", ["1.7.0", "1.11.0"])
def test_host_paths_keep_legacy_directories(version, windows):
    hosts = distribution._host_paths(version, windows=windows)
    assert hosts["kiro-cli"] == (".kiro/skills", ".kiro/skills")
    assert hosts["qwen-code"] == (".qwen/skills", ".qwen/skills")
    assert hosts["hermes-agent"] == (".hermes/skills", ".hermes/skills")


def test_host_paths_use_universal_directories_in_modern_cli():
    hosts = distribution._host_paths("1.12.1", windows=False)
    assert hosts.keys() == distribution._host_paths("1.7.0", windows=False).keys()
    assert hosts["kiro-cli"] == (".agents/skills", ".agents/skills")
    assert hosts["qwen-code"] == (".agents/skills", ".agents/skills")
    assert hosts["hermes-agent"] == (".agents/skills", ".hermes/skills")


def test_host_paths_require_a_resolved_version():
    with pytest.raises(ValueError, match="Unexpected skills CLI version"):
        distribution._host_paths("latest", windows=False)


def test_modern_hermes_windows_global_path_uses_isolated_local_app_data(tmp_path):
    cwd = tmp_path / "project"
    env = distribution.isolated_env(tmp_path / "home")
    paths = distribution._host_paths("1.12.1", windows=True)["hermes-agent"]
    assert distribution._host_folder(paths, False, cwd, env) == cwd / ".agents/skills"
    assert distribution._host_folder(paths, True, cwd, env) == Path(env["LOCALAPPDATA"]) / "hermes/skills"


@pytest.mark.parametrize(("phase", "expected", "count"), [
    ("all", ["install", "github-identifier", "update"], 119),
    ("install", ["install", "github-identifier"], 83),
    ("update", ["update"], 36),
])
def test_main_routes_real_cli_version_and_phases(phase, expected, count, tmp_path, monkeypatch, capsys):
    cli = tmp_path / "cli.mjs"
    called = []

    def resolve(version, temp):
        assert version == "latest"
        return cli

    def run(argv, *args):
        if argv == ["node", str(cli), "--version"]:
            return "1.12.1\n"
        assert argv == ["node", "--version"]
        return "v24.24.0\n"

    def smoke(cli_path, temp, agents):
        assert cli_path == cli
        assert agents["kiro-cli"] == (".agents/skills", ".agents/skills")
        called.append("install")
        return 80

    def github_identifier(cli_path, temp, hermes_paths):
        assert cli_path == cli
        assert hermes_paths[0] == ".agents/skills"
        called.append("github-identifier")
        return 3

    def update(cli_path, temp):
        assert cli_path == cli
        called.append("update")
        return 36

    monkeypatch.setattr(sys, "argv", ["test_distribution.py", "--cli-version", "latest", "--only", phase])
    monkeypatch.setattr(distribution.shutil, "which", lambda _: "node")
    monkeypatch.setattr(distribution, "resolve_cli", resolve)
    monkeypatch.setattr(distribution, "run", run)
    monkeypatch.setattr(distribution, "smoke", smoke)
    monkeypatch.setattr(distribution, "github_identifier_tests", github_identifier)
    monkeypatch.setattr(distribution, "update_tests", update)
    assert distribution.main() == 0
    assert called == expected
    assert f"PASS: {count} real CLI" in capsys.readouterr().out


def test_smoke_selections_reinstalls_each_selection(tmp_path, monkeypatch):
    calls = []

    def fake_run(argv, cwd, env, *, timeout=120):
        calls.append(argv)
        selected = argv[argv.index("--skill") + 1:argv.index("-a")]
        for name in selected:
            _write_skill(cwd / ".agents/skills", name)
        return ""

    monkeypatch.setattr(distribution, "selection_cases", lambda: [("alpha",), ("alpha", "beta")])
    monkeypatch.setattr(distribution, "run", fake_run)
    monkeypatch.setattr(distribution, "verify_package", lambda *args: None)
    assert distribution._smoke_selections("node", tmp_path / "cli", tmp_path) == 4
    assert len(calls) == 4


def test_smoke_hosts_covers_scope_and_methods(tmp_path, monkeypatch):
    agents = {"codex": (".agents/skills", ".agents/skills")}
    monkeypatch.setattr(distribution, "SKILLS", ("alpha",))
    monkeypatch.setattr(distribution, "QDRANT_SKILLS", ("beta",))

    def fake_run(argv, cwd, env, *, timeout=120):
        selected = argv[argv.index("--skill") + 1:argv.index("-a")]
        agent = argv[argv.index("-a") + 1]
        folder = distribution._host_folder(agents[agent], "-g" in argv, cwd, env)
        for name in selected:
            _write_skill(folder, name)
        return ""

    monkeypatch.setattr(distribution, "run", fake_run)
    monkeypatch.setattr(distribution, "verify_package", lambda *args: None)
    assert distribution._smoke_hosts("node", tmp_path / "cli", tmp_path, agents) == 4


def test_smoke_use_reports_prompt_only(tmp_path, monkeypatch):
    monkeypatch.setattr(distribution, "run", lambda *args, **kwargs: "dev-jev")
    assert distribution._smoke_use("node", tmp_path / "cli", tmp_path) == 1


def test_smoke_combines_phase_counts(tmp_path, monkeypatch):
    monkeypatch.setattr(distribution.shutil, "which", lambda _: "/usr/bin/node")
    monkeypatch.setattr(distribution, "run", lambda *args, **kwargs: "alpha beta")
    monkeypatch.setattr(distribution, "SKILLS", ("alpha", "beta"))
    monkeypatch.setattr(distribution, "_smoke_selections", lambda *args: 2)
    monkeypatch.setattr(distribution, "_smoke_hosts", lambda *args: 4)
    monkeypatch.setattr(distribution, "_smoke_use", lambda *args: 1)
    assert distribution.smoke(tmp_path / "cli", tmp_path, {}) == 8


def test_prepare_and_modify_update_source(tmp_path, monkeypatch):
    env = {}
    monkeypatch.setattr(distribution, "run", lambda *args, **kwargs: "")
    monkeypatch.setattr(distribution, "commit_fixture", lambda *args: None)
    source, url = distribution._prepare_update_source(tmp_path, env)
    assert source.is_dir()
    assert url == "https://skills-fixture.invalid/fixtures/source.git"
    assert env["GIT_CONFIG_VALUE_0"] == url
    obsolete = source / distribution.SKILLS[0] / "references/obsolete-fixture.md"
    assert obsolete.exists()
    distribution._modify_update_source(source, env)
    assert not obsolete.exists()
    for name in distribution.SKILLS:
        assert (source / name / "references/update-fixture.md").exists()
    helpers = [name for name in distribution.SKILLS if (source / name / "scripts").is_dir()]
    assert helpers
    assert (source / helpers[0] / "scripts/update_fixture.py").exists()


def test_add_and_update_skills_commands(tmp_path, monkeypatch):
    calls = []

    def record(argv, cwd, env, *, timeout=120):
        calls.append(argv)
        return ""

    monkeypatch.setattr(distribution, "run", record)
    distribution._add_skills("node", tmp_path / "cli", tmp_path, {}, ["alpha"], "url", ["-g"], ["--copy"])
    assert calls[-1] == [
        "node", str(tmp_path / "cli"), "add", "url", "--skill", "alpha",
        "-a", "codex", "-y", "-g", "--copy",
    ]

    monkeypatch.setattr(distribution, "run", lambda *args, **kwargs: "ok")
    assert distribution._update_skills("node", tmp_path / "cli", tmp_path, {}, ["alpha"], "global") == "ok"

    monkeypatch.setattr(distribution, "run", lambda *args, **kwargs: "Failed")
    with pytest.raises(RuntimeError):
        distribution._update_skills("node", tmp_path / "cli", tmp_path, {}, ["alpha"], "project")


def test_assert_first_update_detects_only_requested_changes(tmp_path):
    installed = tmp_path / "installed"
    for name in distribution.SKILLS:
        _write_skill(installed, name)
    obsolete = installed / distribution.SKILLS[0] / "references/obsolete-fixture.md"
    obsolete.parent.mkdir(parents=True, exist_ok=True)
    obsolete.write_text("old", encoding="utf-8")
    before = {name: distribution.hash_folder(installed / name) for name in distribution.SKILLS}
    (installed / distribution.SKILLS[0] / "SKILL.md").write_text("changed", encoding="utf-8")
    obsolete.unlink()
    distribution._assert_first_update(installed, before, "output")


def test_assert_selected_update_checks_reference_and_helper(tmp_path, monkeypatch):
    installed = tmp_path / "installed"
    for name in distribution.SKILLS:
        _write_skill(installed, name)
    before = {name: distribution.hash_folder(installed / name) for name in distribution.SKILLS}
    first_updated = distribution.hash_folder(installed / distribution.SKILLS[0])
    selected = [distribution.SKILLS[1], distribution.SKILLS[2], *distribution.QDRANT_SKILLS]
    monkeypatch.setattr(distribution, "HELPERS", {distribution.SKILLS[1]: "helper.py"})
    for name in selected:
        reference = installed / name / "references/update-fixture.md"
        reference.parent.mkdir(parents=True, exist_ok=True)
        reference.write_text("new", encoding="utf-8")
    scripts = installed / distribution.SKILLS[1] / "scripts"
    scripts.mkdir()
    (scripts / "update_fixture.py").write_text("print('ok')", encoding="utf-8")
    distribution._assert_selected_update(installed, before, first_updated, selected)


def test_assert_pinned_update_keeps_content(tmp_path, monkeypatch):
    installed = tmp_path / "installed"
    _write_skill(installed, distribution.SKILLS[3])
    monkeypatch.setattr(distribution, "_add_skills", lambda *args: None)
    monkeypatch.setattr(distribution, "_update_skills", lambda *args: "ok")
    distribution._assert_pinned_update("node", tmp_path / "cli", tmp_path, {}, installed, "url", "project", [], [])


def test_assert_source_migration_updates_lock_and_preserves_others(tmp_path, monkeypatch):
    cwd = tmp_path / "base/project"
    cwd.mkdir(parents=True)
    source = tmp_path / "source"
    (source / distribution.SKILLS[3] / "references").mkdir(parents=True)
    installed = tmp_path / "installed"
    _write_skill(installed, distribution.SKILLS[0])
    _write_skill(installed, distribution.SKILLS[3])
    migration = installed / distribution.SKILLS[3] / "references/migration-fixture.md"
    migration.parent.mkdir()
    migration.write_text("new", encoding="utf-8")
    first_updated = distribution.hash_folder(installed / distribution.SKILLS[0])
    lock_path = cwd / "skills-lock.json"
    second_url = "https://skills-fixture.invalid/fixtures/migrated.git"
    lock_path.write_text(json.dumps({"skills": {distribution.SKILLS[3]: {"sourceUrl": second_url}}}), encoding="utf-8")
    monkeypatch.setattr(distribution, "run", lambda *args, **kwargs: "")
    monkeypatch.setattr(distribution, "commit_fixture", lambda *args: None)
    monkeypatch.setattr(distribution, "_add_skills", lambda *args: None)
    assert distribution._assert_source_migration(
        "node", cwd / "cli", cwd, {}, installed, first_updated, source, "project", [], []
    ) == second_url


def test_assert_qdrant_update_follows_source_rules(tmp_path, monkeypatch):
    installed = tmp_path / "installed"
    for name in distribution.SKILLS:
        _write_skill(installed, name)
    name = distribution.QDRANT_SKILLS[-1]
    reference = installed / name / "references/update-fixture.md"
    reference.parent.mkdir(parents=True, exist_ok=True)
    reference.write_text("new", encoding="utf-8")
    lock_path = tmp_path / "skills-lock.json"
    lock_path.write_text(json.dumps({"skills": {name: {"sourceUrl": "second"}}}), encoding="utf-8")
    monkeypatch.setattr(distribution, "_add_skills", lambda *args: None)
    monkeypatch.setattr(distribution, "_update_skills", lambda *args: "ok")
    distribution._assert_qdrant_update(
        "node", tmp_path / "cli", tmp_path, {}, installed, lock_path, "url", "second", "project", [], []
    )


def test_update_case_orchestrates_each_mode(tmp_path, monkeypatch):
    lock_path = tmp_path / "lock.json"
    monkeypatch.setattr(distribution, "isolated_env", lambda home: {"HOME": str(home)})
    monkeypatch.setattr(distribution, "_prepare_update_source", lambda base, env: (base / "source", "url"))
    monkeypatch.setattr(distribution, "_add_skills", lambda *args: None)
    monkeypatch.setattr(distribution, "_installed_folder", lambda *args: tmp_path / "installed")
    monkeypatch.setattr(distribution, "hash_folder", lambda path: "hash")
    monkeypatch.setattr(distribution, "_modify_update_source", lambda *args: None)
    monkeypatch.setattr(distribution, "_update_skills", lambda *args: "ok")
    monkeypatch.setattr(distribution, "_assert_first_update", lambda *args: None)
    monkeypatch.setattr(distribution, "_assert_selected_update", lambda *args: None)
    monkeypatch.setattr(distribution, "_assert_pinned_update", lambda *args: None)
    monkeypatch.setattr(distribution, "_assert_source_migration", lambda *args: "second")
    monkeypatch.setattr(distribution, "_assert_qdrant_update", lambda *args: None)
    monkeypatch.setattr(distribution, "_lock_path", lambda *args: lock_path)
    monkeypatch.setattr(distribution, "verify_package", lambda *args: None)
    assert distribution._update_case("node", tmp_path / "cli", tmp_path, "project", False) == 9
    assert distribution._update_case("node", tmp_path / "cli", tmp_path, "global", True) == 9


def test_update_tests_runs_all_scopes(tmp_path, monkeypatch):
    monkeypatch.setattr(distribution.shutil, "which", lambda _: "/usr/bin/node")
    monkeypatch.setattr(distribution, "_update_case", lambda *args: 9)
    assert distribution.update_tests(tmp_path / "cli", tmp_path) == 36
