# AISP Skills

This folder holds the AISP skills of the SoulAgent agent folder: for now one,
the AISP creator, copied from the AISP V1.0.0 release (tag `v1.0.0`). SoulRun
reads the folder when it is started with `--agent-dir` on the folder above, as
`soulagent/SKILL.md` does. Each skill is a folder `<id>/` containing
`aisp.aisop.json` (an AISOP V1.0.0 program), the generated `SKILL.md` that AISP
requires (rule M7) and its own resources (e.g. `schemas/`, `scripts/`). The
folder name equals the skill `id` and **ends with `_aisp`**.

## Discover skills

- **Read the index** (default, safe, no execution): open `aisp_list.json`
  (id, name, summary, path, category, tags, mode, when_to_use,
  when_not_to_use, risk_level).
- **Refresh the index**: run `python -B aisp_list.py --json` (re-scans folders,
  rewrites `aisp_list.json`); `python -B aisp_list.py --check` checks it without
  writing. SoulRun runs the check before it chooses a skill and rewrites a stale
  index, so keep it current.
- **Glob fallback**: read each `*_aisp/aisp.aisop.json` and look at its
  `user.content.aisp_contract`.

> **Truth model.** The skill folders are the single source of truth; `aisp_list.py`
> is the generator; `aisp_list.json` is the cache. If the JSON looks stale, re-run
> the script. Every skill here is self-contained; there is no `_shared/` folder.

## Run a skill

Run a skill only through SoulRun, as `soulagent/SKILL.md` or the skill's own
same-folder `SKILL.md` says. The executor runs `aisp.aisop.json`; the contract is
`user.content.aisp_contract`. Required nodes are never skipped, and
`sys.io.confirm` is never bypassed (Axiom 0). Without the executor the request
is not run.

## Add a skill

Create `<new_id>/aisp.aisop.json`; the folder name equals `id`, which ends with
`_aisp`. Declare resources in `aisp_contract.resources` and bind each red line
to a real mechanism via `non_negotiable.enforced_by`. Then, from the SoulAgent
repository root, generate the required `SKILL.md` and the README and refresh
the index; the release check requires both generated files:

```bash
python -B tools/aisp/aisp_skill_md.py soulagent/aisp/<new_id> --write --executor-version-requirement ">=1.0.4"
python -B tools/aisp/aisp_readme.py soulagent/aisp/<new_id> --write
python -B soulagent/aisp/aisp_list.py --json
```

If the skill serves a new kind of request, add it to `DESCRIPTION` in
`scripts/soulagent_skill_md.py` and run that script with `--write`, so the
skill's description names it. Then run the two sync scripts and the
release check. Keep the AISP program as the only executable source of truth.

## What's here

| Skill | Risk | Demonstrates |
|-------|:----:|-------------|
| `aisp_creator_evolution_aisp/` | high | Creator/evolution meta-skill; works on a private draft, validates each revision and asks separately before replacing an original; embedded specification snapshots, reference tools, schemas, templates and eval evidence; generated same-folder `SKILL.md` |

## Runtime evidence

Static validation keeps `enforced_by: tools` conditional. For release-style
checks, the sample traces in
`aisp_creator_evolution_aisp/evals/runtime-traces/` describe contract
visibility, tool enforcement and sub-agent dispatch (AISP rule R7). They test the
validation rules; they do not certify that such events took place. From the
SoulAgent repository root:

```bash
python -B tools/aisp/aisp_validate.py --strict-tools --runtime-trace soulagent/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json soulagent/aisp/aisp_creator_evolution_aisp
python -B tools/aisp/aisp_check_runtime_trace.py soulagent/aisp/aisp_creator_evolution_aisp soulagent/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json
```

For the repository-level publication checklist, warning policy, and trust
boundaries, see the upstream AISP Protocol
[`release-evidence-matrix.md`](https://github.com/AIXP-Labs/AISP/blob/v1.0.0/docs/reference/release-evidence-matrix.md).

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: AISP V1.0.0. www.aisp.dev
