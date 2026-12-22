# AIAP Programs

This folder holds the AIAP programs of the SoulAgent agent folder: the two AIAP
programs of SoulBot's default agent. SoulRun reads it when it is started with
`--agent-dir` on the folder above, as `soulagent/SKILL.md` does.

| Program | Source | Use for |
|---|---|---|
| `soulbot_yijing_divination_aiap/` | SoulBot, `examples/simple/aiap_store/`, version 1.24.5 | I Ching (Yijing) readings |
| `soulbot_stock_analyzer_aiap/` | SoulBot, `examples/simple/aiap_store/`, version 2.4.0 | US stock analysis from public sources; informational only, not investment advice |

## Index

`aiap_list.py` writes the index `aiap_list.json` from the program folders.
SoulRun runs `aiap_list.py --check` before it chooses a program and rewrites
the index when it is not current, so keep it current:

```powershell
python -X utf8 -B aiap_list.py --check
python -X utf8 -B aiap_list.py --json
```

## Boundaries

- These programs follow the AIAP format SoulBot uses. They do not pass the AIAP
  V1.0.0 reference validator, and they have no `SKILL.md` of their own; they run
  only through SoulRun from this agent folder.
- While they run they keep history in their own folders, so the agent folder
  has to be writable: the Yijing program in `yijing_history/` (with
  `._save_record/` inside), `yijing_memory/` and `_tmp_record_*` files, the
  stock program in `stock_history/`, `claim_ledger/`,
  `calibration_history/`, `calibration_evidence/`, `feature_history/`,
  `stock_alerts/`, `stock_reports/`, `watchlist.json` and `_tmp_*` files. That
  data is not part of a release; the sync scripts stop when they find it.
- The stock program's signed report export reads, and on first use creates,
  `~/.soulbot/stock_signing_ed25519.key`, outside this folder. Signing needs
  the `cryptography` package; without it the report is exported unsigned.
- The Yijing program's history clearing (`tool_dirs/clear_history.py`) expects
  SoulBot's layout, with the run cache inside the agent folder. Started from
  `soulagent/SKILL.md`, whose cache is in the user's working folder, it refuses;
  remove the history by hand.
- The stock program declares MCP data sources (Alpha Vantage, SEC EDGAR) that
  this folder does not provide. Without them the agent reads public market
  sources with the tools the host allows, such as web search and fetch or a
  shell download, and may mark the run degraded.
