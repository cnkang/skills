# Changelog

## Unreleased

- Check that README catalog versions match each skill's `metadata.version`,
  and that the default Runtime pin in CI and install docs matches
  `qdrant-memory/scripts/install_runtime.py`.
- Extend repository validation to check distribution documentation, install
  commands, Runtime/MCP dependencies, Hermes Catalog pins, publication status,
  and consistency between the English and Chinese READMEs.

### qdrant-memory 0.4.12

- Add preflight guidance for identifying the host, installed Skill and Runtime,
  Native or MCP interface, existing memory, other memory plugins, migration
  needs, permissions and verification results.
- Direct Hermes users to the official native Plugin Catalog first and document
  its published Runtime 0.8.1 pin and the Hermes 1.0.1 fallback catalog.
- Document published DSH Bundle rc.10 with Launcher rc.18 and Runtime 0.8.1,
  the official Codex plugin separately from its experimental lifecycle adapter,
  published WorkBuddy Connector 0.2.7 and draft 0.2.8, and Pi compatibility
  limits. Add VS Code Copilot and Copilot CLI setup and OpenCode V1/V2 examples.
- Correct shared-memory guidance to describe the existing opt-in Native Owner
  capture, and explain how to run maintenance when Hermes does not expose
  `hermes qdrant-memory`.
- Align both READMEs and restore the published snapshot headings for Skills
  0.4.10 and 0.4.11, preserving their historical release notes.
- No installation pin, dependency lock, provider or memory data changes.
  Updating this Skill requires no data migration. The HTTPX exception approved
  for the published 0.4.11 snapshot does not extend to this unreleased version.

## skills-20261220.1 — 2026-12-20 (UTC)

### qdrant-memory 0.4.11

- Update the optional standalone installer to published Runtime 0.8.1 and
  verify its wheel in the required acceptance jobs. MCP distribution 0.4.0
  continues to pin Runtime 0.8.0, as do the tested published DSH and WorkBuddy
  routes. Skill installation alone does not upgrade those routes or any
  existing profile.
- Record the maintainer's snapshot-only acceptance of the existing
  SNYK-PYTHON-HTTPX-23352778 finding in the optional Runtime installation.
  Guarded Runtime-owned requests retain their mitigations; host-supplied
  clients are outside that protection. Scans and all other gates are unchanged.

## skills-20261219.1 — 2026-12-19 (UTC)

- Add a Python 3.15 hash-locked CI package leg and Linux-first native
  qualification policy: macOS jobs skip on ordinary/documentation changes,
  native-sensitive changes run a representative native subset, and `main` /
  manual full qualification retain the full generic Linux/Windows matrix plus
  representative native jobs. Rewrite the generic package lock for Python 3.15
  without adding a new Python 3.14 leg.
- Document Python 3.15 installer qualification and upstream blockers in
  [Python 3.15 notes](docs/python-315.md).

### qdrant-memory 0.4.10

- Restore the protected Owner policy argument in the Runtime 0.7.3 policy
  upgrade workflow. An enrolled destination needs the same `--policy` file
  for `upgrade plan`, `plan --replace`, `apply` and `resume`; Runtime refuses
  it otherwise. A private, unenrolled destination omits `--policy`.
- Document the published DSH Bundle rc.8 for DSH 0.3.0-rc.3 and 0.3.0-rc.4.
  Legacy mode uses Launcher 0.1.0-rc.16 and Runtime 0.8.0. The separately
  authorized Python/uvx overlay still requires DSH 0.3.0-rc.3. Do not install
  broken Bundle rc.6.
- Document how to verify a single MCP connection and the four expected
  tools in host inventories. Keep automatic capture separate from explicit
  tools and require evidence before saving engineering lessons.
