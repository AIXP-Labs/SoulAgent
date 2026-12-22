# SoulAgent Agent Folder

This folder is a SoulRun agent folder holding programs of SoulBot's
default agent. An agent that supports Agent Skills loads
[`SKILL.md`](SKILL.md); that file starts SoulRun on this whole folder, and
SoulRun runs the program that fits the user's request. Everything here
runs only through SoulRun (`soulrun>=1.0.4`, a Python package from PyPI that
needs Python 3.11 or newer): without it a request is not run.

## What Is Here

| Path | What it is |
|---|---|
| `SKILL.md` | The one entry. The AIAP V1.0.0 `SKILL.md` template, launching `soulrun --agent-dir` on this folder |
| `aisp/` | The AISP V1.0.0 skill creator; see [`aisp/README.md`](aisp/README.md) |
| `aiap/` | AIAP programs from SoulBot; see [`aiap/README.md`](aiap/README.md) |
| `LICENSE`, `NOTICE` | Apache License 2.0 and its notice |

## Using It

Install the SoulAgent plugin for Claude Code or Codex, or give an agent this
folder as one of its skills, then ask for what you want, for example an I Ching
reading or a stock analysis. With the Claude Code plugin the skill is
`soulagent:run` and only you start it: `/soulagent:run <what you want>`. Before
it runs anything, `SKILL.md` checks the installed SoulRun version; when SoulRun
is missing or too old, the agent shows the installation plan and asks you before
it installs anything. When more than one program fits a request, the agent asks
you which one to run.

Keep the folder whole: `SKILL.md`, `aisp/` and `aiap/` work only together.

## Boundaries

- Do not execute any `.aisop.json` file here yourself or carry out its steps;
  a missing executor is not permission to do so.
- The folder has to be writable: SoulRun takes a lock file in it for every run,
  and the AIAP programs keep history inside their own folders, for example
  `aiap/soulbot_yijing_divination_aiap/yijing_history/`, as does an AISP skill
  evolved in place (`.version_history/`, `.evolution_snapshot/`). Remove that
  history before you copy or publish the folder.
- SoulRun keeps its run records, with your words and the answers, in
  `.soulrun_cache` in your working folder, outside this folder.
- The stock program's signed report export reads, and on first use creates, a
  signing key outside this folder, `~/.soulbot/stock_signing_ed25519.key`.
- The stock program's MCP data sources (Alpha Vantage, SEC EDGAR) are not
  provided here; without them it reads public web pages and may mark the run
  degraded.
- The folder holds Python code that runs with your rights: SoulRun runs the
  two index scripts at every run, and the programs have the agent run their
  Python tools. Install it only from a source you trust.
- The stock program is informational only. It does not place trades and is
  not investment advice.

## Source

This folder is maintained in <https://github.com/AIXP-Labs/SoulAgent>, where
the checks and the plugin packaging live. Its AIAP programs come from SoulBot
(<https://github.com/AIXP-Labs/SoulBot>), its AISP skill from the AISP V1.0.0
release.

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev
