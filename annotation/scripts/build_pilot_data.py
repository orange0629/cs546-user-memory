#!/usr/bin/env python3
"""Build site/data/items.json for annotation pilot v0.

Source: the WildChat users in the PersonalBench annotation pool of the earlier personalization project
(~/llm-personalization/personalize-annotation). Memories are that project's merged attributes
(extract_user_attributes.py, then agglomerative merge at 0.7); evidence pointers come from its
attr_evidence_cache.jsonl.

The 17 users were picked by hand from the 39 that passed a heuristic filter (see annotation/README.md).
This script only re-assembles them; it does not redo the selection.

Usage: python build_pilot_data.py [--src ~/llm-personalization/personalize-annotation] [--out ../site/data/items.json]
"""
import argparse
import ast
import datetime
import json
from pathlib import Path

SHARED = ["70eb433a", "48933639"]  # U01, U02: everyone annotates these
UNIQUE = ["fdabdd14", "108cc176", "04c2e621", "0458fb87", "f06f7204", "6adf2352", "0e90309b", "0f4399ed",
          "01da0eb2", "dd93389d", "37ebbb30", "0feb8493", "4218eed8", "dc9ebaf2", "56f6d0d0"]  # U03..U17
ANNOTATORS = ["Agam", "Lechen", "Michelle", "Yijun", "Yuchen"]


def load_rows(src: Path):
    rows = {}
    for fn in ["task1_items", "task4_items"]:
        for line in open(src / "data/extracted" / f"{fn}.jsonl"):
            r = json.loads(line)
            if r["source"] == "wildchat":
                rows.setdefault(r["user_id"], (fn, r))
    return rows


def to_user(i, fn, r, shared):
    convs = []
    for k, c in enumerate(r["conversations"]):
        # timestamps are stored as a stringified list (one per conversation); keep the k-th as a date
        ts = c.get("timestamp")
        ts = ast.literal_eval(ts) if isinstance(ts, str) else ts
        t = ts[k] if isinstance(ts, list) and k < len(ts) else None
        convs.append({
            "ts": datetime.datetime.fromtimestamp(t / 1000, datetime.timezone.utc).strftime("%Y-%m-%d") if t else None,
            "messages": [{"role": m["role"], "content": m["content"]} for m in c["conversation"]],
        })
    country = r["conversations"][0].get("country")
    try:
        country = ast.literal_eval(country)
    except Exception:
        pass
    if isinstance(country, list):
        country = country[0]
    mems = [{"id": f"m{j}", "text": a["attribute"], "reason": a.get("reason", ""), "confidence": a.get("confidence"),
             "originals": a.get("original_attributes", [])} for j, a in enumerate(r["merged_attributes"])]
    return {"uid": f"U{i + 1:02d}", "hashed_user": r["user_id"], "source_file": fn, "shared": shared,
            "country": country, "conversations": convs, "memories": mems}


def assign(users):
    """Everyone gets the shared users; the 15 others go 3 per person, greedily balanced by length."""
    def size(u):
        return sum(len(m["content"]) for c in u["conversations"] for m in c["messages"] if m["role"] == "user") \
            + len(u["memories"]) * 400
    ann = {n: [u["uid"] for u in users if u["shared"]] for n in ANNOTATORS}
    load = {n: 0 for n in ANNOTATORS}
    for u in sorted([u for u in users if not u["shared"]], key=size, reverse=True):
        n = min(ANNOTATORS, key=lambda n: (len(ann[n]), load[n]))
        ann[n].append(u["uid"])
        load[n] += size(u)
    return ann


def add_evidence(users, src: Path):
    """Attach the extractor's evidence pointers. conv_idx counts conversations, turn_idxs index messages."""
    cache = {}
    for line in open(src / "data/attr_evidence_cache.jsonl"):
        r = json.loads(line)
        cache[r["cache_key"]] = r["evidence"]
    total = bad = 0
    for u in users:
        ev = cache["wildchat:" + u["hashed_user"]]
        for i, m in enumerate(u["memories"]):
            ptr = ev[i] if i < len(ev) else {}
            c, out = ptr.get("conv_idx"), []
            for t in ptr.get("turn_idxs") or []:
                total += 1
                if c is not None and c < len(u["conversations"]) and t < len(u["conversations"][c]["messages"]):
                    out.append({"c": c, "m": t})
                else:
                    bad += 1
            m["evidence"] = out
    print(f"evidence pointers: {total}, out of range and dropped: {bad}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(Path.home() / "llm-personalization/personalize-annotation"))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "site/data/items.json"))
    a = ap.parse_args()
    src = Path(a.src)
    rows = {k[:8]: v for k, v in load_rows(src).items()}
    users = [to_user(i, *rows[p], p in SHARED) for i, p in enumerate(SHARED + UNIQUE)]
    data = {"version": "pilot_v0", "annotators": ANNOTATORS, "assignments": assign(users), "users": users}
    add_evidence(users, src)
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False))
    print(f"wrote {a.out}: {len(users)} users, {sum(len(u['memories']) for u in users)} memories")


if __name__ == "__main__":
    main()
