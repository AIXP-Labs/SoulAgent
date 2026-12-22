# SoulAgent Codex Plugin

This is the repo-local Codex plugin for SoulAgent. The repository marketplace
points to this plugin at `codex_plugin/`. Its skill, `skills/run/` (named
`soulagent:run` in Codex), is a copy of the repository's agent folder
`soulagent/`: the entry `SKILL.md`, its `README.md`, the AISP creator in
`aisp/` and SoulBot's AIAP programs in `aiap/`. Codex also finds the
`SKILL.md` of an AISP skill, so the copy adds `agents/openai.yaml` with
`allow_implicit_invocation: false` beside it; Codex's model then
chooses only `run` by itself. Installation and this behavior were checked with
Codex 0.166.0 (details in the repository's `ARCHITECTURE.md`); no program has been
run in Codex yet.

`skills/run/SKILL.md` starts SoulRun on the folder; SoulRun picks the program
that fits the request and asks when it is unclear. The plugin does not run any
program itself; without SoulRun the request is not run. The AIAP programs keep
history inside their own folders while they run, which for an installed plugin
is the plugin's copy. SoulRun also writes a lock file in that copy at every run,
so Codex has to be allowed to write there.

Up to 1.0.0 the skill was `soulagent-run` and carried its own engine; since
1.1.0 it is `soulagent:run` and runs through SoulRun.

## Install

From the root of your local copy of the SoulAgent repository, register the
local marketplace, then install the plugin from it (or pick it in `/plugins`
inside Codex). This needs Codex 0.131.0 or newer (`codex --version`):

```powershell
codex plugin marketplace add .
codex plugin add soulagent@soulagent
```

Start a new Codex session after installing, then ask, for example, "Use
SoulAgent for an I Ching reading: should I change jobs next month?".

To update, run `git pull` in that copy. After that, or after your own changes to
it, first copy out any history and exported reports you want to keep:
reinstalling replaces the installed copy, and what the programs saved in it is
lost. Then run `codex plugin add soulagent@soulagent` again and
start a new session.

## Maintenance

Codex has no `codex plugin validate`. For release validation, use the
repository `release_check.ps1`: it checks that `skills/run/` matches
`soulagent/` plus the policy files, and when `codex` is on PATH it runs an
isolated marketplace-add smoke test with a temporary `CODEX_HOME`.

`codex plugin marketplace upgrade soulagent` is for Git marketplace sources,
not a local path marketplace registered from this checkout.

Refresh the copy from the repository root with:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync_codex_plugin.ps1
```

Add `-Check` to the same command before release. Do not edit the copy here.
