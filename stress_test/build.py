"""RQ6: real WildChat histories (80 users from the PersonalBench pool). Writes histories.json and whole-history extractor input."""
import json
from pathlib import Path
src = Path.home() / "llm-personalization/personalize-annotation"
ids = set(json.load(open("pool_ids.json")))
H = {}
for fn in ["task1_items", "task4_items"]:
    for l in open(src / "data/extracted" / f"{fn}.jsonl"):
        r = json.loads(l)
        if r["source"] == "wildchat" and r["user_id"] in ids and r["user_id"] not in H:
            H[r["user_id"]] = [[{"role": m["role"], "content": m["content"] if m["role"] == "user" else m["content"][:2000]}
                                for m in c["conversation"]] for c in r["conversations"]]
H = {f"W{i:02d}": v for i, (k, v) in enumerate(sorted(H.items()))}
json.dump(H, open("histories.json", "w"), ensure_ascii=False)
with open("extract_input_user.jsonl", "w") as g:
    for wid, convs in H.items():
        flat = []
        for j, c in enumerate(convs):
            if j: flat.append({"role": "system", "content": f"--- NEW CONVERSATION {j + 1} ---"})
            flat += c
        for r in range(3):
            uid = f"{wid}__r{r}"
            g.write(json.dumps(dict(hashed_ip=uid, conversation_hash=[uid + "__all"], conversation=[flat], assistant_like_confidence=1.0), ensure_ascii=False) + "\n")
print(len(H), "histories")
