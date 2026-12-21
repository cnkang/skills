#!/usr/bin/env python3
"""Real skills CLI installation/update tests in disposable home/project directories."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from validate_skills import LEGACY_SKILLS, QDRANT_SKILLS, SKILLS, validate_skill

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_LOCAL_APP_DATA = "AppData/Local"
# Effective install directories (project, global) in disposable profiles.
AGENTS = {
    "codex": (".agents/skills", ".agents/skills"),
    "claude-code": (".claude/skills", ".claude/skills"),
    "opencode": (".agents/skills", ".agents/skills"),
    "cursor": (".agents/skills", ".agents/skills"),
    "gemini-cli": (".agents/skills", ".agents/skills"),
    "kiro-cli": (".kiro/skills", ".kiro/skills"),
    "kimi-code-cli": (".agents/skills", ".agents/skills"),
    "qwen-code": (".qwen/skills", ".qwen/skills"),
    "hermes-agent": (".hermes/skills", ".hermes/skills"),
}
# skills 1.12 adopted universal paths for these hosts. Hermes still uses
# its own global directory (vercel-labs/skills#3126).
UNIVERSAL_HOST_PATHS = {
    "kiro-cli": (".agents/skills", ".agents/skills"),
    "qwen-code": (".agents/skills", ".agents/skills"),
    "hermes-agent": (".agents/skills", ".hermes/skills"),
}
HELPERS = {
    "qdrant-memory": "install_runtime.py",
    "conventional-commit-batcher": "validate_conventional_commit.py",
    "dev-jev": "telemetry.py",
    "repository-quality-gate-fixer": "repo_quality_probe.py",
    "sonarcloud-link-inspector": "inspect_sonarcloud_link.py",
}


def isolated_env(home: Path) -> dict[str, str]:
    # Do not forward tokens, Git credentials, runtime agent identity or user config.
    keys = ("PATH", "SystemRoot", "SYSTEMROOT", "COMSPEC", "PATHEXT", "TEMP", "TMP", "LANG", "LC_ALL")
    env = {key: os.environ[key] for key in keys if key in os.environ}
    home.mkdir(parents=True, exist_ok=True)
    # An absolute empty file, not os.devnull: skills 1.11.0 resolves a relative
    # GIT_CONFIG_GLOBAL against its cwd, turning Windows "nul" into "<cwd>\\nul".
    empty_git_config = (home / "empty.gitconfig").resolve()
    empty_git_config.touch()
    env.update({"HOME": str(home), "USERPROFILE": str(home), "XDG_CONFIG_HOME": str(home / ".config"), "XDG_STATE_HOME": str(home / ".local/state"), "APPDATA": str(home / "AppData/Roaming"), "LOCALAPPDATA": str(home / WINDOWS_LOCAL_APP_DATA), "GIT_CONFIG_GLOBAL": str(empty_git_config), "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "DO_NOT_TRACK": "1", "DISABLE_TELEMETRY": "1", "CI": "1", "NO_COLOR": "1", "PYTHONDONTWRITEBYTECODE": "1"})
    return env


def run(argv: list[str], cwd: Path, env: dict[str, str], *, timeout: int = 120) -> str:
    result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if result.returncode:
        raise RuntimeError(f"Command failed: {argv[:4]}\n{result.stdout[-3000:]}\n{result.stderr[-1000:]}")
    return result.stdout


def resolve_cli(version: str, temp: Path) -> Path:
    if not re.fullmatch(r"latest|\d+\.\d+\.\d+", version):
        raise ValueError("Use a released CLI version or latest")
    env = isolated_env(temp / "bootstrap-home")
    env["npm_config_cache"] = str(temp / "npm-cache")
    command = ["npm", "exec", "--yes", f"--package=skills@{version}", "--", sys.executable, "-c", "import os,shutil; print(os.path.realpath(shutil.which('skills')))"]
    if os.name == "nt":
        command = ["cmd", "/d", "/c", *command]
    path = Path(run(command, temp, env, timeout=240).strip().splitlines()[-1])
    cli = path if path.suffix == ".mjs" else path.parent.parent / "skills/bin/cli.mjs"
    if not cli.exists():
        raise RuntimeError("Could not resolve installed skills CLI")
    return cli


def hash_folder(folder: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            digest.update(path.relative_to(folder).as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()


def verify_package(folder: Path, env: dict[str, str], cwd: Path) -> None:
    errors = validate_skill(folder)
    if errors:
        raise AssertionError("\n".join(errors))
    if folder.name in HELPERS:
        run([sys.executable, str(folder / "scripts" / HELPERS[folder.name]), "--help"], cwd, env)
    if folder.name == "dev-jev":
        assert run([sys.executable, str(folder / "scripts/telemetry.py"), "mode"], cwd, env).strip() == "shadow"
    if folder.name == "repository-quality-gate-fixer":
        report = json.loads(run([sys.executable, str(folder / "scripts/repo_quality_probe.py"), str(cwd), "--json"], cwd, env))
        assert report["local_skills"] == []


def selection_cases() -> list[tuple[str, ...]]:
    """Preserve legacy exhaustive coverage; grow new coverage linearly."""
    legacy = [case for size in range(1, len(LEGACY_SKILLS) + 1)
              for case in itertools.combinations(LEGACY_SKILLS, size)]
    return legacy + [QDRANT_SKILLS, SKILLS] + [
        (name, *QDRANT_SKILLS) for name in LEGACY_SKILLS
    ]


def _host_paths(version: str, *, windows: bool) -> dict[str, tuple[str, str]]:
    # Use the resolved CLI version even when the requested npm tag is "latest".
    parts = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version)
    if parts is None:
        raise ValueError(f"Unexpected skills CLI version: {version!r}")
    if tuple(map(int, parts.groups())) < (1, 12, 0):
        return AGENTS
    paths = AGENTS | UNIVERSAL_HOST_PATHS
    if windows:
        # v1.12 also follows Hermes's Windows data-home convention.
        paths["hermes-agent"] = (".agents/skills", f"{WINDOWS_LOCAL_APP_DATA}/hermes/skills")
    return paths


def _host_folder(paths: tuple[str, str], global_scope: bool, cwd: Path, env: dict[str, str]) -> Path:
    """Return the expected install directory for one host and scope."""
    return Path(env["HOME"]) / paths[1] if global_scope else cwd / paths[0]


def _smoke_selections(node: str, cli: Path, temp: Path) -> int:
    for number, selected in enumerate(selection_cases()):
        base = temp / f"subset-{number}"
        cwd = base / "project"
        cwd.mkdir(parents=True)
        env = isolated_env(base / "home")
        run([node, str(cli), "add", str(ROOT), "--skill", *selected, "-a", "codex", "-y"], cwd, env)
        folder = cwd / ".agents/skills"
        assert {p.name for p in folder.iterdir() if (p / "SKILL.md").exists()} == set(selected)
        for name in selected:
            verify_package(folder / name, env, cwd)
        before = {name: hash_folder(folder / name) for name in selected}
        run([node, str(cli), "add", str(ROOT), "--skill", *selected, "-a", "codex", "-y"], cwd, env)
        assert before == {name: hash_folder(folder / name) for name in selected}
    print(f"PASS: {len(selection_cases())} selections and repeat installation (all 15 legacy subsets retained)", flush=True)
    return 2 * len(selection_cases())


def _smoke_host_case(
    node: str, cli: Path, paths: tuple[str, str], agent: str,
    global_scope: bool, copy: bool, temp: Path,
) -> None:
    base = temp / f"host-{agent}-{global_scope}-{copy}"
    cwd = base / "project"
    cwd.mkdir(parents=True)
    env = isolated_env(base / "home")
    flags = (["-g"] if global_scope else []) + (["--copy"] if copy else [])
    selected = (SKILLS[0], *QDRANT_SKILLS) if agent in {"codex", "hermes-agent"} else (SKILLS[0],)
    run([node, str(cli), "add", str(ROOT), "--skill", *selected, "-a", agent, "-y", *flags], cwd, env)
    folder = _host_folder(paths, global_scope, cwd, env)
    for name in selected:
        verify_package(folder / name, env, cwd)
    assert {p.name for p in folder.iterdir() if (p / "SKILL.md").exists()} == set(selected)


def _smoke_hosts(node: str, cli: Path, temp: Path, agents: dict[str, tuple[str, str]]) -> int:
    # Every named host/scope/method; Qdrant packages additionally on Codex/Hermes.
    for agent, paths in agents.items():
        for global_scope in (False, True):
            for copy in (False, True):
                _smoke_host_case(node, cli, paths, agent, global_scope, copy, temp)
        print(f"PASS: {agent} project/global symlink/copy package installation", flush=True)
    return len(agents) * 4


def _smoke_use(node: str, cli: Path, temp: Path) -> int:
    # Prompt output only: no host executable is started or persistent skill installed.
    base = temp / "use"
    cwd = base / "project"
    cwd.mkdir(parents=True)
    env = isolated_env(base / "home")
    prompt = run([node, str(cli), "use", str(ROOT), "--skill", "dev-jev"], cwd, env)
    assert "dev-jev" in prompt
    assert not (cwd / ".agents/skills").exists()
    assert not (Path(env["HOME"]) / ".agents/skills").exists()
    print("PASS: single-skill temporary use emits a prompt without persistent installation", flush=True)
    return 1


def smoke(cli: Path, temp: Path, agents: dict[str, tuple[str, str]]) -> int:
    node = shutil.which("node")
    assert node
    listing = run([node, str(cli), "add", str(ROOT), "--list"], temp, isolated_env(temp / "list-home"))
    assert all(name in listing for name in SKILLS)
    selections = _smoke_selections(node, cli, temp)
    hosts = _smoke_hosts(node, cli, temp, agents)
    use = _smoke_use(node, cli, temp)
    return 1 + selections + hosts + use


def commit_fixture(source: Path, env: dict[str, str]) -> None:
    run(["git", "add", "--all"], source, env)
    run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", "fixture update"], source, env)


def github_identifier_tests(cli: Path, temp: Path, hermes_paths: tuple[str, str]) -> int:
    """Exercise documented cnkang/skills syntax against unpublished local bytes."""
    base = temp / "github-identifier"
    cwd = base / "project"
    cwd.mkdir(parents=True)
    env = isolated_env(base / "home")
    preload = base / "offline-fetch.mjs"
    preload.write_text('globalThis.fetch = async () => new Response("fixture-only", {status: 404});\n')
    env["NODE_OPTIONS"] = "--import=" + preload.as_uri()
    source = base / "source"
    source.mkdir()
    for name in SKILLS:
        shutil.copytree(ROOT / name, source / name, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    run(["git", "init", "-b", "main"], source, env)
    commit_fixture(source, env)
    env.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.{source.as_uri()}.insteadOf",
                "GIT_CONFIG_VALUE_0": "https://github.com/cnkang/skills.git"})
    command = [shutil.which("node"), str(cli), "add", "cnkang/skills"]
    listing = run([*command, "--list"], cwd, env)
    assert all(name in listing for name in SKILLS)
    run([*command, "--skill", QDRANT_SKILLS[0], "-a", "hermes-agent", "-y"], cwd, env)
    run([*command, "--skill", *QDRANT_SKILLS, LEGACY_SKILLS[0], "-a", "hermes-agent", "-y"], cwd, env)
    installed = _host_folder(hermes_paths, False, cwd, env)
    assert {p.name for p in installed.iterdir() if (p / "SKILL.md").exists()} == {*QDRANT_SKILLS, LEGACY_SKILLS[0]}
    for name in QDRANT_SKILLS:
        verify_package(installed / name, env, cwd)
    print("PASS: documented GitHub identifier/list/single/group syntax with local Git transport", flush=True)
    return 3


def _prepare_update_source(base: Path, env: dict[str, str]) -> tuple[Path, str]:
    preload = base / "offline-fetch.mjs"
    preload.write_text('globalThis.fetch = async () => new Response("fixture-only", {status: 404});\n')
    env["NODE_OPTIONS"] = "--import=" + preload.as_uri()
    source = base / "source.git"
    source.mkdir()
    for name in SKILLS:
        shutil.copytree(ROOT / name, source / name, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    run(["git", "init", "-b", "main"], source, env)
    (source / SKILLS[0] / "references/obsolete-fixture.md").write_text("old reference\n")
    commit_fixture(source, env)
    run(["git", "tag", "fixture-v1"], source, env)
    # A Git URL and branch/ref semantics with no external service or credentials.
    url = "https://skills-fixture.invalid/fixtures/source.git"
    env.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.{source.as_uri()}.insteadOf", "GIT_CONFIG_VALUE_0": url})
    return source, url


def _modify_update_source(source: Path, env: dict[str, str]) -> None:
    # Change only references/scripts, never metadata.version: hash-based updates.
    for name in SKILLS:
        references = source / name / "references"
        references.mkdir(exist_ok=True)
        (references / "update-fixture.md").write_text("new reference\n")
        scripts = source / name / "scripts"
        if scripts.is_dir():
            (scripts / "update_fixture.py").write_text('print("new helper")\n')
    (source / SKILLS[0] / "references/obsolete-fixture.md").unlink()
    commit_fixture(source, env)


def _add_skills(node: str, cli: Path, cwd: Path, env: dict[str, str], names, origin: str, scope_flags, method) -> None:
    run([node, str(cli), "add", origin, "--skill", *names, "-a", "codex", "-y", *scope_flags, *method], cwd, env)


def _update_skills(node: str, cli: Path, cwd: Path, env: dict[str, str], names, scope: str) -> str:
    output = run([node, str(cli), "update", *names, "-g" if scope == "global" else "-p", "-y"], cwd, env)
    if "Failed" in output or "Cannot" in output or "could not" in output:
        raise RuntimeError(output)
    return output


def _installed_folder(cwd: Path, env: dict[str, str], scope: str) -> Path:
    if scope == "global":
        return Path(env["HOME"]) / ".agents/skills"
    return cwd / ".agents/skills"


def _lock_path(cwd: Path, env: dict[str, str], scope: str) -> Path:
    if scope == "global":
        return Path(env["XDG_STATE_HOME"]) / "skills/.skill-lock.json"
    return cwd / "skills-lock.json"


def _assert_first_update(installed: Path, before: dict[str, str], update_output: str) -> None:
    assert hash_folder(installed / SKILLS[0]) != before[SKILLS[0]], update_output
    assert not (installed / SKILLS[0] / "references/obsolete-fixture.md").exists()
    for name in SKILLS[1:]:
        assert hash_folder(installed / name) == before[name]


def _assert_selected_update(installed: Path, before: dict[str, str], first_updated: str, selected_update) -> None:
    assert hash_folder(installed / SKILLS[0]) == first_updated
    assert hash_folder(installed / SKILLS[3]) == before[SKILLS[3]]
    for name in selected_update:
        assert (installed / name / "references/update-fixture.md").exists()
        if name in HELPERS:
            assert (installed / name / "scripts/update_fixture.py").exists()
        else:
            assert not (installed / name / "scripts").exists()


def _assert_pinned_update(node, cli, cwd, env, installed, url, scope, scope_flags, method) -> None:
    # Pinned ref keeps old content; changing version cannot migrate source/ref.
    _add_skills(node, cli, cwd, env, [SKILLS[3]], url + "#fixture-v1", scope_flags, method)
    pinned = hash_folder(installed / SKILLS[3])
    _update_skills(node, cli, cwd, env, [SKILLS[3]], scope)
    assert hash_folder(installed / SKILLS[3]) == pinned


def _assert_source_migration(node, cli, cwd, env, installed, first_updated, source, scope, scope_flags, method) -> str:
    # A deliberate re-add migrates the source and leaves other skills intact.
    migrated = cwd.parent / "migrated.git"
    shutil.copytree(source, migrated, ignore=shutil.ignore_patterns(".git"))
    run(["git", "init", "-b", "main"], migrated, env)
    (migrated / SKILLS[3] / "references/migration-fixture.md").write_text("new source\n")
    commit_fixture(migrated, env)
    second_url = "https://skills-fixture.invalid/fixtures/migrated.git"
    env.update({"GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_1": f"url.{migrated.as_uri()}.insteadOf", "GIT_CONFIG_VALUE_1": second_url})
    _add_skills(node, cli, cwd, env, [SKILLS[3]], second_url, scope_flags, method)
    lock = json.loads(_lock_path(cwd, env, scope).read_text())
    assert lock["skills"][SKILLS[3]]["sourceUrl"] == second_url
    assert (installed / SKILLS[3] / "references/migration-fixture.md").exists()
    assert hash_folder(installed / SKILLS[0]) == first_updated
    return second_url


def _assert_qdrant_update(node, cli, cwd, env, installed, lock_path, url, second_url, scope, scope_flags, method) -> None:
    # The Qdrant package follows the same pinned/ref and source rules.
    name = QDRANT_SKILLS[-1]
    stable = {n: hash_folder(installed / n) for n in SKILLS if n != name}
    _add_skills(node, cli, cwd, env, [name], url + "#fixture-v1", scope_flags, method)
    pinned = hash_folder(installed / name)
    _update_skills(node, cli, cwd, env, [name], scope)
    assert hash_folder(installed / name) == pinned
    _add_skills(node, cli, cwd, env, [name], second_url, scope_flags, method)
    lock = json.loads(lock_path.read_text())
    assert lock["skills"][name]["sourceUrl"] == second_url
    assert (installed / name / "references/update-fixture.md").exists()
    assert stable == {n: hash_folder(installed / n) for n in stable}


def _update_case(node: str, cli: Path, temp: Path, scope: str, copy: bool) -> int:
    base = temp / f"update-{scope}-{copy}"
    cwd = base / "project"
    cwd.mkdir(parents=True)
    env = isolated_env(base / "home")
    source, url = _prepare_update_source(base, env)
    scope_flags = ["-g"] if scope == "global" else []
    method = ["--copy"] if copy else []
    _add_skills(node, cli, cwd, env, SKILLS, url, scope_flags, method)
    installed = _installed_folder(cwd, env, scope)
    before = {n: hash_folder(installed / n) for n in SKILLS}
    _modify_update_source(source, env)
    update_output = _update_skills(node, cli, cwd, env, [SKILLS[0]], scope)
    _assert_first_update(installed, before, update_output)
    first_updated = hash_folder(installed / SKILLS[0])
    selected_update = [SKILLS[1], SKILLS[2], *QDRANT_SKILLS]
    _update_skills(node, cli, cwd, env, selected_update, scope)
    _assert_selected_update(installed, before, first_updated, selected_update)
    _assert_pinned_update(node, cli, cwd, env, installed, url, scope, scope_flags, method)
    second_url = _assert_source_migration(
        node, cli, cwd, env, installed, first_updated, source, scope, scope_flags, method
    )
    _assert_qdrant_update(
        node, cli, cwd, env, installed, _lock_path(cwd, env, scope), url, second_url,
        scope, scope_flags, method,
    )
    for name in SKILLS:
        verify_package(installed / name, env, cwd)
    print(f"PASS: {scope} {'copy' if copy else 'symlink'} selective updates, hash changes, deletion, pinned ref and source migration", flush=True)
    return 9


def update_tests(cli: Path, temp: Path) -> int:
    node = shutil.which("node")
    assert node
    count = 0
    for scope in ("project", "global"):
        for copy in (False, True):
            count += _update_case(node, cli, temp, scope, copy)
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", type=Path, help="existing skills/bin/cli.mjs; skips npm bootstrap")
    parser.add_argument("--cli-version", default="1.7.0")
    parser.add_argument("--only", choices=["all", "install", "update"], default="all")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="skills-distribution-") as work:
        temp = Path(work)
        cli = args.cli.resolve() if args.cli else resolve_cli(args.cli_version, temp)
        env = isolated_env(temp / "version-home")
        version = run([shutil.which("node"), str(cli), "--version"], temp, env).strip()
        print(f"Python {sys.version.split()[0]}; Node {run(['node', '--version'], temp, env).strip()}; skills {version}", flush=True)
        commands = 0
        if args.only != "update":
            agents = _host_paths(version, windows=os.name == "nt")
            commands += smoke(cli, temp, agents) + github_identifier_tests(cli, temp, agents["hermes-agent"])
        if args.only != "install":
            commands += update_tests(cli, temp)
        print(f"PASS: {commands} real CLI install/use/update commands in isolated fixtures", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
