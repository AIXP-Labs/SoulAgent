# SoulAgent - 把 SoulBot 的默认代理装进 Claude Code 和 Codex

[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.1.0-blue.svg)](CHANGELOG.md)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-orange.svg)](https://code.claude.com/docs/en/skills)
[![Codex](https://img.shields.io/badge/Codex-plugin-blue.svg)](https://github.com/openai/codex)
[![Install](https://img.shields.io/badge/install-soulagent%40soulagent-7c3aed.svg)](https://github.com/AIXP-Labs/SoulAgent)

中文 | [English](README.md) | [使用指南](GUIDE_CN.md)

SoulAgent 把 SoulBot 默认代理里的程序带进 Claude Code 和 Codex：易经解读、美股分析，以及新建和进化 AISP 技能的创建器。你在正在用的会话里直接说要做什么，不需要 SoulBot。agent 不是临场发挥，而是照写好的程序做：SoulRun 一次给它一步，记下结果，要你决定时就停下来。

- **只装一个技能**：SoulRun 按你的话挑选合适的程序，拿不准时让 agent 问你。
- **由你启动**：在 Claude Code 里只有你能启动它，用 `/soulagent:run`；在 Codex 里模型也可能自己启动。
- **不带引擎**：SoulAgent 不是运行时。所有程序只经 SoulRun（`soulrun>=1.0.4`，一个 Python 包）运行；没有它，请求就不会运行。
- **没有自己的服务器**：SoulAgent 没有账号，也没有后端。历史记录和运行记录都是你机器上的文件；存了什么、哪些内容会发出去，见 [PRIVACY.md](PRIVACY.md)（英文）。

**项目信息**：仓库 <https://github.com/AIXP-Labs/SoulAgent> | 主页
<https://soulagent.dev> | 许可 Apache-2.0 | 版本 1.1.0 | (c) 2026 AIXP Labs

---

## 运行什么

| 你要做的事 | 程序 | 它做什么 | 我们测试时的用时 |
|---|---|---|---|
| 易经解读 | 易经解读，来自 SoulBot 的 AIAP 程序 | 起卦，结合四个相关的卦和动爻一起解读，并保存历史记录 | 约 7 分钟 |
| 美股分析 | 美股分析，来自 SoulBot 的 AIAP 程序 | 根据公开来源分析经济背景、技术指标、基本面并给出总体评估；仅供参考，不构成投资建议 | 约 14 分钟 |
| 新建或改进 AISP 技能 | AISP 创建与进化，来自 AISP V1.0.0 发布版 | 新建、进化技能，或把 Agent Skill 改写成 AISP 包；写进目标目录前先问你 | 约 27 分钟（进化一个小技能） |

用时是在 Windows 上的 Claude Code 里用 Claude Opus 5.5 测的，不含你回答提问的时间。这样的运行也很费 token：各用了约 35 到 160 次工具调用。

这些程序 SoulBot 的默认代理都有；它还有第二个易经程序（AISP 技能），SoulAgent 没有带。每个程序还能做什么，见[使用指南](GUIDE_CN.md)。

---

## 快速开始

你需要：

- **Claude Code**（三个程序都在 Windows 上的 Claude Code 里跑过），或 **Codex** 0.131.0 或更新版本（目前只核对过安装）
- **Python 3.11 或更新版本，带 pip**，而且就是 PATH 上的 `python` 命令（只有 `python3` 不行）；用 `python --version` 查看
- **SoulRun**：[PyPI](https://pypi.org/project/soulrun/) 上的 Python 包。不用先装：没装或版本太旧时，技能会列出安装方案，问过你再安装
- 做股票分析，宿主要允许网页搜索或读网页；用 AISP 创建器，宿主要能启动子代理

**1. 安装。** 在 Claude Code 里（Codex 见[下文](#安装为-codex-插件)）：

```text
/plugin marketplace add AIXP-Labs/SoulAgent
/plugin install soulagent@soulagent
/reload-plugins
```

**2. 提出请求。**

```text
/soulagent:run 做一次易经解读：我下个月该不该换工作？
/soulagent:run 分析 MSFT
/soulagent:run 创建一个 AISP 技能，把会议记录整理成待办事项
```

在 Codex 里直接说，例如「使用 SoulAgent 分析 MSFT」。

**3. 它问你时就回答。** 宿主可能要你批准命令和写文件。程序停下来提问时，在下一条消息里回答，例如回选项的编号，运行就会继续。更多说明和出问题时怎么办，见[使用指南](GUIDE_CN.md)。

---

## 安装为 Claude Code 插件

```text
/plugin marketplace add AIXP-Labs/SoulAgent
/plugin install soulagent@soulagent
```

然后执行 `/reload-plugins`，或重启 Claude Code。

**更新。** 先把想留的历史记录和导出的报告复制出来：更新或重装都会换上一份不带它们的新副本，旧副本当时或稍后会被删掉（[在哪里](GUIDE_CN.md#5-你的数据在哪)；从 1.0.0 来的，见[从 1.0.0 升级](#从-100-升级)）。然后在命令行里执行（在 Claude Code 里用 `/plugin ...` 效果相同）：

```text
claude plugin marketplace update soulagent
claude plugin uninstall soulagent@soulagent
claude plugin install soulagent@soulagent
```

然后重启 Claude Code，或在已打开的会话里执行 `/reload-plugins`。

**卸载。** 先把想留的东西复制出来，再执行 `claude plugin uninstall soulagent@soulagent`；以后不再装的话，再用 `claude plugin marketplace remove soulagent` 去掉 marketplace 登记。哪些东西会留在本机、怎样删除，见[使用指南第 5 节](GUIDE_CN.md#5-你的数据在哪)和 [PRIVACY.md](PRIVACY.md#running-the-programs)（英文）。SoulRun 包也会留下：用 `python -m pip uninstall soulrun` 删除，但 SoulSkill 和 SoulBot 也在用它。

**Windows 本地开发。** 把 `%USERPROFILE%\.claude\skills\soulagent` 链接到插件根目录：

```powershell
New-Item -ItemType Junction `
  -Path   "$env:USERPROFILE\.claude\skills\soulagent" `
  -Target "<path-to>\SoulAgent\claude_code_plugin"
```

建好链接后重启 Claude Code。技能名是 `soulagent:run`，用 `/soulagent:run <你要做的事>` 调用。

---

## 安装为 Codex 插件

需要 Codex 0.131.0 或更新版本，可用 `codex --version` 查看。

在本仓库本地副本的根目录执行（用 `git clone https://github.com/AIXP-Labs/SoulAgent` 取得；这个目录要留着，Codex 从它安装和更新插件）：

```powershell
codex plugin marketplace add .
```

再从这个 marketplace 安装插件：

```powershell
codex plugin add soulagent@soulagent
```

也可以在 Codex 里用 `/plugins` 选装。装好后开一个新的 Codex 会话，然后这样说，例如「使用 SoulAgent 做一次易经解读：我下个月该不该换工作？」。SoulRun 每次运行都要往已装的副本里写文件，所以要允许 Codex 写那个目录（[在哪里](GUIDE_CN.md#5-你的数据在哪)）。目前还没有在 Codex 里跑过程序，见[已知限制](#已知限制)。

**更新。** 先在本仓库的本地副本里执行 `git pull`。之后，或你自己改过仓库后，先把想留的历史记录和导出的报告复制出来：重装会替换已装的副本，程序存在里面的东西就没了。然后再跑一次 `codex plugin add soulagent@soulagent`，开新会话。重跑 `codex plugin marketplace add .` 无害，但不会更新任何东西。

**卸载。** 先把想留的东西复制出来，再执行 `codex plugin remove soulagent@soulagent` 和 `codex plugin marketplace remove soulagent`。哪些东西会留在本机、怎样删除，见[使用指南第 5 节](GUIDE_CN.md#5-你的数据在哪)和 [PRIVACY.md](PRIVACY.md#running-the-programs)（英文）。

---

## 从 1.0.0 升级

SoulAgent 1.0.0 自带引擎（SoulBot Execute Engine 5.52），共有三份副本。1.1.0 不再带引擎，全部经 SoulRun 运行：

- 需要 SoulRun 1.0.4 或更新版本，它要 Python 3.11 或更新版本（1.0.0 用 3.10 也行）；技能会先问过你再安装 SoulRun。
- `start.py`、`start.aisop.json`、自带的引擎和意图分类器都去掉了，宿主中立的「Form 2」入口也去掉了；支持 Agent Skills 的 agent 改读 `soulagent/SKILL.md`。
- 程序换成 SoulBot 默认代理也有的那几个。新增美股分析；易经从 1.20.0 升到 1.24.5。
- 去掉了两个 AIAP 创建器（`soulbot_creator_evolution_aiap`、`soulbot_aisp_creator_evolution_aiap`）和 AISP 技能 `random_draw_aisp`、`redline_breach_test_aisp`。
- AISP 创建器保留，用的是 AISP 技能版，现在换成随 AISP V1.0.0 发布的那一份；SoulAgent 1.0.0 里的那份编号同样是 1.1.0，但通不过 AISP V1.0.0 校验器。SoulAgent 1.0.0 存放新建技能的 `aisp_store/` 目录也去掉了：创建器现在先给出确切的目标目录，问过你再写进去。
- Claude Code 里的命令仍是 `/soulagent:run`。Codex 里的技能改名为 `soulagent:run`（原来是 `soulagent-run`）。
- 技能不再预先批准工具（1.0.0 预先批准了 Read、Write、Task 和 Python 命令），Claude Code 会按你自己的权限设置来问你。
- 运行记录由 SoulRun 放在你工作目录的 `.soulrun_cache` 里，不再放在插件里的 `.execution_cache`。
- 1.0.0 插件副本里的东西不会搬过来。更新前先把想留的复制出来（[插件副本在哪](GUIDE_CN.md#5-你的数据在哪)）：易经历史记录（那里的 `soulagent/aiap/soulbot_yijing_divination_aiap/` 下的 `yijing_history/` 和 `yijing_memory/`），以及你在那里的 `soulagent/aisp_store/` 里创建的技能。

---

## 怎样运行

```text
你的请求
  → soulagent/SKILL.md   查 SoulRun 版本，对整个目录启动 SoulRun
  → SoulRun              帮着选定程序，然后一次给 agent 一步
  → 你的 agent           用宿主允许的工具做每一步
  → 你的对话             显示程序的提问，以及最后的答案
```

多个程序都对得上时，SoulRun 让 agent 问你用哪个，并附推荐；一个都对不上时，agent 直接回答，不运行程序。`soulagent/SKILL.md` 照 AIAP V1.0.0 的 `SKILL.md` 模板写成，有哪些不同见 [ARCHITECTURE.md](ARCHITECTURE.md#the-entry)（英文）。

---

## SoulAgent、SoulSkill 和 SoulBot

| | SoulAgent | SoulSkill | SoulBot |
|---|---|---|---|
| 是什么 | 做成插件的 SoulBot 默认代理 | 同样的程序，做成模型能自己启动的技能 | 自带宿主的 agent 框架 |
| 谁来启动 | 你（Claude Code 里用 `/soulagent:run`；Codex 里模型也可能自己启动） | 模型，在你的请求对得上时；你也可以自己启动 | SoulBot，每收到一条消息就由它启动 |
| 引擎 | SoulRun | SoulRun | SoulRun |
| 网页界面、定时任务、多个代理 | 没有 | 没有 | 有 |

三者都经同一个 SoulRun 运行程序。SoulAgent 和 SoulSkill 都在你自己的 Claude Code 或 Codex 会话里运行，带的易经、股票和「AISP 创建与进化」程序相同，装一个就够。

---

## 代理目录

```text
soulagent/
├── SKILL.md            # 唯一入口：对本目录启动 SoulRun
├── README.md           # 写给人看：这个目录是什么、怎么运行
├── LICENSE
├── NOTICE
├── aisp/
│   ├── README.md
│   ├── aisp_list.py    # 生成索引 aisp_list.json
│   ├── aisp_list.json
│   └── aisp_creator_evolution_aisp/
└── aiap/
    ├── README.md
    ├── aiap_list.py    # 生成索引 aiap_list.json
    ├── aiap_list.json
    ├── soulbot_yijing_divination_aiap/
    └── soulbot_stock_analyzer_aiap/
```

两个插件都把这个目录原样放在 `skills/run/`，所以技能名叫 `run`。AISP 创建器保留自己那份由工具生成的 `SKILL.md`；来自 SoulBot 的 AIAP 程序没有 `SKILL.md`，只能经代理目录运行。

- Claude Code 只列出一个技能 `soulagent:run`。它的 `SKILL.md` 设了 `disable-model-invocation: true`，所以只有你能启动它。
- Codex 还会找到里面 AISP 技能的 `SKILL.md`。所以 Codex 副本在它旁边加一个 `agents/openai.yaml`（`allow_implicit_invocation: false`），这样 SoulAgent 的技能里，Codex 只把 `run` 列给模型选用（已用 Codex 0.166.0 核实）。它不理会 `disable-model-invocation: true`，所以在 Codex 里模型也可能自己启动 `run`。

`soulagent/SKILL.md` 由 [`scripts/soulagent_skill_md.py`](scripts/soulagent_skill_md.py) 从 AIAP 模板生成。

---

## 已知限制

- **目前测过的**：在 Windows 上的 Claude Code 里，三个程序都完整跑过。AISP 创建器就地进化了一个小技能，新版随后也单独跑通；新建技能是在 SoulSkill 里测的，两边带的是同一份创建器；把已有的 Agent Skill 改写成 AISP 包还没有测过。Codex 里只核对过安装和技能清单，还没有跑过程序。
- **装好的目录必须可写。** SoulRun 每次运行都在里面建锁文件 `.registry.lock`，AIAP 程序也把历史记录写在自己的目录里（例如 `yijing_history/`、`stock_history/`）。从已安装的插件运行时，这些记录落在插件的副本里，插件更新或重装后就没了。用上面的本地开发链接时，它们落在本仓库的 Claude Code 插件副本里；只要历史记录还在那里，`sync_claude_plugin.ps1` 和发布检查就会停下。
- **进化后的技能留在原处。** 「AISP 创建与进化」就地进化的技能留在它自己的目录里，那里会多出 `.version_history/` 和 `.evolution_snapshot/`，更新插件不影响它。只有进化代理目录里面的技能（现在只有创建器自己）时，结果才在插件的副本里：更新插件或同步前先把它复制出来，因为这两样都会换掉整个副本。
- **运行记录。** SoulRun 自己的运行记录（含你的原话和程序给你的回答）放在你工作目录的 `.soulrun_cache` 里，不在代理目录里；里面存什么、怎样删除见 [PRIVACY.md](PRIVACY.md)。
- **签名私钥。** 股票程序导出签名报告时，要用代理目录以外的签名私钥 `~/.soulbot/stock_signing_ed25519.key`；第一次用时没有这个文件，就新建一个。签名要 `cryptography` 包，没装时照样导出报告，只是不带签名。
- **清空易经记录。** 易经程序的「清空记录」在这种布局下会拒绝执行：它要求 SoulBot 的目录布局。历史记录可以手动删除。
- **股票数据。** 股票程序声明了 MCP 数据源（Alpha Vantage、SEC EDGAR），本插件不提供。没有它们时，agent 用宿主允许的工具读公开网页（例如网页搜索和抓取，或用 shell 下载），可能把这次运行标为降级（DEGRADED）。没能在来源原文里核实的数字（例如只看到搜索摘要的）会标 `unverified`。
- **AIAP 格式。** AIAP 程序来自 SoulBot，用的是 SoulBot 的 AIAP 格式，通不过 AIAP V1.0.0 参考校验器。
- **还没有用代码调用的入口。** SoulAgent 在 Claude Code 或 Codex 的会话里运行，不能从你自己的程序里调用。Claude Code 的非交互模式（`claude -p "/soulagent:run ..."`）在我们的测试里可用：事先允许要用的工具，程序提问时用恢复会话的方式回答。

---

## 信任边界

SoulAgent 是代理目录和插件包，不是信任根。

- AISP 技能里由工具生成的 `README.md` 通过检查，只证明它和这个技能的程序文件一致，不证明技能安全。
- 静态校验通过，只说明技能符合随附校验器已实现的那些规则。
- 规则在运行时有没有真的强制执行、签名是否有效、注册表里的来源是否属实、发布的内容是否可信，本仓库自己都证明不了，要靠独立的运行时证据或外部证据。
- 通用 agent 可以审查程序，但不能在缺执行器时改为自行解释执行；`sys.*` 的硬性强制只有合规的 AISOP 运行时才做得到。
- 这个目录里有 Python 代码，会在你的机器上以你的权限运行：SoulRun 每次运行都用它自己的 Python 跑 `aisp/aisp_list.py` 和 `aiap/aiap_list.py`；程序还会让 agent 运行它们的 Python 工具，这些工具能在本机写文件，例如在代理目录里写数据，导出签名股票报告时写 `~/.soulbot/`。只从你信任的来源安装。

---

## 文档

使用指南和贡献指南有中文版，Security 里附有中文，其余都是英文。

| 想做什么 | 看哪里 |
|---|---|
| 使用每个程序、回答提问、找到数据、解决问题 | [使用指南](GUIDE_CN.md) |
| 了解存了什么、发出什么、怎样删除 | [Privacy](PRIVACY.md) |
| 报告安全问题 | [Security](SECURITY.md) |
| 看改了什么 | [Changelog](CHANGELOG.md) |
| 了解设计 | [Architecture](ARCHITECTURE.md) |
| 看代理目录里面 | [目录说明](soulagent/README.md) · [AIAP 程序](soulagent/aiap/README.md) · [AISP 创建器](soulagent/aisp/README.md) |
| 看插件或工具 | [Claude Code 插件](claude_code_plugin/README.md) · [Codex 插件](codex_plugin/README.md) · [参考工具](tools/README.md) |
| 参与项目 | [贡献指南](CONTRIBUTING_CN.md) · [Governance](GOVERNANCE.md) · [Code of Conduct](CODE_OF_CONDUCT.md) |

---

## 开发与发布检查

改过 `soulagent/` 后，在 Windows 上刷新两个插件里的副本：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync_codex_plugin.ps1
powershell -ExecutionPolicy Bypass -File scripts\sync_claude_plugin.ps1
```

然后运行本地发布检查（PATH 上的 Python 要装 PyYAML，见 `requirements-dev.txt`）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\release_check.ps1
```

它检查：

- `soulagent/` 的目录结构和 `soulagent/SKILL.md` 的内容
- 两个注册索引（`aisp_list.json`、`aiap_list.json`）
- AISP 校验，以及 AISP 创建器里由工具生成的 `README.md` 和 `SKILL.md` 是否和它的程序一致
- Markdown 链接
- 装了 MkDocs 和 Material for MkDocs 时，在临时目录里严格构建一次文档站
- 两个插件里的副本和 `soulagent/` 完全一致，Codex 副本另加那个 `agents/openai.yaml`
- 有 `codex` 时，用隔离的 `CODEX_HOME` 检查 Codex marketplace
- 有 `claude` 时，检查 Claude marketplace 和插件清单
- 不需要这两个命令：每份清单都能解析、名字都是 `soulagent`，版本号在各清单、`_meta.json`、CHANGELOG 最新一条及其链接、README 徽章和项目信息行、每个「Version: SoulAgent」页脚里都一致（正文里别处提到的版本号不查）
- 整个仓库里没有缓存、构建产物或运行数据（按脚本列出的名字）

GitHub Actions 在 Windows 上跑同一套检查，但不构建文档站，也不含需要 `claude`、`codex` 命令的检查（[`.github/workflows/release-check.yml`](.github/workflows/release-check.yml)）。这些脚本用到的参考工具是 [`tools/`](tools/README.md) 里未经修改的副本。

文档站把这份 README 和[「文档」](#文档)一节列出的文档直接显示成页面：`mkdocs.yml` 列出页面，`docs/site_pages.py` 把文档放进去，所以改了文档就是改了网站。用 MkDocs 和 Material for MkDocs 预览或构建（`requirements-dev.txt` 不装它们）：

```powershell
python -m pip install "mkdocs>=1.6.1,<2" "mkdocs-material>=9.7,<10"
python -B -m mkdocs serve
python -B -m mkdocs build --strict
```

严格构建遇到仓库内的坏链接或坏锚点就停下，不检查外部网址。不要加 `-q`，它会让严格检查也看不到警告。它写出的 `site/` 不提交；跑发布检查前先删掉，发布检查把它当作构建产物。

---

## 仓库结构

```text
SoulAgent/
├── .agents/plugins/marketplace.json   # Codex marketplace 元数据
├── .claude-plugin/                    # Claude marketplace 元数据
├── .github/workflows/                 # GitHub Actions 上的发布检查
├── soulagent/                         # 代理目录（见上）
├── codex_plugin/                      # Codex 插件，含 soulagent/ 的副本
├── claude_code_plugin/                # Claude Code 插件，含 soulagent/ 的副本
├── tools/
│   ├── aisp/                          # AISP V1.0.0 参考工具
│   └── aiap/                          # AIAP V1.0.0 SKILL.md 模板工具
├── scripts/
│   ├── soulagent_skill_md.py          # 生成并核对 soulagent/SKILL.md
│   ├── release_check.ps1
│   ├── sync_claude_plugin.ps1
│   └── sync_codex_plugin.ps1
├── docs/site_pages.py                 # 把这些文档显示成网站页面
├── mkdocs.yml                         # 文档站配置
├── requirements-dev.txt               # 发布检查要的 PyYAML
├── README.md
├── README_CN.md
├── GUIDE_EN.md
├── GUIDE_CN.md
├── ARCHITECTURE.md
├── CHANGELOG.md
├── PRIVACY.md
├── SECURITY.md
├── CONTRIBUTING.md
├── CONTRIBUTING_CN.md
├── GOVERNANCE.md
├── CODE_OF_CONDUCT.md
├── LICENSE
└── NOTICE
```

---

## AIXP Labs

SoulAgent 属于 AIXP 协议族，并对齐 **Axiom 0：Human Sovereignty and
Wellbeing**。

| 项目 | 描述 | 网站 |
|------|------|------|
| [HSAW](https://hsaw.dev) | 人类主权与福祉 —— Axiom 0 白皮书（基石） | hsaw.dev |
| [AIZP](https://aizp.dev) | AI Zenith-Zero Protocol —— 运行时行为对齐 | aizp.dev |
| [AIIP](https://aiip.dev) | AI Intent Protocol（AI 意图协议）—— 意图树治理、优先级与反馈 | aiip.dev |
| [AIKP](https://aikp.dev) | AI Knowledge Protocol（AI 知识协议）—— 长期知识组织、导航与治理 | aikp.dev |
| [AIJP](https://aijp.dev) | AI Job Protocol（AI 作业协议）—— 可调度的工作树与作业图 | aijp.dev |
| [AINP](https://ainp.dev) | AI Neogenesis Protocol（AI 创生协议）—— 可治理的生成项目：计划 + 内容 + 证据 | ainp.dev |
| [AILP](https://ailp.dev) | AI List Protocol —— agent 发现与能力广告 | ailp.dev |
| [AIVP](https://aivp.dev) | AI Value Protocol —— 国际商务、加密资产结算 | aivp.dev |
| [AIRP](https://airp.dev) | AI RMB Protocol —— 中国大陆商务、人民币持牌结算 | airp.dev |
| [AIBP](https://aibp.dev) | AI Bot Protocol —— 社交通信与信任 | aibp.dev |
| [AIAP](https://aiap.dev) | AI Application Protocol —— 治理与合规 | aiap.dev |
| [AISP](https://aisp.dev) | AI Skill Protocol —— 目录式技能包，以 AISOP 技能入口和可执行契约绑定为核心 | aisp.dev |
| [AISOP](https://aisop.dev) | AI Standard Operating Protocol —— 流程程序定义 | aisop.dev |
| [AIXPStore](https://aixpstore.dev) | AIAP 程序与 AISP 技能官方市场 —— 发现、发布和分发 AI 能力包 | aixpstore.dev |
| [SoulSkill](https://soulskill.dev) | AISP 技能参考库 & 多 CLI 插件分发 | soulskill.dev |
| [SoulAgent](https://soulagent.dev) | 任何 CLI / SDK / IDE 直接调用的 drop-in AI agent **（本项目）** | soulagent.dev |
| [SoulBot](https://soulbot.dev) | AI agent 运行时 & 自编排框架（定时、建 agent、agent 间通信） | soulbot.dev |
| [SoulRun](https://soulrun.dev) | 一个调用的 AISOP 执行引擎 —— 为任何宿主运行 AIAP 程序与 AISP 技能 | soulrun.dev |
| [SoulACP](https://soulacp.dev) | 适配库 —— 桥接 CLI 工具与 LLM 提供方 | soulacp.dev |

---

## 免责声明

本软件为**实验性**软件，仅供**研究和教育用途**。它不是金融、法律、医疗、安全或投资建议系统。内置的股票程序仅用于信息性分析，不得用于下单交易或投资决策。内置的易经程序仅供反思、文化学习和娱乐，解读不是预测，也不构成专业建议。SoulAgent 本身不提供外部来源证明、注册表信任、签名核验或运行时强制。使用风险由用户自行承担。作者对因使用本软件造成的任何损害不承担责任。完整条款见 [LICENSE](LICENSE)（Apache-2.0）。

---

## License

[Apache License 2.0](LICENSE) - Copyright 2026 AIXP Labs AIXP.dev | SoulAgent.dev

随附内容（包括易经程序里属于公有领域的《周易》经传原文）见 [NOTICE](NOTICE)。

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev

<a id="values-philosophy"></a>

## ⚓ 价值观与哲学 (Alignment & Philosophy)

### Axiom 0: [HSAW | Human Sovereignty and Wellbeing](https://hsaw.dev)

- **No HITL, HSAW.**
  *人类主权与福祉是第零公理，无需虚伪的人机协同。*
- **No w.a.s.h, Real h.s.a.w.**
- **人非蝼蚁，人为道。**
- **We are not beggars. We the People.**
