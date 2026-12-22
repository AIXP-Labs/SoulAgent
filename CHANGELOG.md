# Changelog

All notable changes to SoulAgent are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-21

SoulAgent no longer carries an engine. It is one SoulRun agent folder,
`soulagent/`, with programs of SoulBot's default agent, packaged as a Claude
Code plugin and a Codex plugin; every program runs through SoulRun
(`soulrun>=1.0.4`).

It breaks the invocation in Codex (the skill is now `soulagent:run`) and the
package layout; see Changed and Removed. Updating installs a fresh plugin copy:
any history or created skills kept in the 1.0.0 copy are lost. Copy them out
first; see "Upgrading from 1.0.0" in the README.

### Added

- **Agent folder `soulagent/`** — one entry `SKILL.md`, a short `README.md`,
  `aisp/` and `aiap/` with their index scripts and indexes; both plugins carry
  it as `skills/run/`.
- **Entry `soulagent/SKILL.md`** — written by `scripts/soulagent_skill_md.py`
  from the AIAP V1.0.0 `SKILL.md` template; it checks the installed SoulRun,
  asks before installing it, and starts `soulrun --agent-dir` on the folder.
  It keeps `disable-model-invocation: true`, so in Claude Code only the user
  starts it (`/soulagent:run`).
- **US stock analysis** — SoulBot's stock analyzer (2.4.0), unmodified.
- **`tools/`** — unmodified AISP V1.0.0 reference tools and the AIAP V1.0.0
  `SKILL.md` template tool.
- **Codex policy file** — the Codex copy adds `agents/openai.yaml`
  (`allow_implicit_invocation: false`) beside the nested AISP `SKILL.md`.
- **`scripts/sync_claude_plugin.ps1`** (with `-Check`), which copies the agent
  folder into the Claude Code plugin.
- **Docs** — `GUIDE_EN.md` and `GUIDE_CN.md` rewritten per program; a
  documentation site (`mkdocs.yml`, `docs/site_pages.py`) whose pages are the
  repository's own documents.

### Changed

- The Codex skill is now `soulagent:run` (was `soulagent-run`).
- The Claude Code skill no longer approves tools in advance (1.0.0 set
  `allowed-tools` for Read, Write, Task and Python commands); Claude Code asks
  according to the user's own permission settings.
- Run records are kept by SoulRun in `.soulrun_cache` in the working folder
  (was `.execution_cache` inside the plugin).
- Yijing program 1.20.0 → 1.24.5 (SoulBot, unmodified, with SoulBot's AIAP
  index script).
- AISP creator: replaced by the one in the AISP V1.0.0 release. Both are
  numbered 1.1.0, but the one in SoulAgent 1.0.0 does not pass the AISP V1.0.0
  validator.
- Python 3.11 or newer is needed (for SoulRun; 1.0.0 worked with 3.10).
- `scripts/sync_codex_plugin.ps1` and `scripts/release_check.ps1` rewritten for
  the agent folder. Without any CLI, the release check covers the folder layout,
  the entry text, both indexes, AISP validation, Markdown links, the plugin
  copies, the manifests, leftover run data, and the release version in the
  manifests, the CHANGELOG, the README badges and project lines, and the
  footers. When the `claude` or `codex` CLI is present, it also runs
  `claude plugin validate` or a Codex marketplace smoke test.
- Documentation, manifests and metadata rewritten for the new layout.

### Removed

- The bundled SoulBot Execute Engine 5.52 (three copies), `start.py`,
  `start.aisop.json`, the intent classifier and the host-neutral "Form 2" entry.
- The AIAP creators `soulbot_creator_evolution_aiap` and
  `soulbot_aisp_creator_evolution_aiap`, and the AISP skills
  `random_draw_aisp` and `redline_breach_test_aisp`.
- `aisp_store/`, the folder where 1.0.0 put created AISP skills; the AISP
  creator now shows the destination folder and asks before it writes.
- The Codex interface file beside the entry (`agents/openai.yaml` with the
  display name "SoulAgent Run" and the `$soulagent-run` default prompt); the
  Codex plugin manifest's `interface` now gives the display name and prompts.
- `scripts/sync_plugin_engines.ps1` and the release checks that belonged to the
  engine or to `start.py`, the host-neutral entry and Git metadata.
- The general checks of the 1.0.0 release gate that the new gate does not
  repeat: repository policy files, parsing of every JSON and YAML file, Python
  and PowerShell syntax, LF line endings, the privacy and secret scan, README
  heading alignment, documentation hygiene, the Claude packaging and archive
  smoke test, and the `-RequireHostCli` switch.

## [1.0.0] - 2026-05-30

Initial release. Packages the **SoulBot Execute Engine** as Claude Code and Codex skill plugins, with a host-neutral direct engine entry.

### Added

- **Claude `/soulagent:run` skill** (`claude_code_plugin/skills/run/SKILL.md`) — the current interactive Claude Code session acts as terminal orchestrator (Path A: official CLI + subscription, **no soulacp/ACP**).
- **Codex `$soulagent-run` skill** (`codex_plugin/skills/run/SKILL.md`) — local Codex plugin adapter with repo-local marketplace metadata under `.agents/plugins/marketplace.json`.
- **Host-neutral Form 2 entry** — agents can directly execute a bundled `start.aisop.json` when no native plugin is installed.
- **Bootstrap chain** — `start.aisop.json` (AIAP orchestrator-bootstrap) + `start.py` (cache + AIAP registry loader, self-locating via `__file__`).
- **Bundled engine** — SoulBot Execute Engine Router (`soulagent/soulagent/`, mirrored into Claude and Codex adapters) with node/normal engines and `python_tools/`.
- **Bundled AIAP packages** — `soulbot_creator_evolution` (node), `soulbot_yijing_divination` (normal); plus `soulbot_intent_classifier` for match disambiguation.
- **Self-contained, relative addressing** — Claude resolves via `${CLAUDE_SKILL_DIR}`, Codex resolves via its skill root, and `start.py` self-locates through `__file__`; zero absolute paths in the skill contract.
- **Plugin packaging (Route A)** — `.claude-plugin/plugin.json` + skill at `claude_code_plugin/skills/run/` → loads as `soulagent@skills-dir`; invocation `/soulagent:run`.
- **Codex packaging** — `.codex-plugin/plugin.json` + `codex_plugin/skills/run/` + `.agents/plugins/marketplace.json`; invocation `Use $soulagent-run ...`.
- **Release validation** — `scripts/sync_plugin_engines.ps1`, `scripts/sync_codex_plugin.ps1`, `scripts/release_check.ps1`, and `requirements-dev.txt` validate bundle sync, serialized release-check execution, the Codex sync wrapper, optional `-RequireHostCli` host CLI enforcement, sync-script exclusion coverage, Claude/Codex plugin manifests, Codex marketplace registration, skill shape and Codex SKILL frontmatter, anonymized Git metadata, repository policy files, GitHub Actions release-gate wiring with explicit Python setup and declared PyYAML dependency, manual dispatch, and read-only diff check, documented package exclusion examples, Claude staged-package and zip/archive smoke, JSON/YAML parseability, Python and PowerShell syntax, all Markdown local links, README heading alignment, distribution `LICENSE` / `NOTICE` copies, Claude/Codex adapter text boundaries, Codex interface capabilities, version consistency, privacy/secret hygiene, LF line endings, UTF-8 and relative-path bootstrap round-trips, empty-input `start.py` rejection, split-argv fallback, and runtime/private artifact hygiene.
- **Distribution metadata** — Claude `_meta.json` registry manifest, Codex `.codex-plugin/plugin.json` + `.agents/plugins/marketplace.json`, and shared `LICENSE` / `NOTICE` copies.
- **`.gitignore`** — excludes runtime/private artifacts (`.execution_cache/`, `conversation_context.json`, `yijing_history/`, `.evolution_snapshot/`, `.nihil_backup/`, backups, keys) from version control.
- **Documentation** — `README.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, this `CHANGELOG.md`.

### Engine disciplines enforced

- **DISPATCH** — agent-mode nodes dispatched through the active host's real sub-agent mechanism; no injected auto-approve/skip-confirmation directives; stop if the host cannot dispatch required sub-agents.
- **PYTHON_TOOLS** — JSON passed via STDIN/file-input flags/args-list (never inline in PowerShell); `python -X utf8` minimum and `python -B -X utf8` for release/smoke checks to avoid Windows non-BMP/emoji surrogate and pycache issues.
- **SOVEREIGNTY** — `user_gate_audit.py --enforce` after terminal-status nodes; halt at `WAITING_USER`, never self-approve.
- **SCOPE** — writes confined to the run's `cache_dir`; engine production files untouched without explicit evolution authorization.

[1.1.0]: https://github.com/AIXP-Labs/SoulAgent/releases/tag/v1.1.0
[1.0.0]: https://github.com/AIXP-Labs/SoulAgent/tree/5e613a1880e6d526783229b85d0f5cd09b8ecb0e

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev
