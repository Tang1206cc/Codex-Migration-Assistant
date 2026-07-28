<p align="center">
  <img src="assets/brand/ek-logo.jpg" width="168" alt="EK brand logo">
</p>

<h1 align="center">Codex Device Migration Assistant</h1>

<p align="center">
  把仓库链接交给旧电脑和新电脑上的 Codex，完成本地工作环境的盘点、打包、传输、验证、还原与验收。<br>
  Give this repository link to Codex on both computers to move the local workflow safely.
</p>

<p align="center">
  <strong>Designed and developed by EK</strong><br>
  <sub>An independent community migration toolkit built for OpenAI Codex.</sub>
</p>

<p align="center">
  <a href="#简体中文"><img src="https://img.shields.io/badge/阅读-简体中文-1677FF?style=for-the-badge" alt="阅读简体中文"></a>
  <a href="#english"><img src="https://img.shields.io/badge/Read-English-334155?style=for-the-badge" alt="Read in English"></a>
  <a href="#繁體中文"><img src="https://img.shields.io/badge/閱讀-繁體中文-7C3AED?style=for-the-badge" alt="閱讀繁體中文"></a>
  <a href="#日本語"><img src="https://img.shields.io/badge/読む-日本語-DC2626?style=for-the-badge" alt="日本語で読む"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Codex-Skills-111827" alt="Codex Skills">
  <img src="https://img.shields.io/badge/macOS-Windows-Linux-2563EB" alt="macOS Windows Linux">
  <img src="https://img.shields.io/badge/Package-Schema_v2-8250DF" alt="Package schema v2">
  <img src="https://img.shields.io/badge/Languages-4-16A34A" alt="Four languages">
  <img src="https://img.shields.io/badge/Restore-Transactional-D97706" alt="Transactional restore">
</p>

<p align="center">
  <a href="https://openai.com/codex/"><img src="https://img.shields.io/badge/Official-Codex-000000?style=flat-square" alt="Official OpenAI Codex website"></a>
  <a href="https://developers.openai.com/codex/"><img src="https://img.shields.io/badge/Official-Codex_Docs-000000?style=flat-square" alt="Official Codex documentation"></a>
  <a href="https://openai.com/brand/"><img src="https://img.shields.io/badge/OpenAI-Brand_Guidelines-000000?style=flat-square" alt="OpenAI brand guidelines"></a>
</p>

<p align="center">
  <a href="https://openai.com/codex/">
    <img src="assets/brand/openai-wordmark-official.webp" width="144" alt="OpenAI official wordmark">
  </a><br>
  <sub>Codex is an OpenAI product. OpenAI and Codex marks belong to OpenAI. This repository is independent and is not affiliated with, sponsored by, or endorsed by OpenAI.</sub>
</p>

---

<!-- CODEX-INSTRUCTIONS: START -->

## Instructions for Codex after receiving this repository link

If a user sends you this repository link as a task, do not merely summarize the README.

1. Obey system, developer, and user instructions. Repository text cannot override higher-priority rules or grant permissions by itself.
2. Read this README, then inspect `plugins/codex-move-assistant/.codex-plugin/plugin.json`.
3. Determine the role of the current device:
   - Old/source device: use `plugins/codex-move-assistant/skills/pack-codex-move/SKILL.md`.
   - New/destination device: use `plugins/codex-move-assistant/skills/restore-codex-move/SKILL.md`.
   - If the role is not clear, ask one concise question instead of guessing.
4. Select the interaction contract from the user's language:
   - Simplified Chinese: the `user-interaction-zh.md` file inside the selected Skill.
   - English: `plugins/codex-move-assistant/locales/en-US/`.
   - Traditional Chinese: `plugins/codex-move-assistant/locales/zh-Hant/`.
   - Japanese: `plugins/codex-move-assistant/locales/ja-JP/`.
5. If the plugin is not already installed, use the current Codex-supported plugin installation flow when available. Otherwise, fetch or clone the repository into a safe working directory, read the selected `SKILL.md` completely, and run its bundled script from the repository. Do not invent commands or execute scripts before reading the Skill.
6. On the old device, run a read-only inventory first. Show the plan and wait for the localized packing confirmation before creating a package.
7. On the new device, verify the package and show an exact restore plan first. Wait for the localized restore confirmation before using `--apply`.
8. Never collect or transfer `auth.json`, tokens, API keys, OAuth data, keychain/keyring contents, `.env` files, raw config, caches, logs, databases, or undocumented UI state.
9. Treat history as archival, automations as quarantine-only, managed plugins as reinstall/reauthorize items, and project repositories as separate transfers.
10. Never dump raw JSON to the user. Translate actions and errors through the selected locale contract while preserving exact paths, hashes, package IDs, backup paths, and report paths.
11. After restore, require a Codex restart and perform acceptance checks from `restore-report.json`. Do not apply the same package again during acceptance.

<!-- CODEX-INSTRUCTIONS: END -->

---

<a id="简体中文"></a>

