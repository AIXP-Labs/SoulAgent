# SoulAgent Claude Code Plugin

This folder is a self-contained Claude Code plugin for SoulAgent. Its one skill,
`skills/run/`, is a copy of the repository's agent folder `soulagent/`:

```text
claude_code_plugin/
├── .claude-plugin/plugin.json
├── _meta.json
├── LICENSE
├── NOTICE
└── skills/
    └── run/
        ├── SKILL.md
        ├── README.md
        ├── LICENSE
        ├── NOTICE
        ├── aisp/
        └── aiap/
```

## Install

```text
/plugin marketplace add AIXP-Labs/SoulAgent
/plugin install soulagent@soulagent
```

For local development on Windows:

```powershell
New-Item -ItemType Junction `
  -Path   "$env:USERPROFILE\.claude\skills\soulagent" `
  -Target "<path-to>\SoulAgent\claude_code_plugin"
```

Restart Claude Code, then start the skill yourself, for example:

```text
/soulagent:run an I Ching reading: should I change jobs next month?
/soulagent:run analyze MSFT
/soulagent:run create an AISP skill
```

`skills/run/SKILL.md` sets `disable-model-invocation: true`, so Claude does
not start it on its own. It starts SoulRun on the folder; SoulRun picks the
program in `aisp/` or `aiap/` that fits the request and asks when it is
unclear. It checks the SoulRun version first and asks before installing or
upgrading it.

From the repository root, run
`powershell -ExecutionPolicy Bypass -File scripts\sync_claude_plugin.ps1` to
refresh the copy, add `-Check` to verify it, or run `scripts\release_check.ps1`
the same way for the full local gate. Do not edit the copy here. At each
release, set `latest` in `_meta.json` and add the previous version to `history`.

## Boundary

SoulAgent carries no engine. The plugin lets Claude Code find the agent folder;
the programs run only through SoulRun. Without SoulRun the request is not run.
The AIAP programs keep history inside their own folders while they run, which
for an installed plugin is the plugin's copy; it is lost when the plugin is
updated or reinstalled. With the development junction above, the history lands
in this folder's `skills/run/`, and `sync_claude_plugin.ps1` and the release
check stop until it is moved away.

Local validation and generated README checks are not external trust proof.
