"""Platform scope policy must fail closed and skip native work only for safe changes."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "ci_platform_scope.py"


def _load():
    spec = importlib.util.spec_from_file_location("ci_platform_scope", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_markdown_and_generic_tests_do_not_need_native_platform():
    module = _load()
    assert (
        module.classify("skills", ["qdrant-memory/SKILL.md", "README.md", "docs/ci.md"])
        is False
    )
    assert module.classify("skills", ["tests/test_markdown_style.py"]) is False


@pytest.mark.parametrize(
    "files",
    [
        ["qdrant-memory/scripts/install_runtime.py"],
        ["tests/test_installer_native_acl.py"],
        ["tests/test_install_runtime_versions.py"],
        [".github/workflows/validate.yml"],
        [".github/requirements-ci-3.14.txt"],
        [".github/requirements-ci-3.15.txt"],
        [".github/requirements-ci-3.15.in"],
        [".github/scripts/ci_platform_scope.py"],
        ["tests/test_ci_acceptance.py"],
        ["unknown/new-file"],
        [],
    ],
)
def test_native_or_unknown_changes_fail_closed(files):
    module = _load()
    assert module.classify("skills", files) is True


def test_main_cli_fails_closed_when_git_diff_is_unavailable(tmp_path, capsys):
    module = _load()
    assert (
        module.main(
            [
                "--profile",
                "skills",
                "--repo",
                str(tmp_path),
                "--base",
                "bad",
                "--head",
                "bad",
            ]
        )
        == 0
    )
    assert capsys.readouterr().out.strip() == "true"


def test_validate_workflow_consults_the_trusted_scope_before_macos_jobs():
    import yaml

    workflow = yaml.safe_load(
        (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    )
    assert "scope" in workflow["jobs"]
    for job_name in (
        "packages",
        "qdrant-e2e",
        "qdrant-current-runtime-e2e",
        "pi-host",
        "distribution",
        "qdrant-standalone",
    ):
        generic = workflow["jobs"][job_name]
        assert not any(os.startswith("macos-") for os in generic["strategy"]["matrix"]["os"]), job_name
        assert "if" not in generic, job_name
        mac = workflow["jobs"][f"{job_name}-macos"]
        assert "scope" in mac.get("needs", []), job_name
        assert "needs.scope.outputs" in mac["if"], job_name
        assert "strategy" not in mac, job_name
        assert "macos-latest" in mac["name"], job_name
        expected_runner = (
            "xcode-27"
            if job_name in {"qdrant-current-runtime-e2e", "qdrant-standalone"}
            else "macos-26-intel"
        )
        assert mac["runs-on"] == expected_runner, job_name
        assert "matrix." not in str(mac), job_name
    scope_steps = workflow["jobs"]["scope"]["steps"]
    assert any("ci_platform_scope.py" in step.get("run", "") for step in scope_steps)
    packages = workflow["jobs"]["packages"]["strategy"]["matrix"]["python"]
    assert packages == ["3.10", "3.15"]
    lock = ROOT / ".github" / "requirements-ci-3.15.txt"
    assert lock.is_file()
    lock_text = lock.read_text(encoding="utf-8")
    assert "PyYAML==6.0.4" in lock_text or "pyyaml==6.0.4" in lock_text
    assert "--hash=sha256:" in lock_text
