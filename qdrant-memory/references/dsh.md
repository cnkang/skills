# DeepSeek Harness

**Do not install, update to, or enable the published npm Bundle
`@cnkang/qdrant-memory-dsh-bundle@0.2.0-rc.6`.** Its entry point imports
`#qdrant-native` before mode selection. The manifest maps that import to
`./native/index.js`, which the published tarball omits. Even `legacy` fails
to load. A local checkout or successful launcher preparation does not verify
the npm artifact. Do not downgrade or change an existing profile as a workaround.

**Published DSH Bundle rc.10 supports DSH `0.3.0-rc.3` and `0.3.0-rc.4` only.**
Use the [versioned npm package](https://www.npmjs.com/package/@cnkang/qdrant-memory-dsh-bundle/v/0.2.0-rc.10).
As checked on 2026-12-27, rc.10 is npm `latest` and `next`, and a
[published GitHub prerelease](https://github.com/cnkang/qdrant-memory-mcp/releases/tag/dsh-bundle-v0.2.0-rc.10).
The README embedded in that npm archive still calls rc.10 a candidate; the
registry and GitHub release establish its publication.
Newer DSH hosts, including 0.3.0-rc.5, npm `latest` and `next` 0.4.0-rc.1 and
`alpha` 0.4.0-alpha.3, are outside the declared range.
Check `dsh --version` before any setup. DSH 0.2.x and other 0.3.0 prereleases
are not supported. On another version, do not install, enable or use
`dsh plugin allow-version` to override the host check. Installing the Bundle
does not upgrade DSH. Back up the selected profile before a separately
authorized host or Bundle upgrade.

After approval, install the exact Bundle into the selected prepared profile
(`pnpm` must be on PATH):

```sh
dsh plugin --profile PROFILE add @cnkang/qdrant-memory-dsh-bundle@0.2.0-rc.10
```

For a separately authorized explicit MCP setup in a dedicated profile, use
the **Python/uvx overlay** with DSH's official `@deepseek-ai/dsh-mcp-client`.
Follow only the overlay section of the [English installation guide](https://github.com/cnkang/qdrant-memory-mcp/blob/main/docs/dsh-integration.md#alternative-pythonuvx-overlay)
or [中文说明](https://github.com/cnkang/qdrant-memory-mcp/blob/main/docs/dsh-integration.zh-CN.md#备选pythonuvx-overlay).
Unlike the Bundle, the overlay still requires DSH `0.3.0-rc.3`. Check the
overlay guide's exact host guard before use. It uses the published MCP 0.4.0
with Runtime 0.8.0 and `qdrant-memory-mcp-0.4.0.cordis.yml`. It does not load
the Bundle, capture turns or prefetch memory.
Loading this Skill does not authorize installing software or modifying a profile.

## Native lifecycle adapter (Bundle rc.10)

The [published Bundle](https://github.com/cnkang/qdrant-memory-mcp/releases/tag/dsh-bundle-v0.2.0-rc.10)
requires Node.js `^24.22.3 || >=26.13.1`. Its default Legacy mode pins Launcher
`0.1.0-rc.18`, which provisions Runtime 0.8.1 and locks `grpcio==1.86.1`.
Owner modes use the separately configured Runtime (0.8.0 or 0.8.1) and HTTPS
Owner; installing the Bundle does not upgrade them.
The earlier published rc.8 uses Launcher rc.16 and Runtime 0.8.0. The npm-only
rc.9 uses Launcher rc.17 and Runtime 0.8.1 with `grpcio==1.84.0`.
Keep existing installations unless the user authorizes an upgrade; back up
the profile and stop its writers before changing the Bundle.
The private Native module is not a separate publication.
Runtime 0.6.2 added recovery for persisted Owner events.
When `auto_capture.enabled` is true, DSH session recovery checks
eligible receipts and automatically sends `remote-event --action retry` for
`ACCEPTED`, `PENDING`, and `FAILED` events, reusing each stable event ID. This
does not ask for separate per-event confirmation; the Owner still checks the
configured token, scope, and idempotent receipt. Enable automatic capture only
when unattended retries are authorized for that profile. Disable it to stop
background capture and recovery. Full protected Cloud acceptance with real
models and Desktop GUI acceptance remain unverified for this release.

The rc.10 Bundle defaults to `mode: legacy`, preserving the existing four tools
without requiring an Owner token. It rejects automatic memory in Legacy mode.
`native-owner` selects only the HTTPS Owner lifecycle; `unified-owner` connects
the four tools through the Runtime's stdio bridge and Native lifecycle to the
same HTTPS endpoint and token. An unreachable Owner fails the actual tool call,
even if the tool inventory loaded. Changing modes never migrates existing profile data. Do not combine the Bundle with the old
overlay or the private Native package.

One Owner-enabled DSH profile represents one trusted identity; a shared Host
does not authorize every person using it. First enabling Capture excludes
earlier history. Recovery may replay only turns after the durable activation
boundary, using stable Owner receipts; no implicit backfill is authorized.

The rc.10 Bundle keeps `auto_recall.enabled`, `auto_capture.enabled`, and
`memory_injection.enabled` false by default. Recall needs both recall and
injection enabled; capture is independent. It asks DSH's current model route to
extract candidates and sends those candidates, not the raw assistant transcript,
to the authenticated Python Owner. DSH's configured model still receives the
turn content for extraction. Use a distinct Owner token for each unrelated DSH
profile. On a shared Owner, bind each unrelated profile to a distinct logical
agent and private space.
Runtime remains responsible for scope, relation review, deduplication,
durable receipts and Qdrant writes. No automatic sharing between DSH, Hermes,
or WorkBuddy private profiles is implied.

For the Bundle's storage modes, mode changes, uninstall and recovery, read the
[Bundle configuration guide](https://github.com/cnkang/qdrant-memory-mcp/blob/dsh-bundle-v0.2.0-rc.10/integrations/dsh/bundle/README.md).
For the Native adapter's configuration recipes and its separate rollback
(disable the switches, then remove only the Native plugin), read the
[Native adapter guide](https://github.com/cnkang/qdrant-memory-mcp/blob/dsh-bundle-v0.2.0-rc.10/integrations/dsh/native/README.md#migration-rollback-and-troubleshooting).
See the [rc.10 release record](https://github.com/cnkang/qdrant-memory-mcp/releases/tag/dsh-bundle-v0.2.0-rc.10)
for the published package, packed-host verification and remaining limitations.
Isolated install, rollback and removal passed on both supported DSH versions.
These checks do not establish real-model or Desktop GUI acceptance.

## Explicit MCP setup

Install this canonical `qdrant-memory` directory under a standard DSH Skill
root, such as `.agents/skills` in the selected project. DSH discovers
`qdrant-memory/SKILL.md` under that root. Keep its `references` and `scripts`
together. DSH's filesystem provider also
supports custom Skill roots. Point it at the directory that contains
`qdrant-memory`, not at `SKILL.md`. Do not maintain an independently edited copy.

Choose a DSH memory profile. A dedicated profile is recommended. Authorized
agents can also share one profile when they connect one at a time, under the
[shared memory](shared-memory.md) rules. Prepare the backend before you enable
the MCP overlay. DSH can start and close a temporary probe process before it
starts the persistent connection. Never put downloads or initialization in that
probe.
Apply the additional overlay with `dsh web --patch /absolute/path/to/overlay`.
Do not overwrite `cordis.patch.yml` or modify the default Profile. Enable only
one Qdrant Memory overlay per profile. Never combine it with a Bundle.

The four-tool checks below apply to the overlay. In rc.10
they also apply to `legacy` and `unified-owner`. The `native-owner` mode
opens no MCP connection and provides no MCP tools.

With server name `qdrant-memory`, discover:

| Tool | Operation |
| --- | --- |
| `mcp__qdrant-memory__qdrant_memory_search` | Scoped recall |
| `mcp__qdrant-memory__qdrant_memory_add` | Authorized explicit save |
| `mcp__qdrant-memory__qdrant_memory_update` | Authorized exact-ID replacement |
| `mcp__qdrant-memory__qdrant_memory_delete` | Authorized exact-ID deletion |

DSH scrubs credential-shaped variables from inherited stdio environments.
Explicitly forward required credential variables in the trusted MCP configuration
with `!!js process.env.VARIABLE`. Do not put secret values in YAML, arguments,
Skill text, transcripts or diagnostics. Respect DSH tool approval and cancellation.

For explicit MCP, a connected transport and four discovered
tools do not establish backend readiness. If preparation is pending or fails,
report that no operation succeeded. These MCP checks do not apply to
`native-owner`, which has no MCP transport or tools.
After an interruption, the outcome of a write can stay unknown. Do not repeat
an uncertain write unless a repeat is safe for that operation. To check the
result, compare the exact operation and its ID, not search ranking. For
acceptance, save a synthetic fact in one session. Retrieve and use it in a
fresh session without the old transcript. Then verify exact-ID update/delete
and full host restart persistence. Distinguish official client tests from
model/GUI acceptance. Neither implies automatic extraction or prefetch.

Use [maintenance](maintenance.md) through the standalone CLI when authorized.
Do not require Hermes CLI or WorkBuddy metadata. Never bypass WriterLease or open
the same embedded storage from two hosts. See [shared memory](shared-memory.md).
