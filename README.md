# From One Request to a Lasting Preference — full project archive

> **This is the `archive` branch.** It keeps the complete working history of the project: every pilot,
> exploratory analysis and intermediate result, plus the report sources and slides.
> For the clean, minimal release (code and data behind the paper), see the [`main`](../../tree/main) branch.

*Auditing and Stress-Testing LLM Memories of Real Users*

CS546 (UIUC) Group 24 — Agam Goyal, Lechen Zhang, Michelle Huang, Yijun Liu, Yuchen Wu.

Chat assistants remember their users through short written memories extracted from past conversations.
We study how such memories fare on **real** users (WildChat): do people accept them, can LLM judges audit
them, and do they keep what later requests depend on?

## What is in this branch

```
annotation/                 annotation guideline, website and collected judgments
  site/                     Flask annotation tool (guideline page, side-by-side history and memories)
  site/data/items.json      17 WildChat users, 402 extracted memories, extractor evidence
  scripts/                  data build and annotation-merge utilities
analysis/                   Study 1 (memory audit) and all exploratory studies
  load.py, a1–a5_*.py       agreement, extractor signals, LLM judges, evidence breadth
  llm_judge.py              LLM-as-judge with the annotators' guideline (vLLM)
  rq4_*.py                  do assistants use rejected memories?
  rq5/                      exploratory: hand-constructed scenarios (memory vs. full history)
  rq6/                      Study 2: adversarial stress tests mined from 80 real users
    table_cases/            follow-up cases where the memory misattributes content to the user
  out/                      outputs of the audit scripts
docs/
  final_report/             ACL-format report (LaTeX sources, figures, compiled report.pdf)
  slides/                   presentation deck build script and figures
  CS546_Group24_presentation.pptx
  CS546_Project_Proposal_Group_24.pdf
```

## Headline results

| | |
|---|---|
| Memories that survive human review | **43%** (concrete activities 82%, character/values 28%) |
| Human–human agreement on keep vs. drop | **α = 0.63** |
| LLM judge vs. human agreement | α = 0.37 (Gemma-4), 0.25 (Qwen3.5) |
| Stress test: answers correct with full history / memory / nothing | **63% / 26% / 18%** |

Memories rarely invent facts. They fail by misjudging how far a fact extends: a one-off task becomes a
trait, someone else's text becomes a claim about the user, and the condition under which a preference
holds is dropped.

## Exploratory work kept here

- **`analysis/rq5/`** — an early attempt at hand-built scenarios where the extracted memory and the full
  history should lead to different answers. It motivated the adversarial construction used in `rq6/`.
- **`analysis/rq4_*`** — memory-use attribution: which memories visibly shape an assistant's answer.
- **`analysis/rq6/table_cases/`** — two rounds of targeted requests testing memories that attribute
  someone else's content to the user (round 1 and round 2 inputs, answers and judgments).

See [`analysis/README.md`](analysis/README.md) for the scripts and how they connect.
