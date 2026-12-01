# Annotation pilot v0: what makes a good memory?

Goal: a first working definition of a good user memory, tested by each teammate on 5 histories.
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

## Progress (as of 2026-11-30)

| Annotator | Histories (judged / memories) |
|---|---|
| Agam | U01 0/27 · U02 0/22 · U07 0/17 · U15 0/29 · U16 0/18 |
| Lechen | U01 0/27 · U02 0/22 · U17 0/17 · U03 0/24 · U08 1/19 |
| Michelle | U01 2/27 · U02 0/22 · U12 0/20 · U14 0/33 · U09 0/25 |
| Yijun | U01 done · U02 done · U10 done · U11 done · U13 done |
| Yuchen | U01 done · U02 done · U04 done · U05 done · U06 done |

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

## History of the deployment

- 2026-11-13: site started on the lab server (lilab-srv-01:5546).
- 2026-11-29: the lab server's `/home` NFS mount started refusing new files. Saves for an annotator without
  an existing file failed with `OSError: [Errno 93]` (browsers showed "Unexpected token '<' … not valid
  JSON"). Those failed saves were never written.
- 2026-11-30: moved to a cloud VM (systemd service `annot-site`). Annotations from both servers were merged
  with `scripts/merge_annotations.py` (newest `updated_at` per annotator × history wins; the cloud copy was
  newer or equal everywhere). The lab-server site was stopped.
