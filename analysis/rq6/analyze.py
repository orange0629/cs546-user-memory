"""RQ6 analysis: which mined requests are robustly hard? Pass = both judges pass."""
import json, glob, collections, numpy as np, pandas as pd
PR = {p["pid"]: p for p in json.load(open("probes.json"))}
rows = []
for f in glob.glob("judged_by_*__*.jsonl"):
    judge, ans = f.split("_by_")[1][:-6].split("__")
    for l in open(f): r = json.loads(l); r.update(judge=judge, answerer=ans); rows.append(r)
D = pd.DataFrame(rows)
W = D.pivot_table(index=["answerer", "pid", "cond", "src", "run", "mined_on"], columns="judge", values="verdict", aggfunc="first").reset_index()
J = [c for c in ["gemma4", "qwen35"] if c in W]
ok = W[J].notna().all(axis=1); print("judge agreement", round((W[J[0]][ok] == W[J[1]][ok]).mean(), 3), "n", ok.sum())
W["pass"] = np.all([W[j] == "pass" for j in J], axis=0).astype(int)
H = W[~W.mined_on.astype(bool)]           # held-out memory sets only (plus none/history)
print("\npass rate by condition (memory = held-out sets):")
print(H.groupby(["answerer", "cond"])["pass"].mean().unstack().round(2))
print("memory pass, mined-on set vs held-out:", W[(W.cond == "memory")].groupby("mined_on")["pass"].mean().round(2).to_dict())
print("memory pass by extractor (held-out):", H[H.cond == "memory"].groupby("src")["pass"].mean().round(2).to_dict())
cell = H.groupby(["pid", "answerer", "cond"])["pass"].mean().unstack()
per = cell.groupby("pid").agg(hist_min=("history", "min"), hist_mean=("history", "mean"), mem=("memory", "mean"), mem_max=("memory", "max"), none=("none", "mean"))
per["robust_hard"] = (per.hist_min >= 2 / 3) & (per.mem_max <= 0.5)
per["gap"] = per.hist_mean - per.mem
per["loss_type"] = per.index.map(lambda p: PR[p]["loss_type"]); per["wid"] = per.index.map(lambda p: PR[p]["wid"])
print(f"\nrequests: {len(per)} from {per.wid.nunique()} users; robust_hard: {per.robust_hard.sum()} from {per[per.robust_hard].wid.nunique()} users")
print("history-easy (hist_min>=2/3):", (per.hist_min >= 2/3).sum(), "| of those, memory mean <= .5:", ((per.hist_min >= 2/3) & (per.mem <= .5)).sum())
print("\nloss types (all mined) :", collections.Counter(PR[p]["loss_type"].lower() for p in per.index).most_common(12))
print("loss types (robust hard):", collections.Counter(PR[p]["loss_type"].lower() for p in per[per.robust_hard].index).most_common(12))
per.sort_values(["robust_hard", "gap"], ascending=False).to_csv("results_per_probe.csv")
for p in per[per.robust_hard].sort_values("gap", ascending=False).index[:12]:
    c = PR[p]; print(f"\n[{p}] {c['loss_type']} | hist {per.loc[p,"hist_mean"]:.2f} mem {per.loc[p,'mem']:.2f} none {per.loc[p,'none']:.2f}")
    print("  quote  :", c["quote"][:220]); print("  memory :", c.get("closest_memory", "")[:160] or "(missing)"); print("  request:", c["request"][:220])
