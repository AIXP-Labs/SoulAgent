# SoulAgent 使用指南

中文 | [English](GUIDE_EN.md)

本指南逐个讲各个程序怎么用。安装命令、发布检查和已知限制见 [README](README_CN.md)，设计见 [ARCHITECTURE.md](ARCHITECTURE.md)。

## 1. 启动 SoulAgent

- **Claude Code**：`/soulagent:run <你要做的事>`。只能由你启动，模型不会自己选它。
- **Codex**：直接说，例如「使用 SoulAgent 做一次易经解读：我下个月该不该换工作？」。
- **其他支持 Agent Skills 的 agent**：让它读 `soulagent/SKILL.md`。

每次都先查已装的 SoulRun（`soulrun>=1.0.4`，PyPI 上的 Python 包，要 Python 3.11 或更新版本）；没装或版本太旧时，agent 先列出安装方案、问过你再装。之后它对整个 `soulagent/` 目录（下文叫代理目录）启动 SoulRun，由 SoulRun 按你的话挑程序：多个都对得上时让 agent 问你用哪个（附推荐），都对不上时直接回答、不运行程序。没有 SoulRun 时，agent 会如实告诉你这次没有运行，不会自己执行程序的 `.aisop.json`。

一次运行会调用很多次工具（我们测试时，易经解读约 35 次，完整的股票分析约 65 次），宿主（Claude Code、Codex 等）可能要你逐个批准：`soulrun` 和 Python 命令、在工作目录和已装的代理目录里写文件，股票分析还有网页搜索和读网页。已装的代理目录在你的项目外面，只允许写项目目录的沙箱可能会让运行停下。遇到这种情况，在宿主里也允许写那个目录（[在哪里](#5-你的数据在哪)），再重新提出请求。

### 回答程序的提问

程序停下来问你（选择、确认）时，在下一条消息里回答，例如回选项的编号，agent 会从停下的地方继续这次运行。只要还在同一个工作目录，没回答的问题就一直等着你回答，换新会话也一样：这时提的新请求会被当成对它的回复，不会运行。要做别的事，先回答它，或回复「终止」结束那次运行。

运行中途断掉时，SoulAgent 只会提醒你还有一次没跑完，直到你整条消息只写「继续」或「取消」。

在新的 Claude Code 会话里，这类回复要写在命令后面，例如 `/soulagent:run 继续`。Codex 里还没有跑过程序，在新会话里接着跑也没试过；用 Codex 时，请回到开始那次运行的会话里回复。

## 2. 易经解读

SoulBot 的易经程序（`aiap/soulbot_yijing_divination_aiap/`）由 Python 工具按三枚铜钱法起卦，解本卦、变卦、互卦、综卦、错卦和动爻，最后合参给出综合结论：

```text
/soulagent:run 做一次易经解读：我下个月该不该换工作？
```

它也能解读你给出的卦、分析动爻和变卦、联网查释义、查看以前的占卜（每次占卜它都会保存）。24 小时内问很相似的问题时，它会先提示上次的结果，问过你才重新起卦。我们测试时，解读一次约 7 分钟。解读仅供反思、文化学习和娱乐，不是预测，也不构成专业建议。

这个程序把每次的问题和解读摘要存在它自己目录里的 `yijing_history/`（装成插件时就是插件的副本里）。它的「清空记录」在这种布局下会拒绝执行；要删除就手动删 `yijing_history/` 和 `yijing_memory/`。

## 3. 美股分析

SoulBot 的股票程序（`aiap/soulbot_stock_analyzer_aiap/`）基于公开来源分析美股和 ETF。只说「分析 MSFT」时，做的是宏观背景、技术指标、基本面和综合评估：

```text
/soulagent:run 分析 MSFT
```

其他角度要点名，一次只做一种，例如 `/soulagent:run NVDA 风险分析`：风险、新闻和社媒情绪、同行、回测、期权、分析师评级、内幕交易（公司高管等内部人向 SEC 申报的买卖）、财务健康，或 2 到 5 只股票的趋势对比。它还能给出市场概览、查看以前的分析、管理自选股和价格提醒（提醒只在股票程序启动时核对，不会主动推送）。

完整分析很长：我们测试时，MSFT 用了约 11 分钟才问要不要导出报告，回答之后又用了约 3 分钟。不导出也请回答一声，否则这次运行会一直停着等你回答。

这个程序声明了 MCP 数据源（Alpha Vantage、SEC EDGAR），SoulAgent 不提供。没有它们时，agent 用宿主允许的工具读公开网页，可能把这次运行标为降级（DEGRADED）。没能在来源原文里核实的数字（例如只看到搜索摘要的）会标 `unverified`，当前股价也可能在内。分析仅供参考：程序不下单交易，报告也不构成投资建议。

程序把分析结果、导出的报告（在 `stock_reports/`）、论断台账、校准记录、自选股和提醒存在它自己的目录里，不在你的工作目录；想留的报告，更新插件前先复制出来。导出签名报告时，它要用代理目录以外的签名私钥 `~/.soulbot/stock_signing_ed25519.key`；第一次用时没有这个文件，就新建一个。

## 4. 创建或进化 AISP 技能

AISP 创建器（`aisp/aisp_creator_evolution_aisp/`）可以新建 AISP 技能、进化已有技能，或把一个技能改写成原生 AISP 包。

```text
/soulagent:run 创建一个 AISP 技能，把会议记录整理成待办事项
```

它要求宿主能启动子代理，不能的话会停下并说明。它在私有草稿上工作，每改一版都校验；写入前先给你看草稿和确切的目标目录（没有另外指定时在你的工作目录里），问过你再写；要替换原件时会再问一次。就地进化的技能目录里会多出 `.version_history/` 和 `.evolution_snapshot/`。

我们测试时，进化一个小技能共运行约 27 分钟、调用约 160 次工具，中途停下来问了两次：一次是批准草稿，一次是批准替换原件。它会检查技能的文件，技能带脚本时还会以你的权限运行脚本的测试用例，但不会把改好的技能真的跑一遍，所以新版本要先拿真实例子试一试再用。

SoulAgent 不会自己挑到新技能：它是一个单独的目录，有自己的 `SKILL.md`，默认同样经 SoulRun 运行。要用它，就把这个目录当作另一个技能交给你的 agent；在 Claude Code 里，把它复制到 `~/.claude/skills/`（或某个项目的 `.claude/skills/`），再开新会话。

SoulAgent 1.1.0 不再带 1.0.0 的 AIAP 创建器；这一版不能创建或进化 AIAP 程序。

## 5. 你的数据在哪

- SoulRun 的运行记录（含你的原话和程序给你的回答）在你工作目录的 `.soulrun_cache` 里。
- 各程序的历史记录在代理目录里它们自己的目录下：`aiap/soulbot_yijing_divination_aiap/` 和 `aiap/soulbot_stock_analyzer_aiap/`。

装成插件时，代理目录就是插件的副本，通常在：

- Claude Code：`~/.claude/plugins/cache/soulagent/soulagent/<版本>/skills/run/`
- Codex：`~/.codex/plugins/cache/soulagent/soulagent/<版本>/skills/run/`；设了 `CODEX_HOME` 就在它下面

每次运行的 `soulrun` 命令里，`--agent-dir` 后面也是这个目录。

各自存了什么、怎样删除见 [PRIVACY.md](PRIVACY.md)（英文）。卸载后要删干净，就删掉这些：

- 每个用过的工作目录里的 `.soulrun_cache`，以及 agent 可能留在那里的消息文件（写着你的原话）；
- 上面 `plugins/cache/` 下的 `soulagent/` 目录，里面有各版本的副本和历史记录；
- 导出过签名报告的，还有 `~/.soulbot/stock_signing_ed25519.key`；SoulSkill 和 SoulBot 也用这一把，还在用它们就留着。

## 6. 改过 `soulagent/` 以后

只改仓库里的 `soulagent/`，不要改插件里的副本：同步会用 `soulagent/` 覆盖它们。改完在 Windows 上、仓库根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync_codex_plugin.ps1
powershell -ExecutionPolicy Bypass -File scripts\sync_claude_plugin.ps1
powershell -ExecutionPolicy Bypass -File scripts\release_check.ps1
```

前两条刷新两个插件里的副本；发布检查已包含两个索引、AISP 校验、`soulagent/SKILL.md` 核对和插件副本比对，要装 PyYAML。索引过期时用 `python -B soulagent\aisp\aisp_list.py --json` 或 `python -X utf8 -B soulagent\aiap\aiap_list.py --json` 重写；`soulagent/SKILL.md` 过期时先读 `--check` 打印出的差异，再用 `python -B scripts\soulagent_skill_md.py --write` 重写。这些检查通过只表示静态规则通过，不证明运行时真的强制执行了这些规则。

## 7. 出问题时

- **找不到 `soulagent:run`**：Claude Code 里执行 `/reload-plugins` 或重启；Codex 里开新会话，再看 `codex plugin list`。
- **刚装好 SoulRun，请求却没有运行**：多半是 `soulrun` 命令不在 PATH 上。把那个 Python 的脚本目录加进 PATH，重启 Claude Code 或 Codex 再试。
- **股票分析没有数据**：在宿主里允许网页搜索或读网页。
- **其他情况**：下面的命令逐项给出 OK、WARN 或 FAIL，不启动运行：

```text
soulrun --doctor --agent-dir "<代理目录>" --soulrun-cache-dir "<你的工作目录>/.soulrun_cache"
```

其中 `registry scripts` 一行显示 WARN 是正常的：它指的是这个目录自带的两个索引脚本，不要删。

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev
