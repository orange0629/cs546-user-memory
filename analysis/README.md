# Pilot v0 analysis

Findings and research questions are written up in `report.html` (bilingual; hosted copy via `publish_report.sh`).

| Script | What it does |
|---|---|
| `load.py` | flattens `items.json` + annotations into one row per (annotator, memory) |
| `a1_agreement_features.py` | agreement (Krippendorff α), grounding vs verdict, issue tags, extractor signals → `joined.csv` |
| `a2_filter.py` | RQ3: leave-one-user-out filter from extractor signals |
| `llm_judge.py` | RQ2: LLM judge with the annotators' guideline (`judge_guideline.txt`), vLLM; `full` and `blind` conditions |
| `a3_judge_vs_human.py` | RQ2: judge vs human agreement, by memory type, anchoring check |
| `a4_breadth.py`, `a5_scope.py` | RQ1: embedding support per conversation (Qwen3-Embedding-0.6B); breadth vs keep and vs disagreement |

Runs (2026-11-30): Gemma-4-31B on all 402 memories; Qwen3.5-27B (thinking) on the 200 memories of the 8 human-judged users.
Outputs are in `out/`. Only finished histories are used (Yijun, Yuchen).
