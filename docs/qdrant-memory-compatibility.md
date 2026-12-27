# Qdrant memory compatibility

The independent Qdrant package routes to three documentation workflows using
scoped MCP/Hermes tools, a standalone JSON CLI and the compatible Hermes CLI.
The shared backend is the sole core code source. It owns scope, schema,
embedding, ledger, WriterLease and recovery. Standalone interfaces require no
Hermes and use operator-configured profile identities.
No dependency is installed or configuration changed by loading a skill.

The additive standalone acceptance includes eight installed CLI/official MCP
contracts. It also covers public API/protocol tests for file boundaries and
startup cleanup, real Pi CLI tool discovery and cross-client
shared-scope/private-agent isolation. Installed local Codex/OpenCode/Pi acceptance is opt-in. See
`agent-host-acceptance.md` for exact versions, interface coverage and limits.

## Host compatibility and evidence

Distribution and source versions below were checked on 2026-12-27. See
[distribution versions](../qdrant-memory/references/distribution.md).
"Configured CI" describes the checks defined by this repository; consult the
CI run for the exact commit to determine its result. Source inspection does
not establish a successful host run.

| Host | Installation route | Recorded evidence | Remaining boundary |
|---|---|---|---|
| Hermes | Official native Plugin Catalog first; Runtime 0.8.1 requires Hermes 1.0.1+ | Current Runtime CI lane uses published Runtime 0.8.1 and Hermes 1.0.3 with deterministic embeddings | Latest stable Hermes 1.1.1 and newer canaries are not the pinned host in this repository's current Runtime lane. Real-model acceptance is separate. |
| Codex | `cnkang` marketplace plugin 0.1.5, or manual MCP | Plugin 0.1.5 release documentation records CLI and protected Cloud acceptance with Runtime 0.8.0. Local manual MCP checks on 2026-12-14 used Runtime 0.7.3 | OpenAI public directory: `NOT_SUBMITTED`. Desktop GUI and native-memory adoption remain separate. Experimental lifecycle adapter 0.2.2 is a separate preview. |
| OpenCode | Manual stdio MCP, with V1 or V2 configuration | 2026-12-14 connection check with OpenCode 2.5.1 and Runtime 0.7.3 | No recorded OpenCode check here with Runtime 0.8.1; connection listing does not inventory tools. |
| Pi | Built-in `pi mcp` where available, or standalone CLI | Required CI checks Pi 1.1.0 MCP discovery with Runtime 0.2.2; local 2026-12-14 checks used Pi 1.1.0 and 1.10.0 with Runtime 0.7.3 | Runtime 0.8.1 retains the MCP and Pi Owner command interfaces by source inspection. Pi 1.12.0 and Runtime 0.8.1 have no recorded combined acceptance here. |
| VS Code Copilot / Copilot CLI | Workspace `.mcp.json`, or Copilot CLI registration | MCP quickstart records VS Code 1.146.0 with MCP 0.3.5/0.3.6 and Copilot CLI 1.0.112 with MCP 0.3.5 | Current Runtime 0.8.1 configuration is an interface-compatible example. Registry one-click installation is unverified. |
| Claude Code | Manual stdio MCP | Configuration guidance only | No recorded local host acceptance. |
| DSH | Published Bundle 0.2.0-rc.10, only on DSH 0.3.0-rc.3 and 0.3.0-rc.4 | Bundle release records isolated installation, storage-mode checks, rollback and removal on both supported hosts | DSH 0.3.0-rc.5 and 0.4.0 prereleases are outside the declared range. Protected Cloud, real-model and Desktop GUI acceptance remain unverified. |
| WorkBuddy | Published connector 0.2.7, or custom MCP | Connector 0.2.7 release records three-platform packaging, tool discovery, explicit CRUD and persistence | Connector 0.2.8 is a draft. Desktop GUI import, clean-machine provisioning and Marketplace admission remain unverified. |

Hermes Native is the priority integration. Other harnesses retain their
existing interfaces for maintenance; this table adds no adapters.

## Validation layers

