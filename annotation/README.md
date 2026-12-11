# Annotation pilot v0: what makes a good memory?

Goal: a working definition of a good user memory, applied by annotators to real WildChat histories.
The definition and rubric are on the site's Guidelines page (`site/templates/guide.html`).

## Data (`site/data/items.json`)

- **Source:** 17 WildChat users from the PersonalBench annotation pool of the earlier personalization project
  (`~/llm-personalization/personalize-annotation/data/extracted/task{1,4}_items.jsonl`, 97 WildChat users).
- **Memories:** that project's merged attributes (`extract_user_attributes.py` per conversation, then
  agglomerative merge at threshold 0.7). 402 memories, 17 to 42 per user.
- **Evidence:** the old pipeline's pointers (`attr_evidence_cache.jsonl`): 775 turn pointers, 29 out of range
  and dropped. Shown on the site as "Extractor's evidence".
- **Selection:** a heuristic filter (≥5 first-person pronouns in user turns, user text ≤40k chars,
  assistant text ≤130k, template ratio <0.2, assistant-like confidence ≥0.8) left 39 users. 17 were picked
  by hand for personal signal and topic variety, excluding role-play/fiction-heavy users, MCQ dumps and one
  user with fetish content. The hand selection is recorded as the user-id list in `scripts/build_pilot_data.py`.
- **Rebuild:** `python scripts/build_pilot_data.py` (needs `~/llm-personalization`). It reproduces the
  committed `items.json` exactly.

## Assignment

U01 and U02 are shared: all five annotate them, for calibration and agreement. U03–U17 have one annotator
each, three per person, balanced by length.

## Annotation format (`site/data/annotations/<Annotator>.json`)

```jsonc
{ "U01": {
    "judgments": { "m0": { "verdict": "keep|edit|drop",        // required
                           "grounding": "stated|inferred|none",
                           "conf": "1|2|3",                       // annotator confidence
                           "issues": ["overgeneral", ...],        // see ISSUES in site/app.py
                           "rewrite": "...", "note": "..." } },
    "added":   [ { "text": "...", "grounding": "stated|inferred", "note": "..." } ],  // missing memories
    "overall": "...", "insight": "...", "done": true,
    "annotator": "Yijun", "uid": "U01", "updated_at": "2026-11-30T05:03:10+00:00" } }
```

Memory ids (`m0`, `m1`, …) refer to `users[].memories[].id` in `items.json`. A few early records also
carry an `evidence` list of `{c, m}` turn pointers, from a feature that was later removed.
