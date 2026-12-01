"""Insert each scenario's seed conversation(s) into 2 real host histories; write extractor input (3 copies each)."""
import json, sys
sys.path.insert(0, "..")
import load
S = json.load(open("scenarios.json"))
users = {u["uid"]: u for u in load.items()["users"]}
HOSTS = ["U05", "U08", "U09", "U11", "U13", "U14", "U15", "U03"]   # histories under ~15k tokens
def conv(turns): return [{"role": r, "content": t} for r, t in turns]
inst = []
for i, s in enumerate(S):
    for host in [HOSTS[i % 8], HOSTS[(i + 3) % 8]]:
        H = [[{"role": m["role"], "content": m["content"]} for m in c["messages"]] for c in users[host]["conversations"]]
        seeds = [conv(x) for x in s["seed"]]
        if s.get("order") == "first_and_last":
            convs = [seeds[0]] + H + [seeds[1]]; seed_pos = [0, len(convs) - 1]
        else:
            k = len(H) // 2; convs = H[:k] + seeds + H[k:]; seed_pos = list(range(k, k + len(seeds)))
        inst.append(dict(iid=f"{s['id']}_{host}", sid=s["id"], host=host, convs=convs, seed_pos=seed_pos))
json.dump(inst, open("instances.json", "w"), ensure_ascii=False)
with open("extract_input.jsonl", "w") as f:
    for x in inst:
        for r in range(3):
            f.write(json.dumps(dict(hashed_ip=f"{x['iid']}__r{r}", conversation_hash=[f"{x['iid']}__r{r}__c{j}" for j in range(len(x["convs"]))],
                                    conversation=x["convs"], assistant_like_confidence=1.0), ensure_ascii=False) + "\n")
print(len(inst), "instances,", 3 * len(inst), "extractor rows")
