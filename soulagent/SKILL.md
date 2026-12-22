---
name: "run"
description: "Runs programs of SoulBot's default agent through SoulRun when the user invokes it: I Ching (Yijing) readings, US stock analysis and AISP skill creation. Use when the user invokes SoulAgent for an I Ching reading or a stock analysis; the user wants to create or evolve an AISP skill. Do not use when the user wants trades placed or personalized investment advice; the user needs a medical, legal or financial decision from a professional; no bundled skill or program covers the request."
license: "Apache-2.0"
disable-model-invocation: true
argument-hint: "<what you want, e.g. an I Ching reading for a question, or analyze MSFT>"
metadata:
  template: "AIAP V1.0.0 SKILL.md, adapted for a SoulRun agent folder"
  agent_folder: "aiap/, aisp/"
  protocol: "AIAP V1.0.0"
  bridge_mode: "agent_skills_bridge"
---

# SoulAgent (run with an executor)

<!-- adapted_from: AIAP V1.0.0 SKILL.md template -->
<!-- source: aiap/, aisp/ -->
<!-- generator: scripts/soulagent_skill_md.py -->

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "run_with_executor_aisp",
      "name": "Run this AISP skill with an executor",
      "version": "1.0.0",
      "license": "Apache-2.0",
      "summary": "This SKILL.md is a thin bridge, not the source of truth: the executor set in params (SoulRun by default), an AIAP/AISOP runtime, runs the AIAP programs in aiap/ and the AISP skills in aisp/ beside this SKILL.md, and asks the user when it is unclear which one fits. Without an executor none of them runs.",
      "flow_format": "mermaid",
      "loading_mode": "node",
      "params": {
        "executor": "soulrun",
        "executor_version": "soulrun --version",
        "executor_command": "soulrun --agent-dir \"<the folder of this SKILL.md>\" --soulrun-cache-dir \"<your working folder>/.soulrun_cache\" --user-message-file \"<a file holding the user message>\" --host-tool \"agent=<true if you can start a sub-agent, otherwise false>\"",
        "executor_install": "python -m pip install --upgrade \"soulrun>=1.0.4\"",
        "executor_help": "soulrun",
        "executor_version_policy": {
          "requirement": ">=1.0.4",
          "source": "explicit"
        }
      },
      "system_prompt": "For help, run {executor_help}."
    }
  },
  {
    "role": "user",
    "content": {
      "instruction": "STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main",
      "user_input": "{user_input}",
      "aisp_contract": {
        "profile": "aisp.skill.v1",
        "invocation": {
          "mode": "auto_or_manual",
          "when_to_use": [
            "the request matches the Use when part of this skill's description"
          ],
          "when_not_to_use": [
            "the request matches the Do not use when part of this skill's description"
          ]
        },
        "non_negotiable": [
          {
            "rule": "Run every request this skill is used for in this conversation through aisop.main the same way, a repeated one too; do not answer it yourself.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Run these programs only through the executor; never execute or continue any .aisop.json file under aiap/ or aisp/ yourself. Reading them through the executor's commands, or reviewing them when the user asks, is not running them.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Show the verified installation plan before asking. Apply only the plan the user approves.",
            "enforced_by": "ask.step1:sys.io.confirm"
          }
        ],
        "risk_level": "medium"
      },
      "aisop": {
        "main": "graph TD\n    check{Check the executor package version} -->|satisfied| run[Run this skill with the executor]\n    check -->|mismatch| prepare_install[Verify the requested installation target]\n    check -.-> probe_error{Classify the failed probe}\n    probe_error -->|missing| prepare_install\n    probe_error -->|unusable| unavailable[Tell the user this request cannot run]\n    prepare_install --> ask{Ask the user to install the required executor}\n    ask -->|install| install[Install and verify the executor]\n    ask -->|do_not_install| unavailable\n    ask -.-> unavailable\n    install --> run\n    install -.-> unavailable\n    run --> end_node((End))\n    unavailable --> end_node"
      },
      "functions": {
        "check": {
          "step1": "sys.run('{executor_version}') -> version_probe",
          "step2": "sys.assert('The probe unambiguously identifies the configured executor package version as three non-negative numeric components; do not use the protocol or bundled engine version, and never treat unknown output as compatible')",
          "step3": "Compare the numeric version components with executor_version_policy.requirement. Return satisfied for >= when installed is at least the bound, or for == only when equal; otherwise return mismatch. A satisfied version runs directly without asking to install or upgrade. Do not query a package index during this check.",
          "on_error": {
            "command_error": "probe_error",
            "assertion_error": "unavailable",
            "command_timeout": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline"
        },
        "ask": {
          "step1": "sys.io.confirm('Apply the executor installation plan shown above?', options=['install', 'do_not_install']) -> choice",
          "step2": "Return choice as the branch label",
          "on_error": {
            "confirm_rejected": "unavailable",
            "confirm_timeout": "unavailable",
            "default": "unavailable"
          },
          "constraints": [
            "Wait for the user's answer, even if that ends this turn; never choose for the user."
          ],
          "execute_mode": "inline"
        },
        "install": {
          "constraints": [
            "End this attempt if the approved plan cannot be guaranteed. Any later attempt requires a new verified plan and fresh consent."
          ],
          "step1": "sys.assert('The exact command, environment and concrete release still match the plan shown to and approved by the user; otherwise stop without installing')",
          "step2": "sys.run('{executor_install}') -> install_log",
          "step3": "sys.run('{executor_version}') -> installed",
          "on_error": {
            "command_error": "unavailable",
            "command_timeout": "unavailable",
            "assertion_error": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline",
          "step4": "sys.assert('After installation, verify that the configured executor package version is exactly the approved release and satisfies executor_version_policy.requirement. Unparseable, failed or mismatching rechecks stop without execution, retries or fallback')"
        },
        "run": {
          "step1": "sys.run('{executor_command}') -> printed",
          "step2": "Do what printed says, to the end of this turn",
          "execute_mode": "inline",
          "constraints": [
            "Only run after a verified matching installed version or a successful installation and matching recheck. Do not suppress the skill's own business confirmation gates. A business run failure is not permission to reinstall or upgrade.",
            "Write the file holding the user message inside your working folder, never in a system temporary folder or anywhere else outside it."
          ]
        },
        "unavailable": {
          "step1": "sys.io.notify('This request was not run.')",
          "step2": "Explain what prevented the run, including a declined or timed-out confirmation if that was the reason. State the executor version requirement when relevant.",
          "constraints": [
            "Do not execute the .aisop.json files under aiap/ or aisp/ or carry out their steps yourself.",
            "Do not answer the request yourself, not even partly: give no substitute result, analysis or advice. You may only offer other help and wait for the user to choose.",
            "After a failed installation or upgrade, run {executor_version} again and tell the user truthfully whether a previously installed executor still works; even if it does, never run this skill with an executor that does not satisfy executor_version_policy, in any environment."
          ],
          "execute_mode": "inline"
        },
        "end_node": {
          "step1": "End this turn",
          "execute_mode": "inline"
        },
        "probe_error": {
          "step1": "Return missing only when the probe proves the configured executor package or entry point is not installed in the current environment, including a proven missing executor module behind an available launcher. A missing unrelated dependency/helper, invalid command, permission denial, timeout, other started-but-failed command or ambiguous failure returns unusable; do not reinstall to conceal it.",
          "execute_mode": "inline"
        },
        "prepare_install": {
          "step1": "Resolve the concrete installation target in the intended environment. For >=, it is the latest stable executor release satisfying the frozen lower bound. For ==, it is exactly the declared release, even if the installed version is newer. Use the configured executor_install command.",
          "step2": "sys.assert('The installation command can apply only the intended concrete executor release in this environment and matches the frozen version policy; stop if this cannot be established')",
          "step3": "Immediately before asking for consent, show the user the executor, the verified installed version or confirmed absence, the frozen requirement and concrete target version, the destination environment, whether this is an install, upgrade or downgrade, and the exact command that would run.",
          "on_error": {
            "assertion_error": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline"
        }
      }
    }
  }
]
```

Align Axiom 0: Human Sovereignty and Wellbeing. Version: SoulAgent V1.1.0. www.soulagent.dev