- Installing the Skill alone does not authorize a provider switch or a second MCP connection.
- Default the optional standalone installer to public Runtime 0.8.0; the metadata-only MCP distribution 0.4.0 uses the same Runtime. Existing profiles are not migrated. Preserve the previous wheel lock for explicit probes.
- Ordinary stdio supports SDK 1.x/2.x; only the opt-in isolated entry requires SDK 2.3+ and HTTPX2. Hermes native requires Hermes 1.0.1+.
- Document the maintainer's one-time release exception for Skill 0.4.10 and
  SNYK-PYTHON-HTTPX-23352778. The Skill alone installs no Python dependencies;
  running the optional Runtime installer can still resolve affected standard
  HTTPX. Runtime 0.8.0 protects its guarded HTTP paths against decoded compressed
  responses, not host-owned clients. No scan, threshold or other gate changes.

## skills-20261128.1 — 2026-11-28 (UTC)

### qdrant-memory 0.4.9

- Add memory judgment guidance under progressive disclosure: `memory-policy.md`
  (recommended category vocabulary, admission policy, trust and freshness),
  `search-policy.md` (when to search, query construction, multilingual queries,
  natural impact reporting) and `experience-capture.md` (evidence-backed
  recording of verified engineering lessons).
- State the actual interface limits. Only `qdrant_memory_search` accepts a
  category filter. `add` and `update` accept text and an exact ID. The taxonomy
  stays optional vocabulary and never becomes a schema or a data scope.
- Record that automatic task learning is not part of the shipped Runtime, and
  point to the Runtime design assessment. No tool, schema or Runtime behavior
  changes in this release.
- Rewrite the Skill description around the situations that need memory: continuing
  earlier work, applying a past decision or preference, repeating a known problem,
  following an established procedure, or recording a verified lesson.
- Correct the DSH distribution status. Bundle `0.2.0-rc.6` and launcher
  `0.1.0-rc.15` are published on npm and select Runtime 0.7.3. Their
  verification limits stay unchanged.
- Align the tool contract text with the shipped schemas: `add` takes text,
  `update` and `delete` take an exact ID, the category filter is an exact match,
  the default search limit is eight records, and each argument is capped. Split
  the example calls so each one is valid JSON.

## skills-20261123.1 — 2026-11-23 (UTC)

### qdrant-memory 0.4.8

- Align install guidance and the bundled installer with published Runtime 0.7.3
  and metadata-only MCP distribution 0.3.7; retain the 0.7.2 wheel lock as a
  compatibility probe.
- Document Runtime 0.7.3 upgrade-plan watermarks, reset epochs, checkpoint
  verification, invalidation, Shared Owner receipt blockers and ENOSPC retry
  behavior. Runtime installation remains separate from policy adoption.
- Update DSH guidance to published Bundle rc.5 / launcher rc.14 and label
  Bundle rc.6 / launcher rc.15 as unpublished candidates.
- Keep Skills snapshot publication separate from merging the default branch;
  readers must select a published snapshot containing qdrant-memory 0.4.8.

## skills-20261118.1 — 2026-11-18 (UTC)

### qdrant-memory 0.4.7

- Default the bundled Runtime installer to published Runtime 0.7.2 and verify
  the 0.7.2 wheel SHA-256 in the required current-runtime lane.
- Keep the 0.7.1 wheel lock as an explicit compatibility probe and retain the
  0.2.2 standalone fixture. A newer installed version is still accepted without
  reinstalling an existing environment.
- Document the Runtime 0.7.2 upgrade-plan write watermark. `apply` and `resume`
  refuse an interrupted plan when a later local write crossed the stop-write
  boundary. A plan without a watermark needs `upgrade plan --replace`.
- State the watermark scope in the operator guidance. It covers writes recorded
  in the selected profile's local Ledger only.

## skills-20261115.2 — 2026-11-15 (UTC)

### qdrant-memory 0.4.6

- Default the bundled Runtime installer to published Runtime 0.7.1 and verify
  the 0.7.1 wheel SHA-256 in the required current-runtime lane.
- Keep the 0.7.0 wheel lock as an explicit compatibility probe and retain the
  0.2.2 standalone fixture; newer versions are accepted without reinstalling an
  existing environment.
