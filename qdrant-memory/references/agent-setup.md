# Connect an agent

For shared mode, use [shared-memory setup](shared-memory.md) and [security boundaries](shared-security.md). Give each agent only its fixed-grant Owner token. Never add database write keys or mount Owner state into an agent.

Check the selected profile read-only first. Use [runtime setup](runtime.md)
for installation. Only run `init` on a separately authorized destination;
`doctor` can also open storage. Use absolute executable/profile paths.
Register only the selected MCP entry with the user's authorization.
Loading or installing the Skill does not authorize changing settings.

Hermes users should start with the official native Plugin Catalog; see
[Hermes interface choice](../SKILL.md#hermes-interface-choice). The other
harnesses below are maintained for their existing interfaces. Before changing
any host, follow [preflight](preflight.md). Check the host's existing entries
and register only one Qdrant Memory connection per profile.

The commands below use the standalone Runtime 0.8.1 installed through
[runtime setup](runtime.md). An existing MCP 0.4.0 installation uses Runtime
0.8.0; retain its executable and profile unless the user authorizes a change.

## Codex CLI

Inspect `codex mcp list` and the installed Codex plugins first. The official
Codex plugin is available from the `cnkang` GitHub marketplace. If the user
chooses that plugin, follow [Codex installation](codex.md#codex-plugin-installation)
and do not also run the manual registration below.

For a separately authorized manual connection:

```bash
codex mcp add qdrant-memory -- /private/path/qdrant-env/bin/qdrant-memory \
  --home /private/path/profile mcp
codex mcp list
```

Check `codex mcp add --help` for the installed CLI's options.

## Claude Code

```bash
claude mcp add --transport stdio qdrant-memory -- \
  /private/path/qdrant-env/bin/qdrant-memory --home /private/path/profile mcp
```

Choose local/project/user configuration scope deliberately. See the
[official guide](https://code.claude.com/docs/en/mcp).

## OpenCode

Check `opencode --version` and `opencode mcp add --help`. On OpenCode versions
that support the following command syntax, register the local server:

```bash
opencode mcp add qdrant-memory -- /private/path/qdrant-env/bin/qdrant-memory \
  --home /private/path/profile mcp
opencode mcp list
```

The current CLI writes project configuration by default; add `--global` before
`--` for a global entry. Use manual configuration if the installed CLI does not accept this syntax.

For manual config, V1 puts entries directly under `mcp` with `enabled`. V2 uses
`mcp.servers` and optional `disabled`. Merge only the selected entry into the
existing `opencode.json` or `opencode.jsonc`.

OpenCode V2:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "qdrant-memory": {
        "type": "local",
        "command": ["/private/path/qdrant-env/bin/qdrant-memory", "--home", "/private/path/profile", "mcp"]
      }
    }
  }
}
```

OpenCode V1:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "qdrant-memory": {
      "type": "local",
      "command": ["/private/path/qdrant-env/bin/qdrant-memory", "--home", "/private/path/profile", "mcp"],
      "enabled": true
    }
  }
}
```

See the [current OpenCode guide](https://opencode.ai/docs/mcp-servers/) or the
[V2 guide](https://dev.opencode.ai/v2/docs/mcp-servers/) before editing.

## Pi

```bash
pi mcp add qdrant-memory -- /private/path/qdrant-env/bin/qdrant-memory \
  --home /private/path/profile mcp
pi mcp list
```

Pi adds user-level servers by default; add `-l` before the server name for
project configuration in a trusted project. Older Pi versions without
`pi mcp` can use a separately installed MCP extension or the standalone CLI.
See [Pi MCP documentation](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/mcp.md).
Load the skill with `/skill:qdrant-memory` after installation/discovery.

Published Runtime 0.8.1 retains the standard stdio MCP interface and the
`remote-call` and `remote-event` commands used by the optional Pi Owner
extension. This source comparison establishes interface availability.
Recorded Pi host checks used Runtime 0.2.2, 0.7.3 and, for the current MCP
repository's Owner lifecycle CI configuration, 0.8.0; they do not establish
Pi acceptance with Runtime 0.8.1. Pi 1.12.0 was the latest npm release on
2026-12-27; its use with Qdrant Memory has not been recorded here.
Keep the [optional Pi lifecycle extension](universal-owner.md) separate and
off unless the user authorizes it.

## VS Code Copilot and Copilot CLI

Prepare the profile first. For the VS Code Copilot harness, merge this entry
into the workspace-root `.mcp.json`, then select the Copilot harness in chat:

```json
{
  "mcpServers": {
    "qdrant-memory": {
      "type": "stdio",
      "command": "/private/path/qdrant-env/bin/qdrant-memory",
      "args": ["--home", "/private/path/profile", "mcp"]
    }
  }
}
```

The deprecated VS Code Local harness uses `.vscode/mcp.json` with a different
`servers` structure. Do not copy one format into the other. Use absolute paths;
workspace configuration is often shared through source control, so keep
credentials out of it. See the
[VS Code MCP guide](https://code.visualstudio.com/docs/copilot/customization/mcp-servers).

For a separately authorized Copilot CLI user-level connection:

```sh
copilot mcp add qdrant-memory -- /private/path/qdrant-env/bin/qdrant-memory --home /private/path/profile mcp
copilot mcp list
```

The CLI stores this entry in `~/.copilot/mcp-config.json`. Check both user and
workspace configurations before adding an entry. See the
[Copilot CLI guide](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers).
To use the published MCP distribution instead, follow the
[MCP quickstart](https://github.com/cnkang/qdrant-memory-mcp/blob/59eaae7c57ca5293faa4128a3baa1417b0862f91/docs/quickstart.md#vs-code-copilot)
for MCP 0.4.0 with Runtime 0.8.0.

Copilot can start a server for each session. Stop the previous process and
confirm it exited before opening another session against the same embedded
profile. Recorded Copilot acceptance used earlier MCP and Runtime versions;
these Runtime 0.8.1 configurations are based on the same stdio interface and
have no separate recorded Copilot acceptance. Manual configuration does not
establish GitHub Registry one-click installation.

## Other agents and Hermes

Compatible stdio MCP clients can discover four `qdrant_memory_*` tools. Hosts
may prefix their names. Agents with command execution can use the JSON CLI through
[usage](usage.md). Interface compatibility is not a claim that every host/model
has been tested.

Hermes users can keep native tools without switching profiles. Use
`hermes qdrant-memory` for maintenance/migration when the active host exposes
it; otherwise use the `qdrant-memory` executable from the enabled plugin's
Hermes-managed environment with the same profile. See [commands](commands.md).
Standalone adds scoped CRUD.
Avoid concurrent embedded writers against the same storage.

Use one memory interface per Hermes profile. Start with the official native
Plugin Catalog (`hermes plugins install qdrant-memory --no-enable`) after
authorization. Check `hermes plugins list` and `hermes mcp list`, and follow
[Hermes interface choice](../SKILL.md#hermes-interface-choice).
Installation alone does not authorize provider switching. Keep the current
provider and data in place. Register MCP instead only when the user chooses
that interface, never alongside the native provider for the same profile.
