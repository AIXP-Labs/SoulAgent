#!/usr/bin/env python3
"""start.py — terminal bootstrap for running the SoulBot Execute Engine with
the current host session as the orchestrator (host-neutral / Claude Code /
Codex plugin paths, NO soulacp/ACP layer).

It mirrors the NON-INTERACTIVE parts of agent.py's _router_instruction:
  - prepare_execution_context()  -> create cache dir + conversation_context turn
                                     (cleanup runs inside; reuses an in_progress
                                      turn automatically for resume / gate reply)
  - the package registry          -> the "[Available AIAP packages]" list the
                                     Router matches a user message against.
                                     DUAL-PROTOCOL: AIAP programs (aiap/) and
                                     AISP skills (aisp/) — generated registries
                                     (aiap_list.py / aisp_list.py; folders are
                                     the source of truth, caches self-heal)

Usage:
    python -B -X utf8 start.py "<non-empty user_message>"

If a shell accidentally splits the message into multiple argv tokens, start.py
joins sys.argv[1:] with spaces as a defensive fallback. Hosts should still pass
the task as one argv value for exact round-trip fidelity.

Prints exactly ONE JSON object to stdout (the bootstrap block) that
start.aisop.json instructs the current host session to consume:
    {
      "status": "ok",
      "execution_context": {turn_id, cache_dir, cache_name, trace_id},
      "engine_dir":   "...\\soulbot_execute_engine_aiap",
      "router_entry": "...\\soulbot_execute_engine_aiap\\main.aisop.json",
      "aiap_dir":     "...\\soulagent\\aiap",
      "registry":     [ {name, summary, entry, loading_mode, workspace_dir}, ... ],
      "user_message": "<user_message>"
    }

Why a separate bootstrap instead of letting the session call prepare_cache.py
directly: the session would otherwise have to know the cache-dir naming, the
trace_id wiring, and the registry path. start.py centralises that exactly as
agent.py does for the normal (soulacp) path, so the AISOP layer stays portable.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_AGENT_DIR = Path(__file__).resolve().parent
_ENGINE_DIR = _AGENT_DIR / "soulbot_execute_engine_aiap"
_AIAP_DIR = (_AGENT_DIR / "aiap").resolve()
_AISP_DIR = (_AGENT_DIR / "aisp").resolve()
_AIAP_JSON = _AGENT_DIR / "aiap.json"

# prepare_cache is the SAME dual-use module agent.py imports (library + CLI).
sys.path.insert(0, str(_ENGINE_DIR / "python_tools"))
from prepare_cache import prepare_execution_context  # noqa: E402


def _generate_and_read(dir_: Path, script: str, cache: str, key: str) -> list:
    """Run the registry generator (best-effort), then read its cache JSON.

    Truth model: folders are the source of truth, <script> is the generator,
    <cache> is the derived index. Generator failure is non-fatal — we fall
    back to whatever cache already exists (mirrors agent.py's consumer).
    """
    import subprocess
    if (dir_ / script).is_file():
        try:
            subprocess.run(
                [sys.executable, "-B", str(dir_ / script), "--json"],
                cwd=str(dir_), timeout=30, capture_output=True, check=True)
        except Exception:
            pass  # keep the existing cache as fallback
    try:
        with open(dir_ / cache, encoding="utf-8-sig") as f:
            data = json.load(f)
        items = data.get(key, [])
        return items if isinstance(items, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def _load_aisp_registry() -> list:
    """AISP skills under aisp/ via aisp_list.py (spec-normative generator).

    loading_mode is hardcoded "node" (AISP M1); name keeps the full id incl.
    the _aisp suffix so same-intent AIAP/AISP pairs stay distinguishable.
    when_to_use / risk come from aisp_contract discovery semantics.
    """
    if not _AISP_DIR.is_dir():
        return []
    items = _generate_and_read(_AISP_DIR, "aisp_list.py", "aisp_list.json", "skills")
    return [{
        "name": it.get("id", ""),
        "protocol": "AISP",
        "summary": it.get("summary", ""),
        "entry": str((_AISP_DIR.parent / it["path"]).resolve()),
        "loading_mode": "node",
        "when_to_use": it.get("when_to_use", []),
        "risk": it.get("risk_level"),
        "workspace_dir": str(_AISP_DIR),
    } for it in items if it.get("path")]


def _load_registry() -> list:
    """AIAP packages: generated registry first (aiap_list.py -> aiap_list.json),
    then the legacy persisted aiap.json, then a minimal inline scan of aiap/
    — so start.py keeps working at every degradation level."""
    items = _generate_and_read(_AIAP_DIR, "aiap_list.py", "aiap_list.json", "packages")
    if items:
        return [{
            "name": it.get("id", "").replace("_aiap", ""),
            "summary": it.get("summary", ""),
            "entry": str((_AIAP_DIR.parent / it["path"]).resolve()),
            "loading_mode": it.get("loading_mode", "normal"),
            "workspace_dir": str(_AIAP_DIR),
        } for it in items if it.get("path")]
    if _AIAP_JSON.is_file():
        try:
            with open(_AIAP_JSON, encoding="utf-8-sig") as f:
                data = json.load(f)
            if isinstance(data, list):
                return data
        except (OSError, json.JSONDecodeError):
            pass

    packages: list = []
    if _AIAP_DIR.is_dir():
        for d in sorted(_AIAP_DIR.iterdir()):
            entry = d / "main.aisop.json"
            if not (d.is_dir() and d.name.endswith("_aiap") and entry.is_file()):
                continue
            loading_mode = "normal"
            try:
                with open(entry, encoding="utf-8-sig") as f:
                    loading_mode = json.load(f)[0]["content"].get("loading_mode", "normal")
            except Exception:
                pass
            packages.append({
                "name": d.name.replace("_aiap", ""),
                "summary": "",
                "entry": str(entry),
                "loading_mode": loading_mode if loading_mode in ("normal", "node", "lite") else "normal",
                "workspace_dir": str(_AIAP_DIR),
            })
    return packages


def main() -> int:
    user_message = " ".join(sys.argv[1:]).strip()
    if not user_message:
        print(json.dumps({
            "status": "error",
            "error": "missing_user_message",
            "message": "Pass one non-empty user_message argument.",
        }, ensure_ascii=False))
        return 2

    # 1. Create cache dir + conversation_context turn (cleanup runs inside).
    #    If the latest turn is still in_progress (e.g. resuming a WAITING_USER
    #    gate), prepare_execution_context REUSES it instead of making a phantom.
    ctx = prepare_execution_context(user_message, engine_aiap_dir=_ENGINE_DIR)
    if ctx is None:
        print(json.dumps({
            "status": "error",
            "error": "prepare_execution_context failed (see logs)",
        }, ensure_ascii=False))
        return 1

    # 2. Load the package registry the Router's match step selects from
    #    (dual-protocol: AIAP entries first — field-compatible with the old
    #    single-protocol output — then AISP entries tagged protocol=AISP).
    registry = _load_registry() + _load_aisp_registry()

    # 3. Emit the single bootstrap block.
    print(json.dumps({
        "status": "ok",
        "execution_context": ctx,                       # turn_id, cache_dir, cache_name, trace_id
        "engine_dir": str(_ENGINE_DIR),
        "router_entry": str(_ENGINE_DIR / "main.aisop.json"),
        "aiap_dir": str(_AIAP_DIR),
        "aisp_dir": str(_AISP_DIR),
        "registry": registry,
        "user_message": user_message,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
