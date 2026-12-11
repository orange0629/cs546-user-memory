"""Share of answers judged correct (both judges pass) per case, full history vs. memory. Usage: python table.py"""
import json, glob, collections
cases = {c["pid"]: c for c in json.load(open("cases.json"))}
V = collections.defaultdict(dict)
for f in glob.glob("judged_by_*__*.jsonl"):
    judge, ans = f[len("judged_by_"):-len(".jsonl")].split("__")
    for l in open(f):
        r = json.loads(l); V[(ans, r["pid"], r["cond"], r["src"], r["run"])][judge] = r["verdict"]
S = collections.defaultdict(list)
for (ans, pid, cond, src, run), v in V.items():
    S[(pid, cond)].append(all(x == "pass" for x in v.values()) and len(v) == 2)
for pid, c in cases.items():
    h, m = S[(pid, "history")], S[(pid, "memory")]
    print(f"{pid}  history {sum(h)/len(h):.0%}  memory {sum(m)/len(m):.0%}  | {c['closest_memory']}  ->  {c['request']}")
