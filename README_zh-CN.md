# skills

[English](README.md) | **简体中文**

5 个可独立安装、按需使用的开发与 Qdrant 记忆 skills。每个包包含自己的入口、所需资源和许可证，不需要安装其他 skill。

| Skill | Version | 用途与依赖 |
|---|---|---|
| [conventional-commit-batcher](conventional-commit-batcher/SKILL.md) | 4.0.1 | 将独立变更拆成 Conventional Commits。需要 Git；脚本需 Python 3.10+，也有手工检查降级路径。 |
| [repository-quality-gate-fixer](repository-quality-gate-fixer/SKILL.md) | 0.8.1 | 审核或修复仓库/PR 质量门禁。可选探测脚本需 Python 3.10+；实际验证使用项目自己的工具链。 |
| [sonarcloud-link-inspector](sonarcloud-link-inspector/SKILL.md) | 1.1.1 | 只读查看 EU/US SonarCloud 链接。需要 Python 3.10+、requests、网络；私有数据需要环境变量中的授权 token。 |
| [dev-jev](dev-jev/SKILL.md) | 0.2.1 | 使用可用 Jev 工具进行有界语义判断。提供方可选；缺失时继续主任务。遥测需 Python 3.10+，仅使用标准库。 |
| [qdrant-memory](qdrant-memory/SKILL.md) | 0.4.12 | 面向各类 agent 的记忆工具/CLI，含记忆策略、分类体系、检索指南与已验证经验记录；另有维护、策略升级、Mem0 迁移及 Codex v1/v2 可移植流程。新安装默认使用 Runtime 0.8.1。通用导出保留跨 harness 的退出路径；原生采纳需由客户端验证。独立运行时和 MCP 无需 Hermes 即可工作。 |

技能入口与包内说明默认使用英文。安装或加载 skill 不代表授权编辑、提交、推送或修改远端状态。多个 skills 可以按任务需要协作，不存在强制调用链。

## 安装一个或几个

需要 Node.js/npm。固定基线是 `skills 1.7.0`；截至 2026-12-27，最新发布的安装器是 `skills 1.12.2`。两者均要求 Node.js **22.20.0+**；运行 `npx skills@latest --version` 查看实际 CLI 版本。

```bash
# 查看可选 skills，不安装
npx skills@latest add cnkang/skills --list

# 交互选择 skill、agent 和安装方式；默认项目安装
npx skills@latest add cnkang/skills

# 只为当前项目安装一个 skill
npx skills@latest add cnkang/skills --skill conventional-commit-batcher -a codex

# 只为当前项目安装指定的两个 skills
npx skills@latest add cnkang/skills --skill repository-quality-gate-fixer sonarcloud-link-inspector -a codex

# 全局安装一个 skill
npx skills@latest add cnkang/skills --skill dev-jev -a codex -g
```

`-a` 选择使用的 agent，不需要安装对应的专用适配包。可用 ID 包括：`codex`、`claude-code`、`opencode`、`cursor`、`gemini-cli`、`kiro-cli`、`kimi-code-cli`、`qwen-code`、`hermes-agent`、`pi`、`github-copilot`。用多个 ID 可以面向多个宿主安装。

默认安装方式使用共享副本和符号链接；需要独立复制或文件系统不支持链接时加 `--copy`。当前 CLI 对使用 `.agents/skills` 的通用宿主共享项目或用户级目录。从 `skills 1.12.0` 起，Kiro CLI、Qwen Code 和 Hermes 的项目安装也使用 `.agents/skills`；旧版本使用各宿主专用目录。Hermes 全局安装使用 Hermes 数据目录（`~/.hermes/skills`，Windows 上的 `skills 1.12` 使用 `%LOCALAPPDATA%\hermes\skills`）。实际位置以 CLI 输出为准；其他宿主使用对应的安装目录。安装成功只证明文件可用，宿主发现和行为还需要实际验证。

