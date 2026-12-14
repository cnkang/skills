"""Opt-in installed agent acceptance; isolated profiles, no model/API calls."""
import importlib.util
import json
import os
from pathlib import Path
import queue
import shutil
import socket
import subprocess
import sysconfig
import threading

import pytest

CANONICAL_TOOLS = ["qdrant_memory_add", "qdrant_memory_delete", "qdrant_memory_search", "qdrant_memory_update"]

pytestmark = pytest.mark.skipif(os.environ.get("QDRANT_LOCAL_AGENTS") != "1", reason="installed CLI acceptance is opt-in")


@pytest.fixture
def backend_profile(tmp_path):
    root = Path(os.environ["QDRANT_STANDALONE_ROOT"])
    spec = importlib.util.spec_from_file_location("standalone_fixture", root / "tests/standalone/test_standalone.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    generator = module.profile.__wrapped__(tmp_path)
    try:
        profile = next(generator)
        module.command(profile, "init")
        home, env = profile
        for key in list(env):
            if any(word in key.upper() for word in ("TOKEN", "API_KEY", "AUTH", "PASSWORD")):
                env.pop(key)
        env.update(HOME=str(tmp_path), CODEX_HOME=str(tmp_path / "codex"),
                   XDG_CONFIG_HOME=str(tmp_path / "config"), XDG_DATA_HOME=str(tmp_path / "data"),
                   XDG_CACHE_HOME=str(tmp_path / "cache"))
        Path(env["CODEX_HOME"]).mkdir()
        executable = str(Path(sysconfig.get_path("scripts")) / ("qdrant-memory.exe" if os.name == "nt" else "qdrant-memory"))
        yield home, env, executable
    finally:
        try:
            next(generator)
        except StopIteration:
            pass



def test_installed_codex_discovers_and_calls_scoped_mcp(backend_profile):
    home, env, executable = backend_profile
    assert shutil.which("codex")
    subprocess.run(["codex", "mcp", "add", "qdrant-memory", "--", executable, "--home", str(home), "mcp"], env=env, cwd=home, check=True, capture_output=True, timeout=20)
    process = subprocess.Popen(["codex", "app-server", "--stdio"], env=env, cwd=home,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    messages = queue.Queue()
    def read():
        for line in process.stdout:
            try:
                messages.put(json.loads(line))
            except ValueError:
                pass
    threading.Thread(target=read, daemon=True).start()
    def rpc(identifier, method, params):
        process.stdin.write(json.dumps({"id": identifier, "method": method, "params": params}) + "\n")
        process.stdin.flush()
        while True:
            message = messages.get(timeout=45)
            if message.get("id") == identifier:
                assert "error" not in message, message
                return message["result"]
    try:
        rpc(1, "initialize", {"clientInfo": {"name": "qdrant-acceptance", "version": "1"}, "capabilities": {"experimentalApi": True}})
        process.stdin.write('{"method":"initialized"}\n')
        process.stdin.flush()
        thread = rpc(2, "thread/start", {"cwd": str(home), "model": "fixture", "modelProvider": "openai"})
        thread_id = thread["thread"]["id"]
        inventory = rpc(3, "mcpServerStatus/list", {"threadId": thread_id, "serverName": "qdrant-memory"})
        _assert_codex_inventory(inventory)

        def call(identifier, tool, arguments):
            result = rpc(identifier, "mcpServer/tool/call", {"threadId": thread_id, "server": "qdrant-memory", "tool": tool, "arguments": arguments})
            assert not result.get("isError"), result
            return json.loads(result["content"][0]["text"])

        def found(identifier, query):
            return {(item["id"], item["text"]) for item in call(identifier, "qdrant_memory_search", {"query": query})["memories"]}

        memory_id = call(4, "qdrant_memory_add", {"text": "Codex scoped memory"})["id"]
        assert (memory_id, "Codex scoped memory") in found(5, "Codex scoped memory")
        call(6, "qdrant_memory_update", {"id": memory_id, "text": "Codex corrected memory"})
        assert {text for item_id, text in found(7, "Codex corrected memory") if item_id == memory_id} == {"Codex corrected memory"}
        call(8, "qdrant_memory_delete", {"id": memory_id})
        assert memory_id not in {item_id for item_id, _ in found(9, "Codex corrected memory")}
    finally:
        process.terminate()
        process.wait(timeout=10)


def test_installed_opencode_connects_scoped_mcp(backend_profile):
    home, env, executable = backend_profile
    assert shutil.which("opencode")
    registered = subprocess.run(["opencode", "mcp", "add", "qdrant-memory", "--global", "--", executable, "--home", str(home), "mcp"], env=env, cwd=home, capture_output=True, text=True, timeout=20)
    assert registered.returncode == 0, (registered.stdout, registered.stderr)
    config_path = Path(env["XDG_CONFIG_HOME"]) / "opencode" / "opencode.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    server = config["mcp"]["servers"]["qdrant-memory"]
    assert server["type"] == "local"
    assert server["command"] == [executable, "--home", str(home), "mcp"]
    assert server.get("disabled", False) is False
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    configured = subprocess.run(["opencode", "service", "set", "port", str(port)], env=env, cwd=home, capture_output=True, text=True, timeout=20)
    assert configured.returncode == 0, (configured.stdout, configured.stderr)
    try:
        connected = subprocess.run(["opencode", "api", "experimental.mcp.add", "--param", "server=qdrant-memory", "--data", json.dumps({"config": {"type": "local", "command": [executable, "--home", str(home), "mcp"]}})], env=env, cwd=home, capture_output=True, text=True, timeout=45)
        assert connected.returncode == 0, (connected.stdout, connected.stderr)
        connected = subprocess.run(["opencode", "api", "experimental.mcp.connect", "--param", "server=qdrant-memory"], env=env, cwd=home, capture_output=True, text=True, timeout=45)
        assert connected.returncode == 0, (connected.stdout, connected.stderr)
        result = subprocess.run(["opencode", "mcp", "list"], env=env, cwd=home, capture_output=True, text=True, timeout=60)
        assert result.returncode == 0, (result.stdout, result.stderr)
        inventory = subprocess.run(["opencode", "api", "mcp.list"], env=env, cwd=home, capture_output=True, text=True, timeout=30)
        _assert_opencode_connection(inventory)
    finally:
        subprocess.run(["opencode", "service", "stop"], env=env, cwd=home, capture_output=True, timeout=20)


def _inventory_json(raw):
    """Parse a whole JSON object; text output and repeated keys never count as an inventory."""
    def unique_fields(pairs):
        row = dict(pairs)
        assert len(row) == len(pairs), "duplicate inventory key"
        return row

    try:
        report = json.loads(raw, object_pairs_hook=unique_fields)
    except ValueError as error:
        raise AssertionError(f"inventory is not JSON: {raw[:200]!r}") from error
    assert isinstance(report, dict), report
    return report


def _only_row(rows):
    assert isinstance(rows, list), rows
    assert len(rows) == 1, rows
    assert isinstance(rows[0], dict), rows
    return rows[0]


def _assert_no_errors(*items):
    for item in items:
        assert item.get("error") is None, item
        assert item.get("errors", []) == [], item


def _assert_opencode_connection(inventory):
    """Only the named server's API status proves the explicit connection.

    OpenCode 2.5.1's ``mcp.list`` reports name and status only, not tool names.
    """
    assert inventory.returncode == 0, (inventory.stdout, inventory.stderr)
    report = _inventory_json(inventory.stdout)
    server = _only_row(report.get("data"))
    status = server.get("status")
    assert isinstance(status, dict), server
    assert server.get("name") == "qdrant-memory", server
    assert status.get("status") == "connected", server
    _assert_no_errors(report, server, status)


def test_installed_pi_discovers_scoped_mcp(backend_profile):
    home, env, executable = backend_profile
    cli_path = os.environ.get("PI_ACCEPTANCE_CLI")
    pi = ["node", cli_path] if cli_path else ["pi"]
    assert shutil.which(pi[0])
    env["PI_CODING_AGENT_DIR"] = str(home.parent / "pi-agent")
    result = subprocess.run([*pi, "mcp", "add", "qdrant-memory", "--", executable, "--home", str(home), "mcp"], env=env, cwd=home, capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, (result.stdout, result.stderr)
    result = subprocess.run([*pi, "mcp", "list", "--json"], env=env, cwd=home, capture_output=True, text=True, timeout=45)
    assert result.returncode == 0, (result.stdout, result.stderr)
    _assert_pi_inventory(_inventory_json(result.stdout))


def _assert_pi_inventory(inventory):
    """The disposable profile has exactly one server; names in errors are not tools."""
    assert inventory.get("errors") == [], inventory
    server = _only_row(inventory.get("servers"))
    _assert_no_errors(inventory, server)
    assert server.get("name") == "qdrant-memory", server
    assert server.get("enabled") is True, server
    assert server.get("state") == "connected", server
    tools = server.get("tools")
    assert isinstance(tools, list), server
    assert all(isinstance(tool, str) for tool in tools), server
    assert sorted(tools) == CANONICAL_TOOLS, server


def _assert_codex_inventory(inventory):
    """Codex reports tools keyed by name; count alone would accept a renamed tool."""
    server = _only_row(inventory.get("data"))
    assert server.get("name") == "qdrant-memory", server
    assert server.get("runtimeStatus") == "connected", server
    assert server.get("toolsError") is None, server
    tools = server.get("tools")
    assert isinstance(tools, dict), server
    assert sorted(tools) == CANONICAL_TOOLS, server