| Layer | Command / coverage | Boundary |
|---|---|---|
| Static/package | `python3 scripts/validate_skills.py`, repository pytest | YAML, controlled catalog, independent resources/license, reference and syntax integrity. No runtime claim. |
| Real skills CLI | `python3 scripts/test_distribution.py --cli-version 1.7.0` and `latest` | Disposable homes/projects, 21 selections, nine host paths, copy/link, selective/ref/source updates and documented GitHub identifier syntax via local Git transport. No agent runtime. |
| Offline plugin contract | `QDRANT_MEMORY_PLUGIN_ROOT=/path/plugin python3 -m pytest -q tests/test_qdrant_plugin_contract.py` | Actual schemas/parser/dispatcher, fixture profile/config, blocked service constructors. No Hermes lifecycle or live embedding. Requires plugin dependencies, Python 3.11+. |
| Hermes Hub fixture | `HERMES_SKILL_HOST_ROOT=/path/hermes-agent python3 -m pytest -q tests/test_hermes_skill_paths.py` in the host environment | Real Hub fetch/quarantine/local scan/install and root Tap parsing with local transport. The optional remote advisory is omitted. No live GitHub publication. |
| Pi skill host | `npm test --prefix tests/agent-hosts/pi` after `npm ci` | Actual discovery/explicit prompt expansion and read-tool loop. The model SSE is scripted localhost. Instructions load on Pi. A separately configured backend supplies memory operations. See `agent-host-acceptance.md`. |
| Disposable runtime E2E | `QDRANT_RUNTIME_E2E=1` with both source roots and `tests/test_qdrant_runtime_e2e.py` | Real Hermes discovery/provider and discovered CLI handler, actual embedded Qdrant/ledger, HTTP embedding transport and subprocess restarts. Deterministic localhost vectors. No semantic model judgment. |
| Real host/model | Scenarios in `behavior-scenarios.md` | Explicit operator acceptance is needed. Static or install tests do not establish it. |

CI retains Ubuntu/macOS/Windows package coverage and Python 3.10/3.15 generic
package jobs, plus pinned/latest skills CLI jobs. macOS native jobs are
risk-based on ordinary pull requests: `native`-scoped jobs run a representative
native subset on native-sensitive changes, while `full`-scoped jobs run on
`main` or manual full qualification. See [Python 3.15 qualification](python-315.md). The offline contract and legacy Hermes E2E lanes retain plugin
release commit `c85d2bce788b117dddd854bb124971f7de8e564c` (Runtime 0.2.2) as a
compatibility baseline. Offline contracts skip explicitly when no plugin checkout
is supplied. A supplied but invalid checkout fails. A separate mandatory
Ubuntu/macOS/Windows job runs Hub fixtures and disposable runtime E2E against the
published PyPI Runtime 0.8.1 package and Hermes pinned to
`0d1146454c1f98757ec420f14ab480c29dc8367e`. The test reconstructs the host plugin
root from installed wheel files, so this lane validates the public artifact rather
than a Runtime source checkout. On 2026-12-14 the same six tests passed on Runtime 0.7.3
locally (macOS arm64, Python 3.14) against Hermes `v1.0.3`
(`0d1146454c1f98757ec420f14ab480c29dc8367e`); the current lane now pins that release.
Ordinary package jobs leave these environment-driven
tests disabled. Dedicated acceptance jobs reject any skip, failure, error or
insufficient test count and retain JUnit reports for 14 days. `Required checks`
fails if any package, distribution, contract, Hermes E2E or Pi host job fails or is skipped.
Runtime `v0.8.1` is pinned to source commit
`7d015a3892fa865d9c0e22700c8576e9575681c3`; its public wheel is verified by SHA-256
`32aa47ae617e0371e593e25413584b8610cb84ff6db825aafed1f229f83be603`.
A separate required three-platform standalone matrix installs the pinned
backend independently with MCP SDK 1.x and 2.x. It also exercises real JSON
CLI subprocesses and an official MCP client without Hermes source or fake host
modules. It retains
zero-skip JUnit reports. No test contacts personal Qdrant or embeddings.

The Ubuntu standalone job additionally uses real `npx skills@1.7.0`. It installs
the candidate package from GitHub at the exact branch/PR head commit into an
isolated global Codex directory. It executes that
installed package's backend installer in a fresh venv. The installer fetches
an exact PyPI release by default, or a separately configured immutable source
when testing a newer, unpublished Runtime candidate. Source selection is never
a fallback for the published Runtime 0.8.1 default. It verifies version and source provenance,
CLI init/doctor/add, official stdio MCP discovery/search/delete and safe reuse.
The installation report has a required zero-skip gate. Embeddings use localhost
fixtures, with no Hermes installation or paid model calls.

For current-release local acceptance, install `requirements-runtime-tests.txt`
and `hermes-plugin-qdrant-memory==0.8.1` from PyPI into an isolated environment.
Set `QDRANT_MEMORY_PLUGIN_ROOT` to the installed `qdrant_memory` package
directory. Then run:

```bash
HERMES_SKILL_HOST_ROOT=/path/hermes-agent \
QDRANT_MEMORY_PLUGIN_ROOT=/path/to/site-packages/qdrant_memory \
QDRANT_RUNTIME_E2E=1 python -m pytest -q \
  tests/test_hermes_skill_paths.py tests/test_qdrant_runtime_e2e.py \
  --junitxml=reports/runtime-e2e.xml
python scripts/check_test_report.py reports/runtime-e2e.xml --minimum-tests 6
```

