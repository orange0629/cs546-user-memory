# Analysis

## Study 1: memory audit

| Script | What it does |
|---|---|
| `load.py` | flattens `items.json` and the annotations into one row per (annotator, memory) |
| `a1_agreement_features.py` | Krippendorff's α, grounding vs. verdict, issue tags, extractor signals → `joined.csv` |
| `a2_filter.py` | leave-one-user-out classifier: can extractor signals predict the human verdict? |
| `llm_judge.py` | LLM judge with the annotators' guideline (`judge_guideline.txt`), vLLM; `full` and `blind` conditions |
| `a3_judge_vs_human.py` | LLM judge vs. human agreement, by memory kind |
| `a4_breadth.py`, `a5_scope.py` | how many conversations support each memory (Qwen3-Embedding-0.6B) |
| `rq4_respond.py`, `rq4_attribute.py`, `rq4_analyze.py` | do assistants use rejected memories as often as accepted ones? |

Outputs are in `out/`.

## Study 2: adversarial stress tests (`rq6/`)

`build.py` (80 WildChat users) → `run_extractor.py` (the extractor of Zhang et al., whole-history mode,
Gemma-4-31B and Llama-3.3-70B, three runs each) → `to_mem.py` → `mine.py` (Qwen3.5-27B adversary proposes
cases: quote, lost detail, later request, rubric) → `answer.py` (no memory / full history / memory) →
`judge.py` (two judges, rubric plus ground truth) → `analyze.py`.

The adversary sees only Gemma-4 run 0; answers use the held-out runs. One case per user is evaluated
(`probes_sub.json`, 79 requests); all 274 cases are in `probes.json`.

`table_cases/` holds follow-up requests for memories that attribute content to the user
(`judge_table.py`, same answer and judge setup).

## Exploratory: constructed scenarios (`rq5/`)

`scenarios.json` → `build_instances.py` → extractor via `run_extractor.py` → `to_mem.py` → `answer.py` →
`judge.py` and `mem_check.py` → `analyze.py`.

## Notes

The extractor script's `--group-by user` mode fails on nested lists, so whole-history extraction passes each
user's history as one conversation with `--- NEW CONVERSATION k ---` markers.
