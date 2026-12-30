# skills

**English** | [简体中文](README_zh-CN.md)

Five skills for development and Qdrant memory workflows that you can install independently and use as needed. Each package includes its own entrypoint, required resources and license, without requiring another skill.

| Skill | Version | Purpose and dependencies |
|---|---|---|
| [conventional-commit-batcher](conventional-commit-batcher/SKILL.md) | 4.0.1 | Split independent changes into Conventional Commits. Requires Git. Helper scripts require Python 3.10+. Manual checks are available as a fallback. |
| [repository-quality-gate-fixer](repository-quality-gate-fixer/SKILL.md) | 0.8.1 | Audit or fix repository/PR quality gates. The optional probe requires Python 3.10+. Validation uses the project's own toolchain. |
| [sonarcloud-link-inspector](sonarcloud-link-inspector/SKILL.md) | 1.1.1 | Inspect EU/US SonarCloud links using read-only requests. Requires Python 3.10+, requests, and network access. Private data requires an authorized token supplied through an environment variable. |
| [dev-jev](dev-jev/SKILL.md) | 0.2.1 | Use available Jev tools for bounded semantic judgment. The provider is optional. Continue the main task when it is unavailable. Telemetry requires Python 3.10+ and uses only the standard library. |
| [qdrant-memory](qdrant-memory/SKILL.md) | 0.4.12 | Agent-neutral memory tools/CLI with memory policy, taxonomy, search guidance and verified experience capture; plus maintenance, policy upgrade, Mem0 migration and Codex v1/v2 portability. New installs use Runtime 0.8.1. Portable exports preserve a safe exit across harnesses; native adoption requires client verification. Standalone runtime and MCP work without Hermes. |

Skill entrypoints and bundled instructions use English by default. Installing or loading a skill does not authorize edits, commits, pushes, or remote changes. Skills can cooperate when the task calls for it. There is no mandatory invocation chain.

## Install one or several skills

Requires Node.js/npm. The pinned baseline is `skills 1.7.0`; the latest published installer on 2026-12-27 is `skills 1.12.2`. Both require Node.js **22.20.0+**. Run `npx skills@latest --version` to check the actual CLI version.

```bash
# List available skills without installing
npx skills@latest add cnkang/skills --list

# Choose skills, agents, and installation mode interactively. Project scope is the default
npx skills@latest add cnkang/skills

# Install just one skill for the current project
npx skills@latest add cnkang/skills --skill conventional-commit-batcher -a codex

# Install only the two selected skills for the current project
npx skills@latest add cnkang/skills --skill repository-quality-gate-fixer sonarcloud-link-inspector -a codex

# Install one skill globally
npx skills@latest add cnkang/skills --skill dev-jev -a codex -g
```

`-a` selects the agent without requiring a separate adapter package. Available IDs include `codex`, `claude-code`, `opencode`, `cursor`, `gemini-cli`, `kiro-cli`, `kimi-code-cli`, `qwen-code`, `hermes-agent`, `pi`, and `github-copilot`. Supply multiple IDs to install for multiple hosts.

The default installation uses shared copies and symlinks. Add `--copy` for independent copies or filesystems that do not support links. The current CLI shares project or user-level directories for universal hosts using `.agents/skills`. Since `skills 1.12.0`, project installations for Kiro CLI, Qwen Code and Hermes also use `.agents/skills`; older versions use host-specific directories. Global Hermes installations use the Hermes data directory (`~/.hermes/skills`, or `%LOCALAPPDATA%\hermes\skills` on Windows with `skills 1.12`). Check its output for the actual location. Other hosts use their corresponding installation directories. A successful installation verifies file availability. Host discovery and behavior still require live verification.

