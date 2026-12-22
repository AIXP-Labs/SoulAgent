# Contributing to SoulAgent

[中文](CONTRIBUTING_CN.md) | English

Thank you for your interest in contributing to SoulAgent!

> ⚠️ **Contribution Status (Current Stage)**
>
> We welcome **discussion through GitHub Issues** at this stage of development.
>
> **External Pull Requests are not currently accepted.** If you have a proposal — bug report, feature idea, new AIAP package, or improvement — please open an issue describing it. If we agree it adds value, maintainers will implement it and credit you.
>
> This policy may be revisited in the future.
>
> **Stage Status (v1.1.0)**
>
> SoulAgent is at an early development stage. The processes below describe the *target* development model. Initial decisions are made by AIXP Labs core maintainers; the community discussion period scales as the contributor base grows.

## What SoulAgent Is

SoulAgent is one SoulRun agent folder, `soulagent/`, holding programs of SoulBot's default agent, packaged as a Claude Code plugin and a Codex plugin. It carries no engine: the programs run through SoulRun, installed from PyPI, inside the user's own host session. It is part of the `soulbot.dev` Executor Layer — see [GOVERNANCE.md](GOVERNANCE.md). Contributions therefore touch one of four areas:

1. **Packaging / skill layer** — `claude_code_plugin/`, `codex_plugin/`, `.agents/plugins/`, `.claude-plugin/`, `SKILL.md`, `plugin.json`, install/distribution
2. **Agent folder** — `soulagent/` (the entry `SKILL.md`, `aisp/`, `aiap/`); the plugins carry copies as `skills/run/`. The AIAP programs come from SoulBot and the AISP skills from the AISP release, so changes to the programs themselves go to those projects; engine changes go to SoulRun
3. **Release tooling** — `scripts/soulagent_skill_md.py`, `scripts/sync_claude_plugin.ps1`, `scripts/sync_codex_plugin.ps1`, `scripts/release_check.ps1`, gitignore/release hygiene
4. **Docs** — README, guides, architecture, privacy, security, this file, etc.

## How to Contribute

### Reporting Issues

- Use [GitHub Issues](https://github.com/AIXP-Labs/SoulAgent/issues) to report bugs, suggest features, or propose new packages
- Include the Claude Code or Codex CLI version, the SoulRun version (`soulrun --version`), Python version, OS, and exact invocation
- Provide minimal reproduction steps
- For AISOP / AIAP-related issues, link to the relevant `.aisop.json` file
- **Never paste private content** — scrub real paths, usernames, secrets, and `.soulrun_cache/` contents and program history from logs (see [.gitignore](.gitignore) and [PRIVACY.md](PRIVACY.md))

### Discussion-Driven Development

1. Propose discussion via issue
2. Maintainers evaluate value, feasibility, and Axiom 0 alignment
3. After consensus, maintainers implement the change
4. Contributors are credited in commit / release notes

## Guidelines

### Quality Standards

- Edit `soulagent/`, never the plugin copies; refresh them with `scripts\sync_claude_plugin.ps1` and `scripts\sync_codex_plugin.ps1`
- `soulagent/SKILL.md` is generated: change `scripts/soulagent_skill_md.py` and run it with `--write`
- Invoke `python` with `-X utf8` for tools that print non-ASCII text, as the release check does for `aiap_list.py`
- Before release, run `python -m pip install -r requirements-dev.txt`, then `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\release_check.ps1`; GitHub Actions runs the same gate on push, pull request, and manual dispatch, without the checks that need the `claude` or `codex` command and without the documentation site, because `requirements-dev.txt` does not install MkDocs.
- With `claude` or `codex` on PATH the release check also validates the Claude manifests and runs an isolated Codex marketplace smoke test; `-SkipClaude` and `-SkipCodex` turn these off.

### AISOP / AIAP Contributions

Changes to AISOP blueprints (`.aisop.json`) or AIAP packages (`*_aiap/`) should:

- Be made in their source project first (SoulBot for the AIAP programs, AISP for the AISP skills), then copied here unmodified
- Follow the [AIAP](https://github.com/AIXP-Labs/AIAP) or [AISP](https://github.com/AIXP-Labs/AISP) specification
- Keep governance metadata (`AIAP.md`, `quality_baseline.json`, `governance_hash`) consistent
- Never bake absolute paths (e.g. a real `$HOME`) into templates — keep them relative / placeholder
- Keep the plugin copies synchronized. `scripts/release_check.ps1` rejects Claude/Codex copy drift and run data.

### Bilingual Note

Issues and discussion may be in English or Chinese.

## Code of Conduct

By participating, you agree to abide by the [Code of Conduct](CODE_OF_CONDUCT.md).

## License of Contributions

By submitting (via issue or any future PR), your contribution is licensed under [Apache License 2.0](LICENSE).

Copyright 2026 AIXP Labs AIXP.dev | SoulAgent.dev

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev
