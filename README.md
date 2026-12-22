# SoulAgent - SoulBot's Default Agent as a Claude Code and Codex Plugin

[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.1.0-blue.svg)](CHANGELOG.md)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-orange.svg)](https://code.claude.com/docs/en/skills)
[![Codex](https://img.shields.io/badge/Codex-plugin-blue.svg)](https://github.com/openai/codex)
[![Install](https://img.shields.io/badge/install-soulagent%40soulagent-7c3aed.svg)](https://github.com/AIXP-Labs/SoulAgent)

[中文文档](README_CN.md) | English | [Guide](GUIDE_EN.md)

SoulAgent brings programs of SoulBot's default agent into Claude Code and Codex:
an I Ching (Yijing) reading, a US stock analysis, and a creator that makes or
evolves AISP skills. You ask in your own words, in the session you are already
working in and without SoulBot. The agent then follows a written program instead
of improvising: SoulRun gives it one step at a time, records the results and
pauses when you have to decide.

- **One skill to install**: SoulRun picks the program that fits your words and
  has the agent ask you when it is unclear.
- **You start it**: in Claude Code only you start it, with `/soulagent:run`.
  In Codex the model may also start it.
- **No engine inside**: SoulAgent is not a runtime. Every program runs only
  through SoulRun (`soulrun>=1.0.4`, a Python package); without it the request
  is not run.
- **No server of its own**: there is no SoulAgent account or backend. Histories
  and run records are files on your machine; [PRIVACY.md](PRIVACY.md) says what
  is saved and what leaves it.

**Project**: repo <https://github.com/AIXP-Labs/SoulAgent> | homepage
<https://soulagent.dev> | license Apache-2.0 | version 1.1.0 | (c) 2026 AIXP Labs

---

## What Runs

| Ask for | Program | What it does | Time in our tests |
|---|---|---|---|
| An I Ching reading | Yijing Divination, an AIAP program from SoulBot | Casts a hexagram, reads it with its four related hexagrams and the changing lines, and keeps a history | about 7 minutes |
| A US stock analysis | Stock Analyzer, an AIAP program from SoulBot | Economic background, technical indicators, fundamentals and an overall assessment from public sources; informational only, not investment advice | about 14 minutes |
| A new or better AISP skill | AISP Creator & Evolution, from the AISP V1.0.0 release | Creates or evolves a skill, or adapts an Agent Skill, and asks you before it writes to the destination | about 27 minutes, evolving a small skill |

The times are from Claude Code on Windows with Claude Opus 5.5, without the time
to answer the programs' questions. Such runs also use many tokens: they made
about 35 to 160 tool calls.

SoulBot's default agent has these programs too, and a second I Ching program, an
AISP skill, which SoulAgent leaves out. The [guide](GUIDE_EN.md) shows what else
each program can do.

---

## Quick Start

You need:

- **Claude Code**, where all three programs have been run (on Windows), or
  **Codex** 0.131.0 or newer, where so far only the installation has been
  checked
- **Python 3.11 or newer with pip**, as the `python` command on your PATH
  (`python3` alone is not enough); `python --version` shows yours
- **SoulRun**, a Python package from [PyPI](https://pypi.org/project/soulrun/).
  You need not install it first: when it is missing or too old, the skill shows
  the installation plan and asks before it installs anything
- for the stock analysis, a host that allows web search or page reading; for the
  AISP creator, a host that can start sub-agents

**1. Install.** In Claude Code (for Codex see
[below](#install-as-a-codex-plugin)):

```text
/plugin marketplace add AIXP-Labs/SoulAgent
/plugin install soulagent@soulagent
/reload-plugins
```

**2. Ask.**

```text
/soulagent:run an I Ching reading: should I change jobs next month?
/soulagent:run analyze MSFT
/soulagent:run create an AISP skill that turns meeting notes into action items
```

In Codex, ask in words, for example "Use SoulAgent to analyze MSFT."

**3. Answer when it asks.** Your host may ask you to approve commands and file
writes. When a program stops with a question, answer in your next message, for
example with the option's number, and the run goes on. The
[guide](GUIDE_EN.md) has more on this and on what to do when something goes
wrong.

---

## Install as a Claude Code Plugin

```text
/plugin marketplace add AIXP-Labs/SoulAgent
/plugin install soulagent@soulagent
```

Then run `/reload-plugins`, or restart Claude Code.

**Update.** First copy out any history and exported reports you want to keep:
updating or reinstalling installs a fresh copy without them, and the old copy is
deleted, at once or later ([where it is](GUIDE_EN.md#5-where-your-data-goes);
coming from 1.0.0, see [Upgrading](#upgrading-from-100)). Then, in your shell
(`/plugin ...` inside Claude Code does the same):

```text
claude plugin marketplace update soulagent
claude plugin uninstall soulagent@soulagent
claude plugin install soulagent@soulagent
```

Then restart Claude Code, or run `/reload-plugins` in an open session.

**Uninstall.** First copy out what you want to keep, then run
`claude plugin uninstall soulagent@soulagent`; if you will not install it again,
`claude plugin marketplace remove soulagent` removes the marketplace entry too.
[PRIVACY.md](PRIVACY.md#running-the-programs) lists what stays on your machine
and how to delete it. The SoulRun package also stays:
`python -m pip uninstall soulrun` removes it, but SoulSkill and SoulBot use it
too.

**Local development on Windows.** Link `%USERPROFILE%\.claude\skills\soulagent`
to the plugin root:

```powershell
New-Item -ItemType Junction `
  -Path   "$env:USERPROFILE\.claude\skills\soulagent" `
  -Target "<path-to>\SoulAgent\claude_code_plugin"
```

Restart Claude Code after the junction is created. The skill is
`soulagent:run`; invoke it as `/soulagent:run <what you want>`.

---

## Install as a Codex Plugin

This needs Codex 0.131.0 or newer; `codex --version` shows yours.

From the root of your local copy of this repository
(`git clone https://github.com/AIXP-Labs/SoulAgent`; keep the folder, because
Codex installs and updates the plugin from it):

```powershell
codex plugin marketplace add .
```

Then install the plugin from that marketplace:

```powershell
codex plugin add soulagent@soulagent
```

It can also be picked in `/plugins` inside Codex. Start a new Codex session
after installing, then ask, for example, "Use SoulAgent for an I Ching reading:
should I change jobs next month?". SoulRun writes into the installed copy at
every run, so Codex has to be allowed to write there
([where it is](GUIDE_EN.md#5-where-your-data-goes)). No program has been run in
Codex yet; see [Known Limits](#known-limits).

**Update.** Run `git pull` in your local copy of this repository. After that, or
after your own changes to it, first copy out any history and exported reports
you want to keep: reinstalling replaces the installed copy, and what the
programs saved in it is lost. Then run `codex plugin add soulagent@soulagent`
again and start a new session. Re-running `codex plugin marketplace add .` does
no harm but updates nothing.

**Uninstall.** First copy out what you want to keep, then run
`codex plugin remove soulagent@soulagent` and
`codex plugin marketplace remove soulagent`.
[PRIVACY.md](PRIVACY.md#running-the-programs) lists what stays on your machine
and how to delete it.

---

## Upgrading from 1.0.0

SoulAgent 1.0.0 bundled its own engine (SoulBot Execute Engine 5.52) in three
copies. 1.1.0 carries none and runs everything through SoulRun:

- SoulRun 1.0.4 or newer is needed, which needs Python 3.11 or newer (1.0.0
  worked with 3.10); the skill asks before it installs SoulRun.
- `start.py`, `start.aisop.json`, the bundled engine and the intent classifier
  are gone, and so is the host-neutral "Form 2" entry; an agent that supports
  Agent Skills reads `soulagent/SKILL.md` instead.
- The programs are now ones that SoulBot's default agent also has. US stock
  analysis is new, and Yijing is updated from 1.20.0 to 1.24.5.
- Removed: the AIAP creators (`soulbot_creator_evolution_aiap`,
  `soulbot_aisp_creator_evolution_aiap`) and the AISP skills
  `random_draw_aisp` and `redline_breach_test_aisp`.
- The AISP creator stays, as an AISP skill, and now comes from the AISP V1.0.0
  release. The one in SoulAgent 1.0.0 has the same version number, 1.1.0, but
  does not pass the AISP V1.0.0 validator. The `aisp_store/` folder where
  SoulAgent 1.0.0 put created skills is gone: the creator now shows the exact
  destination folder and asks you before it writes there.
- In Claude Code the command is still `/soulagent:run`. In Codex the skill is
  now `soulagent:run` (it was `soulagent-run`).
- The skill no longer approves tools in advance (1.0.0 did so for Read, Write,
  Task and Python commands), so Claude Code asks you according to your own
  permission settings.
- Run records are kept by SoulRun in `.soulrun_cache` in your working folder,
  no longer in `.execution_cache` inside the plugin.
- Nothing is carried over from the 1.0.0 plugin copy. Before you update, copy
  out what you want to keep
  ([where the plugin's copy is](GUIDE_EN.md#5-where-your-data-goes)): the
  Yijing history (`yijing_history/` and `yijing_memory/` in
  `soulagent/aiap/soulbot_yijing_divination_aiap/` there) and any skill you
  created in `soulagent/aisp_store/` there.

---

## How It Works

```text
your request
  → soulagent/SKILL.md   checks the SoulRun version, starts it on this folder
  → SoulRun              helps pick the program, then gives one step at a time
  → your agent           does each step with the tools your host allows
  → your chat            the program's questions and, at the end, its answer
```

When more than one program fits your request, SoulRun has the agent ask you
which one to run, with a recommendation; when none fits, the agent replies
without running a program. `soulagent/SKILL.md` follows the AIAP V1.0.0
`SKILL.md` template; [ARCHITECTURE.md](ARCHITECTURE.md#the-entry) lists where it
differs.

---

## SoulAgent, SoulSkill and SoulBot

| | SoulAgent | SoulSkill | SoulBot |
|---|---|---|---|
| What it is | SoulBot's default agent as a plugin | The same programs as a skill the model can start | Agent framework with its own hosting |
| Who starts it | You (`/soulagent:run` in Claude Code; in Codex the model may also start it) | The model, when your request fits, or you | SoulBot, for each message |
| Engine | SoulRun | SoulRun | SoulRun |
| Web UI, schedules, several agents | No | No | Yes |

All three run the programs through the same SoulRun. SoulAgent and SoulSkill run
inside your own Claude Code or Codex session and share the same Yijing, stock
and creator programs; you need only one of them.

---

## The Agent Folder

```text
soulagent/
├── SKILL.md            # the one entry: starts SoulRun on this folder
├── README.md           # for people: what the folder is and how it runs
├── LICENSE
├── NOTICE
├── aisp/
│   ├── README.md
│   ├── aisp_list.py    # writes the index aisp_list.json
│   ├── aisp_list.json
│   └── aisp_creator_evolution_aisp/
└── aiap/
    ├── README.md
    ├── aiap_list.py    # writes the index aiap_list.json
    ├── aiap_list.json
    ├── soulbot_yijing_divination_aiap/
    └── soulbot_stock_analyzer_aiap/
```

Each plugin carries a copy of this folder at `skills/run/`, which is why the
skill is named `run`. The AISP creator keeps its own generated `SKILL.md`; the
AIAP programs from SoulBot have none and run only through the agent folder.

- Claude Code lists one skill, `soulagent:run`. Its `SKILL.md` sets
  `disable-model-invocation: true`, so only you start it.
- Codex also finds the `SKILL.md` of an AISP skill inside. The Codex copy
  therefore adds `agents/openai.yaml` with `allow_implicit_invocation: false`
  beside it, so of SoulAgent's skills Codex offers its model only `run` (checked
  with Codex 0.166.0). It offers `run` in spite of
  `disable-model-invocation: true`, so in Codex the model may also start it.

`soulagent/SKILL.md` is written by
[`scripts/soulagent_skill_md.py`](scripts/soulagent_skill_md.py) from the AIAP
template.

---

## Known Limits

- **Tested so far**: complete runs of the three programs in Claude Code on
  Windows. The AISP creator evolved a small skill in place, and the new version
  then ran on its own; creating a new skill was tested from SoulSkill, which
  carries the same creator, and adapting an existing Agent Skill has not been
  tested. In Codex only the installation and the skill list were checked; no
  program has been run there yet.
- **The installed folder must be writable.** SoulRun takes a lock file,
  `.registry.lock`, in it for every run, and the AIAP programs keep history
  inside their own folders (for example `yijing_history/` and `stock_history/`).
  Run from an installed plugin, that history lands in the plugin's copy and is
  lost when the plugin is updated or reinstalled. With the local development
  junction above it lands in this repository's Claude Code plugin copy;
  `sync_claude_plugin.ps1` and the release check then stop while that history is
  there.
- **Evolved skills stay where they are.** A skill that the creator evolves in
  place stays in its own folder, which gets `.version_history/` and
  `.evolution_snapshot/`; a plugin update does not touch it. Only when you
  evolve a skill inside the agent folder (now the creator itself) does the
  result live in the plugin's copy: copy it out before you update the plugin or
  sync, because both replace the whole copy.
- **Run records.** SoulRun keeps its own run records, with your words and the
  answers, in `.soulrun_cache` in your working folder, outside the agent folder;
  see [PRIVACY.md](PRIVACY.md) for what they hold and how to remove them.
- **Signing key.** The stock program's signed report export reads, and on first
  use creates, a signing key outside the folder,
  `~/.soulbot/stock_signing_ed25519.key`. Signing needs the `cryptography`
  package; without it the report is exported unsigned.
- **Clearing the Yijing history.** The program's "clear my history" refuses to
  run in this layout: it expects SoulBot's folder layout. Its history can be
  removed by hand.
- **Stock data.** The stock program declares MCP data sources (Alpha Vantage,
  SEC EDGAR) that this plugin does not provide. Without them the agent reads
  public web pages with the tools the host allows, such as web search and fetch
  or a shell download, and may mark the run degraded. Figures it could not
  confirm in the text of a source, for example because it saw only a search
  summary, are labeled `unverified`.
- **AIAP format.** The AIAP programs come from SoulBot and follow its AIAP
  format; they do not pass the AIAP V1.0.0 reference validator.
- **No programmatic entry yet.** SoulAgent runs inside a Claude Code or Codex
  session, not from your own code. Claude Code's non-interactive mode
  (`claude -p "/soulagent:run ..."`) did work in our tests, with the tools
  allowed in advance and each question answered by resuming the session.

---

## Trust Boundary

SoulAgent is an agent folder and plugin bundle. It is not a trust root.

- A passing check of a generated README proves only that it matches the skill's
  program file, not that the skill is safe.
- Passing static validation shows only that a skill meets the rules the bundled
  validator implements.
- Runtime enforcement, signatures, registry provenance, and publication trust
  require independent runtime or external evidence.
- A generic agent may inspect a program, but must not self-execute it as a
  fallback for a missing executor. Hard `sys.*` enforcement requires a
  conforming AISOP runtime.
- The folder holds Python code that runs on your machine with your rights:
  SoulRun runs `aisp/aisp_list.py` and `aiap/aiap_list.py` with its own Python
  at every run, and the programs have the agent run their Python tools, which
  can write files on this machine, for example in the agent folder and, for a
  signed stock report, in `~/.soulbot/`.
  Install it only from a source you trust.

---

## Documentation

| To | Read |
|---|---|
| Use each program, answer it, find your data, solve problems | [Guide](GUIDE_EN.md) · [中文](GUIDE_CN.md) |
| Know what is saved, what is sent and how to delete it | [Privacy](PRIVACY.md) |
| Report a security problem | [Security](SECURITY.md) |
| See what changed | [Changelog](CHANGELOG.md) |
| Understand the design | [Architecture](ARCHITECTURE.md) |
| Look inside the agent folder | [Folder](soulagent/README.md) · [AIAP programs](soulagent/aiap/README.md) · [AISP creator](soulagent/aisp/README.md) |
| Look at a plugin or the tools | [Claude Code plugin](claude_code_plugin/README.md) · [Codex plugin](codex_plugin/README.md) · [Reference tools](tools/README.md) |
| Take part | [Contributing](CONTRIBUTING.md) · [Governance](GOVERNANCE.md) · [Code of Conduct](CODE_OF_CONDUCT.md) |

---

## Development and Release Checks

After editing `soulagent/`, refresh the plugin copies on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync_codex_plugin.ps1
powershell -ExecutionPolicy Bypass -File scripts\sync_claude_plugin.ps1
```

Then run the local release gate (the Python on PATH needs PyYAML, listed in
`requirements-dev.txt`):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\release_check.ps1
```

It checks:

- the layout of `soulagent/` and the text of `soulagent/SKILL.md`
- both registry indexes (`aisp_list.json`, `aiap_list.json`)
- AISP validation and the generated `README.md` and `SKILL.md` of the AISP
  creator
- Markdown links
- the documentation site, with a strict build in a temporary folder, when MkDocs
  and Material for MkDocs are installed
- that both plugins hold an exact copy of `soulagent/`, the Codex copy with its
  `agents/openai.yaml` file added
- the Codex marketplace with an isolated `CODEX_HOME`, when `codex` is available
- the Claude marketplace and plugin manifests, when `claude` is available
- with or without either CLI: every manifest parses and names `soulagent`, and
  the version is the same in the manifests, `_meta.json`, the newest CHANGELOG
  entry and its link, the README badges and project lines, and every "Version:
  SoulAgent" footer (other mentions in the prose are not checked)
- no cache, build output or run data, by the names the scripts list, anywhere in
  the repository

GitHub Actions runs the same gate on Windows, without the site build and the
checks that need the `claude` or `codex` command
([`.github/workflows/release-check.yml`](.github/workflows/release-check.yml)).
The reference tools these scripts use are unmodified copies in
[`tools/`](tools/README.md).

The documentation site shows this README and the documents under
[Documentation](#documentation) as its pages; `mkdocs.yml` lists them and
`docs/site_pages.py` puts them in, so a change to a document is also a change to
the site. Preview it or build it with MkDocs and Material for MkDocs, which
`requirements-dev.txt` does not install:

```powershell
python -m pip install "mkdocs>=1.6.1,<2" "mkdocs-material>=9.7,<10"
python -B -m mkdocs serve
python -B -m mkdocs build --strict
```

The strict build stops at a broken link or anchor in the repository; it does not
check web addresses. Do not add `-q`: it hides the warnings from the strict
check too. It writes `site/`, which is not committed;
delete it before you run the release gate, which treats it as build output.

---

## Repository Layout

```text
SoulAgent/
├── .agents/plugins/marketplace.json   # Codex marketplace metadata
├── .claude-plugin/                    # Claude marketplace metadata
├── .github/workflows/                 # the release gate on GitHub Actions
├── soulagent/                         # the agent folder (see above)
├── codex_plugin/                      # Codex plugin, with a copy of soulagent/
├── claude_code_plugin/                # Claude Code plugin, with a copy of soulagent/
├── tools/
│   ├── aisp/                          # AISP V1.0.0 reference tools
│   └── aiap/                          # AIAP V1.0.0 SKILL.md template tools
├── scripts/
│   ├── soulagent_skill_md.py          # writes and checks soulagent/SKILL.md
│   ├── release_check.ps1
│   ├── sync_claude_plugin.ps1
│   └── sync_codex_plugin.ps1
├── docs/site_pages.py                 # makes these documents the site's pages
├── mkdocs.yml                         # documentation site configuration
├── requirements-dev.txt               # PyYAML, for the release gate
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

SoulAgent is part of the AIXP protocol family and is aligned with **Axiom 0:
Human Sovereignty and Wellbeing**.

| Project | Description | Website |
|---------|-------------|---------|
| [HSAW](https://hsaw.dev) | Human Sovereignty and Wellbeing — Axiom 0 white paper (foundation) | hsaw.dev |
| [AIZP](https://aizp.dev) | AI Zenith-Zero Protocol — runtime behavioral alignment | aizp.dev |
| [AIIP](https://aiip.dev) | AI Intent Protocol — governed intent trees, priorities and feedback | aiip.dev |
| [AIKP](https://aikp.dev) | AI Knowledge Protocol — long-term knowledge organization, navigation and governance | aikp.dev |
| [AIJP](https://aijp.dev) | AI Job Protocol — schedulable work trees and job graphs | aijp.dev |
| [AINP](https://ainp.dev) | AI Neogenesis Protocol — governable generation projects: plan + content + evidence | ainp.dev |
| [AILP](https://ailp.dev) | AI List Protocol — agent discovery and capability advertising | ailp.dev |
| [AIVP](https://aivp.dev) | AI Value Protocol — international commerce, crypto asset settlement | aivp.dev |
| [AIRP](https://airp.dev) | AI RMB Protocol — Mainland China commerce, RMB licensed settlement | airp.dev |
| [AIBP](https://aibp.dev) | AI Bot Protocol — social communication and trust | aibp.dev |
| [AIAP](https://aiap.dev) | AI Application Protocol — governance and compliance | aiap.dev |
| [AISP](https://aisp.dev) | AI Skill Protocol — directory packages with a canonical AISOP skill entry and enforceable contract bindings | aisp.dev |
| [AISOP](https://aisop.dev) | AI Standard Operating Protocol — flow program definition | aisop.dev |
| [AIXPStore](https://aixpstore.dev) | Official marketplace for AIAP programs and AISP skills — discover, publish, and distribute AI capabilities | aixpstore.dev |
| [SoulSkill](https://soulskill.dev) | AISP skill reference library & multi-CLI plugin distribution | soulskill.dev |
| [SoulAgent](https://soulagent.dev) | Drop-in AI agent invoked directly by any CLI / SDK / IDE **(this project)** | soulagent.dev |
| [SoulBot](https://soulbot.dev) | AI agent runtime & orchestration framework (scheduling, agent-spawn, inter-agent comms) | soulbot.dev |
| [SoulRun](https://soulrun.dev) | AISOP execution engine as one call — runs AIAP programs and AISP skills for any host | soulrun.dev |
| [SoulACP](https://soulacp.dev) | Adapter library — bridging CLI tools and LLM providers | soulacp.dev |

---

## Disclaimer

This software is **experimental** and provided for **research and educational
purposes only**. It is not a financial, legal, medical, security, or investment
advisory system. The bundled stock program is informational only and must not
be used to place trades or make investment decisions. The bundled I Ching
program is for reflection, cultural learning and entertainment; a reading is
not a prediction or professional advice. SoulAgent does not
provide external provenance, registry trust, signature verification, or runtime
enforcement by itself. Use at your own risk. The authors assume no liability for
damages arising from the use of this software. See [LICENSE](LICENSE) for full
Apache-2.0 terms.

---

## License

[Apache License 2.0](LICENSE) - Copyright 2026 AIXP Labs AIXP.dev | SoulAgent.dev

For the bundled content, including the public-domain hexagram texts of the
Yijing program, see [NOTICE](NOTICE).

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev

<a id="alignment-philosophy"></a>

## ⚓ Alignment & Philosophy

### Axiom 0: [HSAW | Human Sovereignty and Wellbeing](https://hsaw.dev)

- **No HITL, HSAW.**
  *Human Sovereignty and Wellbeing is Axiom 0, requiring no hypocritical human-in-the-loop.*
- **No w.a.s.h, Real h.s.a.w.**
- **人非蝼蚁，人为道。**
- **We are not beggars. We the People.**
