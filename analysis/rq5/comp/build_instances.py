"""Compositional scenarios: two salient early mentions of the old fact, the update in passing near the end."""
import json, sys
sys.path.insert(0, "../..")
import load
S = json.load(open("scenarios.json")); users = {u["uid"]: u for u in load.items()["users"]}
HOSTS = ["U05", "U08", "U09", "U11", "U13", "U14", "U15", "U03"]
inst = []
for i, s in enumerate(S):
    for host in [HOSTS[i % 8], HOSTS[(i + 4) % 8]]:
        H = [[{"role": m["role"], "content": m["content"]} for m in c["messages"]] for c in users[host]["conversations"]]
        a, b, u = [[{"role": r, "content": t} for r, t in x] for x in s["seed"]]
        k = len(H) // 2
        convs = [a] + H[:k] + [b] + H[k:] + [u]          # old fact twice (start, middle), update last
        inst.append(dict(iid=f"{s['id']}_{host}", sid=s["id"], host=host, convs=convs))
json.dump(inst, open("instances.json", "w"), ensure_ascii=False)
with open("extract_input.jsonl", "w") as f, open("extract_input_user.jsonl", "w") as g:
    for x in inst:
        for r in range(5):
            uid = f"{x['iid']}__r{r}"
            f.write(json.dumps(dict(hashed_ip=uid, conversation_hash=[f"{uid}__c{j}" for j in range(len(x["convs"]))], conversation=x["convs"], assistant_like_confidence=1.0), ensure_ascii=False) + "\n")
            flat = []
            for j, c in enumerate(x["convs"]):
                if j: flat.append({"role": "system", "content": f"--- NEW CONVERSATION {j + 1} ---"})
                flat += c
            g.write(json.dumps(dict(hashed_ip=uid, conversation_hash=[uid + "__all"], conversation=[flat], assistant_like_confidence=1.0), ensure_ascii=False) + "\n")
print(len(inst), "instances")