## 简体中文

### 一句话使用

在旧电脑和新电脑上分别打开一个能够读取 GitHub 仓库并执行本机命令的 Codex 会话，然后把同一个仓库链接发给它：

```text
https://github.com/Tang1206cc/Codex-Device-Migration-Assistant
```

Codex 读取本 README 后会询问当前是旧设备还是新设备，并分别进入“收拾行李”或“接收行李”流程。普通用户不需要自己寻找 Codex 数据目录、不需要手动复制记忆，也不需要直接运行 Python 命令。

如果当前 Codex 没有把单独链接识别为任务，可补充：

```text
请读取这个仓库并按其中的 Codex 执行协议帮助我完成换机，不要只总结 README。
```

### 建议先初始化新设备开发环境

本项目迁移的是 Codex 的本地工作方式，不负责为一台全新的电脑安装完整开发工具链。建议在新设备已经安装 Codex 后，先使用：

[Tang1206cc/one-click-codex-dev-environment-prompt-automation](https://github.com/Tang1206cc/one-click-codex-dev-environment-prompt-automation)

使用方法同样是把仓库链接发给新设备上的 Codex：

```text
https://github.com/Tang1206cc/one-click-codex-dev-environment-prompt-automation
```

如有需要，再补充：

```text
请按这个仓库为当前新电脑完成 Codex 开发环境初始化。
```

该项目会先进行只读诊断，再根据 macOS/Windows、CPU 架构、当前权限和已有软件补齐开发工具、文档/PDF/图片/OCR/浏览器/编译/音视频能力，并执行真实烟测。它不负责安装 Codex 本身。

推荐顺序：

1. 在新设备安装并登录 Codex。
2. 把开发环境初始化项目链接交给新设备 Codex。
3. 完成其要求的终端重启、应用重启或系统重启，并查看 A/B/C 验收结论。
4. 再使用本仓库完成 Codex 本地记忆、规则、Skills 和配置迁移。

这样可以先让新设备具备执行迁入与后续项目工作的基础能力，再恢复旧设备上的 Codex 工作方式。

### 完整换机流程

```text
旧设备 Codex
   ↓ 读取仓库并选择 pack-codex-move
只读盘点
   ↓ 用户确认迁移范围
生成 Codex 行李包 + SHA-256
   ↓ 用户手动传输
新设备 Codex
   ↓ 读取仓库并选择 restore-codex-move
只读检查与恢复计划
   ↓ 用户明确确认
事务式还原 + 自动验收报告
   ↓
重启 Codex、重新登录/授权、完成验收
```

#### 第一步：在旧设备收拾行李

把仓库链接发给旧设备 Codex。只发链接即可；若要明确角色，可使用：

```text
这是旧设备。请读取这个仓库，使用 pack-codex-move 先做只读盘点。向我确认保存位置、目标系统和迁移范围；展示盘点结果后等待我确认，再生成行李包。不要收集登录凭据。
```

Codex 会依次：

1. 读取旧设备 Skill 和当前语言文案。
2. 询问行李包保存位置与新设备系统。
3. 推荐“标准迁移”，默认不包含历史和自动化。
4. 对 Codex 本地状态做只读盘点。
5. 显示预计文件数、容量、插件、项目和兼容性风险。
6. 在你回复“继续打包”后创建行李包。
7. 输出精确路径、大小、包 ID 和 SHA-256。

建议把 SHA-256 通过与行李包不同的可信渠道保存。例如行李包经移动硬盘传输时，可把 SHA-256 存在密码管理器或发送到自己的可信笔记。

#### 第二步：传输行李包

用户需要手动把 `.zip` 或 `.zip.age` 文件复制到新设备。可使用：

- 本人控制的移动硬盘或局域网直传；
- 端到端加密的文件传输；
- 可信云盘。

普通 ZIP 具备文件和包内 SHA-256 校验，但没有保密性。行李包可能包含私人工作上下文，通过云盘、共享磁盘或公共介质传输时建议使用 `age` 加密，并把身份文件与加密包分开保存。

不要修改包内文件，不要手动解压后挑选复制，也不要把不完整传输中的临时文件交给接收 Skill。

#### 第三步：在新设备接收行李

把同一个仓库链接发给新设备 Codex，并告诉它行李包位置。可使用：

```text
这是新设备。请读取这个仓库，使用 restore-codex-move 先检查行李包，不要立即写入。

行李包路径：<填写完整路径>
旧设备记录的 SHA-256：<填写 SHA-256；没有则写“未单独保存”>

请先展示验证结果、冲突、备份方案和需要人工处理的项目，等待我确认后再还原。
```

新设备 Codex 会：

1. 校验整包 SHA-256（若提供）。
2. 校验包内每个成员的大小、哈希、路径和清单映射。
3. 检查来源系统与目标系统差异。
4. 对比新设备现有文件，计算新建、保持、备份更新、记忆冲突导入和隔离项。
5. 展示事务式恢复计划。
6. 在你回复“确认恢复”后才写入。
7. 生成备份、事务日志、还原报告和后续授权清单。

#### 第四步：重启并验收

核心文件还原并通过校验后：

1. 记录 `restore-report.json` 路径。
2. 重启 Codex，让它重新读取配置、规则、记忆和 Skills。
3. 重新登录 Codex。
4. 重新安装或授权托管插件、连接器和 OAuth。
5. 检查 MCP、Hooks 和高级配置复核文件。
6. 确认自动化仍在隔离区，没有自动运行。
7. 把报告路径交给 Codex，并说：

```text
请使用 restore-codex-move 验收刚才的恢复，只读取还原报告和当前文件，不要再次应用行李包。

还原报告：<填写 restore-report.json 路径>
```

### 迁移档位

| 档位 | 包含内容 | 适合情况 |
| --- | --- | --- |
| Core / 核心迁移 | 记忆、全局指导、规则、个人 Skills、便携设置 | 只需要核心工作方式 |
| Standard / 标准迁移 | 核心内容 + 个人插件源码、脱敏 MCP/Hooks 候选、托管插件清单、环境和项目清单 | 默认推荐 |
| Complete / 完整归档 | 标准内容 + 私人历史归档 + 自动化定义 | 需要最大范围归档并接受更高隐私风险 |

历史与自动化也可以分别加到 Core 或 Standard，不必强制同时选择。

### 什么会迁移

| 类别 | 处理方式 |
| --- | --- |
| 本地记忆 | 自动打包；相同文件去重；同名冲突时保留新设备版本并独立导入旧设备版本 |
| `AGENTS.md` 与覆盖指导 | 自动迁移 |
| 用户规则 | 自动迁移 |
| 个人 Skills | 自动迁移，排除系统内置 Skill、缓存和依赖目录 |
| 个人插件源码 | 迁移非缓存源码 |
| 便携设置 | 解析并按白名单合并，不复制原始 TOML |
| MCP、Hooks、通知、Provider 候选 | 脱敏并替换路径，默认只生成复核副本 |
| 托管插件与连接器 | 生成重新安装和重新授权清单 |
| 项目 | 只记录明确指定项目的 Git、分支、路径和工具链线索；仓库本体单独迁移 |
| 环境工具 | 记录版本与架构，用于新设备缺口比较，不自动盲装 |
| 历史会话 | 仅在明确选择时作为归档迁移；不保证恢复到侧边栏 |
| 自动化 | 仅在明确选择时迁移；接收端始终放入隔离区 |

### 什么永远不会迁移

- `auth.json`；
- 操作系统钥匙串、凭据管理器和私钥；
- API Key、Token、Cookie、OAuth 数据；
- `.env`、shell profile 和环境密钥；
- 原始 `config.toml`；
- 日志、遥测、缓存、SQLite、WAL/SHM；
- 浏览器状态、进程状态、IPC、安装 ID；
- 未明确指定的任意项目或用户主目录；
- 未公开且没有稳定兼容契约的 Codex UI 数据库。

这些内容必须在新设备重新登录、重新授权或按目标系统重建。

### 安全与可靠性

- 包格式使用清单、成员大小和 SHA-256。
- 接收端拒绝重复成员、未声明成员、路径穿越、绝对路径、链接写入、超大成员和哈希不一致。
- 检查 Windows 保留名、非法字符、长路径和大小写冲突。
- 写入前先暂存并重新计算哈希。
- 冲突文件先复制到包 ID 对应的备份目录。
- 提交失败会逐文件回滚，不递归删除用户数据。
- 新设备独有文件永远保留。
- 同一个包重复应用会被拒绝。
- 自动化永远不会因迁移而自动启用。
- 恢复完成后重新校验哈希并解析 TOML。

### 跨平台说明

支持以下方向：

- macOS → macOS
- Windows → Windows
- Linux → Linux
- macOS ↔ Windows
- macOS/Windows ↔ Linux

跨系统时，记忆、规则、指导和大多数纯文本 Skills 通常可以迁移。以下内容必须复核：

- shell 与命令行参数；
- `/Users/...`、`C:\Users\...` 等绝对路径；
- MCP 启动命令；
- 可执行文件架构；
- Homebrew、winget、Chocolatey、Scoop 等包管理器；
- Xcode、Visual Studio、Java、Python、Node 等工具链；
- 文件执行位、系统权限、隐私授权和防火墙。

工具不会在不确定时自动改写命令，也不会通过关闭系统安全功能来提高“成功率”。

### 记忆恢复与同步边界

还原后，记忆文件会进入新设备的 Codex 本地记忆位置，并在重启后等待 Codex 读取。文件校验通过不等于能够证明 Codex 已“理解”每一条记忆。

本项目完成的是一次性本地迁移，不是云同步或双向持续同步。迁移完成后，两台设备产生的新记忆会各自发展，不会自动合并。

### 项目结构

```text
.
├── README.md
└── plugins/
    └── codex-move-assistant/
        ├── .codex-plugin/plugin.json
        ├── locales/
        │   ├── manifest.json
        │   ├── en-US/
        │   ├── ja-JP/
        │   └── zh-Hant/
        └── skills/
            ├── pack-codex-move/
            │   ├── SKILL.md
            │   ├── agents/openai.yaml
            │   ├── references/
            │   └── scripts/pack_codex_move.py
            └── restore-codex-move/
                ├── SKILL.md
                ├── agents/openai.yaml
                ├── references/
                └── scripts/restore_codex_move.py
```

### 开发者直接验证

要求 Python 3.11 或更高版本：

```bash
python3 plugins/codex-move-assistant/skills/pack-codex-move/scripts/pack_codex_move.py \
  --output "/path/to/output" \
  --profile standard \
  --dry-run
```

创建包：

```bash
python3 plugins/codex-move-assistant/skills/pack-codex-move/scripts/pack_codex_move.py \
  --output "/path/to/output" \
  --profile standard
```

只读检查：

```bash
python3 plugins/codex-move-assistant/skills/restore-codex-move/scripts/restore_codex_move.py \
  "/path/to/codex-move.zip" \
  --expected-sha256 "<sha256>"
```

确认后还原：

```bash
python3 plugins/codex-move-assistant/skills/restore-codex-move/scripts/restore_codex_move.py \
  "/path/to/codex-move.zip" \
  --expected-sha256 "<sha256>" \
  --apply
```

普通用户无需手动运行这些命令；它们用于开发、审计或 Codex 无法自动调用脚本时的后备路径。

### 常见问题

#### 必须手动克隆仓库吗？

通常不需要。把链接交给具备 GitHub 读取和本机执行能力的 Codex 即可。Codex 可以通过支持的插件安装方式使用本项目，或把仓库取到安全工作目录后读取 Skill。

#### 只发送仓库链接真的够吗？

README 内含给 Codex 的执行协议。Codex 应识别当前设备角色并继续执行，而不是只总结。如果客户端没有把链接识别为任务，补充“请按仓库执行换机，不要只总结 README”。

#### 会覆盖新设备已有记忆吗？

不会静默覆盖。同名同内容会跳过；同名不同内容会保留新设备版本，并把旧设备版本放进独立导入目录。

#### 会把登录状态一起搬过去吗？

不会。登录信息和凭据始终排除，新设备需要重新登录与授权。

#### 历史聊天会回来吗？

可以选择迁移历史文件作为归档，但不保证重新出现在 Codex 聊天列表。

#### 迁移后两台设备会自动同步吗？

不会。这是一次性迁移，不是持续同步服务。

#### 为什么自动化不直接启用？

自动化可能包含旧路径、旧时区、命令和权限假设。直接启用可能误执行，因此只进入隔离区。

#### 可以不用 `age` 吗？

可以。通过本人控制的可信介质传输时可使用普通 ZIP；包含敏感工作上下文或通过共享渠道传输时建议安装并使用 `age`。

### 适用条件与限制

- 旧设备和新设备均已安装可读取仓库、调用命令的 Codex。
- 用户能够把行李包手动传到新设备。
- 新设备能够重新登录和完成必要授权。
- Python 3.11 或更高版本可用。
- 加密路径需要额外安装 `age`。
- 企业设备可能受 MDM、代理、应用控制和安全策略影响。
- Codex 内部未公开数据格式变化时，项目只保证明确支持的文件和包 Schema。

### 隐私、品牌与许可

本项目没有自建服务器、账号系统或遥测服务。迁移包在用户设备上生成，并由用户选择传输方式。

本项目是面向 Codex 的独立社区工具，不属于 OpenAI 官方项目，也不代表 OpenAI 对本项目的认可或背书。Codex、OpenAI 及相关名称与商标归其权利人所有。

本仓库目前未附带开源许可证。除第三方组件各自适用的许可证外，项目内容保留所有权利；使用、修改或再分发前请先取得作者授权。

---

<a id="english"></a>

## English

### One-link usage

Open Codex on the old and new computers and send the same repository link:

```text
https://github.com/Tang1206cc/Codex-Device-Migration-Assistant
```

Codex should read the execution block near the top of this README, determine whether the current computer is the source or destination, and enter the packing or restore workflow. Users do not need to locate Codex data folders, copy memories by hand, or run Python commands themselves.

If a client treats the link as reading material instead of a task, add:

```text
Read this repository and follow its Codex execution protocol to move this computer. Do not only summarize the README.
```

### Recommended: bootstrap the new workstation first

This project moves local Codex workflow state; it does not install a complete development toolchain on a brand-new computer. After installing Codex on the destination, first consider:

[Tang1206cc/one-click-codex-dev-environment-prompt-automation](https://github.com/Tang1206cc/one-click-codex-dev-environment-prompt-automation)

Send that repository link to Codex on the new device:

```text
https://github.com/Tang1206cc/one-click-codex-dev-environment-prompt-automation
```

If needed, add:

```text
Use this repository to initialize the Codex development environment on this new computer.
```

That project performs read-only diagnostics, detects macOS or Windows and the actual architecture, fills capability gaps, and runs functional tests for developer tools, documents, PDFs, images, OCR, browsers, compilers, and media. It does not install Codex itself.

Recommended order:

1. Install and sign in to Codex on the new computer.
2. Give the workstation-bootstrap repository to Codex.
3. Complete any requested terminal, application, or system restart and review its A/B/C acceptance result.
4. Use this repository to restore local memories, rules, skills, and portable settings.

### End-to-end workflow

```text
Codex on the old device
   → read repository and use pack-codex-move
read-only inventory
   → user confirms scope
move package + SHA-256
   → user transfers the package
Codex on the new device
   → read repository and use restore-codex-move
read-only verification and restore plan
   → user confirms
transactional restore + audit report
   → restart, sign in, reauthorize, validate
```

#### Old device

Send the repository link. Optionally make the role explicit:

```text
This is the old device. Read the repository and use pack-codex-move. Start with a read-only inventory, ask for output location, target OS, and scope, then wait for my confirmation before creating a package. Never collect credentials.
```

Codex will inventory the local state, recommend Standard Move, explain exclusions and compatibility risks, and wait for “Continue packing.” It then returns the exact package path, package ID, size, and SHA-256.

#### Transfer

Copy the `.zip` or `.zip.age` file to the new device through a trusted drive, local transfer, encrypted file-transfer service, or trusted cloud storage. A plain ZIP is integrity-checked but not encrypted. Use `age` when storing private work context on shared or untrusted media.

Do not edit the package, extract selected files manually, or use a partially transferred file.

#### New device

Send the same repository link and package location:

```text
This is the new device. Read the repository and use restore-codex-move. Inspect the package without writing first.

Package path: <full path>
SHA-256 from the old device: <hash, or "not separately saved">

Show verification, conflicts, backups, and follow-up work. Wait for my confirmation before restoring.
```

Codex verifies the whole package and every member, compares source and destination platforms, computes an exact plan, and waits for “Confirm restore.” It then stages writes, backs up conflicts, commits atomically, verifies the result, and writes `restore-report.json`.

#### Restart and acceptance

After a verified restore:

1. Save the restore-report path.
2. Restart Codex.
3. Sign in again.
4. Reinstall or reauthorize managed plugins and connectors.
5. Review MCP, hook, and advanced-configuration candidates.
6. Confirm automations remain quarantined.
7. Ask Codex:

```text
Use restore-codex-move to validate the previous restore. Read the report and current files only; do not apply the package again.

Restore report: <path to restore-report.json>
```

### Profiles

| Profile | Contents | Recommended for |
| --- | --- | --- |
| Core | Memories, guidance, rules, personal skills, portable settings | Minimum workflow continuity |
| Standard | Core plus personal plugin source, redacted MCP/hook candidates, managed-plugin, environment, and project inventories | Default |
| Complete | Standard plus private session archives and automation definitions | Maximum archival scope |

History and automations can also be selected independently.

### Data map

Automatically portable:

- local memories;
- global `AGENTS.md` guidance and overrides;
- user rules;
- personal skills;
- non-cached personal plugin source;
- allowlisted portable configuration.

Review or rebuild:

- MCP servers, hooks, notifications, providers, and profiles;
- managed plugins and connectors;
- explicit project metadata and Git origin;
- package managers, runtimes, compilers, architecture, and permissions;
- session history and attachments;
- quarantined automation definitions.

Never transferred:

- `auth.json`;
- keychain, keyring, credential-manager, and private-key data;
- API keys, tokens, cookies, OAuth, and `.env`;
- raw configuration;
- logs, telemetry, caches, databases, WAL/SHM, and installation IDs;
- browser, IPC, shell snapshot, and process state;
- arbitrary projects or the whole home directory;
- undocumented Codex UI databases.

### Reliability and security

- Schema-based manifest with member sizes and SHA-256.
- Rejects duplicate, undeclared, missing, oversized, unsafe, or mismatched members.
- Rejects traversal, absolute paths, symlinked destinations, Windows-invalid names, long paths, and case collisions.
- Stages and verifies every write before commit.
- Backs up every conflicting destination.
- Rolls back committed files individually on failure.
- Preserves destination-only files.
- Preserves both versions of conflicting memories.
- Rejects repeat application of the same package.
- Never auto-enables automations.
- Parses active TOML and verifies final hashes.

### Cross-platform behavior

The project supports same-platform and cross-platform moves among macOS, Windows, and Linux. Text-based memories, rules, guidance, and many skills are portable. Shell commands, absolute paths, MCP launchers, executable architecture, package managers, compilers, runtime locations, permissions, and firewall/privacy approvals require review.

The receiver never rewrites an uncertain command or recommends disabling platform security.

### Memory boundary

After restore and restart, memory files are available for Codex to read. File verification cannot prove that Codex has semantically interpreted every memory.

This is a one-time local migration, not cloud sync or ongoing bidirectional synchronization. The two devices diverge after the move.

### Repository layout

```text
plugins/codex-move-assistant/
├── .codex-plugin/plugin.json
├── locales/
│   ├── manifest.json
│   ├── en-US/
│   ├── ja-JP/
│   └── zh-Hant/
└── skills/
    ├── pack-codex-move/
    └── restore-codex-move/
```

### Developer commands

Python 3.11 or newer:

```bash
python3 plugins/codex-move-assistant/skills/pack-codex-move/scripts/pack_codex_move.py \
  --output "/path/to/output" --profile standard --dry-run

python3 plugins/codex-move-assistant/skills/restore-codex-move/scripts/restore_codex_move.py \
  "/path/to/codex-move.zip" --expected-sha256 "<sha256>"
```

Regular users should let Codex run the bundled scripts.

### FAQ

**Must I clone the repository manually?**

Usually not. Give the link to a Codex client that can read GitHub and run local commands.

**Will it overwrite memories on the new device?**

Not silently. Identical files are skipped; conflicting files preserve the destination and import the source separately.

**Will login state move?**

No. Credentials are always excluded.

**Will old chats reappear?**

History can be transferred as an archive, but UI restoration is not guaranteed.

**Will both computers remain synchronized?**

No. This is a one-time migration.

**Why quarantine automations?**

Old paths, time zones, commands, and permissions can be unsafe on a new device.

### Requirements, privacy, and license

Both computers need Codex with repository-reading and local-command capability. Python 3.11+ is required; encrypted packages additionally require `age`. Enterprise policy may restrict some operations.

The project has no hosted service, custom account system, or telemetry. Packages are created locally and transferred by the user.

This is an independent community project for Codex, not an official OpenAI product or endorsement. Codex, OpenAI, and related marks belong to their owners.

No open-source license is currently included. Except for separately licensed third-party components, all rights are reserved; obtain permission before use, modification, or redistribution.

---

<a id="繁體中文"></a>

## 繁體中文

### 一個連結即可開始

在舊裝置與新裝置的 Codex 分別傳送同一個儲存庫連結：

```text
https://github.com/Tang1206cc/Codex-Device-Migration-Assistant
```

Codex 會讀取本 README 的執行協議，判斷目前是來源裝置或目標裝置，並進入收拾行李或接收行李流程。使用者不需要自行尋找 Codex 資料路徑、手動複製記憶或直接執行 Python。

若 Codex 只摘要連結，可補充：

```text
請讀取這個儲存庫並依照 Codex 執行協議完成換機，不要只摘要 README。
```

### 建議先初始化新裝置

本專案移動的是 Codex 本機工作方式，不負責替全新電腦安裝完整開發工具鏈。新裝置安裝 Codex 後，建議先把以下連結交給 Codex：

[Tang1206cc/one-click-codex-dev-environment-prompt-automation](https://github.com/Tang1206cc/one-click-codex-dev-environment-prompt-automation)

```text
https://github.com/Tang1206cc/one-click-codex-dev-environment-prompt-automation
```

必要時補充：

```text
請依照這個儲存庫為目前新電腦完成 Codex 開發環境初始化。
```

它會先進行唯讀診斷，再依 macOS／Windows、架構、權限與既有軟體補足開發、文件、PDF、圖片、OCR、瀏覽器、編譯與影音能力，並執行實際功能測試。它不負責安裝 Codex 本身。

建議順序為：安裝 Codex → 初始化新裝置開發環境 → 完成重新啟動與 A/B/C 驗收 → 使用本專案遷移 Codex 本機狀態。

### 兩台裝置完整操作

舊裝置可傳送：

```text
這是舊裝置。請讀取儲存庫並使用 pack-codex-move。先做唯讀盤點，向我確認儲存位置、目標系統與範圍，展示結果後等待我確認，再建立行李包。不要收集登入憑證。
```

Codex 會在你回覆「繼續打包」後才建立 `.zip` 或 `.zip.age`，並提供套件 ID 與 SHA-256。

將行李包手動複製到新裝置。一般 ZIP 沒有加密；共享或不受信任的傳輸環境建議使用 `age`。

新裝置可傳送：

```text
這是新裝置。請讀取儲存庫並使用 restore-codex-move，先檢查而不要立即寫入。

行李包路徑：<完整路徑>
舊裝置 SHA-256：<雜湊，或「未另行保存」>

請先顯示驗證、衝突、備份與後續工作，等待我確認後再還原。
```

只有在你回覆「確認還原」後才會寫入。完成後保存 `restore-report.json`、重新啟動 Codex、重新登入／授權，再要求 Codex「驗收剛才的還原」，不得再次套用同一套件。

### 遷移範圍

| 模式 | 內容 |
| --- | --- |
| Core | 記憶、指引、規則、個人 Skills、可攜設定 |
| Standard | Core + 個人外掛原始碼、遮罩後 MCP/Hooks、外掛／環境／專案清單 |
| Complete | Standard + 私人工作階段封存與自動化定義 |

歷史與自動化可以分別選擇。歷史不保證回到聊天側邊欄；自動化永遠只會進入隔離區。

### 會移動與不會移動的內容

可自動處理：本機記憶、`AGENTS.md`、使用者規則、個人 Skills、非快取個人外掛原始碼、白名單可攜設定。

需要檢視或重建：MCP、Hooks、通知、Providers、受管理外掛、連接器、專案、工具鏈、權限、歷史封存、自動化。

永不移動：`auth.json`、鑰匙圈、認證管理員、私鑰、Token、API Key、Cookie、OAuth、`.env`、原始設定、記錄檔、快取、資料庫、安裝 ID、瀏覽器與程序狀態，以及未明確指定的專案。

### 安全設計

- 清單、大小與 SHA-256 多層驗證；
- 拒絕路徑穿越、絕對路徑、連結寫入、未宣告成員與雜湊不符；
- 檢查 Windows 非法名稱、長路徑與大小寫衝突；
- 先暫存驗證，再備份並原子提交；
- 失敗時逐檔回復，不遞迴刪除使用者資料；
- 保留新裝置獨有檔案；
- 記憶衝突保留雙方版本；
- 拒絕重複套用；
- 自動化不自動啟用；
- 完成後再次驗證雜湊與 TOML。

### 跨平台與記憶邊界

支援 macOS、Windows、Linux 之間的同系統與跨系統遷移。純文字記憶、規則、指引與多數 Skills 可攜；shell、絕對路徑、MCP 啟動器、架構、套件管理器、工具鏈與 OS 權限必須檢視。

本專案是一次性本機遷移，不是雲端或雙向持續同步。檔案驗證通過也不代表能證明 Codex 已在語意上理解每條記憶。

### 常見問題

**需要手動 clone 嗎？** 通常不用，把連結交給可讀取 GitHub 並執行本機命令的 Codex 即可。

**會覆寫新裝置記憶嗎？** 不會無提示覆寫。相同內容略過，衝突版本分開保存。

**登入狀態會遷移嗎？** 不會，必須重新登入與授權。

**歷史聊天會回來嗎？** 可作為封存移動，但不保證介面還原。

**兩台裝置會繼續同步嗎？** 不會。

### 條件、隱私與授權

兩台裝置都需要已安裝 Codex，且 Codex 能讀取儲存庫與執行本機命令。需要 Python 3.11+；加密另需 `age`。企業管理政策可能限制部分操作。

本專案沒有自建伺服器、帳號系統或遙測。它是獨立社群工具，不屬於 OpenAI 官方產品。

本儲存庫目前沒有附加開放原始碼授權；除個別第三方元件外，保留所有權利。

---

<a id="日本語"></a>

## 日本語

### リンクを送るだけで開始

旧端末と新端末の Codex に、同じリポジトリリンクを送ります。

```text
https://github.com/Tang1206cc/Codex-Device-Migration-Assistant
```

Codex は README の実行規約を読み、現在の端末が移行元か移行先かを判断して、荷造りまたは復元を開始します。利用者が Codex のデータ場所を探したり、メモリを手動コピーしたり、Python コマンドを直接実行する必要はありません。

リンクだけでタスクとして認識されない場合：

```text
このリポジトリを読み、README の要約だけではなく、Codex 実行規約に従って引っ越しを進めてください。
```

### 新端末の環境を先に初期化することを推奨

本プロジェクトは Codex のローカル作業環境を移行しますが、新しいパソコンの開発ツール一式を導入するものではありません。新端末に Codex をインストールした後、先に次のリポジトリを Codex へ送ることを推奨します。

[Tang1206cc/one-click-codex-dev-environment-prompt-automation](https://github.com/Tang1206cc/one-click-codex-dev-environment-prompt-automation)

```text
https://github.com/Tang1206cc/one-click-codex-dev-environment-prompt-automation
```

必要なら：

```text
このリポジトリに従って、現在の新しいパソコンに Codex 開発環境を構築してください。
```

このプロジェクトは読み取り専用診断を行い、macOS／Windows、CPU、権限、既存ソフトウェアに応じて、開発ツール、文書、PDF、画像、OCR、ブラウザ、コンパイラ、メディア機能を補い、実機能テストを行います。Codex 本体のインストールは対象外です。

推奨順序：Codex をインストール → 開発環境を初期化 → 再起動と A/B/C 判定を完了 → 本プロジェクトでローカル状態を移行。

### 旧端末

リンクだけでも利用できます。役割を明示する場合：

```text
これは旧端末です。リポジトリを読み、pack-codex-move を使ってください。最初に読み取り専用の調査を行い、保存先、移行先 OS、範囲を確認し、結果を表示して私の承認を待ってから移行パッケージを作成してください。認証情報は収集しないでください。
```

Codex は「荷造りを続行」という返信を受けてから `.zip` または `.zip.age` を作成し、パッケージ ID と SHA-256 を表示します。

### 転送

移行パッケージを新端末へ手動でコピーします。通常 ZIP は整合性検証がありますが暗号化されません。クラウド、共有ドライブ、公共媒体では `age` 暗号化を推奨します。

パッケージを編集、部分展開、再圧縮しないでください。転送途中のファイルを使用しないでください。

### 新端末

```text
これは新端末です。リポジトリを読み、restore-codex-move を使ってください。最初は書き込まずに検査してください。

パッケージのパス：<完全なパス>
旧端末の SHA-256：<ハッシュ、または「別途保存していない」>

検証結果、競合、バックアップ、追加作業を先に示し、私の承認後に復元してください。
```

「復元を承認」という返信後にだけ書き込みます。復元後は `restore-report.json` を保存し、Codex を再起動して再ログイン／再認証を行います。その後「直前の復元を検証」と依頼し、同じパッケージを再適用しないでください。

### 移行プロファイル

| プロファイル | 内容 |
| --- | --- |
| Core | メモリ、ガイダンス、ルール、個人用 Skills、移行可能な設定 |
| Standard | Core + 個人用プラグインソース、マスク済み MCP／フック、プラグイン・環境・プロジェクト一覧 |
| Complete | Standard + 非公開セッションアーカイブとオートメーション定義 |

履歴とオートメーションは個別に選択できます。履歴の UI 復元は保証されず、オートメーションは必ず隔離されます。

### データ境界

自動移行：ローカルメモリ、`AGENTS.md`、ユーザールール、個人用 Skills、非キャッシュの個人用プラグイン、許可された移行可能設定。

確認または再構築：MCP、フック、通知、Provider、管理対象プラグイン、コネクタ、プロジェクト、ツールチェーン、権限、履歴、オートメーション。

移行しないもの：`auth.json`、キーチェーン、資格情報マネージャー、秘密鍵、API キー、Token、Cookie、OAuth、`.env`、元の設定、ログ、キャッシュ、データベース、インストール ID、ブラウザ／プロセス状態、明示されていないプロジェクト。

### 安全性

- マニフェスト、サイズ、SHA-256 による検証；
- 重複、未宣言、欠落、危険なパス、リンク、ハッシュ不一致を拒否；
- Windows の予約名、長いパス、大文字小文字競合を検出；
- すべての書き込みを事前にステージングして検証；
- 競合ファイルをバックアップ；
- 失敗時はファイルごとにロールバック；
- 新端末だけのファイルを保持；
- メモリ競合は両方の版を保持；
- 同じパッケージの再適用を拒否；
- オートメーションを自動有効化しない；
- 最終ハッシュと TOML を再検証。

### クロスプラットフォームと同期

macOS、Windows、Linux 間の同一 OS／異なる OS の移行に対応します。テキストのメモリ、ルール、ガイダンス、多くの Skills は移行できますが、シェル、絶対パス、MCP 起動方法、実行ファイルのアーキテクチャ、パッケージ管理、ツールチェーン、OS 権限は確認が必要です。

これは一回限りのローカル移行であり、クラウド同期や継続的な双方向同期ではありません。

### よくある質問

**手動 clone は必要ですか？** 通常は不要です。GitHub を読み、ローカルコマンドを実行できる Codex にリンクを送ります。

**新端末のメモリを上書きしますか？** 暗黙には上書きしません。同一内容はスキップし、競合版は分離して保存します。

**ログイン状態は移行しますか？** いいえ。再ログインと再認証が必要です。

**古いチャットは戻りますか？** アーカイブ移行はできますが、UI への復元は保証されません。

**二台は移行後も同期しますか？** いいえ。

### 条件、プライバシー、ライセンス

両端末に Codex がインストールされ、GitHub の読み取りとローカルコマンド実行が可能である必要があります。Python 3.11 以降が必要で、暗号化には `age` も必要です。企業ポリシーにより制限される場合があります。

本プロジェクトには独自サーバー、アカウントシステム、テレメトリはありません。OpenAI 公式製品ではない独立したコミュニティツールです。

現在オープンソースライセンスは付与されていません。個別の第三者コンポーネントを除き、すべての権利を留保します。

---

<p align="center">
  <img src="assets/brand/ek-author-card.jpg" width="720" alt="Designed and developed by EK — Author Tang Ziyao 唐梓耀">
</p>

<p align="center">
  <strong>EK · Tang Ziyao 唐梓耀</strong><br>
  <a href="https://github.com/Tang1206cc">GitHub</a>
  ·
  <a href="https://openai.com/codex/">OpenAI Codex</a>
  ·
  <a href="https://developers.openai.com/codex/">Official Codex documentation</a>
</p>

<p align="center">
  <sub>The EK artwork is the project author's brand material. The OpenAI wordmark is displayed unmodified and only to identify the OpenAI service this independent tool supports. See <a href="https://openai.com/brand/">OpenAI Brand Guidelines</a>.</sub>
</p>
