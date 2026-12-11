# Annotation

## Data (`site/data/items.json`)

- **Users:** 17 WildChat users from the annotation pool of Zhang et al. (2026), selected with a heuristic
  filter (at least five first-person pronouns in user turns, at most 40k characters of user text, low template
  ratio, assistant-like conversations) and then by hand for personal signal and topic variety, excluding
  role-play and quiz dumps. 112 conversations in total.
- **Memories:** the extractor's merged attributes (per-conversation extraction, then agglomerative merge at
  threshold 0.7). 402 memories, 17 to 42 per user, each with the extractor's reason, confidence and evidence
  pointers.
- **Rebuild:** `python scripts/build_pilot_data.py` (needs the extraction pipeline's output).

## Guideline

A good memory is about the person typing, grounded in specific user turns, no more general than its evidence,
still true after the conversation, and useful for a plausible later request. The full guideline is the site's
Guidelines page (`site/templates/guide.html`). For each memory, annotators choose **keep**, **edit** (with a
rewrite) or **drop**, mark grounding (stated / inferred / unsupported), confidence, and issue tags.

## Annotation format (`site/data/annotations/<Annotator>.json`)

```jsonc
{ "U01": {
    "judgments": { "m0": { "verdict": "keep|edit|drop",
                           "grounding": "stated|inferred|none",
                           "conf": "1|2|3",
                           "issues": ["overgeneral", ...],        // see ISSUES in site/app.py
                           "rewrite": "...", "note": "..." } },
    "added":   [ { "text": "...", "grounding": "stated|inferred", "note": "..." } ],  // missing memories
    "overall": "...", "insight": "...", "done": true } }
```

Memory ids (`m0`, `m1`, …) refer to `users[].memories[].id` in `items.json`.
