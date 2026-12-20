"""Acceptance gates must fail closed on missing/skipped runtime tests."""

import json
import sys
from pathlib import Path
from subprocess import CompletedProcess

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_test_report import validate_report  # noqa: E402


def _active_lock_requirements(lock: str) -> set[str]:
    requirements = set()
    for line in lock.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        requirement = line.split("#", 1)[0].split("\\", 1)[0].split(";", 1)[0].strip()
        if requirement:
            requirements.add(requirement)
    return requirements


@pytest.mark.parametrize(
    "xml",
    [
        "<testsuites/>",
        '<testsuite><testcase name="fixture"><skipped/></testcase></testsuite>',
        '<testsuite><testcase name="fixture"><failure/></testcase></testsuite>',
        '<testsuite><testcase name="fixture"><error/></testcase></testsuite>',
    ],
)
def test_unverified_acceptance_is_rejected(tmp_path, xml):
    path = tmp_path / "results.xml"
    path.write_text(xml, encoding="utf-8")
    with pytest.raises(ValueError):
        validate_report(path, 1)


def test_successful_acceptance(tmp_path):
    path = tmp_path / "results.xml"
    path.write_text(
        '<testsuites><testsuite><testcase name="fixture"/></testsuite></testsuites>',
        encoding="utf-8",
    )
    validate_report(path, 1)
    with pytest.raises(ValueError):
        validate_report(path, 2)


def test_active_lock_requirement_ignores_comments():
    lock = "\n".join(
        [
            "# hermes-plugin-qdrant-memory==0.6.0",
            "hermes-plugin-qdrant-memory==0.6.1 \\",
            "    # via requirements.in",
        ]
    )
    requirements = _active_lock_requirements(lock)
    assert "hermes-plugin-qdrant-memory==0.6.1" in requirements
    assert "hermes-plugin-qdrant-memory==0.6.0" not in requirements


