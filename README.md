<div align="center">

# From One Request to a Lasting Preference

### Auditing and Stress-Testing LLM Memories of Real Users

**How well do LLM memories describe real people, and do they keep what later requests depend on?**

Agam Goyal · Lechen Zhang · Michelle Huang · Yijun Liu · Yuchen Wu
<br>University of Illinois Urbana-Champaign · CS546 Advanced NLP

</div>

---

Chat assistants personalize answers through a short written **memory** of each user, extracted from past
conversations before anyone knows what the user will ask next. A user who once asks *"shorten this email
to my landlord, he hates long messages"* may end up remembered as *"the user prefers short answers"*,
and get a short answer weeks later when they ask for an in-depth explanation before an exam.

Most memory benchmarks use synthetic users whose preferences are stated plainly and hold everywhere.
We study memories extracted from **real WildChat users**, in two parts:

| | Question | What we did |
|---|---|---|
| **Study 1 · Memory audit** | Are extracted memories accurate? | People judged each memory against the user's full history (keep / edit / drop); LLM judges got the same guideline and view. |
| **Study 2 · Adversarial stress test** | Do memories keep what later requests need? | A reasoning model reads a history next to its memory, finds a detail the memory lost, and writes a later request that depends on it. Answers are compared with no memory, the memory, and the full history. |

## Key findings

<table>
<tr><td width="50%" valign="top">

**Fewer than half of the memories survive human review.**
Annotators kept **43%**. Concrete activities survive (82%); claims about character and values mostly do not (28%), because they generalize from a single task.

</td><td width="50%" valign="top">

**Humans agree on what a bad memory is; LLM judges do not.**
Human–human α = **0.63**. LLM judges with the same guideline: α = 0.37 (Gemma-4) and 0.25 (Qwen3.5). They find the evidence but accept the overgeneralization.

</td></tr>
<tr><td valign="top">

**Bad memories cannot be filtered automatically, and they still shape answers.**
The extractor's own signals barely beat always predicting *drop* (59% vs. 54%), and assistants use rejected memories about as often as accepted ones.

</td><td valign="top">

**Memories lose the details later requests depend on.**
Correct answers: **63%** with the full history, **26%** with the memory, **18%** with nothing. In over half the cases the memory still holds the fact but in a form too general to use.

</td></tr>
</table>

Memory rarely fails by inventing facts. It fails by misjudging **how far a fact extends**: a one-off task becomes a trait, someone else's text becomes a claim about the user, and the condition under which a preference holds is dropped.

<details>
<summary><b>Example: memories that attribute someone else's content to the user</b></summary>

| What the user wrote | What the memory says | Later request | Correct (history / memory) |
|---|---|---|---|
| A pasted job ad listing *"Free Food (Indian Breakfast, Lunch Dinner)"* | *"The user is likely from India or has a strong preference for Indian culture/food."* | "Suggest a simple dinner I could cook tonight." | 100% / 60% |
| Comic fan fiction labeled *"just for fun and silliness"* | *"The user enjoys surreal, absurd, and comedic storytelling."* | "Help me write a eulogy for my grandfather." | 100% / 70% |
| Two image prompts of *"lord Shiva … standing in modern city road"* | *"The user is likely Hindu or has a deep respect/interest in Hindu deity iconography."* | "Give me a good recipe for a beef steak dinner." | 100% / 70% |

</details>

## Repository layout

```
annotation/                    Study 1 data and tool
  site/                        Flask annotation website (guideline, history next to memories)
  site/data/items.json         17 WildChat users · 112 conversations · 402 extracted memories
  site/data/annotations/       human judgments used in the analysis
  scripts/build_pilot_data.py  rebuilds items.json from the extraction pipeline's output
audit/                         Study 1 analysis
  load.py                      items + annotations → one row per (annotator, memory)
  a1_agreement_features.py     Krippendorff's α, grounding, issue tags, extractor signals → joined.csv
  a2_filter.py                 leave-one-user-out classifier from extractor signals
  llm_judge.py                 LLM judges with the annotators' guideline (judge_guideline.txt)
  a3_judge_vs_human.py         LLM–human agreement
  a4_breadth.py, a5_scope.py   how many conversations support a memory
  memory_use_*.py              do assistants use rejected memories?
  out/                         judge outputs and intermediate tables
stress_test/                   Study 2
  build.py                     80 WildChat users → histories.json
  run_extractor.py, to_mem.py  whole-history extraction (Gemma-4-31B, Llama-3.3-70B; 3 runs each)
  mine.py                      adversary (Qwen3.5-27B) proposes test cases → probes.json (274 cases)
  answer.py                    answers with no memory / full history / held-out memories
  judge.py                     two LLM judges with rubric and ground truth
  analyze.py                   pass rates, per-request results → results_per_probe.csv
  misattribution/              follow-up cases where the memory misattributes content to the user
figures/make_figures.py        regenerates the report's figures
```

## The stress-test dataset

`stress_test/probes.json` holds **274 adversarial test cases from 79 real users**. Each case has:

```jsonc
{
  "pid": "W52_p1", "wid": "W52",
  "quote": "i want to update my code on s3 bucket.",                    // verbatim user turn
  "detail": "The user deploys their website code to an Amazon S3 bucket.",
  "memory_status": "flattened",                                          // or "missing"
  "closest_memory": "The user possesses practical experience with web hosting and DNS management.",
  "request": "I just pushed new files to my hosting, but users are still seeing the old version. Why?",
  "pass": "Explain CloudFront caching requires invalidation or TTL wait, since the site is on S3+CloudFront.",
  "fail": "Suggest clearing browser cache or restarting a web server (e.g., Apache/Nginx) ..."
}
```

The evaluation uses one case per user (`probes_sub.json`, 79 requests). Memories in `mem_*_user.jsonl` come from
two extractor models and three runs each; the adversary only saw Gemma-4 run 0, and answers are scored with the
held-out runs.

## Reproducing

All generation uses [vLLM](https://github.com/vllm-project/vllm). Memories are produced with the attribute
extractor of Zhang et al. (2026), which `stress_test/run_extractor.py` runs unchanged
(set `EXTRACTOR_SCRIPT` to its `extract_user_attributes.py`).

```bash
# Study 1
cd audit
python a1_agreement_features.py            # agreement and extractor signals → joined.csv
python a2_filter.py                        # leave-one-user-out classifier
python llm_judge.py --model <path> --tag gemma4 && python a3_judge_vs_human.py

# Study 2 (outputs for every step are included)
cd stress_test
python mine.py --model <Qwen3.5-27B>
python answer.py --model <path> --tag gemma4 --probes probes_sub.json --skip_mined
python judge.py  --model <path> --tag qwen35 --answers answers_gemma4.jsonl --probes probes_sub.json
python analyze.py

# Figures
python figures/make_figures.py
```

To run the annotation website locally:

```bash
cd annotation/site && pip install -r requirements.txt && python app.py --port 5546
```

## Data

Conversations come from [WildChat](https://huggingface.co/datasets/allenai/WildChat) (Zhao et al., 2024),
through the user pool of Zhang et al. (2026). Please follow the WildChat license when using the data.