- Document the 0.7.1 interrupted-upgrade recovery boundary: keep writers
  isolated when resuming an interrupted plan, and replace a plan whose
  maintenance window was broken instead of reusing its recovery point.

## skills-20261115.1 — 2026-11-15 (UTC)

- Republish the controlled skill catalog at a new annotated snapshot whose
  release notes list every skill version. Skill content and versions are
  unchanged from `skills-20261114.1`. qdrant-memory remains 0.4.5.

## skills-20261114.1 — 2026-11-14 (UTC)

### qdrant-memory 0.4.5

- Document the Runtime 0.7.0 policy upgrade: `upgrade plan`, `apply`, `resume`
  and `status` for an existing destination, with the maintenance window,
  blocker reference, recovery point and rollback boundaries.
- Install Runtime 0.7.0 by default and verify the public wheel hash in the
  current-runtime lane. The Runtime wheel lock covers 0.7.0 and the optional
  probe keeps every earlier checked-in lock.
- Keep the MCP boundary explicit: no maintenance route is exposed through MCP,
  no connection creates payload indexes and no upgrade runs automatically.

## skills-20261113.2 — 2026-11-13 (UTC)

### qdrant-memory 0.4.4

- Report the exact unsafe POSIX requirements-lock path and show how to remove
  group/world write access without changing the existing security checks.
- Reject pip environment-variable expansion in active lock lines after
  continuation joining and comment removal; keep commented references valid.
- Clarify the trusted requirements-lock rules in the Runtime reference.

## skills-20261113.1 — 2026-11-13 (UTC)

### qdrant-memory 0.4.3

- Reject pip requirements includes hidden behind a UTF-8 BOM and reject invalid
  UTF-8 before invoking pip.
- Keep strict Windows ACL checks on the selected lock and its immediate parent;
  check higher ancestors for rights that can replace or redirect the path, and
  ignore inherit-only entries when checking the ancestor itself.
- Document DSH's opt-in automatic retries for eligible persisted Owner event
  receipts and update the pinned Bundle guide and readiness report links.
- The other four skill versions are unchanged.

## skills-20261112.1 — 2026-11-12 (UTC)

### qdrant-memory 0.4.2

- Default new installs and current-release acceptance to the published Runtime
  0.6.2 wheel; pin its immutable source commit for explicit source verification.
- Document Runtime 0.6.1's authenticated Owner extraction-v1 candidate-event
  boundary and Runtime 0.6.2's receipt-scoped retry for persisted `FAILED`
  events, without implying that the Skill installs Codex hooks or authorizes
  automatic capture.
- Correct DSH guidance: Runtime 0.6.2 is published, while its protected Cloud
  matrix, full UPDATE/CONFLICT and cross-client acceptance, and Desktop
  acceptance remain release gates.
- Publish qdrant-memory 0.4.2 in the versioned Skills snapshot; the other four
  skill versions are unchanged.

### Changes carried forward from the 0.4.1 source candidate

- Require `--requirements-lock`, its containing directory and every ancestor to
  be free of other-account writes (and macOS allow ACLs) before pip consumes
  it; POSIX permits a writable ancestor such as a root-owned mode-1777
  directory only when its sticky bit prevents replacement. Windows checks the
  directory, every ancestor, and file DACLs. The lock must be self-contained:
  `-r`/`-c` includes are rejected so pip reads only the validated file.
- Verify Codex profile selection through the plugin's effective environment and
  launcher doctor; a standalone CLI status command only checks its own path.
- Distinguish the logical embedding model from its immutable ONNX artifact
  repository.

## skills-20261105.1 — 2026-11-05 (UTC)

### qdrant-memory 0.4.0

- Rebuild the versioned snapshot after CI and release-guide updates. The
  qdrant-memory skill source is unchanged from `skills-20261104.1`; other skill
  package versions are unchanged.

## skills-20261104.1 — 2026-11-04 (UTC)

### qdrant-memory 0.4.0