def test_runtime_ci_is_required_pinned_and_opted_in():
    workflow = yaml.safe_load(
        (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    )
    if "on" not in workflow and True in workflow:
        workflow["on"] = workflow.pop(True)
    jobs = workflow["jobs"]
    runtime_version_input = workflow["on"]["workflow_dispatch"]["inputs"][
        "qdrant_runtime_probe_version"
    ]
    assert runtime_version_input == {
        "description": "Optional exact hash-locked Runtime compatibility probe; the required lane always uses 0.8.1",
        "required": False,
        "default": "none",
        "type": "choice",
        "options": [
            "none",
            "0.6.0",
            "0.6.1",
            "0.6.2",
            "0.7.0",
            "0.7.1",
            "0.7.2",
            "0.7.3",
            "0.8.0",
            "0.8.1",
        ],
    }
    runtime = jobs["qdrant-e2e"]
    assert set(runtime["strategy"]["matrix"]["os"]) == {
        "ubuntu-latest",
        "windows-latest",
    }
    runtime_macos = jobs["qdrant-e2e-macos"]
    assert "strategy" not in runtime_macos
    assert "macos-latest" in runtime_macos["name"]
    assert runtime_macos["runs-on"] == "macos-26-intel"
    assert "matrix." not in str(runtime_macos)
    assert "scope" in runtime_macos["needs"]
    assert "needs.scope.outputs.full" in runtime_macos["if"]
    refs = {
        step["with"]["repository"]: step["with"]["ref"]
        for step in runtime["steps"]
        if "repository" in step.get("with", {})
    }
    assert refs == {
        "cnkang/hermes-agent": "4787e4d56fc8d9265d4c7d3c0fe5accee86b4078",
        "cnkang/hermes-plugin-qdrant-memory": "c85d2bce788b117dddd854bb124971f7de8e564c",
    }
    execution = next(
        step for step in runtime["steps"] if "--junitxml" in step.get("run", "")
    )
    assert (
        "not writer_busy_callbacks_fail_safely_then_same_instance_recovers"
        in execution["run"]
    )
    assert execution["env"]["QDRANT_RUNTIME_E2E"] == "1"
    assert execution["env"]["HERMES_SKILL_HOST_ROOT"]
    assert execution["env"]["QDRANT_MEMORY_PLUGIN_ROOT"]
    assert any(
        "check_test_report.py" in step.get("run", "")
        and "--minimum-tests 5" in step["run"]
        for step in runtime["steps"]
    )
    assert any(
        "check_test_report.py" in step.get("run", "")
        and "--minimum-tests 25" in step["run"]
        for step in jobs["qdrant-contract"]["steps"]
    )
    current = jobs["qdrant-current-runtime-e2e"]
    assert set(current["strategy"]["matrix"]["os"]) == {
        "ubuntu-latest",
        "windows-latest",
    }
    current_macos = jobs["qdrant-current-runtime-e2e-macos"]
    assert "strategy" not in current_macos
    assert "macos-latest" in current_macos["name"]
    assert current_macos["runs-on"] == "xcode-27"
    assert "matrix." not in str(current_macos)
    assert "scope" in current_macos["needs"]
    assert "needs.scope.outputs.native" in current_macos["if"]
    current_refs = {
        step["with"]["repository"]: step["with"]["ref"]
        for step in current["steps"]
        if "repository" in step.get("with", {})
    }
    assert current_refs == {
        "NousResearch/hermes-agent": "0d1146454c1f98757ec420f14ab480c29dc8367e"
    }
    assert any(
        "--require-hashes" in step.get("run", "")
        and "requirements-current-runtime-ci.txt" in step.get("run", "")
        for step in current["steps"]
    )
    lock = (ROOT / ".github/requirements-current-runtime-ci.txt").read_text(
        encoding="utf-8"
    )
    active_runtime_pins = sorted(
        requirement
        for requirement in _active_lock_requirements(lock)
        if requirement.startswith("hermes-plugin-qdrant-memory")
    )
    assert active_runtime_pins == ["hermes-plugin-qdrant-memory==0.8.1"]
    expected_runtime_wheels = {
        "0.6.0": "484a3cdd45ee5ecff92b76be062046597a7fcf9e58ad9667a993a80b77ef6a15",
        "0.6.1": "5ad7835f454789c1bcb48d877a303ebb6f95e6084ab62d0ecaf50e4f44d26cc9",
        "0.6.2": "4606d1529092104d5594866032c61a02376c127f2ffc483c0442a7549b40c264",
        "0.7.0": "931737e5ce30e5e708144a3fe88622f1daedbe233006c8b6a736623f72511ffa",
        "0.7.1": "0cbb7ed46dbe1eac191e51e076601c2744dc21dd108db03bf17e357b60aea75a",
        "0.7.2": "c0e5e82dc11eccff7f67ceaaa40caaa8df6396b14fbad7f55ceb116b6cf9efb9",
        "0.7.3": "ae41d7f7be6058f262e727e205914a81df4531a1a926226c79fd134a150e46ed",
        "0.8.0": "fa6c37c07a83f7dfd1f83f590976f8cbe311bbe9215ff99db65b2f5fca89a15b",
        "0.8.1": "32aa47ae617e0371e593e25413584b8610cb84ff6db825aafed1f229f83be603",
    }
    for version, digest in expected_runtime_wheels.items():
        wheel_lock = (
            ROOT
            / f".github/runtime-wheel-locks/requirements-runtime-qdrant-memory-{version}.txt"
        )
        contents = wheel_lock.read_text(encoding="utf-8")
        assert f"hermes-plugin-qdrant-memory=={version}" in _active_lock_requirements(
            contents
        )
        assert f"--hash=sha256:{digest}" in contents
    assert current["name"].startswith(
        "Hermes Hub and disposable Qdrant E2E (Runtime 0.8.1,"
    )
    selected_runtime = next(
        step
        for step in current["steps"]
        if step.get("name") == "Install current hash-locked Runtime wheel"
    )
    assert "requirements-runtime-qdrant-memory-0.8.1.txt" in selected_runtime["run"]
    assert "--require-hashes" in selected_runtime["run"]
    assert "--no-deps" in selected_runtime["run"]
    resolve_runtime = next(
        step
        for step in current["steps"]
        if step.get("name") == "Resolve installed Runtime plugin package"
    )
    assert "importlib.metadata.version" in resolve_runtime["run"]
    assert "actual != expected" in resolve_runtime["run"]
    assert any(
        "qdrant_memory.__file__" in step.get("run", "")
        and "GITHUB_ENV" in step.get("run", "")
        for step in current["steps"]
    )
    assert any(
        "Path('reports').mkdir" in step.get("run", "") for step in current["steps"]
    )
    current_execution = next(
        step
        for step in current["steps"]
        if "tests/test_qdrant_runtime_e2e.py" in step.get("run", "")
    )
    assert "-k " not in current_execution["run"]
    assert "tests/test_hermes_skill_paths.py" in current_execution["run"]
    assert "--junitxml=reports/current-runtime-e2e.xml" in current_execution["run"]
    assert current_execution["env"]["QDRANT_RUNTIME_E2E"] == "1"
    assert current_execution["env"]["HERMES_SKILL_HOST_ROOT"]
    assert any(
        "current-runtime-e2e.xml --minimum-tests 6" in step.get("run", "")
        for step in current["steps"]
    )

    probe = jobs["qdrant-runtime-probe"]
    assert (
        probe["name"] == "Optional Runtime compatibility probe (manual dispatch only)"
    )
    assert (
        probe["if"]
        == "github.event_name == 'workflow_dispatch' && inputs.qdrant_runtime_probe_version != 'none'"
    )
    assert set(probe["steps"][1]["with"].keys()) == {
        "repository",
        "ref",
        "path",
        "persist-credentials",
    }
    probe_install = next(
        step
        for step in probe["steps"]
        if step.get("name") == "Install selected hash-locked Runtime wheel"
    )
    assert (
        probe_install["env"]["QDRANT_RUNTIME_VERSION"]
        == "${{ inputs.qdrant_runtime_probe_version }}"
    )
    assert "0.6.0|0.6.1|0.6.2|0.7.0|0.7.1|0.7.2|0.7.3|0.8.0|0.8.1" in probe_install["run"]
    assert (
        "requirements-runtime-qdrant-memory-${QDRANT_RUNTIME_VERSION}.txt"
        in probe_install["run"]
    )
    assert "--require-hashes" in probe_install["run"]
    assert "--no-deps" in probe_install["run"]
    assert set(jobs["required-checks"]["needs"]) == {
        "scope",
        "packages",
        "packages-macos",
        "distribution",
        "distribution-macos",
        "qdrant-contract",
        "qdrant-e2e",
        "qdrant-e2e-macos",
        "qdrant-current-runtime-e2e",
        "qdrant-current-runtime-e2e-macos",
        "pi-host",
        "pi-host-macos",
        "qdrant-standalone",
        "qdrant-standalone-macos",
        "sonarcloud",
        "workflow-security",
        "secret-scan",
        "dependency-review",
    }
    assert "qdrant-runtime-probe" not in jobs["required-checks"]["needs"]
    assert jobs["required-checks"]["if"] == "always()"


def test_pi_host_is_locked_required_and_rejects_skips():
    import json

    jobs = yaml.safe_load(
        (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    )["jobs"]
    pi = jobs["pi-host"]
    assert set(pi["strategy"]["matrix"]["os"]) == {"ubuntu-latest", "windows-latest"}
    pi_macos = jobs["pi-host-macos"]
    assert "strategy" not in pi_macos
    assert "macos-latest" in pi_macos["name"]
    assert pi_macos["runs-on"] == "macos-26-intel"
    assert "matrix." not in str(pi_macos)
    assert "scope" in pi_macos["needs"]
    assert "needs.scope.outputs.full" in pi_macos["if"]
    assert any(
        "npm ci" in step.get("run", "") and "--ignore-scripts" in step["run"]
        for step in pi["steps"]
    )
    assert any(
        "check_test_report.py" in step.get("run", "")
        and "--minimum-tests 14" in step["run"]
        for step in pi["steps"]
    )
    directory = ROOT / "tests/agent-hosts/pi"
    package = json.loads((directory / "package.json").read_text(encoding="utf-8"))
    lock = json.loads((directory / "package-lock.json").read_text(encoding="utf-8"))
    name = "@earendil-works/pi-coding-agent"
    assert package["devDependencies"][name] == "1.1.0"
    assert package["overrides"]["undici"] == "8.12.3"
    assert lock["packages"][f"node_modules/{name}"]["version"] == "1.1.0"
    assert lock["packages"][f"node_modules/{name}"]["integrity"].startswith("sha512-")
    assert lock["packages"]["node_modules/undici"]["version"] == "8.12.3"
    assert (directory / ".npmrc").read_text(
        encoding="utf-8"
    ).strip() == "ignore-scripts=true"


_PI_TOOLS = [
    "qdrant_memory_search",
    "qdrant_memory_add",
    "qdrant_memory_update",
    "qdrant_memory_delete",
]
# Shapes recorded from real disposable runs of Pi 1.1.0/1.10.0 `mcp list --json` and OpenCode 2.5.1 `api mcp.list`.
_PI_SERVER = {
    "name": "qdrant-memory",
    "scope": "global",
    "source": "/tmp/pi-agent/mcp.json",
    "enabled": True,
    "exposure": "codemode",
    "transport": "/tmp/bin/qdrant-memory --home /tmp/profile mcp",
    "state": "connected",
    "tools": _PI_TOOLS,
}
_OPENCODE_SERVER = {"name": "qdrant-memory", "status": {"status": "connected"}}


def _legacy_pi_accepts(stdout):
    """The replaced stdout-substring check; every historical negative must have passed it."""
    return all(
        "qdrant_memory_" + operation in stdout
        for operation in ("search", "add", "update", "delete")
    )


def _legacy_opencode_accepts(stdout):
    """The replaced stdout-substring check; every historical negative must have passed it."""
    return "qdrant-memory" in stdout and "connected" in stdout.lower()


def _pi(*servers, errors=(), **extra):
    return json.dumps({"servers": list(servers), "errors": list(errors), **extra})


def _opencode(*rows, **extra):
    return json.dumps(
        {"location": {"directory": "/tmp/home"}, "data": list(rows), **extra}
    )


def _opencode_result(stdout, returncode=0):
    return CompletedProcess(["opencode", "api", "mcp.list"], returncode, stdout, "")


def test_opencode_connection_requires_one_named_connected_server():
    from test_local_agent_mcp import _assert_opencode_connection

    target = _OPENCODE_SERVER
    other = {**target, "name": "qdrant-memory-old"}
    disconnected = {**target, "status": {"status": "disconnected"}}
    _assert_opencode_connection(_opencode_result(_opencode(target)))
    historical = (
        "qdrant-memory connected\n",
        _opencode(disconnected),
        _opencode(other),
        _opencode(target, disconnected),
        _opencode(other, target),
        _opencode({**target, "status": {"status": "failed"}}, other),
        _opencode({**target, "error": "refused"}),
        _opencode({**target, "status": {"status": "connected", "error": "failed"}}),
        _opencode(target, errors=["failed"]),
        '{"data": [], "data": [' + json.dumps(target) + "]}",
        _opencode({"name": "qdrant-memory", "status": "connected"}),
    )
    for stdout in historical:
        assert _legacy_opencode_accepts(stdout), stdout
        result = _opencode_result(stdout)
        with pytest.raises(AssertionError):
            _assert_opencode_connection(result)
    for invalid in (
        _opencode_result(_opencode(target), returncode=1),
        # OpenCode reports a disconnected server as "disabled".
        _opencode_result(_opencode({**target, "status": {"status": "disabled"}})),
        _opencode_result(""),
        _opencode_result("[]"),
        _opencode_result('{"data": ['),
        _opencode_result(json.dumps({"location": {}})),
        _opencode_result(_opencode("qdrant-memory")),
    ):
        with pytest.raises(AssertionError):
            _assert_opencode_connection(invalid)


def _assert_pi_stdout(stdout):
    from test_local_agent_mcp import _assert_pi_inventory, _inventory_json

    _assert_pi_inventory(_inventory_json(stdout))


def test_pi_inventory_rejects_false_positives():
    from test_local_agent_mcp import _assert_pi_inventory, _inventory_json

    tools = _PI_TOOLS
    server = _PI_SERVER
    _assert_pi_inventory(_inventory_json(_pi(server)))
    with pytest.raises(AssertionError, match="duplicate inventory key"):
        _inventory_json(
            '{"servers": [{"state": "disconnected", "state": "connected"}]}'
        )
    broken = {
        **server,
        "name": "qdrant-memory-broken",
        "transport": "/tmp/missing mcp",
        "state": "failed",
        "tools": [],
        "error": "spawn /tmp/missing ENOENT",
    }
    historical = (
        # Pi's text listing names every tool, but it is not a structured inventory.
        "qdrant-memory: connected, 4 tools (codemode, global)\n"
        "  tools: qdrant_memory_search, qdrant_memory_add, qdrant_memory_update, qdrant_memory_delete\n",
        _pi(server, broken),
        _pi(server, server),
        _pi({**server, "name": "qdrant-memory-old"}),
        _pi({**server, "name": "other"}),
        _pi({**server, "enabled": False}),
        _pi({**server, "enabled": "true"}),
        _pi({**server, "state": "disconnected"}),
        _pi({**server, "state": "failed"}),
        _pi({**server, "error": "failed"}),
        _pi({**server, "errors": ["failed"]}),
        _pi(server, error="failed"),
        _pi(server, errors=["server failed"]),
        _pi({**server, "tools": tools[:-1]}, errors=["missing qdrant_memory_delete"]),
        _pi({**server, "tools": tools[:-1] + ["qdrant_memory_delete_all"]}),
        _pi({**server, "tools": tools + [tools[0]]}),
        _pi({**server, "tools": tools + ["unexpected"]}),
        _pi({**server, "tools": dict.fromkeys(tools)}),
        _pi({**server, "tools": [{"name": t} for t in tools]}),
        '{"servers": [{"state": "failed", '
        + json.dumps(server)[1:]
        + '], "errors": []}',
    )
    for stdout in historical:
        assert _legacy_pi_accepts(stdout), stdout
        with pytest.raises(AssertionError):
            _assert_pi_stdout(stdout)
    for stdout in ("", "[]", '{"servers": [', _pi(), json.dumps({"servers": [server]})):
        with pytest.raises(AssertionError):
            _assert_pi_stdout(stdout)


def test_codex_inventory_requires_the_exact_named_tools():
    from test_local_agent_mcp import CANONICAL_TOOLS, _assert_codex_inventory

    # Codex 0.170.0/0.177.4 `mcpServerStatus/list` keys tools by name.
    tools = {name: {"name": name} for name in CANONICAL_TOOLS}
    server = {
        "name": "qdrant-memory",
        "runtimeStatus": "connected",
        "toolsError": None,
        "tools": tools,
    }
    _assert_codex_inventory({"data": [server], "nextCursor": None})
    renamed = {
        **{name: tools[name] for name in CANONICAL_TOOLS[:3]},
        "qdrant_memory_delete_all": {},
    }
    for invalid in (
        {
            "data": [{**server, "tools": renamed}]
        },  # The replaced len()==4 check accepted this.
        {"data": [{**server, "name": "qdrant-memory-old"}]},
        {"data": [server, server]},
        {"data": [{**server, "runtimeStatus": "failed"}]},
        {"data": [{**server, "toolsError": "list failed"}]},
        {"data": [{**server, "tools": list(tools)}]},
        {"data": []},
        {},
    ):
        with pytest.raises(AssertionError):
            _assert_codex_inventory(invalid)


def test_standalone_acceptance_has_no_hermes_checkout_and_rejects_skips():
    jobs = yaml.safe_load(
        (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    )["jobs"]
    job = jobs["qdrant-standalone"]
    assert set(job["strategy"]["matrix"]["os"]) == {"ubuntu-latest", "windows-latest"}
    mac_job = jobs["qdrant-standalone-macos"]
    assert "strategy" not in mac_job
    assert "macos-latest" in mac_job["name"]
    assert mac_job["runs-on"] == "xcode-27"
    assert "matrix." not in str(mac_job)
    assert "mcp>=2,<3" in str(mac_job)
    assert any(
        "requirements-standalone-mcp2-ci.txt" in step.get("run", "")
        for step in mac_job["steps"]
    )
    assert "scope" in mac_job["needs"]
    assert "needs.scope.outputs.native" in mac_job["if"]
    checkouts = [
        step["with"] for step in job["steps"] if "repository" in step.get("with", {})
    ]
    assert {sdk["requirement"] for sdk in job["strategy"]["matrix"]["mcp"]} == {
        "mcp>=1.30,<2",
        "mcp>=2,<3",
    }
    assert len(checkouts) == 1
    assert checkouts[0]["repository"] == "cnkang/hermes-plugin-qdrant-memory"
    import re

    assert re.fullmatch(r"[0-9a-f]{40}", checkouts[0]["ref"])
    assert checkouts[0]["ref"] in (
        ROOT / "qdrant-memory/references/runtime.md"
    ).read_text(encoding="utf-8")
    for document in ("README.md", "README_zh-CN.md"):
        assert "hermes-plugin-qdrant-memory[mcp]==0.8.1" in (ROOT / document).read_text(
            encoding="utf-8"
        )
    assert "hermes-plugin-qdrant-memory[mcp]==0.2.2" in (
        ROOT / "qdrant-memory/references/runtime.md"
    ).read_text(encoding="utf-8")
    assert any("[mcp]" in step.get("run", "") for step in job["steps"])
    assert any("tests/standalone" in step.get("run", "") for step in job["steps"])
    assert any(
        "check_test_report.py" in step.get("run", "")
        and "--minimum-tests 27" in step["run"]
        for step in job["steps"]
    )
    assert any(
        "test_installed_pi_discovers_scoped_mcp" in step.get("run", "")
        for step in job["steps"]
    )
    assert any(
        "pi-mcp.xml --minimum-tests 1" in step.get("run", "") for step in job["steps"]
    )
    assert any(
        "test_shared_memory_mcp.py" in step.get("run", "") for step in job["steps"]
    )
    assert any(
        "shared-memory.xml --minimum-tests 1" in step.get("run", "")
        for step in job["steps"]
    )
    installer = next(
        step
        for step in job["steps"]
        if "test_skill_runtime_install.py" in step.get("run", "")
    )
    assert "if" not in installer
    assert installer["env"]["QDRANT_SKILL_INSTALL_E2E"] == "1"
    assert installer["env"]["QDRANT_SKILL_INSTALL_DEFAULT_VERSION"] == "0.8.1"
    assert (
        installer["env"]["QDRANT_SKILL_MCP_REQUIREMENT"]
        == "${{ matrix.mcp.requirement }}"
    )
    assert installer["env"]["QDRANT_SKILL_INSTALL_REVISION"] == checkouts[0]["ref"]
    assert (
        installer["env"]["QDRANT_SKILLS_SOURCE"]
        == "https://github.com/${{ github.event.pull_request.head.repo.full_name || github.repository }}/tree/${{ github.event.pull_request.head.sha || github.sha }}"
    )
    gate = next(
        step
        for step in job["steps"]
        if step.get("name") == "Reject skipped installation acceptance"
    )
    assert "if" not in gate
