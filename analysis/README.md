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

## RQ4 and RQ5 (2026-11-30 night)

- `rq4_respond.py`, `rq4_attribute.py`, `rq4_analyze.py`: do assistants use the memories people rejected? (F11)
- `rq5/`: constructed scenarios where memory and full history disagree (F12).
  `scenarios.json` (21 scenarios, key fact and trap per scenario) → `build_instances.py` (2 real hosts each) →
  original extractor `~/llm-personalization/scripts/extract_user_attributes.py` via `run_extractor.py` (unchanged
  script; adds vLLM loading kwargs for Gemma) and `merge_attributes.py --cluster-method agglo --sim-threshold 0.7`
  → `to_mem.py` → `answer.py` (none / history / memory) → `judge.py` (rubric + ground truth, 2 judges) and
  `mem_check.py` (kept / missing / distorted) → `analyze.py`.
  Whole-history mode: the script's `--group-by user` crashes (joins a list of lists), so each user's history is
  passed as one conversation with "NEW CONVERSATION k" markers. Raw extractor outputs are not committed (regenerable).
- `rq6/`: lost-detail requests mined from 80 real WildChat users (whole-history extraction, Gemma-4-31B and Llama-3.3-70B, 3 runs); `mine.py` → `answer.py` → `judge.py` → `analyze.py`. Reduced run: 79 requests, one per user.