Runtime coverage includes scoped explicit CRUD, duplicate reconciliation,
foreign-ID denial, competing writer refusal and persistence after process
restart. The current Runtime lane also holds a real cross-process WriterLease,
checks failed-initialization lifecycle behavior and retries the same provider
instance after clean lease release. It also covers dry-run isolation, migration/resume/verification,
failed embedding and recovery, scoped export and overwrite refusal, and
confirmed scoped deletion. It does not
exercise an LLM, automatic extraction, remote Qdrant or abrupt process termination.

## Installation and runtime limits

Hermes users should start with the official native Plugin Catalog:
`hermes plugins install qdrant-memory --no-enable`, after authorizing installation.
Use one memory interface per Hermes profile. For standalone or other-host use,
install the skill independently, then install/configure the shared backend using
[runtime setup](../qdrant-memory/references/runtime.md). The additive standalone
installation defaults to exact PyPI Runtime 0.8.1. MCP-focused
agents may use the metadata-only MCP 0.4.0 distribution in a separate
environment. MCP 0.4.0 still pins Runtime 0.8.0. Both installation routes support
MCP Python SDK 1.x and 2.x. Hermes uses its native plugin with host-managed dependencies. Only the opt-in `qdrant_memory.modern_mcp` entry
point requires a dedicated virtual environment, isolated Python (`-I`),
`mcp>=2.3,<3` and `httpx2>=2.18.2,<3` (the published Runtime accepts `httpx2>=2.18.1,<3`; use the fixed version). The client negotiates the MCP wire
protocol independently of the server's Python SDK version. Neither this
Skill nor the published MCP package selects the isolated entry point.
Do not install an unpublished Runtime or MCP candidate from PyPI. Development/candidate
installs require an explicitly chosen full SHA and expected version; the
downstream `qdrant-memory-mcp` candidate lane uses a reviewed Runtime source
commit without changing its public Runtime pin. Both retain
the durable transcript-author isolation fix. Original release v0.1.0 remains
the Hermes compatibility baseline. Skill installation alone does not create memory tools.
Connect an authorized MCP process or use the standalone JSON CRUD CLI. Hermes
native tools remain supported. Do not use private APIs. MCP client names and
model arguments do not choose scope. Automatic extraction/prefetch remain Hermes
lifecycle features. Common agent connection examples describe supported
interfaces, not evidence that every model or host has been exercised.

Hermes exposes `hermes qdrant-memory` only when the active memory provider's
CLI is available to the host. Otherwise use the executable from the enabled
plugin's managed environment with the same profile.

Hermes GitHub direct identifiers preserve root paths:
`hermes skills install cnkang/skills/qdrant-memory`. The local Hub fixture
validates this package path using local transport. Remote fetching is a separate
installation step. Security scanning/confirmation remains part of the
real host installation workflow.

Default Tap `path: "skills/"` misses this root layout. Hermes supports a stored
Tap `path: ""` for repository-root discovery. The CI fixture verifies the
manager and discovery behavior. Prefer direct install. If the user chooses a
Tap, deliberately set that entry in the active profile's `skills/.hub/taps.json`:

```json
{"taps": [{"repo": "cnkang/skills", "path": ""}]}
```

This shows the entry format, not permission to overwrite other Tap entries.
Never copy packages into a second `skills/` publishing tree. Older Hermes
versions may differ. Check their actual Hub support.

Known plugin limits: vector reuse is refused. Migration has no scope remapping.
List/export without scope may disclose all collection users. CLI selections are
operator-authorized, unlike trusted native-tool scope. Embedded readers need
exclusive storage access. Diagnostics open Ledger and may create/migrate local
state. Retry and deletion modify durable state. Interrupted deletion/reset must
finish through recorded plugin recovery. No direct state-file repair.

## Sources checked

- [Agent Skills specification](https://agentskills.io/specification): standard
  frontmatter and optional scripts/references. Retain repository string metadata.
- [Hermes authoring](https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills):
  progressive disclosure and native skill resources.
- [Hermes Skills/Hub](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills):
  direct GitHub identifiers and non-default Tap paths.
- [skills CLI](https://github.com/vercel-labs/skills): selection and host paths.
  Local tests verify actual released CLI behavior.
- [Published Runtime 0.8.1 source](https://github.com/cnkang/hermes-plugin-qdrant-memory/tree/7d015a3892fa865d9c0e22700c8576e9575681c3):
  current published tools, CLI parser/dispatch and ownership contract.
- [Legacy Runtime 0.2.2 source](https://github.com/cnkang/hermes-plugin-qdrant-memory/tree/c85d2bce788b117dddd854bb124971f7de8e564c):
  retained compatibility baseline.
