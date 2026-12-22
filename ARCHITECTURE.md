# SoulAgent Architecture

## Design Goal

SoulAgent ships one SoulRun agent folder, `soulagent/`, holding programs of
SoulBot's default agent, to two consumption paths:

1. A self-contained Claude Code plugin whose skill, `skills/run/`, is a copy
   of the agent folder; the user starts it as `/soulagent:run`.
2. A self-contained Codex plugin with the same skill, plus a policy file beside
   the nested AISP skill (see [Plugins](#plugins)).

SoulAgent carries no engine. Up to 1.0.0 it bundled the SoulBot Execute Engine
5.52 in three copies (the root and both plugins) with its own bootstrap
(`start.py`, `start.aisop.json`); since 1.1.0 SoulRun, installed from PyPI, is
the engine, as it is for SoulBot and SoulSkill.

The practical design target is:

1. Keep one entry: `soulagent/SKILL.md` starts SoulRun on the whole folder.
2. Keep the programs native: AISP skills as `aisp/<id>/aisp.aisop.json` (the
   id ends with `_aisp`),
   AIAP programs as `aiap/<id>/main.aisop.json`.
3. Treat `SKILL.md` as a host discovery bridge, never as the executable source
   of truth.
4. Keep validation honest: static validation and generated docs are not runtime
   or external trust proof.
5. Keep plugin exports exact: each plugin's `skills/run/` matches
   `soulagent/` file for file, with no run data; the Codex copy adds only its
   `agents/openai.yaml` policy files.

## Layers

| Layer | Path | Role |
|---|---|---|
| Entry | `soulagent/SKILL.md` | AIAP V1.0.0 `SKILL.md` template that starts `soulrun --agent-dir` on the folder |
| Folder README | `soulagent/README.md` | Short, hand-written text for people who get the folder on its own; leaves the list of programs to `aisp/README.md` and `aiap/README.md` |
| AISP skill | `soulagent/aisp/` | The AISP V1.0.0 release's creator skill, with its own generated `SKILL.md` |
| AIAP programs | `soulagent/aiap/` | SoulBot's Yijing and stock programs |
| Reference tools | `tools/aisp/`, `tools/aiap/` | Unmodified protocol tools used by the checks; not shipped in the plugins |
| Scripts | `scripts/` | Entry generator, plugin sync, release gate |
| Codex plugin | `codex_plugin/` | Repo-local Codex plugin with the same skill, plus Codex policy files |
| Codex marketplace metadata | `.agents/plugins/marketplace.json` | Repo-local Codex marketplace index pointing to `./codex_plugin` |
| Claude Code plugin | `claude_code_plugin/` | Self-contained Claude Code plugin with one skill, `run` |
| Claude marketplace metadata | `.claude-plugin/marketplace.json` | Root marketplace index pointing to `./claude_code_plugin` |

## The Agent Folder

```text
soulagent/
├── SKILL.md
├── README.md
├── LICENSE
├── NOTICE
├── aisp/
│   ├── README.md
│   ├── aisp_list.py
│   ├── aisp_list.json
│   └── aisp_creator_evolution_aisp/
└── aiap/
    ├── README.md
    ├── aiap_list.py
    ├── aiap_list.json
    ├── soulbot_yijing_divination_aiap/
    └── soulbot_stock_analyzer_aiap/
```

SoulRun started with `--agent-dir` on this folder reads `aiap/` and `aisp/`.
Before it chooses a program it runs each folder's index script with `--check`,
using the Python that runs SoulRun, and rewrites a stale index where the
folder is installed, so keep the indexes current in the repository.
With no program named, every program in both folders is a candidate. SoulRun's
routing step tells the agent to run the one program that fits the request, to
ask the user with a recommendation when more than one fits (an AIAP program and
an AISP skill of the same domain count as a tie), and to reply directly when
none fits. SoulRun's routing does not use exclusions: from `aisp_list.json` it
takes `when_to_use` but not `when_not_to_use`, and `aiap_list.json` has none.
An AISP skill's exclusions (`when_not_to_use`) are part of its contract, which
the agent reads once the skill has started. An AIAP program keeps its exclusions in the header
of its `AIAP.md`; SoulRun reads that header but neither applies the exclusions
nor shows them to the agent unless it asks for that part. Beyond the entry's
own description only the checks in the program's own flow apply.

## The Entry

`soulagent/SKILL.md` is written by `scripts/soulagent_skill_md.py` from the
AIAP V1.0.0 template in `tools/aiap/aiap_skill_md.py`. The JSON program is the
template's, byte for byte, except:

- `params.executor_command` is
  `soulrun --agent-dir "<the folder of this SKILL.md>" ...` instead of
  `soulrun --aiap "<the folder of this SKILL.md>" ...`;
- the version requirement is `>=1.0.4`, declared explicitly;
- three sentences that named one program's files (the summary, the second
  non-negotiable rule and the first constraint of `unavailable`) name the
  `aiap/` and `aisp/` folders instead; the summary also says the executor
  asks the user when it is unclear which one fits.

The header names the skill `run` (the folder's name in both plugins), gives
its own description and license, adds two Claude Code keys,
`disable-model-invocation: true` (only the user starts the skill, as in
1.0.0) and `argument-hint`, and marks the text as adapted from the template
rather than generated from an AIAP program; the title, comment markers and
closing line are SoulAgent's own.
The `protocol` and `bridge_mode` header values are kept from the template: the
bootstrap is the AIAP V1.0.0 one and the file is an Agent Skills bridge; they do
not claim that the programs in the folder conform to AIAP V1.0.0.

The script stops when one of the reworded sentences no longer occurs exactly
once in the template. Any other change in the template shows only as a
difference: `--check` fails and prints it, and it is to be read before `--write`
takes it over. The template's own launch values are never taken over, because
the script sets the params. The AIAP reference check requires exactly one
`--aiap` and does not accept this launch; `soulagent_skill_md.py --check`
compares the whole text instead. The script needs PyYAML, which the AIAP
template tools import.

## Plugins

Both plugins hold the agent folder as `skills/run/`, so the skill is named
`run`:

```text
<plugin>/
└── skills/
    └── run/
        ├── SKILL.md
        ├── README.md
        ├── LICENSE
        ├── NOTICE
        ├── aisp/
        └── aiap/
```

The AISP skill inside keeps its own `SKILL.md`. SoulRun looks for programs
only in folders under `aisp/` and `aiap/` that hold an entry file, so
`README.md` is never a candidate. Hosts list skills from `SKILL.md` only, and
they look to different depths:

- Claude Code lists the skill folders directly under `skills/`: one skill,
  `soulagent:run`. Because of `disable-model-invocation: true` its model does
  not start it; the user does, with `/soulagent:run`.
- Codex 0.166.0 also lists `SKILL.md` files deeper below `skills/` as skills
  (its source looks up to six levels deep and skips hidden folders), so it finds
  the AISP creator too. `scripts/sync_codex_plugin.ps1` therefore adds
  `agents/openai.yaml`, whose `policy` sets `allow_implicit_invocation: false`,
  beside every `SKILL.md` below `skills/run/` in the Codex copy (not beside the
  entry). Codex then leaves such a skill out of the list its model chooses from,
  so the model picks only `run` by itself. This was checked with Codex 0.166.0
  while the folder held two AISP skills: with the plugin installed,
  `codex debug prompt-input` listed `soulagent:run` and neither of the two. It
  listed `run` although its `SKILL.md` sets `disable-model-invocation: true`, a
  Claude Code key, so in Codex the model may still start `run` by itself when a
  request fits, as it could in 1.0.0. No program has been run in Codex yet.
  `soulagent/` itself never holds the policy files.

## Run Data

The agent folder is written to while it runs, so it has to be writable where it
is installed:

- SoulRun takes the lock file `.registry.lock` in the agent folder for every
  run, and rewrites `aisp_list.json` or `aiap_list.json` when an index is stale.
- The Yijing program writes `yijing_history/` (with `._save_record/`
  inside), `yijing_memory/` and `_tmp_record_*` files in its own folder.
- The stock program writes `stock_history/`, `claim_ledger/`,
  `calibration_history/`, `calibration_evidence/`, `feature_history/`,
  `stock_alerts/`, `stock_reports/`, `watchlist.json` and `_tmp_*` files in its
  own folder. Its signed report export also reads, and on first use creates,
  `~/.soulbot/stock_signing_ed25519.key` outside the agent folder.
- An evolution by the AISP creator writes `.version_history/` and
  `.evolution_snapshot/` in the evolved skill's folder.

SoulRun keeps its own runs in the cache folder the host passes with
`--soulrun-cache-dir`. None of this belongs in the repository or a plugin. The
sync scripts stop, without copying or deleting anything, when run data, a link,
or anything other than `skills/run/` is found on either side; the release
gate fails on the same names.

The Yijing program's history clearing (`tool_dirs/clear_history.py`) checks for
SoulBot's layout, a run cache inside the agent folder; with the entry's cache in
the user's working folder it refuses, and the history has to be removed by
hand.

## Synchronization

`soulagent/` is the source; the plugin copies are derived:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync_codex_plugin.ps1
powershell -ExecutionPolicy Bypass -File scripts\sync_claude_plugin.ps1
```

Before release, use drift checks:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync_codex_plugin.ps1 -Check
powershell -ExecutionPolicy Bypass -File scripts\sync_claude_plugin.ps1 -Check
```

The checks compare `soulagent/` with each plugin's `skills/run/` by
relative path and SHA-256, and report anything else under `skills/`. In the
Codex copy they also expect the policy files described under
[Plugins](#plugins), byte for byte; a sync writes them, and refuses when
`soulagent/` holds one. They
also require the `LICENSE` and `NOTICE` at each plugin's root and in
`soulagent/` to equal the repository root's. When `soulagent/` and the root
disagree, a sync refuses rather than choose one; at each plugin's root, a sync
replaces the two files with the root's.

## Release Gate

Use `scripts/release_check.ps1` for the local gate. It covers:

- the layout of `soulagent/` and the text of `soulagent/SKILL.md`
- both registry indexes
- AISP validation and generated `README.md` and `SKILL.md` checks of the AISP skill
- Markdown links
- the documentation site, with a strict build in a temporary folder, when MkDocs
  and Material for MkDocs are installed
- plugin drift, including the Codex policy files
- Codex marketplace-add smoke with isolated `CODEX_HOME`, when `codex` is available
- Claude marketplace and plugin validation when `claude` is available
- with or without either CLI: every manifest parses and names `soulagent`, and the
  version agrees across the manifests, `_meta.json`, the newest CHANGELOG entry
  and its link, the README badges and project lines, and every
  "Version: SoulAgent" footer
- that no cache, build output or run data, by the names the scripts list, is
  left anywhere in the repository

## Source References

- AISP skill and tools: <https://github.com/AIXP-Labs/AISP>, tag `v1.0.0`
  (`examples/aisp/`, `tools/`): AISP creator 1.1.0. SoulBot's default agent
  carries its own copy of this skill (1.1.1); it does not pass the AISP V1.0.0
  validator, so SoulAgent takes the released one.
- AIAP template tools: <https://github.com/AIXP-Labs/AIAP>, tag `v1.0.0`
  (`tools/`)
- AIAP programs: SoulBot, `examples/simple/aiap_store/` (Yijing 1.24.5,
  stock 2.4.0)

The tool copies serve local generation and checks only. None of these copies
proves by itself that it is authentic or up to date.
