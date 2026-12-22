"""Write or check soulagent/SKILL.md.

soulagent/ is a SoulRun agent folder: AIAP programs in aiap/, AISP skills in aisp/. Its SKILL.md is the AIAP V1.0.0
SKILL.md template (tools/aiap/aiap_skill_md.py) with three changes to the JSON program: the params are set here (the
launch points at the whole folder with --agent-dir, and soulrun>=1.0.4 is declared explicitly), and the three
sentences that name one program's files are reworded for the two folders (the summary also gains: the executor asks
the user when it is unclear which one fits). The header, title, comment markers and
closing line are SoulAgent's own, and the header adds two Claude Code keys: disable-model-invocation, so the
skill runs only when the user invokes it (/soulagent:run), and argument-hint. Every other byte of the JSON
program comes from the template.

The script stops when a reworded sentence no longer occurs exactly once in the template. Any other change in the
template only shows as a difference: --check fails and prints it, and it is to be read before --write takes it over.
Changes to the template's own launch values are never taken over, because the params are set here.

Usage (from anywhere; needs PyYAML, which tools/aiap/aiap_hash.py imports):
  python -B scripts/soulagent_skill_md.py --check     exit 0 when soulagent/SKILL.md is current, else print the diff
  python -B scripts/soulagent_skill_md.py --write     rewrite soulagent/SKILL.md
  python -B scripts/soulagent_skill_md.py --print     print the text
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "soulagent" / "SKILL.md"
sys.path.insert(0, str(ROOT / "tools" / "aiap"))
import aiap_skill_md as aiap  # noqa: E402  (AIAP V1.0.0 reference generator)

# The plugins carry this folder as skills/run/, so the skill is invoked as /soulagent:run (Claude Code).
NAME = "run"
DESCRIPTION = (
    "Runs programs of SoulBot's default agent through SoulRun when the user invokes it: I Ching (Yijing) "
    "readings, US stock analysis and AISP skill creation. Use when the user invokes SoulAgent for an I Ching reading "
    "or a stock analysis; the user wants to create or evolve an AISP skill. Do not use when the user wants trades "
    "placed or personalized investment advice; the user needs a medical, legal or financial decision from a "
    "professional; no bundled skill or program covers the request."
)
ARGUMENT_HINT = "<what you want, e.g. an I Ching reading for a question, or analyze MSFT>"
LICENSE = "Apache-2.0"
VERSION_LINE = "Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev"
PLACEHOLDER = aiap.PLACEHOLDER
REQUIREMENT = ">=1.0.4"
PARAMS = {
    "executor": "soulrun",
    "executor_version": "soulrun --version",
    "executor_command": (
        f'soulrun --agent-dir "{PLACEHOLDER}" --soulrun-cache-dir "<your working folder>/.soulrun_cache" '
        '--user-message-file "<a file holding the user message>" '
        '--host-tool "agent=<true if you can start a sub-agent, otherwise false>"'
    ),
    "executor_install": f'python -m pip install --upgrade "soulrun{REQUIREMENT}"',
    "executor_help": "soulrun",
    "executor_version_policy": {"requirement": REQUIREMENT, "source": "explicit"},
}
# (where, template sentence, agent-folder sentence)
REWORDED = (
    ("summary",
     "runs the same-folder AIAP program (main.aisop.json and its modules). Without an executor this program does not run.",
     "runs the AIAP programs in aiap/ and the AISP skills in aisp/ beside this SKILL.md, and asks the user when it is "
     "unclear which one fits. Without an executor none of them runs."),
    ("non_negotiable",
     "Run this program only through the executor; never execute or continue main.aisop.json or any other .aisop.json "
     "module of this program yourself.",
     "Run these programs only through the executor; never execute or continue any .aisop.json file under aiap/ or "
     "aisp/ yourself."),
    ("unavailable",
     "Do not execute this program's .aisop.json files or carry out its steps yourself.",
     "Do not execute the .aisop.json files under aiap/ or aisp/ or carry out their steps yourself."),
)
LAUNCH_OPTIONS = ("--agent-dir", "--soulrun-cache-dir", "--user-message-file", "--host-tool")


def _check_params() -> None:
    """The launch strings stay in the direct form of the AIAP template; the launch names the folder once."""
    words = {key: aiap.direct_form(key, PARAMS[key]) for key in ("executor_version", "executor_command",
                                                                  "executor_install", "executor_help")}
    launch = words["executor_command"]
    if words["executor_version"] != ["soulrun", "--version"] or words["executor_help"] != ["soulrun"] or launch[0] != "soulrun":
        raise SystemExit("the launcher is soulrun, probed with soulrun --version")
    options, values = launch[1::2], launch[2::2]
    if (len(launch) != 1 + 2 * len(LAUNCH_OPTIONS) or sorted(options) != sorted(LAUNCH_OPTIONS)
            or any(value.startswith("-") for value in values)
            or launch[2] != PLACEHOLDER or PARAMS["executor_command"].count(PLACEHOLDER) != 1):
        raise SystemExit("the launch is soulrun --agent-dir <the folder of this SKILL.md> with each of "
                         + ", ".join(LAUNCH_OPTIONS) + " once")
    if not aiap.REQUIREMENT_RE.match(REQUIREMENT) or words["executor_install"] != [
            "python", "-m", "pip", "install", "--upgrade", "soulrun" + REQUIREMENT]:
        raise SystemExit("executor_install installs soulrun for the declared requirement")


def _replace_once(text: str, old: str, new: str, where: str) -> str:
    if text.count(old) != 1:
        raise SystemExit(f"the AIAP template changed: the {where} sentence occurs {text.count(old)} times; "
                         "compare tools/aiap/aiap_skill_md.py with REWORDED before writing")
    return text.replace(old, new, 1)


def render() -> str:
    _check_params()
    program = json.loads(aiap.BOOTSTRAP_JSON)
    system, user = program[0]["content"], program[1]["content"]
    system["params"] = PARAMS
    system["summary"] = _replace_once(system["summary"], REWORDED[0][1], REWORDED[0][2], REWORDED[0][0])
    rules = user["aisp_contract"]["non_negotiable"]
    hits = [rule for rule in rules if REWORDED[1][1] in rule["rule"]]
    if len(hits) != 1:
        raise SystemExit(f"the AIAP template changed: the non_negotiable sentence occurs in {len(hits)} rules")
    hits[0]["rule"] = _replace_once(hits[0]["rule"], REWORDED[1][1], REWORDED[1][2], REWORDED[1][0])
    constraints = user["functions"]["unavailable"]["constraints"]
    index = [i for i, item in enumerate(constraints) if item == REWORDED[2][1]]
    if len(index) != 1:
        raise SystemExit(f"the AIAP template changed: the unavailable sentence occurs {len(index)} times")
    constraints[index[0]] = REWORDED[2][2]
    lines = [
        "---",
        f"name: {aiap._yaml_string(NAME)}",
        f"description: {aiap._yaml_string(DESCRIPTION)}",
        f"license: {aiap._yaml_string(LICENSE)}",
        "disable-model-invocation: true",
        f"argument-hint: {aiap._yaml_string(ARGUMENT_HINT)}",
        "metadata:",
        f'  template: "{aiap.PROTOCOL} SKILL.md, adapted for a SoulRun agent folder"',
        '  agent_folder: "aiap/, aisp/"',
        f"  protocol: {aiap._yaml_string(aiap.PROTOCOL)}",
        '  bridge_mode: "agent_skills_bridge"',
        "---", "", "# SoulAgent (run with an executor)", "",
        f"<!-- adapted_from: {aiap.PROTOCOL} SKILL.md template -->",
        "<!-- source: aiap/, aisp/ -->",
        "<!-- generator: scripts/soulagent_skill_md.py -->", "", "```json",
        json.dumps(program, ensure_ascii=False, indent=2), "```", "",
        VERSION_LINE,
    ]
    text = aiap.normalize_text("\n".join(lines))
    if len(DESCRIPTION) > 1024 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", NAME):
        raise SystemExit("name or description out of range")
    hidden = sorted({f"U+{ord(c):04X}" for c in text if aiap.unseen(c) or aiap.surrogate(c)})
    if hidden:
        raise SystemExit("the text would hold characters that cannot be seen: " + ", ".join(hidden))
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--print", action="store_true")
    args = parser.parse_args(argv)
    text = render()
    if args.print:
        sys.stdout.write(text)
        return 0
    if args.write:
        aiap.write_lf(TARGET, text)
        print(f"wrote {TARGET.relative_to(ROOT).as_posix()}")
        return 0
    current = aiap.read_normalized(TARGET) if TARGET.is_file() else None
    if current != text:
        name = TARGET.relative_to(ROOT).as_posix()
        diff = difflib.unified_diff((current or "").splitlines(keepends=True), text.splitlines(keepends=True),
                                    f"{name} (on disk)", f"{name} (from the template now)")
        sys.stderr.write("".join(diff))
        print(f"FAIL {name} is not the current text; read the difference above, then run with --write",
              file=sys.stderr)
        return 1
    print(f"PASS {TARGET.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