OpenCode supports global installation. PromptScript is a separate agent that supports only project installation. Its restriction does not apply to OpenCode. See [CLI supported agents](https://github.com/vercel-labs/skills#supported-agents) for other host restrictions.

The CLI does not install Python dependencies, a Jev provider, or legacy commands/hooks. Install SonarCloud dependencies in the virtual environment used for your task:

```bash
python3 -m pip install -r <installed-sonarcloud-skill-dir>/requirements.txt
```

## Use a skill independently

Reference an installed skill in a supported host, for example:

```text
Use $conventional-commit-batcher to split these changes into logical commits and commit them. Do not push.
Use $repository-quality-gate-fixer to audit this PR. Do not edit, commit, or push.
Use $sonarcloud-link-inspector to explain this URL without editing code or changing remote state.
Use $dev-jev for one bounded judgment if compatible tools are available, then continue the task normally.
Use $qdrant-memory to recall my review preferences without saving or changing memories.
```

Each request works independently without installing the other skills. Ask for “plan only” to review a commit plan first, and explicitly request fixes, commits, or pushes when needed. Jev's default `shadow` mode must not affect real actions, and a missing provider does not block the task.

CLI versions that support `skills use` can also load a single skill temporarily:

```bash
# Print a prompt containing temporary resource paths; do not persist an installation or launch an agent
npx skills@latest use cnkang/skills --skill sonarcloud-link-inspector

# Pass the generated prompt to a supported agent and launch that host
npx skills@latest use cnkang/skills --skill conventional-commit-batcher --agent codex
```

Launching a host requires that agent to be installed and follows its own permission settings. `use` does not automatically add other skills. See [CLI use documentation](https://github.com/vercel-labs/skills#use-a-skill-without-installing).

## Update only selected skills

```bash
# Run from the target project: update just one skill
npx skills@latest update conventional-commit-batcher -p

# Update only the two selected global skills
npx skills@latest update repository-quality-gate-fixer sonarcloud-link-inspector -g
```

Add `-y` for automation. Use explicit names and `-p`/`-g` to avoid updating unrelated skills or guessing the installation scope. An `update` without names updates all skills in the selected scope.

`skills@latest` selects the latest published CLI. Skill content updates follow the recorded source, path, and ref. `metadata.version` documents a release. It is not the CLI's version comparison mechanism. Changes to scripts or references can also trigger updates. Installations pinned to a tag/ref continue to follow that ref and do not automatically switch to the default branch. See the [upstream update implementation](https://github.com/vercel-labs/skills/blob/main/src/update.ts).

Updates may replace the entire installed package. Back up intentional local changes first. The CLI may restore the shared symlink installation mode. Environments using `--copy` should check the resulting layout and reinstall with the original command plus `--copy` if needed. Updating optional adapter templates inside a package does not update commands or hooks deployed elsewhere.

## Migration and advanced installation

- To migrate from the old `cnkang/conventional-commit-batcher` source, rerun `add cnkang/skills --skill conventional-commit-batcher` with the required agent and scope. A regular `update` does not change the source.
- For manually copied packages, old locks missing a path/source, or installations that updates cannot identify, back up customizations. Reinstall the selected skill with `add` to record its source. Do not edit version fields to simulate an update.
- Commit batcher **v4** removes legacy entrypoints in hidden directories and automatically discovered package AGENTS/CLAUDE files. Optional commands, dedicated agents, steering, and hooks are now templates. See [adapter setup](conventional-commit-batcher/references/adapter-setup.md) for migration. Do not automatically delete external custom configuration.
- Jev still accepts legacy telemetry arguments and reads historical logs. See [dev-jev](dev-jev/SKILL.md) for neutral paths and optional Hermes configuration.

Install every skill only when you need them all:

```bash
npx skills@latest add cnkang/skills --skill '*' -a codex
```

Keep the complete skill directory. Copying only `SKILL.md` omits scripts and references. Manual installation does not provide CLI source tracking.

To install a published, fixed snapshot, use its GitHub tree URL:

```bash
npx skills@latest add https://github.com/cnkang/skills/tree/skills-20261220.1 --skill qdrant-memory -a codex
```

This example installs published Qdrant Memory Skill 0.4.11. The unpinned `cnkang/skills` source follows `main`. To return a pinned installation to `main`, back up customizations and explicitly add the selected skill again from `cnkang/skills` with the same agent and scope.

## Development, validation, and releases

```bash
python3 -m venv .venv
# After activating the project virtual environment:
python3 -m pip install -r requirements-dev.txt
python3 scripts/validate_skills.py
python3 -m pytest -q tests
python3 scripts/test_distribution.py --cli-version 1.7.0
```

Skill packages contain runtime files only. Development tests for every skill live
under the top-level `tests/` directory. The CLI does not install them, and
WorkBuddy packaging rejects test files. Pi host acceptance dependencies remain a
separate dev-only npm package with lifecycle scripts disabled.

Distribution tests use isolated HOME, configuration, and project directories. They retain all 15 original-skill subsets and add the Qdrant singleton, full catalog and a mix with each original skill (21 total). They verify repeat installation, project/global and symlink/copy paths for nine hosts. They also cover the Qdrant package on Codex/Hermes, temporary use and selective reference/helper updates. Update sources use local Git fixtures without accessing real private repositories or tokens. A script failure does not establish that a real host is unavailable. Distinguish packaging defects from upstream CLI changes.

CI checks both the pinned baseline and the latest CLI. See [behavior scenarios](docs/behavior-scenarios.md) for acceptance of real agent authorization and invocation behavior. Structural checks cannot establish model behavior. [Release and rollback guidance](docs/releasing.md) covers the default-branch update channel, versions, tags, and migration.

Required three-platform [agent host acceptance](docs/agent-host-acceptance.md)
uses Hermes and the MIT-licensed Pi Coding Agent. Pi verifies real skill discovery,
explicit loading and reference reads with a local deterministic model fixture,
requiring no paid API or downloaded model. Host loading is distinct from real-model
judgment and each skill's runtime dependencies.

## Qdrant memory skill

[qdrant-memory](qdrant-memory/SKILL.md) supplies agent-neutral memory search,
explicit edits, maintenance and Mem0 migration instructions. It supports Codex,
OpenCode, Pi, Hermes and other agents that can call its CLI or MCP tools. Agents can share
an authorized memory scope or keep private scopes. Install the skill and its
runtime separately. The optional standalone installer installs published
Runtime 0.8.1. It does not migrate profiles or change providers. The published
[DSH Bundle rc.10](https://github.com/cnkang/qdrant-memory-mcp/releases/tag/dsh-bundle-v0.2.0-rc.10)
supports DSH 0.3.0-rc.3 and 0.3.0-rc.4; do not install broken Bundle rc.6.
The separately authorized explicit MCP overlay still requires DSH 0.3.0-rc.3.
See [DSH setup](qdrant-memory/references/dsh.md).
Handoff verification does not establish native adoption.
Exports remain readable without the service or a subscription. A merge to
`main` does not publish a Skills snapshot: choose a snapshot from the
[release list](https://github.com/cnkang/skills/releases) only after it is
published and check its notes for the desired qdrant-memory version.

The bundled Runtime installer selects Runtime 0.8.1 and its `mcp` extra. This
serves stdio MCP directly without the separate metadata-only distribution
`qdrant-memory-mcp` 0.4.0, which still pins Runtime 0.8.0. Choose one
installation route per environment. Both support MCP Python SDK 1.x and 2.x.
Only the opt-in modern stdio entry point requires SDK 2.3+ and HTTPX2 in a dedicated
environment. Do not upgrade Hermes dependencies for it. The SDK major is
not the MCP wire protocol version. See the [compatibility guide](docs/qdrant-memory-compatibility.md).

**HTTPX release exception (Qdrant Memory Skill 0.4.11 only).** Installing
the Skill's instructions alone installs no Python dependencies. Running its
optional installer separately installs public Runtime 0.8.1, which still
resolves [affected standard HTTPX](https://security.snyk.io/vuln/SNYK-PYTHON-HTTPX-23352778)
both directly and through Qdrant Client. On guarded Runtime-owned Qdrant REST,
embedding, Owner LLM and lifecycle receipt requests, Runtime 0.8.1 rejects
encoded responses before decoding. This reduces decompression exposure on those
paths; it neither patches HTTPX nor covers HTTP clients supplied by a host.
Use trusted endpoints that honor identity encoding. See [the Runtime risk record
and remaining limits](https://github.com/cnkang/hermes-plugin-qdrant-memory/blob/v0.8.1/docs/design/httpx-snyk-23352778-decision.md#residual-risks).
The maintainer approved this known finding for the published 0.4.11 snapshot only.
Scans and other gates are unchanged. A future snapshot, including one containing
Skill 0.4.12, requires its own maintainer review of this finding.

### Published versions and development source

Distribution status checked on **2026-12-30**. See the
[distribution reference](qdrant-memory/references/distribution.md) for exact
commits, older routes and differences in upstream source pins.

| Route | Version | Availability and Runtime |
|---|---|---|
| Qdrant Memory Skill | 0.4.12 | Current source; not yet in a published Skills snapshot. Published snapshot [skills-20261220.1](https://github.com/cnkang/skills/releases/tag/skills-20261220.1) contains 0.4.11. |
| Runtime / Hermes Native | 0.8.1 | Published on GitHub and PyPI. Native requires Hermes 1.0.1+; latest stable Hermes is 1.1.2. |
| Official Hermes Plugin Catalog | 0.8.1 | Live catalog and Hermes 1.1.2 bundled catalog provide 0.8.1. Hermes 1.0.1 bundled fallback provides 0.7.3. |
| Python MCP distribution | 0.4.0 | Published on GitHub, PyPI and the MCP Registry; pins Runtime 0.8.0. |
| Managed Launcher | 0.1.0-rc.18 | Published npm prerelease; Runtime 0.8.1. |
| DSH Bundle | 0.2.0-rc.10 | Published npm and GitHub prerelease; Launcher 0.1.0-rc.18 and Runtime 0.8.1. |
| Codex plugin (`cnkang` marketplace) | 0.1.5 | Installable from GitHub; not submitted to the OpenAI public directory. MCP 0.4.0, Runtime 0.8.0, Skill 0.4.10. |
| WorkBuddy connector | 0.2.7 | Published GitHub release; Launcher 0.1.0-rc.16, Runtime 0.8.0, Skill 0.4.10. |
| WorkBuddy connector draft | 0.2.8 | Draft, no public release; Launcher 0.1.0-rc.18, Runtime 0.8.1, Skill 0.4.11. |

Checked on 2026-12-30: development commit
`076c4b876b3b7eb0b3724b0a49dfed25c0aaf15f` contains unpublished changes.
Published Runtime 0.8.1 uses FastEmbed 0.9.1; that development commit uses
FastEmbed 0.10.0, which changes the CPU embedding fingerprint. Installing from
`main` requires an explicit development choice.

### Hermes installation

Hermes users should start with the official native Plugin Catalog. Before
installing, follow [preflight](qdrant-memory/references/preflight.md) to check
the selected profile, existing memory and other memory plugins. After the user
authorizes installation:

```sh
hermes plugins install qdrant-memory --no-enable
```

Enable the plugin and run `hermes memory setup` only after separate
authorization to connect a new destination or switch providers. Use one memory
interface per Hermes profile: do not enable the Native Provider and register a
duplicate Qdrant MCP server. See [Hermes interface choice](qdrant-memory/SKILL.md#hermes-interface-choice).

### Standalone Runtime and MCP installation

Do not install unpublished candidates from PyPI.
The following commands install the Skill from `main` and pin the exact
published Runtime version on PyPI:

Direct `venv` and `pip` setup does not run the bundled installer's ACL checks.
Use a parent directory that only your account can change. This also applies to
inherited ACLs. For automatic permission checks, use the bundled installer below.

```bash
npx skills@latest add cnkang/skills --skill qdrant-memory -a codex -g
# Choose another supported agent ID, or multiple IDs, as needed.
python3 -m venv /private/path/qdrant-env
/private/path/qdrant-env/bin/python -m pip install \
  'hermes-plugin-qdrant-memory[mcp]==0.8.1'
```

The backend retains its original repository/distribution name. Its standalone
CLI and stdio MCP server require no Hermes installation.
For MCP-focused agents, use the published Runtime 0.8.1 command installed
above to start its stdio MCP server. Configure and initialize the profile first:

```bash
/private/path/qdrant-env/bin/qdrant-memory \
  --home /private/path/profile mcp
```

If the backend is missing, an agent authorized to set it up can instead run the
bundled installer from the installed skill directory:

```bash
python3 ~/.agents/skills/qdrant-memory/scripts/install_runtime.py --venv /private/path/qdrant-env
```

Use the actual skill directory printed by the CLI. By default the installer needs only Python 3.11+ and PyPI. Source installs also
need Git and GitHub access. It returns the absolute runtime command and verifies CLI/MCP imports.
It leaves existing installations and Hermes settings intact. `npx skills` itself
does not execute it. CI exercises real npx distribution, fresh pinned-source
backend installation, CLI CRUD and MCP discovery/calls using isolated profiles.

Configure the private profile and embedding service following
[runtime setup](qdrant-memory/references/runtime.md), then initialize only a
confirmed new, empty and authorized collection. For an existing profile, start
with `status` and skip `init`:

```bash
qdrant-memory --home /private/path/profile init
qdrant-memory --home /private/path/profile doctor
qdrant-memory --home /private/path/profile search --query 'review preferences'
```

Use the executable from the virtual environment (activate it or use its absolute
path). Connect [Codex, Claude Code, OpenCode, Pi or VS Code Copilot through MCP](qdrant-memory/references/agent-setup.md),
or use the standalone JSON CLI from an agent with command execution. Discover
the four scoped tools before operations. MCP client names do not grant identity:
scope comes from the operator's fixed profile configuration.

### MCP capabilities

The skill supplies operating instructions. The separately installed runtime
supplies a local stdio MCP server. A client can use that server without loading
the skill. Agents that support skill instructions can use them together with
MCP tools or the JSON CLI.

| MCP tool | Operation |
|---|---|
| `qdrant_memory_search` | Recall scoped memories with IDs and provenance. |
| `qdrant_memory_add` | Persist an explicitly authorized fact or preference. |
| `qdrant_memory_update` | Replace an authorized memory by exact ID. |
| `qdrant_memory_delete` | Delete an authorized memory by exact ID. |

Verify a connected server and discovery of all four tools before requesting an
authorized search. MCP exposes explicit memory operations. Maintenance/migration
uses the CLI. Automatic conversation extraction remains a Hermes feature.
See [MCP capabilities and verification](qdrant-memory/references/mcp.md) for
transport, permissions, sharing and host-specific validation boundaries.

### Shared memory and workflows

For [cross-agent sharing](qdrant-memory/references/shared-memory.md), released
mode configures the same user/profile and `agent_id: null`. This is one shared
partition, and current embedded/MCP writers access it sequentially under the
profile lease. Explicit agent IDs remain private. Concurrent cross-agent
sharing requires the opt-in single-owner service. See the shared-memory guide
for explicit setup, grants and destination protection.

| Workflow | Examples | Interface |
|---|---|---|
| [Usage](qdrant-memory/references/usage.md) | Search, authorized save, exact-ID update/delete | Scoped MCP/Hermes tools or standalone CRUD CLI |
| [Maintenance](qdrant-memory/references/maintenance.md) | Status, diagnostics, inventory/export, recovery | Standalone CLI or compatible Hermes CLI |
| [Migration](qdrant-memory/references/migration.md) | Mem0 dry-run/import/resume/verify | Standalone or Hermes `migrate mem0` |

```text
Use $qdrant-memory to find my review language preference; do not change memories.
Use $qdrant-memory to save this preference: write review summaries in Chinese.
Use $qdrant-memory to show the exact outdated memory ID before editing it.
Use $qdrant-memory to dry-run my authorized JSON migration; do not import yet.
```

Hermes users should use the official native Plugin Catalog first, as described
in [Hermes installation](#hermes-installation). Existing users can retain their
MemoryProvider and native tools. Use `hermes qdrant-memory` when the host exposes
it, or the executable in the plugin's Hermes-managed environment.
Install optional instructions with
`npx skills@latest add cnkang/skills --skill qdrant-memory -a hermes-agent`
or `hermes skills install cnkang/skills/qdrant-memory`. Automatic extraction and
prefetch remain Hermes lifecycle features. Loading a skill does not install
services, authorize writes or change configuration.

Update only this skill using `npx skills@latest update qdrant-memory -p` (use
`-g` for global scope). Keep its complete reference directory.

Maintenance list/export can select all collection users when no user selector
is provided. Check operator authorization and selectors. Preserve ledger and
ownership during recovery. Embedded storage requires exclusive access.
WriterLease is not a distributed lock across independent profiles. Migration
re-embeds. Vector reuse and scope remapping remain unsupported.
See [compatibility and validation boundaries](docs/qdrant-memory-compatibility.md).

## License

[MIT](LICENSE). Every independent skill package includes a license copy.
