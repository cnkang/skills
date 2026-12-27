# Agent host acceptance

The current Runtime acceptance lane installs published PyPI Runtime 0.8.1.
The standalone compatibility lane retains Runtime 0.2.2.
The original host baseline was prepared for Skill 0.2.4 with Runtime 0.2.1 /
MCP distribution 0.1.1. Historical host results below retain their
original revisions and dates. They do not certify the new release or all agents.
No installer configures an agent, initializes storage or upgrades an existing venv.

Two independent open-source hosts have mandatory acceptance jobs: Hermes and Pi.
The existing skills CLI distribution matrix separately checks nine installation
layouts. A layout check alone is not evidence that a host loads instructions.

## Pi baseline and scope

[Pi Coding Agent](https://github.com/earendil-works/pi) is MIT licensed and exposes
a Node.js SDK with native Agent Skills discovery and built-in read tools. Its
[skills documentation](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md)
and [SDK documentation](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/sdk.md)
describe the interfaces used by these tests. The published SDK is pinned to
`@earendil-works/pi-coding-agent@1.1.0`. The npm lockfile pins transitive
versions and integrity hashes. An npm override pins the transitive `undici`
dependency to `8.12.3`, which contains the fix for GHSA-xjj6-f33q-929c; the Pi
SDK itself still declares `8.10.2`. Node 24 runs the suite without a Python host
environment, model download, GPU, paid API, account or real credentials.
Install scripts are disabled with `npm ci --ignore-scripts`, and the test
package's `.npmrc` sets `ignore-scripts=true` for local installs.

The real Pi SDK performs discovery, catalog prompt construction, `/skill:name`
expansion, agent iteration and its built-in `read` tool. Only the model server
is a scripted localhost OpenAI-compatible SSE fixture. It returns predetermined
read calls and a completion, allowing CI to verify the instructions and reference
contents actually enter the model requests without probabilistic judgments.
The suite removes inherited provider credentials and uses disposable profiles,
in-memory sessions/settings, disabled external model-catalog refresh and a read-only
tool allowlist. It never executes package scripts or memory operations.

| Acceptance | Assertions |
|---|---|
| Project `.pi/skills` and global `<agentDir>/skills` discovery | Exact five-package catalog, names/descriptions, expected paths and no diagnostics. |
| Independent Qdrant installation | Only Qdrant is present. No sibling dependencies. |
| Explicit invocation of all five skills | Actual `/skill:name` expansion sends the installed body to the fixture model, including CRLF normalization exercised on every OS. |
| Qdrant progressive disclosure | Initial prompt contains catalog metadata, not the full skill body. |
| Usage, maintenance and migration | Real read-tool loop reads the entrypoint and selected reference. Full file content appears in subsequent model requests. |

These are 11 host tests plus three fixture transport regression tests. The
transport tests check that malformed JSON and assertion failures receive only a fixed HTTP 500 body. Original
errors stay in the test process and cause acceptance teardown to fail. Valid text and read-tool streams remain covered.
They establish host loading and deterministic tool
transport compatibility. They do not establish autonomous skill selection,
reasoning quality, execution of all workflows or support for every model/version.
Package loading on Pi supplies instructions. Qdrant operations still require the
configured standalone CLI/MCP or Hermes integration. The skill-loading suite
does not test Pi MCP transport. The separate official MCP acceptance verifies
the backend protocol.

## CI and local reproduction

`Pi skill host acceptance` runs on Ubuntu, macOS and Windows, alongside the pinned
Hermes Hub/disposable Qdrant runtime jobs. Both hosts feed `Required checks`.
Pi reports must contain at least 14 cases with zero skips, failures or errors.
JUnit artifacts are kept for 14 days, including failed runs. No account secrets
are required by this job.

```bash
npm ci --prefix tests/agent-hosts/pi --ignore-scripts --no-audit --no-fund
python3 -c "from pathlib import Path; Path('reports').mkdir(exist_ok=True)"
npm test --prefix tests/agent-hosts/pi
python3 scripts/check_test_report.py reports/pi-host.xml --minimum-tests 14
```

When upgrading Pi, deliberately change the exact SDK version and regenerate its
lockfile, then rerun all three OS jobs. Retain the host test count and failure
gates. For real-model behavioral acceptance, use the separate scenarios in
`behavior-scenarios.md` and record host/model versions and results explicitly.

Local baseline on 2026-10-12: all 11 tests and the JUnit gate passed on macOS
with Node 24.18.0. The test runtime stayed under one second after dependency
installation. Local results do not establish remote three-platform success. Inspect the CI
results for the exact pushed commit before merging.

## Standalone memory and installed local CLIs

The required three-platform standalone job installs the immutable additive
backend (Runtime 0.2.2 source `c85d2bce`) with its MCP extra. It runs eight real
CLI/official-client contracts plus 19 public API/protocol boundary tests without
Hermes source. It also runs the locked Pi 1.1.0 CLI. The test parses
`pi mcp list --json` and requires exactly one enabled, connected `qdrant-memory`
server with exactly the four canonical tools and no reported errors. Text
output, repeated JSON keys, similar server names, failed siblings and extra,
missing or duplicate tools all fail. It also adds a cross-client test: two different
MCP client names share persisted records in the same fixed scope. A separate
agent scope cannot search or delete them. Every report rejects skips.
The cross-client names are protocol fixtures, not real-model executions.

Opt-in local acceptance uses installed CLIs with disposable homes/configuration,
the same backend's deterministic HTTP embedding fixture and embedded Qdrant:

```bash
QDRANT_LOCAL_AGENTS=1 QDRANT_STANDALONE_ROOT=/path/standalone-backend \
  python -m pytest -q tests/test_local_agent_mcp.py
QDRANT_STANDALONE_E2E=1 QDRANT_STANDALONE_ROOT=/path/standalone-backend \
  python -m pytest -q tests/test_shared_memory_mcp.py
```

Each host check parses the structured response and accepts only the named
server and its exact inventory. `tests/test_ci_acceptance.py` holds the negative
controls and asserts that each historical case passed the replaced substring
checks.

| Host | Interface checked | Assertion |
|---|---|---|
| Codex CLI | `app-server` `mcpServerStatus/list` and `mcpServer/tool/call` | One `qdrant-memory` server, `runtimeStatus` connected, no `toolsError`, exactly four named tools; add, search, update, search, delete and search on the same exact ID |
| OpenCode | `opencode api mcp.list` after explicit `experimental.mcp.add`/`connect` | One `qdrant-memory` row with status `connected` and no errors. OpenCode 2.5.1 does not report tool names here, so this check does not inventory tools |
| Pi | `pi mcp list --json` | As in the required job above |

Local 2026-12-14 results (macOS arm64, Node.js 24.18.0, Python 3.11, PyPI
Runtime 0.7.3 with MCP SDK 2.3.0): Codex CLI 0.170.0, 0.177.4 and
0.178.0-alpha.5, OpenCode 2.5.1, and Pi 1.1.0 and 1.10.0 each passed their test.
Shared-scope acceptance passed separately. Earlier 2026-10-12 results (Codex
0.160.0, OpenCode 2.0.24, Pi 1.1.0) used substring checks and are superseded.
OpenCode registers in isolated global configuration and verifies the saved
executable, profile arguments and enabled local entry. Its project CLI listing
can reflect a different loaded location. These tests do not certify automatic
project-config activation, desktop apps or model-driven tool use. No paid model,
account authentication, production profile or real embedding service is used.

## Pi compatibility with published Runtime 0.8.1

Checked on 2026-12-27 against published Runtime 0.8.1
(`7d015a3892fa865d9c0e22700c8576e9575681c3`) and MCP repository commit
`59eaae7c57ca5293faa4128a3baa1417b0862f91`: Runtime 0.8.1 retains stdio MCP
and the `remote-call` / `remote-event` arguments used by the optional Pi Owner
extension. The MCP repository configures its Owner lifecycle job with Runtime
0.8.0. The Pi extension guide records earlier Runtime 0.7.3 tests with Pi 1.5.2
and 1.10.0. npm lists Pi 1.12.0 as latest.

These are source and configuration checks. They do not add a recorded execution
of Pi with Runtime 0.8.1 or of Pi 1.12.0 with Qdrant Memory. The existing Pi
1.1.0 test dependency remains pinned.
