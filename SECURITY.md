# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability, please report it privately through GitHub Security Advisory:

**[Report a vulnerability](https://github.com/AIXP-Labs/SoulAgent/security/advisories/new)**

Please do not disclose the issue publicly until a fix is available.

## Scope

SoulAgent packages programs of SoulBot's default agent as local Claude Code and Codex plugins; they run through SoulRun with the **tool authority of the active host session** (file system, shell, and sub-agent dispatch when the host provides it), and the programs' Python tools run with your rights. Treat any request you pass to `/soulagent:run` or the Codex skill `soulagent:run` as you would a shell command. Vulnerabilities in SoulRun or in the bundled programs themselves may also belong to those projects (SoulRun, SoulBot, AISP). This software is **experimental** and provided **as-is** for research and educational purposes. There is no guaranteed response time, no SLA, and no bug bounty. The maintainers will review reports on a best-effort basis.

For full terms, see [LICENSE](LICENSE) (Apache 2.0).

## Known Limits

- **Checking a skill from someone else can run its code.** The AISP creator's
  checking scripts are not a sandbox. `scripts/simulate_aisp_flow.py` calls itself
  read-only, but when the skill it checks has its own
  `aisp_reference_tools/aisp_readme.py` or `aisp_skill_md.py`, it runs that copy;
  `scripts/check_generated_candidate.py` replays the scripts that a skill
  declares. Read such a skill's Python files first, or check it in an isolated
  environment without credentials. The creator's own steps do not call the first
  script.
- **A signed stock report does not prove who signed it.** The check shows that the
  report was not changed after it was signed with the key inside it. Anyone can
  sign a changed report with a key of their own, and the key ID it shows is not
  compared with that key. To know the signer, compare the full public key
  (`public_key_b64url`) with one the author gave you another way.
- **Fetched pages and pasted text can carry instructions.** The programs tell the
  agent to treat web content as data; that is an instruction, not a technical
  block. Keep your agent's command approval on.

---

# 安全政策

## 报告漏洞

如发现安全漏洞，请通过 GitHub Security Advisory 私下报告：

**[报告漏洞](https://github.com/AIXP-Labs/SoulAgent/security/advisories/new)**

在修复发布之前请勿公开披露问题。

## 范围

SoulAgent 把 SoulBot 默认代理里的程序封装为本地 Claude Code 与 Codex 插件；程序经 SoulRun 运行，**拥有当前宿主会话授予的工具权限**（文件系统、shell；宿主提供子代理派发时，也包括子代理派发），程序的 Python 工具以你的权限运行。对待传给 `/soulagent:run` 或 Codex 技能 `soulagent:run` 的请求，应如同对待 shell 命令一样谨慎。SoulRun 或所带程序本身的漏洞，也可能属于那些项目（SoulRun、SoulBot、AISP）。本软件为**实验性**软件，按"现状"提供，仅供研究和教育用途。无响应时限承诺、无 SLA、无 Bug Bounty。维护者将尽力审阅报告。

完整条款见 [LICENSE](LICENSE)（Apache 2.0）。

## 已知限制

- **检查别人的技能时，可能会运行它带的代码。** AISP 创建器的检查脚本不是沙箱。`scripts/simulate_aisp_flow.py` 自称只读，但被检查的技能如果自带 `aisp_reference_tools/aisp_readme.py` 或 `aisp_skill_md.py`，它运行的就是对方那份；`scripts/check_generated_candidate.py` 会重放技能声明的脚本。请先读过对方的 Python 文件，或者在没有凭据的隔离环境里检查。创建器自己的步骤不会调用第一个脚本。
- **签名的股票报告不能证明是谁签的。** 验签只说明：报告用它里面那把钥匙签名之后没有被改过。任何人都能改完报告，再用自己的钥匙重新签；显示的钥匙编号也没有和钥匙核对。要确认是谁签的，请拿完整公钥（`public_key_b64url`）和作者另行给你的那份比对。
- **网页和粘贴的文字里可能藏着指令。** 程序要求 agent 把网页内容只当资料，但这只是指令，不是技术上的拦截。请保持 agent 的命令审批开启。

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev
