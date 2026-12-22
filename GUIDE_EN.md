# SoulAgent Guide

[中文](GUIDE_CN.md) | English

This guide walks through each program. Install commands, the release gate and
the limits are in the [README](README.md); the design is in
[ARCHITECTURE.md](ARCHITECTURE.md).

## 1. Starting SoulAgent

- **Claude Code**: `/soulagent:run <what you want>`. Only you start it; the
  model does not pick it on its own.
- **Codex**: ask for it, for example "Use SoulAgent for an I Ching reading:
  should I change jobs next month?".
- **Another agent that supports Agent Skills**: have it read
  `soulagent/SKILL.md`.

Each time, the skill first checks the installed SoulRun (`soulrun>=1.0.4`, a
Python package from PyPI that needs Python 3.11 or newer). When it is missing
or too old, the agent shows the installation plan and asks you before it
installs anything. It then starts SoulRun on the whole `soulagent/` folder (the
agent folder); SoulRun picks the program that fits your words. When more than one fits, the
agent asks you which one to run, with a recommendation; when none fits, it
answers without running a program. Without SoulRun the agent tells you the
request was not run; it does not execute the programs' `.aisop.json` files
itself.

A run makes many tool calls (in our tests about 35 for an I Ching reading and
about 65 for a full stock analysis), and your host (Claude Code, Codex or
another) may ask you to approve them: `soulrun` and Python commands, files
written in your working folder and in the installed agent folder and, for
stocks, web searches and page reads. The installed agent folder is outside your
project, so a sandbox that allows writing only in the project can stop the run.
If that happens, let your host write in that folder too
([where it is](#5-where-your-data-goes)), then ask again.

### Answering a program

When a program stops to ask you something (a choice, a confirmation), answer in
your next message, for example with the option's number; the agent continues
the same run. The question stays open, also in a new session, as long as you
work in the same folder: a new request is then taken as a reply to it and is
not run. To do something else, answer first, or reply `stop` to end that run.

When a run was cut off halfway, SoulAgent only reminds you of it until your
whole message is `continue` or `cancel`.

In a new Claude Code session, put such a reply after the command, for example
`/soulagent:run continue`. No program has been run in Codex yet, so this is
untried there; in Codex, reply in the session where the run started.

## 2. I Ching (Yijing) readings

SoulBot's Yijing program (`aiap/soulbot_yijing_divination_aiap/`) casts by the
three-coin method with a Python tool and reads the main, changed, nuclear,
reversed and opposite hexagrams, the changing lines, and all of them combined:

```text
/soulagent:run an I Ching reading: should I change jobs next month?
```

It can also interpret a hexagram you name, analyze changing lines, look up
published explanations on the web and show your earlier readings, which it
saves. When you ask much the same question again within 24 hours, it points to
the earlier reading and asks before it casts again. In our test a reading took
about 7 minutes. The readings are for reflection, cultural learning and
entertainment, not predictions or professional advice.

The program saves each question and a summary of its reading in
`yijing_history/` inside its own folder (for an installed plugin, the plugin's
copy). Its "clear my history" refuses in this layout; delete
`yijing_history/` and `yijing_memory/` by hand to remove it.

## 3. US stock analysis

SoulBot's stock program (`aiap/soulbot_stock_analyzer_aiap/`) analyzes US
stocks and ETFs from public sources. A plain `analyze MSFT` covers the economic
background, technical indicators, fundamentals and an overall assessment:

```text
/soulagent:run analyze MSFT
```

Other views run one at a time, when you name them, for example
`/soulagent:run risk analysis of NVDA`: risk, news and social sentiment, peers,
backtest, options, analyst ratings, insider trades, financial health, or the
trends of 2 to 5 stocks. The program can also show a market overview and your
earlier analyses, and keep a watchlist and price alerts (checked only when the
stock program starts, never pushed to you).

A full analysis is long: in our test, MSFT took about 11 minutes until it asked
whether to export the report, and about 3 more after the answer. Answer that
question even if it is no; until you do, the run stays paused, waiting for you.

The program declares MCP data sources (Alpha Vantage, SEC EDGAR) that SoulAgent
does not provide. Without them the agent reads public web pages with the tools
your host allows and may mark the run degraded. Figures it could not confirm in
the text of a source, for example because it saw only a search summary, are
labeled `unverified`; that can include the current price. The analysis is
informational only: the program does not place trades, and its reports are not
investment advice.

The program saves its analyses, exported reports (in `stock_reports/`), claim
ledgers, calibration records, watchlist and alerts in its own folder, not in
your working folder; copy out a report you want to keep before you update the
plugin. A signed report export uses a private signing key outside the agent
folder, `~/.soulbot/stock_signing_ed25519.key`, and creates it on first use.

## 4. Creating or evolving an AISP skill

The AISP creator (`aisp/aisp_creator_evolution_aisp/`) creates a new AISP
skill, evolves an existing one, or adapts a skill into a native AISP package.

```text
/soulagent:run create an AISP skill that turns meeting notes into action items
```

It needs a host that can start sub-agents; without that it stops and says so. It
works on a private draft and validates each revision. It then shows you the
draft and the exact destination folder (inside your working folder unless you
name another) and asks before it writes anything there; before it replaces an
original it asks once more. A skill evolved in place gets `.version_history/`
and `.evolution_snapshot/` in its folder.

In our test, evolving a small skill took about 27 minutes of running time and
about 160 tool calls. It stopped twice: for the approval of the draft, and for
the approval to replace the original. It checks the skill's files and, when the
skill has scripts, runs their test cases with your rights, but it does not run
the finished skill: try the new version on a real example before you rely on it.

SoulAgent does not pick up a new skill: it is a separate folder with its own
`SKILL.md`, which by default also runs through SoulRun. To use it, give that
folder to your agent as a skill of its own; in Claude Code, copy it into
`~/.claude/skills/`, or into `.claude/skills/` in one project, and start a new
session.

SoulAgent 1.1.0 no longer carries the AIAP creators of 1.0.0; creating or
evolving AIAP programs is not part of this release.

## 5. Where your data goes

- SoulRun's run records, with your words and the answers, are in
  `.soulrun_cache` in your working folder.
- The programs' history is inside their own folders in the agent folder,
  `aiap/soulbot_yijing_divination_aiap/` and
  `aiap/soulbot_stock_analyzer_aiap/`.

For an installed plugin the agent folder is the plugin's copy, normally:

- Claude Code: `~/.claude/plugins/cache/soulagent/soulagent/<version>/skills/run/`
- Codex: `~/.codex/plugins/cache/soulagent/soulagent/<version>/skills/run/`, or
  under `CODEX_HOME` when that is set

Every run also shows the folder, after `--agent-dir` in its `soulrun` command.

[PRIVACY.md](PRIVACY.md) lists what each holds and how to remove it.

## 6. After editing `soulagent/`

Edit only `soulagent/` in the repository, not the plugin copies: a sync
overwrites them from it. Then, from the repository root on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync_codex_plugin.ps1
powershell -ExecutionPolicy Bypass -File scripts\sync_claude_plugin.ps1
powershell -ExecutionPolicy Bypass -File scripts\release_check.ps1
```

The first two refresh the plugin copies; the release check covers both
indexes, AISP validation, `soulagent/SKILL.md` and the plugin copies, and needs
PyYAML. A stale index is rewritten with
`python -B soulagent\aisp\aisp_list.py --json` or
`python -X utf8 -B soulagent\aiap\aiap_list.py --json`; a stale
`soulagent/SKILL.md` with `python -B scripts\soulagent_skill_md.py --write`,
after reading the difference `--check` prints. Passing these checks proves the
static rules only, not that a runtime enforces them.

## 7. If something goes wrong

- **`soulagent:run` is not listed**: in Claude Code run `/reload-plugins` or
  restart; in Codex start a new session and look at `codex plugin list`.
- **SoulRun was just installed, but the request was not run**: the `soulrun`
  command is probably not on your PATH. Add the scripts folder of that Python to
  PATH, restart Claude Code or Codex, and ask again.
- **A stock analysis has no data**: allow web search or page reading in your
  host.
- **Anything else**: this check prints OK, WARN or FAIL lines and starts no
  run:

```text
soulrun --doctor --agent-dir "<the agent folder>" --soulrun-cache-dir "<your working folder>/.soulrun_cache"
```

Its WARN line `registry scripts` is normal here: it names the folder's own two
index scripts. Keep them.

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev
