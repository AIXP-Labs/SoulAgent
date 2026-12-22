# Reference Tools

These are unmodified copies of protocol reference tools. SoulAgent's own scripts
use them to check the agent folder; nothing here is part of `soulagent/`, the
plugins or a run.

| Folder | Source | Used for |
|---|---|---|
| `aisp/` | AISP V1.0.0, tag `v1.0.0` of <https://github.com/AIXP-Labs/AISP>, the Python files of folder `tools/` | AISP validation, generated README and `SKILL.md` checks, Markdown link check |
| `aiap/` | AIAP V1.0.0, tag `v1.0.0` of <https://github.com/AIXP-Labs/AIAP>, files `tools/aiap_skill_md.py`, `aiap_hash.py`, `aiap_aisop.py`, `_aisop_reference.py` | The SKILL.md template that `scripts/soulagent_skill_md.py` adapts for `soulagent/SKILL.md` |

Refresh them only from a released tag of the protocol, and never edit them here.
After a refresh, run `scripts/soulagent_skill_md.py --check` and
`scripts/release_check.ps1`. When the template's JSON program changed, the first
fails and prints the difference; read it before `--write` takes it over. It
stops outright when one of its reworded sentences is gone from the template.
The launch values and the params keys are set by the script, so a change to
them in the template does not show; after a refresh, compare `PARAMS` in
`scripts/soulagent_skill_md.py` with `EXECUTOR_DEFAULTS` in
`tools/aiap/aiap_skill_md.py`.

`tools/aiap/aiap_hash.py` imports PyYAML, so the Python that runs
`scripts/soulagent_skill_md.py` and the release check needs it. The tools in
`tools/aisp/` use only the standard library.

The AIAP programs in `soulagent/aiap/` come from SoulBot and are not checked
with the AIAP V1.0.0 validator; see `soulagent/aiap/README.md`.