- Default new installations to Runtime 0.6.0 and retain the explicit Runtime
  0.2.2 compatibility baseline. Update the current-release CI lock and examples.
- Document Codex v1/v2 inspection, authorized migration and bounded portable
  handoff, including supported Windows local-file security checks.
- Keep native adoption separate from checksum verification: handoff remains
  HANDOFF_PENDING with native_verified=false until confirmed in the client.
- Preserve standard JSON/Markdown exports, original harness data and stored
  memories when an integration is removed. The four other skills are unchanged.

## skills-20261102.2 — 2026-11-02 (UTC)

### qdrant-memory 0.3.8

- Default new Runtime installations to the published Runtime 0.5.5 release and
  record its immutable source commit. Keep accepting already-installed versions
  that meet or exceed the requested version.
- Update the current MCP distribution reference to 0.2.9 and align the
  three-platform current Runtime acceptance lock with Runtime 0.5.5.
- Keep the four existing skills at their current versions.

## skills-20261102.1 — 2026-11-02

### qdrant-memory 0.3.7

- Default new Runtime installations to the published 0.5.4 maintainability
  release. The installer keeps accepting an installed Runtime that is newer than
  the requested version.
- Require every CI install from a package index to come from a hash-locked
  file, and keep the SonarCloud scan in the validation workflow.
- Move the Pi host acceptance harness past the `minimatch` advisory and the CI
  locks past the `pytest` tmpdir advisory.

## skills-20261101.1 — 2026-11-01

### qdrant-memory 0.3.6

- Default new Runtime installations to the published 0.5.3 P0 fix. Preserve
  Runtime 0.2.2 as an explicit private compatibility baseline and keep its
  immutable CI coverage alongside current-release validation.
- Document diagnosis and supported recovery for `writer_busy` and other
  initialization failures, including the local-only scope of WriterLease.

## skills-20261029.1 — 2026-10-29

### qdrant-memory 0.3.5

- Select Runtime 0.5.2 for Owner controls and record the current MCP
  distribution version. The Owner install example now names Runtime 0.5.2.
  Describe the replay contract for an interrupted remote write. No permission or
  installer rule changed.

## skills-20261027.2 — 2026-10-27

### Catalog distribution and CI

- Move development-only Python tests for conventional-commit-batcher, dev-jev,
  repository-quality-gate-fixer and sonarcloud-link-inspector into the
  repository-level `tests/` directory. Patch-bump those four skills so installed
  packages contain runtime resources only.
- Set `ignore-scripts=true` for the Pi host acceptance npm package so local
  installs follow the same no-lifecycle-script policy as CI.
- No skill runtime behavior, interfaces or dependencies changed.

## skills-20261027.1 — 2026-10-27

### Catalog distribution and CI

- Override the Pi acceptance host's transitive `undici` dependency to 8.12.3,
  resolving the high-severity GHSA-xjj6-f33q-929c denial-of-service advisory.
  The pinned Pi SDK version and acceptance behavior are unchanged.

## skills-20261024.1 — 2026-10-24

### qdrant-memory 0.3.4

- Select Runtime 0.5.1 for Owner controls and record the current MCP
  distribution version. No install command, permission or installer rule
  changed.
- Keep the private compatibility baseline and all authorization checks.

## skills-20261023.2 — 2026-10-23

### qdrant-memory 0.3.3

- Describe Runtime 0.5.0 Owner and protected destination controls as published
  features. Pin their guide to the reviewed release source and the merged MCP
  adapter revision. Keep preview adapter, Cloud evidence and model quality limits.
- Retain the independent minimum installer baseline and all authorization checks.
- Align the English and Chinese catalog versions. No other Skill version changes.

## skills-20261023.1 — 2026-10-23

### qdrant-memory 0.3.2

- Include installer isolation and native parent ACL checks. Reject unsafe
  environments before setup. Read trusted hash locks in their original
  directory and keep isolated, fixed-argument subprocess calls.
- Align the optional Owner preview guide with reviewed Runtime and MCP main
  source revisions. Preserve the independent published installation baseline.
- Keep English and Chinese catalog version guidance consistent.
- Document the HTTPS requirement for non-loopback embedding endpoints,
  including endpoints without credentials.

### Catalog distribution and CI

- Build reproducible WorkBuddy ZIP files and checksums for each controlled
  catalog skill. Annotated snapshot tags prepare verified Draft Release assets
  before publication. Generated packages include bilingual metadata.
- Let a manual preview run select one catalog skill through the `skill` input.
  An empty input builds every catalog skill.
- Enable grouped weekly Dependabot updates for GitHub Actions pins.

## qdrant-memory 0.3.1

- Add a shared-security reference: protected enrollment, Owner-only write
  credentials, diagnostic limits, coherent backups and unsupported remote
  transport. Link setup and maintenance guidance to it.
- Separate unpublished Runtime hardening work from the released 0.3.0 baseline.
- Fix the exact-ID authorization contract test so each tool receives valid
  arguments. The scope denial assertion is unchanged.

## qdrant-memory 0.3.0

- Add the cross-agent shared-memory reference: single-owner service, loopback
  bridge, explicit spaces, grants, revisions and retry rules. The service is
  opt-in and operator-configured.
- Separate private and shared workflows. Private records stay isolated. A
  read-only grant cannot mutate. Native Provider automatic shared extraction
  remains out of scope.
- Document the Runtime 0.4.0 install path and the WorkBuddy and DSH client
  configuration.

## qdrant-memory 0.2.6

- Route DeepSeek Harness and WorkBuddy users to dedicated setup references:
  tool-catalogue discovery, credential and scope boundaries, and acceptance
  steps for the four scoped MCP tools.
- Document the shared Runtime installation options and the connector Skill pin.
- Clarify retry and profile-sharing guidance for explicit memory operations.

## qdrant-memory 0.2.5

- Pin Runtime 0.2.2 and MCP distribution 0.1.2 with MCP Python SDK 1.x/2.x
  support. Keep the four scoped tools and stdio configuration unchanged.
- Verify installation through the Runtime server adapter instead of the
  SDK 1.x-only FastMCP import. Exercise both SDK majors in standalone acceptance.
- Synchronize English and Chinese installation guidance and version references.

## qdrant-memory 0.2.4 — 2026-10-13

- Default authorized backend installation to exact PyPI Runtime 0.2.1, with
  optional immutable source installation and version/provenance verification.
  Reuse matching environments and refuse implicit upgrades of other versions.
- Recommend MCP distribution 0.1.1 for MCP-focused agents. Both installation
  choices use the same Runtime and require no Hermes installation.
- Document deterministic explicit-add deduplication: distinct texts remain
  separate even when highly similar, without an LLM. Preserve scope, writer
  ownership, Hermes lifecycle, and authorized maintenance boundaries.
- Synchronize English and Chinese README version guidance and validate the
  installer and standalone CLI/MCP contracts across supported platforms.

## Earlier updates

- Apply Simplified Technical English across all skill documentation: shorter
  sentences, no semicolons, active voice. No interface changes.

- **qdrant-memory 0.2.3:** recommend one memory interface for each Hermes
  profile in the skill guidance and MCP/Hermes setup notes. Direct users to
  enable the native plugin when needed, then select it with `hermes memory
  setup`. The bundled installer detects Hermes and prints an advisory. The
  advisory recommends the native plugin when it is missing. It reports an
  installed plugin that is disabled or not selected as the memory provider. It
  states that the skill is not necessary for Hermes only when the plugin
  is enabled and selected. It infers the plugin state from the active
  profile's config.yaml and never runs a Hermes command. Other agents can
  still use the runtime. No interface changes.

- Clarify public Qdrant compatibility and authorized runtime setup guidance.
  Exclude local environment secrets while retaining publishable example files.

