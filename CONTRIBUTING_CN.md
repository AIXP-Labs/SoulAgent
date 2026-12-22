# 为 SoulAgent 贡献

[English](CONTRIBUTING.md) | 中文

感谢你有意为 SoulAgent 做贡献！

> ⚠️ **贡献状态（当前阶段）**
>
> 现阶段我们欢迎**通过 GitHub Issues 讨论**。
>
> **暂不接受外部 Pull Request。** 若你有提议 —— bug 报告、功能想法、新的 AIAP 包、或改进 —— 请开一个 issue 说明。如果我们认同其价值，由维护者实现并署名致谢。
>
> 此政策未来可能调整。
>
> **阶段状态（v1.1.0）**
>
> SoulAgent 处于早期开发阶段。下述流程描述的是*目标*开发模型。初期决策由 AIXP Labs 核心维护者做出；社区讨论期随贡献者规模增长而扩大。

## SoulAgent 是什么

SoulAgent 是一个 SoulRun 代理目录 `soulagent/`，装的是 SoulBot 默认代理里的程序，并打包成 Claude Code 插件和 Codex 插件。它不带引擎：程序经从 PyPI 安装的 SoulRun、在用户自己的宿主会话里运行。它属于 `soulbot.dev` Executor 层 —— 见 [GOVERNANCE.md](GOVERNANCE.md)。因此贡献会落在四个区域之一：

1. **封装 / 技能层** —— `claude_code_plugin/`、`codex_plugin/`、`.agents/plugins/`、`.claude-plugin/`、`SKILL.md`、`plugin.json`、安装/分发
2. **代理目录** —— `soulagent/`（入口 `SKILL.md`、`aisp/`、`aiap/`）；两个插件里的 `skills/run/` 是它的副本。AIAP 程序来自 SoulBot，AISP 技能来自 AISP 发布版，所以程序本身的改动交给那两个项目；引擎的改动交给 SoulRun
3. **发布工具** —— `scripts/soulagent_skill_md.py`、`scripts/sync_claude_plugin.ps1`、`scripts/sync_codex_plugin.ps1`、`scripts/release_check.ps1`、`.gitignore` 和发布前的清理
4. **文档** —— README、指南、架构、隐私、安全、本文件等

## 如何贡献

### 报告问题

- 用 [GitHub Issues](https://github.com/AIXP-Labs/SoulAgent/issues) 报告 bug、提议功能或新包
- 附上 Claude Code 或 Codex CLI 版本、SoulRun 版本（`soulrun --version`）、Python 版本、操作系统、以及确切的调用方式
- 提供最小复现步骤
- AISOP / AIAP 相关问题，请链接到对应的 `.aisop.json` 文件
- **切勿粘贴私密内容** —— 从日志中清除真实路径、用户名、密钥、`.soulrun_cache/` 的内容和程序的历史记录（见 [.gitignore](.gitignore) 和 [PRIVACY.md](PRIVACY.md)）

### 讨论驱动开发

1. 通过 issue 提出讨论
2. 维护者评估价值、可行性与 Axiom 0 对齐
3. 达成共识后由维护者实现
4. 贡献者在 commit / release notes 中署名致谢

## 准则

### 质量标准

- 只改 `soulagent/`，不改插件里的副本；用 `scripts\sync_claude_plugin.ps1` 和 `scripts\sync_codex_plugin.ps1` 刷新副本
- `soulagent/SKILL.md` 是生成的：改 `scripts/soulagent_skill_md.py`，再用 `--write` 重写
- 会打印非 ASCII 文字的工具用 `python -X utf8` 调用，发布检查对 `aiap_list.py` 就是这样做的
- 发布前先运行 `python -m pip install -r requirements-dev.txt`，再运行 `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\release_check.ps1`；GitHub Actions 会在 push、pull request 和手动触发时跑同一套发布检查，但不含需要 `claude`、`codex` 命令的检查，也不构建文档站（`requirements-dev.txt` 不装 MkDocs）。
- PATH 上有 `claude` 或 `codex` 时，发布检查还会校验 Claude 清单、在隔离环境里试加 Codex marketplace；`-SkipClaude`、`-SkipCodex` 可关掉这两项。

### AISOP / AIAP 贡献

对 AISOP 蓝图（`.aisop.json`）或 AIAP 包（`*_aiap/`）的改动应：

- 先在来源项目里改（AIAP 程序在 SoulBot，AISP 技能在 AISP），再原样复制过来
- 遵循 [AIAP](https://github.com/AIXP-Labs/AIAP) 或 [AISP](https://github.com/AIXP-Labs/AISP) 规范
- 保持治理元数据（`AIAP.md`、`quality_baseline.json`、`governance_hash`）一致
- 切勿把绝对路径（例如真实的 `$HOME`）写死进模板 —— 保持相对 / 占位符
- 保持插件副本同步；插件副本和 `soulagent/` 不一致，或仓库里留有运行数据时，`scripts/release_check.ps1` 不会通过。

### 双语说明

Issue 与讨论可用中文或英文。

## 行为准则

参与即表示你同意遵守[行为准则](CODE_OF_CONDUCT.md)。

## 贡献的许可

提交（通过 issue 或将来的 PR）即表示你的贡献以 [Apache License 2.0](LICENSE) 授权。

Copyright 2026 AIXP Labs AIXP.dev | SoulAgent.dev

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev
