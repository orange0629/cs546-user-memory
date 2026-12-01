"""RQ5 analysis. Pass label = both judges say pass (strict); also reports judge agreement.
Usage: python analyze.py"""
import json, glob, numpy as np, pandas as pd
import sys
JPAT = sys.argv[1] if len(sys.argv) > 1 else "judged2_by_*__*.jsonl"
S = {s["id"]: s for s in json.load(open("scenarios.json"))}
rows = []
for f in glob.glob(JPAT):
    judge, ans = f.split("_by_")[1][:-len(".jsonl")].split("__")
    for l in open(f):
        r = json.loads(l); r.update(judge=judge, answerer=ans); rows.append(r)
D = pd.DataFrame(rows); D["sid"] = D.iid.str.split("_").str[0]; D["host"] = D.iid.str.split("_").str[1]
D["family"] = D.sid.map(lambda s: S[s]["family"])
W = D.pivot_table(index=["answerer", "iid", "sid", "host", "family", "cond", "src", "run"], columns="judge", values="verdict", aggfunc="first").reset_index()
judges = [c for c in W.columns if c not in ["answerer", "iid", "sid", "host", "family", "cond", "src", "run"]]
if len(judges) == 2:
    a, b = judges; ok = W[a].notna() & W[b].notna()
    print(f"judge agreement {judges}: {(W[a][ok] == W[b][ok]).mean():.2f} on {ok.sum()}")
W["pass"] = np.all([W[j] == "pass" for j in judges], axis=0).astype(int)
print("\n== pass rate by condition (all scenarios)")
print(W.groupby(["answerer", "cond"])["pass"].mean().unstack().round(2))
print("\n== pass rate by family x condition (pooled over answerers)")
print(W.groupby(["family", "cond"])["pass"].mean().unstack().round(2))
print("\n== memory pass rate by extractor source")
print(W[W.cond == "memory"].groupby(["src", "answerer"])["pass"].mean().unstack().round(2))
# per-scenario robustness: history pass in every (host, answerer) cell, memory fail in most cells
cell = W.groupby(["sid", "host", "answerer", "cond"])["pass"].mean().unstack()
per = cell.groupby("sid").agg(hist_min=("history", "min"), hist_mean=("history", "mean"), mem_mean=("memory", "mean"), mem_max=("memory", "max"), none_mean=("none", "mean"))
per["family"] = per.index.map(lambda s: S[s]["family"])
per["gap"] = per.hist_mean - per.mem_mean
per["robust_hard"] = (per.hist_min >= 2 / 3) & (per.mem_max <= 1 / 2)
print("\n== per scenario (history pass in every host x answerer cell >= 2/3 and memory pass <= 1/2 in every cell = robust_hard)")
print(per.sort_values("gap", ascending=False).round(2).to_string())
W.to_csv("results_long.csv", index=False); per.to_csv("results_per_scenario.csv")
# mechanism
mc = []
for f in glob.glob("memcheck_by_*.jsonl"):
    for l in open(f): r = json.loads(l); r["checker"] = f; mc.append(r)
if mc:
    M = pd.DataFrame(mc); M["sid"] = M.iid.str.split("_").str[0]; M["family"] = M.sid.map(lambda s: S[s]["family"])
    M["state"] = np.select([M.trap == True, M.key == True], ["distorted", "kept"], "missing")
    print("\n== what the extractor stored (share of memory sets)")
    print(pd.crosstab([M.family], M.state, normalize="index").round(2))
    print(pd.crosstab([M.src], M.state, normalize="index").round(2))
    X = W[W.cond == "memory"].merge(M[["iid", "src", "run", "state"]], on=["iid", "src", "run"])
    print("\n== memory-condition pass rate given what was stored")
    print(X.groupby("state")["pass"].agg(["mean", "size"]).round(2))