- **qdrant-memory 0.2.2:** pin new backend installation and required runtime CI
  to the merged backend PR #35 with the transcript-author isolation fix. Preserve
  CLI/MCP interfaces. Document that receiving the security update requires a fresh
  private environment because the installer never upgrades an existing runtime.

- **qdrant-memory 0.2.1:** make the four MCP tools, skill/runtime separation,
  local stdio setup and verified host boundaries explicit. Keep Hermes lifecycle
  compatibility and sequential shared scopes. Pin installation and CI to the
  tested merged backend snapshot, refreshed after backend PR #34. Bundle an
  authorized missing-backend installer. Reject shell-sensitive POSIX environment
  paths before pip creates CLI wrappers, with literal-path and space-path
  regression checks in installation acceptance. Require real npx distribution,
  fresh VCS installation and CLI/MCP acceptance in CI. No backend runtime
  interface changes.

- **qdrant-memory 0.2.0:** agent-neutral standalone JSON CLI and stdio MCP
  instructions, fixed-profile scope, Codex/Claude Code/OpenCode/Pi setup, and
  no-Hermes runtime acceptance. Preserve the original Hermes tools and CLI.
  Automatic extraction remains its lifecycle feature. Pin the additive backend
  source until a release includes standalone support.

- **Second agent host:** add MIT Pi Coding Agent 1.1.0 SDK acceptance with a
  pinned integrity-checked npm lockfile. Eleven tests exercise all five packages'
  discovery and explicit expansion plus real Qdrant reference reads. Three OS
  jobs, zero-skip JUnit gates and required-check aggregation need no paid API,
  account, model download or GPU. Model responses are deterministic fixtures.

- **qdrant-memory 0.1.0:** one independent document-only package with
  usage, maintenance and migration workflows loaded on demand, using the Hermes
  Qdrant plugin v0.1.0 public tools/CLI.
  Scope, exact-ID checks, writer ownership, destructive recovery and unsupported
  vector reuse are explicit. No plugin core, direct write path or auto-setup.
- **Validation/distribution:** controlled five-skill catalog, document-only
  package support, 21 bounded selections retaining all 15 legacy subsets,
  Qdrant Codex/Hermes paths and document-only selective/pinned/source updates.
  A separate offline CI job checks the immutable plugin release parser/tool
  contract. Three-platform Hermes Hub and disposable runtime E2E use pinned host
  and plugin sources, real embedded storage and local HTTP embedding fixtures.
  JUnit artifacts, rejection of skipped/empty acceptance and a required-checks
  aggregate complete the CI gates. No production services. Existing skill
  versions and paths remain.

- **conventional-commit-batcher 4.0.0 (breaking):** one native skill entrypoint.
  Legacy hidden adapters and AGENTS/CLAUDE files move to opt-in templates. Existing
  external adapters require deliberate migration. Safety checks read index blob
  sizes, handle special paths and unresolved index entries, and withhold secret
  snippets from reports.
- **repository-quality-gate-fixer 0.8.0:** local installed-skill scanning is off by
  default. Opt in with `--skill-scan`. The `--no-skill-scan` flag remains supported.
  Home-path display handles Windows separators, case and UNC paths. Git fixtures
  use an explicit identity so tests do not depend on user configuration.
- **sonarcloud-link-inspector 1.1.0:** EU/US routing, precise URL/endpoint validation,
  bounded transient-only retries, retained batch failures, fetch statuses and
  process exit codes. Existing data fields remain. Callers should now handle
  nonzero exits for partial/failed results or invalid input/configuration.
- **dev-jev 0.2.0:** host-neutral instructions and optional Hermes provider setup.
  Neutral telemetry arguments and platform paths keep legacy argument, field and
  log-reading compatibility. Missing providers never block the main task.
- **Distribution:** individual/selected installation and updates, self-contained
  licenses, native UI metadata, package validation and isolated CLI regressions.

Unit, packaging and CLI results are separate from live-host/model behavior.
Snapshot tags and release publication occur after authorized review/merge.
