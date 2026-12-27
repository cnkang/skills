# WorkBuddy

Use the [Qdrant Memory connector guide](https://github.com/cnkang/qdrant-memory-mcp/tree/main/integrations/workbuddy).
The [published Connector 0.2.7 ZIP](https://github.com/cnkang/qdrant-memory-mcp/releases/tag/workbuddy-v0.2.7)
pins Launcher 0.1.0-rc.16 and Runtime 0.8.0, and embeds Skill 0.4.10 at
`85f50ff8a880538031f27cab42c9976f571f9b2b`. The separate Python/uvx route
uses MCP 0.4.0 with Runtime 0.8.0. A Release ZIP does not establish
WorkBuddy Marketplace or Desktop GUI acceptance.

As checked on 2026-12-27, Connector 0.2.8 remains a draft at tag
`workbuddy-v0.2.8` (`a669758f06a88f5556acfc5374dff289abb70076`), with no public
GitHub release. It prepares Launcher 0.1.0-rc.18, Runtime 0.8.1 and Skill
0.4.11. Preserve the draft; use published 0.2.7 for public installation.
Updating the standalone Skill does not update the Skill or Runtime embedded
in either connector.

The connector requires WorkBuddy 5.0.0 or newer. Verify the downloaded ZIP
against its SHA-256 file. The managed connector uses its own
`profiles/workbuddy/local` under the managed data root; a custom Python/uvx
connection uses the profile passed with `--home`. Choose one of these routes
and preserve the existing profile during an authorized update.
The connector packages this canonical Skill at an exact commit. Keep its body
and references together. WorkBuddy-specific metadata belongs to the connector.

Discover the four scoped `qdrant_memory_*` MCP tools, including any prefix shown
by WorkBuddy. Follow [usage](usage.md) for authorized saves and exact-ID edits.
The MCP connection provides explicit operations, not automatic turn capture.

The Qdrant Memory connector starts a managed launcher. On first use, the
launcher prepares a private Python runtime and a CPU embedding model. It does
not require a system Python, uvx or Ollama installation. Preparation needs
network access and can take several minutes. A successful connection does not
mean the backend is ready. An unready tool error never means a save succeeded.
Retry after preparation. Never queue a write. Do not repeat an uncertain write
unless a repeat is safe for that operation.

Advanced users can choose custom MCP with the published Python/uvx distribution
and a separately prepared backend instead. Follow the
[connector guide](https://github.com/cnkang/qdrant-memory-mcp/tree/main/integrations/workbuddy)
for both routes and their documented status. Describe installation and support
only as the guide documents them.

Keep WorkBuddy's profile separate from DSH and Hermes. This separation is
recommended. Authorized agents can also share one profile when they connect
one at a time, under the [shared memory](shared-memory.md) rules. Loading this
Skill does not authorize software installation, profile replacement, erasure
or migration.
Credentials belong in the host's credential form/environment, not Skill files,
arguments or diagnostics. Use [maintenance](maintenance.md) for authorized CLI
operations. No Hermes installation is required.