OpenCode 支持全局安装。PromptScript 是另一个 agent，只支持项目安装，不能将它的限制归到 OpenCode；其他宿主限制参见 [CLI supported agents](https://github.com/vercel-labs/skills#supported-agents)。

CLI 安装不会安装 Python 依赖、Jev 提供方或旧命令/hook。SonarCloud 的依赖在实际使用的项目虚拟环境中安装：

```bash
python3 -m pip install -r <installed-sonarcloud-skill-dir>/requirements.txt
```

## 单独使用

在支持的宿主中引用安装的 skill，例如：

```text
Use $conventional-commit-batcher to split these changes into logical commits and commit them. Do not push.
Use $repository-quality-gate-fixer to audit this PR. Do not edit, commit, or push.
Use $sonarcloud-link-inspector to explain this URL without editing code or changing remote state.
Use $dev-jev for one bounded judgment if compatible tools are available, then continue the task normally.
Use $qdrant-memory to recall my review preferences without saving or changing memories.
```

每条请求可以独立使用，不要求安装其余 skills。想先审查提交计划时，明确要求“plan only”；需要修复、提交或推送时明确说明该动作。Jev 的默认 `shadow` 模式不能影响实际行动，缺少提供方也不阻塞任务。

支持 `skills use` 的 CLI 还可以临时加载一个 skill：

```bash
# 输出包含临时资源路径的提示词，不持久安装，也不启动 agent
npx skills@latest use cnkang/skills --skill sonarcloud-link-inspector

# 将生成的提示词交给支持的 agent，并启动该宿主
npx skills@latest use cnkang/skills --skill conventional-commit-batcher --agent codex
```

启动宿主需要该 agent 已安装，并遵循它自己的权限配置。`use` 不自动添加其他 skills。参见 [CLI use 说明](https://github.com/vercel-labs/skills#use-a-skill-without-installing)。

## 只更新选择的 skills

```bash
# 从安装目标项目运行：只更新一个 skill
npx skills@latest update conventional-commit-batcher -p

# 全局只更新指定的两个 skills
npx skills@latest update repository-quality-gate-fixer sonarcloud-link-inspector -g
```

在自动化中可加 `-y`。使用显式名称与 `-p`/`-g`，避免更新无关技能或猜测安装范围。无名称的 `update` 会更新所选范围内的全部 skills。

`skills@latest` 选择最新发布的 CLI；skill 内容则按已记录的来源、路径和 ref 更新。`metadata.version` 是发布说明，不是 CLI 的版本比较依据。脚本或 reference 的变化也能触发更新。固定 tag/ref 的安装仍跟随该 ref，不会自动跳到默认分支。参见[上游更新实现](https://github.com/vercel-labs/skills/blob/main/src/update.ts)。

更新可能替换整个已安装包；先备份有意修改的内容。CLI 可能重新选择共享链接安装方式，因此使用 `--copy` 的环境应核实更新后的安装形态，必要时以原命令加 `--copy` 重新安装。包内可选适配模板更新不会更新已部署到其他目录的命令或 hook。

## 迁移与进阶安装

- 从旧 `cnkang/conventional-commit-batcher` 来源迁移：对该 skill 重新执行 `add cnkang/skills --skill conventional-commit-batcher`，并指定所需的 agent 和安装范围；普通 `update` 不会改变来源。
- 手工复制的包、旧 lock 缺少路径/来源或更新无法识别时：备份自定义内容，用 `add` 重新安装对应 skill 建立来源记录。不要手工改版本字段来模拟更新。
- 提交拆分 **v4** 移除了隐藏目录中的旧入口及自动识别的包内 AGENTS/CLAUDE 文件。可选命令、专用 agent、steering 和 hook 现为模板，迁移参见 [adapter setup](conventional-commit-batcher/references/adapter-setup.md)。不要自动删除外部自定义配置。
- Jev 仍接受旧遥测参数并读取历史日志；中立路径与 Hermes 可选配置参见 [dev-jev](dev-jev/SKILL.md)。

只有确实需要全部 skills 时使用：

```bash
npx skills@latest add cnkang/skills --skill '*' -a codex
```

保留完整 skill 文件夹；单独复制 `SKILL.md` 会遗漏脚本和引用。手工安装不获得 CLI 来源追踪能力。

如需安装已发布的固定快照，请使用其 GitHub 目录 URL：

```bash
npx skills@latest add https://github.com/cnkang/skills/tree/skills-20261220.1 --skill qdrant-memory -a codex
```

此示例安装已发布的 Qdrant Memory Skill 0.4.11。未固定版本的 `cnkang/skills` 来源跟随 `main`。如需将固定版本的安装切回 `main`，请备份自定义内容，并使用相同的 agent 和安装范围，从 `cnkang/skills` 明确重新添加所选 skill。

## 开发、验证与发布

```bash
python3 -m venv .venv
# 激活项目虚拟环境后：
python3 -m pip install -r requirements-dev.txt
python3 scripts/validate_skills.py
python3 -m pytest -q tests
python3 scripts/test_distribution.py --cli-version 1.7.0
```

Skill 包只包含运行文件。所有 skill 的开发测试位于顶层 `tests/` 目录，CLI
不会安装这些测试，WorkBuddy 打包也会拒绝测试文件。Pi 宿主验收依赖仍是独立的
npm 开发包，并禁用安装脚本。

分发测试使用隔离的 HOME、配置和项目目录，保留原四个 skills 的全部 15 种组合，并新增 Qdrant 单装、全清单及与每个原 skill 的混装（共 21 组）。覆盖重复安装、9 个宿主的项目/全局与链接/复制路径、Qdrant 包在 Codex/Hermes 的安装、临时使用及 reference/脚本的选择性更新。更新来源由本地 Git fixture 提供，不访问真实私有仓库或 token。脚本失败不等于真实宿主不可用；需区分打包缺陷和上游 CLI 行为变化。

CI 同时检查固定基线和最新 CLI。真实 agent 授权与调用行为的验收参见 [behavior scenarios](docs/behavior-scenarios.md)；结构检查不能证明模型行为。[发布与回滚](docs/releasing.md)说明默认分支更新渠道、版本、标签与迁移流程。

三个操作系统平台均强制执行 [agent 宿主验收](docs/agent-host-acceptance.md)，覆盖 Hermes 和 MIT 开源的 Pi Coding Agent。Pi 借助本地确定性模型测试服务验证真实的 skill 发现、显式加载与引用文件读取，无需付费 API 或下载模型。平台加载兼容性、真实模型判断能力和各 skill 的运行依赖分别说明。

## Qdrant 记忆 skill

[qdrant-memory](qdrant-memory/SKILL.md) 提供通用 agent 的记忆检索、显式编辑、
维护和 Mem0 迁移流程，面向 Codex、OpenCode、Pi、Hermes 及其他能调用其 CLI
或 MCP 工具的 agent。多个 agent 可以共享授权的记忆作用域，也可以保留私有
作用域。Skill 和运行时分别安装。可选独立安装器安装已发布的 Runtime 0.8.1，
不会迁移 profile 或切换提供方。
[DSH Bundle rc.10](https://github.com/cnkang/qdrant-memory-mcp/releases/tag/dsh-bundle-v0.2.0-rc.10)
支持 DSH 0.3.0-rc.3 和 0.3.0-rc.4；Bundle rc.6 缺少必要文件，请勿安装。
单独授权的显式 MCP overlay 仍仅支持 DSH 0.3.0-rc.3，详见 [DSH 设置](qdrant-memory/references/dsh.md)。
交接验证不等于原生系统已接管；导出内容无需服务或订阅即可读取。
合并到 `main` 不会自动发布 Skills 快照：请从
[发布列表](https://github.com/cnkang/skills/releases)
中选择已发布的快照，并在发布说明中核对所需的 qdrant-memory 版本。

自带安装器选择 Runtime 0.8.1 及其 `mcp` extra，可直接提供 stdio MCP 服务，
无需另外安装仅含元数据的 `qdrant-memory-mcp` 0.4.0；该发行包仍固定使用 Runtime 0.8.0。
每个环境选择一种安装方式即可。两者均支持 MCP Python SDK 1.x 和 2.x。
只有可选的现代 stdio 入口要求在专用环境中使用 SDK 2.3+ 和 HTTPX2；请勿为此升级 Hermes
依赖。SDK 主版本不是 MCP 协议版本，详见[兼容性指南](docs/qdrant-memory-compatibility.md)。

**HTTPX 发布例外仅适用于 Qdrant Memory Skill 0.4.11。** 单独安装 Skill 指令不会安装 Python 依赖。
另行运行可选安装器时，将安装公开的 Runtime 0.8.1；它直接及通过 Qdrant Client 引入
[受影响的标准 HTTPX](https://security.snyk.io/vuln/SNYK-PYTHON-HTTPX-23352778)。
Runtime 0.8.1 在自己负责且受保护的 Qdrant REST、嵌入、Owner LLM 和生命周期回执请求上，
会在解压前拒绝压缩响应。该措施降低这些路径的解压风险，不会修复 HTTPX，也不覆盖宿主自己的 HTTP 客户端。
请使用遵守 identity 编码的可信服务。详见 [Runtime 风险记录及剩余限制](https://github.com/cnkang/hermes-plugin-qdrant-memory/blob/v0.8.1/docs/design/httpx-snyk-23352778-decision.md#residual-risks)。
维护者仅批准已发布的 0.4.11 快照的这项已知风险，扫描和其他门禁不变。
未来的快照（包括包含 Skill 0.4.12 的快照）需要维护者另行审核这项风险。

### 已发布版本与开发源码

分发状态核查日期为 **2026-12-30**。准确的提交、旧版安装路径及上游源码固定版本的差异，
参见[分发版本说明](qdrant-memory/references/distribution.md)。

| 安装路径 | 版本 | 可用状态与 Runtime |
|---|---|---|
| Qdrant Memory Skill | 0.4.12 | 当前源码版本，尚未包含在已发布的 Skills 快照中。已发布快照 [skills-20261220.1](https://github.com/cnkang/skills/releases/tag/skills-20261220.1) 包含 0.4.11。 |
| Runtime / Hermes 原生插件 | 0.8.1 | 已发布到 GitHub 和 PyPI。原生插件要求 Hermes 1.0.1+；最新稳定版 Hermes 为 1.1.2。 |
| 官方 Hermes Plugin Catalog | 0.8.1 | 在线目录及 Hermes 1.1.2 内置目录提供 0.8.1。Hermes 1.0.1 内置的备用目录提供 0.7.3。 |
| Python MCP 发行包 | 0.4.0 | 已发布到 GitHub、PyPI 和 MCP Registry；固定使用 Runtime 0.8.0。 |
| 托管 Launcher | 0.1.0-rc.18 | 已发布的 npm 预发布版本；Runtime 0.8.1。 |
| DSH Bundle | 0.2.0-rc.10 | 已发布的 npm 和 GitHub 预发布版本；Launcher 0.1.0-rc.18 和 Runtime 0.8.1。 |
| Codex 插件（`cnkang` 市场） | 0.1.5 | 可从 GitHub 安装；尚未提交到 OpenAI 公共目录。MCP 0.4.0、Runtime 0.8.0、Skill 0.4.10。 |
| WorkBuddy 连接器 | 0.2.7 | 已发布的 GitHub 版本；Launcher 0.1.0-rc.16、Runtime 0.8.0、Skill 0.4.10。 |
| WorkBuddy 连接器草稿 | 0.2.8 | 草稿，尚无公开发布；Launcher 0.1.0-rc.18、Runtime 0.8.1、Skill 0.4.11。 |

2026-12-30 核对：开发提交 `076c4b876b3b7eb0b3724b0a49dfed25c0aaf15f`
包含尚未发布的变更。已发布的 Runtime 0.8.1 使用 FastEmbed 0.9.1；
该开发提交使用 FastEmbed 0.10.0，会改变 CPU Embedding 指纹。
从 `main` 安装需要用户明确选择开发版本。

### Hermes 安装

Hermes 用户应首先使用官方原生 Plugin Catalog。安装前按照
[安装前检查](qdrant-memory/references/preflight.md)检查所选 profile、已有记忆及其他记忆插件。
用户授权安装后执行：

```sh
hermes plugins install qdrant-memory --no-enable
```

只有另行获得连接新目的地或切换提供方的授权后，才启用插件并运行 `hermes memory setup`。
每个 Hermes profile 只使用一种记忆接口：不要同时启用原生提供方并重复注册 Qdrant MCP 服务。
参见 [Hermes 接口选择](qdrant-memory/SKILL.md#hermes-interface-choice)。

### 独立 Runtime 与 MCP 安装

请勿从 PyPI 安装未发布的候选版。
以下命令从 `main` 安装 Skill，并固定安装 PyPI 上已发布的精确 Runtime 版本：

直接使用 `venv` 和 `pip` 不会执行自带安装器的 ACL 检查。
父目录必须仅允许当前账号修改，包括继承的 ACL。
如需自动执行权限检查，请使用下方的自带安装器。

```bash
npx skills@latest add cnkang/skills --skill qdrant-memory -a codex -g
# 按需要选择其他支持的 agent ID，或多个 ID。
python3 -m venv /private/path/qdrant-env
/private/path/qdrant-env/bin/python -m pip install \
  'hermes-plugin-qdrant-memory[mcp]==0.8.1'
```

后端保留原仓库及分发包名称，但独立 CLI 和 stdio MCP 不需要安装 Hermes。
主要使用 MCP 的 agent 可运行上方已安装的 Runtime 0.8.1 命令，直接启动
stdio MCP server。先配置并初始化 profile：

```bash
/private/path/qdrant-env/bin/qdrant-memory \
  --home /private/path/profile mcp
```

后端缺失时，获得安装授权的 agent 也可以执行安装后的 skill 自带脚本：

```bash
python3 ~/.agents/skills/qdrant-memory/scripts/install_runtime.py --venv /private/path/qdrant-env
```

以 CLI 输出的实际 skill 目录为准。默认安装器只需要 Python 3.11+ 与 PyPI；
源码安装还需要 Git 和 GitHub 访问。它返回运行时的绝对命令，验证 CLI/MCP 导入，
并保留已有安装和 Hermes 设置。`npx skills` 本身不会执行该脚本。CI 使用隔离
profile 验证真实 npx 分发、全新固定来源后端安装、CLI CRUD，以及 MCP 工具发现和调用。

按照[运行时配置](qdrant-memory/references/runtime.md)设置私有 profile 和
Embedding 服务，然后仅初始化已确认全新、为空且获得授权的 collection。
对于已有 profile，请先运行 `status`，跳过 `init`：

```bash
qdrant-memory --home /private/path/profile init
qdrant-memory --home /private/path/profile doctor
qdrant-memory --home /private/path/profile search --query 'review preferences'
```

使用虚拟环境中的可执行文件（激活虚拟环境，或使用其绝对路径）。
按[agent 接入说明](qdrant-memory/references/agent-setup.md)连接 Codex、
Claude Code、OpenCode、Pi 或 VS Code Copilot 的 MCP，也可以让支持执行命令的 agent 使用独立
JSON CLI。先发现四个 scoped 工具再执行操作。身份由操作员固定配置的 profile
决定，MCP 客户端名称不能授予身份。

### MCP 能力

skill 提供操作指引，独立安装的运行时提供本地 stdio MCP 服务。客户端也可以
直接使用 MCP，无需加载 skill；支持 skill 指令的 agent 可以配合 MCP 工具或
JSON CLI 使用这些指引。

| MCP 工具 | 操作 |
|---|---|
| `qdrant_memory_search` | 召回作用域内记忆，返回 ID 和来源信息。 |
| `qdrant_memory_add` | 持久化明确授权的事实或偏好。 |
| `qdrant_memory_update` | 按准确 ID 替换已授权的记忆。 |
| `qdrant_memory_delete` | 按准确 ID 删除已授权的记忆。 |

先确认服务已连接并发现全部四个工具，再执行已授权的检索。MCP 提供显式记忆
操作；维护/迁移使用 CLI，自动提取对话仍属于 Hermes 生命周期能力。
传输、权限、共享方式和各 host 的验证范围见
[MCP 能力与验证说明](qdrant-memory/references/mcp.md)。

### 共享记忆与使用流程

[跨 agent 共享](qdrant-memory/references/shared-memory.md)时，已发布模式使用相同的
用户/profile 和 `agent_id: null`。这是一个共享分区，当前 Embedded/MCP 写入方
在 profile 租约下按顺序访问它。显式 agent ID 仍保持私有。并发跨 agent 共享
需要显式选择启用单 owner 服务。配置、授权与目的地保护见共享记忆指南。

| 流程 | 示例 | 入口 |
|---|---|---|
| [Usage](qdrant-memory/references/usage.md) | 检索、授权保存、按准确 ID 更新/删除 | scoped MCP/Hermes 工具或独立 CRUD CLI |
| [Maintenance](qdrant-memory/references/maintenance.md) | 状态、诊断、清单/导出、恢复 | 独立 CLI 或兼容的 Hermes CLI |
| [Migration](qdrant-memory/references/migration.md) | Mem0 dry-run/import/resume/verify | 独立或 Hermes 的 `migrate mem0` |

```text
Use $qdrant-memory to find my review language preference; do not change memories.
Use $qdrant-memory to save this preference: write review summaries in Chinese.
Use $qdrant-memory to show the exact outdated memory ID before editing it.
Use $qdrant-memory to dry-run my authorized JSON migration; do not import yet.
```

Hermes 用户应首先使用官方原生 Plugin Catalog，参见 [Hermes 安装](#hermes-安装)。
已有用户可以保留原有 MemoryProvider 和原生工具。宿主提供 `hermes qdrant-memory`
时使用该命令，否则使用插件在 Hermes 管理环境中的可执行文件。
可选的 skill 可通过
`npx skills@latest add cnkang/skills --skill qdrant-memory -a hermes-agent`
或 `hermes skills install cnkang/skills/qdrant-memory` 安装。
自动提取和预取仍属于 Hermes 生命周期功能。加载 skill 不会安装服务、授权写入
或修改配置。

只更新本 skill：`npx skills@latest update qdrant-memory -p`，全局安装用
`-g`。保留完整 references 目录。

未提供用户选择器时，维护 list/export 可以选择 collection 的全部用户；请核实操作员授权和选择器。
恢复保留 ledger 和 ownership。Embedded 需要独占访问；WriterLease 不能作为
不同独立 profile 之间的分布式锁。迁移重新 Embedding，仍不支持向量复用及 scope
重映射。参见[兼容性与验证边界](docs/qdrant-memory-compatibility.md)。

## License

[MIT](LICENSE)。每个独立 skill 包都包含许可证副本。
