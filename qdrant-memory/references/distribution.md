# Distribution versions and installation routes

Distribution status checked on **2026-12-27**. Each component has its own
version. A registry listing establishes availability; it does not establish
compatibility with every host. Before an authorized installation, check the
actual version offered by the selected channel. This documentation does not
change any installation pin.

## Published versions and installation routes

| Route | Version | Status | Runtime and dependencies |
|---|---|---|---|
| Runtime and Hermes Native plugin | 0.8.1 | Published on GitHub and PyPI, 2026-12-20 | Hermes Native requires Hermes 1.0.1 or newer; standalone CLI/MCP require Python 3.11 or newer and no Hermes |
| Hermes official Plugin Catalog | 0.8.1 | Live catalog and Hermes 1.1.1 bundled catalog | `7d015a3892fa865d9c0e22700c8576e9575681c3`, the `v0.8.1` release commit |
| Hermes 1.0.1 bundled fallback catalog | 0.7.3 | Used only when the live catalog cannot be read | `62cf418f3de3ab59dd93989eb5f5c40131317605` |
| Skill bundled standalone installer | 0.8.1 | Installs published Runtime from PyPI | `hermes-plugin-qdrant-memory[mcp]==0.8.1` |
| Python MCP distribution | 0.4.0 | Published on GitHub and PyPI; active latest in the MCP Registry as `io.github.cnkang/qdrant-memory` | Runtime 0.8.0 |
| Managed Launcher | 0.1.0-rc.18 | npm `latest` and `next` | Runtime 0.8.1; `grpcio==1.86.1` |
| DSH Bundle | 0.2.0-rc.10 | npm `latest` and `next`; published GitHub prerelease | Launcher 0.1.0-rc.18; Runtime 0.8.1 |
| Codex plugin in the `cnkang` marketplace | 0.1.5 | Installable from the pinned GitHub marketplace; OpenAI public directory `NOT_SUBMITTED` | MCP 0.4.0; Runtime 0.8.0; Skill 0.4.10 |
| WorkBuddy connector | 0.2.7 | Published GitHub release | Launcher 0.1.0-rc.16; Runtime 0.8.0; Skill 0.4.10 |
| WorkBuddy connector draft | 0.2.8 | Draft; no public GitHub release | Launcher 0.1.0-rc.18; Runtime 0.8.1; Skill 0.4.11 |

The latest published Skills snapshot is
[skills-20261220.1](https://github.com/cnkang/skills/releases/tag/skills-20261220.1),
commit `cbbbb1cce80c100536bd6c085d37fc619bcdd211`, containing Qdrant Memory
Skill 0.4.11. The default `main` branch is the continuous-update channel.
Read the installed `SKILL.md` for its `metadata.version`. A Skill version newer
than the published snapshot is unreleased development content, even when the
default branch already distributes it. Codex and WorkBuddy packages keep the
Skill copies pinned by their own releases.

DSH and Launcher `rc` versions above are published and installable prereleases.
The suffix alone does not mean that a version is unpublished. The WorkBuddy
0.2.8 tag `workbuddy-v0.2.8`
(`a669758f06a88f5556acfc5374dff289abb70076`) exists, but the connector remains a
draft. Preserve that draft and do not offer it as a public installation.

## Development source and retained pins

Runtime `main` at
[`ac38e4b255ab0bc848ddadb9c34c90b02c5bb91b`](https://github.com/cnkang/hermes-plugin-qdrant-memory/tree/ac38e4b255ab0bc848ddadb9c34c90b02c5bb91b)
contains unpublished dependency updates and a shared HTTP response helper.
Published Runtime 0.8.1 uses FastEmbed 0.9.1 for its optional local CPU
embeddings. That development commit uses FastEmbed 0.10.0, which changes the
CPU embedding fingerprint. Do not install development source over an existing
profile or reuse its CPU collection without a separately authorized export,
re-embedding and verification.

Older published routes remain available with their own pins:

- DSH Bundle rc.9 is on npm without a GitHub release. It uses Launcher rc.17,
  which provisions Runtime 0.8.1 with `grpcio==1.84.0`.
- DSH Bundle rc.8 uses Launcher rc.16 and Runtime 0.8.0.
- Launcher rc.15 provisions Runtime 0.7.3.
- DSH Bundle rc.6 is deprecated and broken because its archive lacks
  `native/index.js`. Do not install it.

MCP repository `main` at
[`59eaae7c57ca5293faa4128a3baa1417b0862f91`](https://github.com/cnkang/qdrant-memory-mcp/tree/59eaae7c57ca5293faa4128a3baa1417b0862f91)
has source metadata that differs from the latest npm packages:
`integrations/managed` describes Launcher rc.16 and Runtime 0.8.0, and
`launcher-source.json` describes Launcher rc.15 and Runtime 0.7.3. Its
`release-channels.json` still records DSH Bundle rc.8. These implementation
pins are unchanged. Use the published npm package or the selected connector's
release ZIP to determine what that route installs. Do not combine a source
checkout's metadata with a different installed package.

Choose one Runtime installation route per environment. Do not install the
direct Runtime 0.8.1 and MCP distribution 0.4.0 into the same environment:
the latter pins Runtime 0.8.0. Updating this Skill does not upgrade an installed
Runtime, plugin, connector or memory profile.
