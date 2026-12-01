"""RQ1 analysis: does support breadth (how many conversations back a memory) predict human keep, within users?"""
import json, numpy as np, pandas as pd
import statsmodels.formula.api as smf
from sklearn.metrics import roc_auc_score
B = pd.read_csv("out/breadth.csv"); B["sims"] = B.sims.map(json.loads)
def feats(s):
    s = np.array(s); top = s.max(); srt = np.sort(s)[::-1]
    return pd.Series(dict(top=top, second=srt[1] if len(s) > 1 else 0,
                          n_close=int((s >= top - 0.05).sum()),          # conversations nearly as supportive as the best
                          n_abs=int((s >= 0.45).sum())))
B = B.join(B.sims.apply(feats))
B["multi"] = (B.n_close >= 2).astype(int)
X = pd.read_csv("joined.csv").merge(B.drop(columns="sims"), on=["uid","mid"])
print("memories supported by >=2 conversations (within 0.05 of best):", B.multi.mean().round(2))
print("\nkeep rate by multi:\n", X.groupby("multi").keep.agg(["mean","size"]).round(2))
print("\nkeep rate by top similarity tercile:\n", X.groupby(pd.qcut(X.top, 3)).keep.agg(["mean","size"]).round(2))
# within-user effects: logistic regression with user fixed effects (+ annotator)
for f in ["top", "second", "multi", "n_abs"]:
    r = smf.logit(f"keep ~ {f} + C(uid) + C(annotator)", X).fit(disp=0)
    print(f"within-user logit  {f:7s} coef {r.params[f]:+.2f}  p={r.pvalues[f]:.3f}")
# memory-level: majority label, within-user AUC averaged over users
Y = X.groupby(["uid","mid"]).agg(y=("keep", lambda v: int(v.mean() >= .5)), top=("top","first"), second=("second","first"), multi=("multi","first"), type=("type","first")).reset_index()
for f in ["top","second"]:
    aucs = [roc_auc_score(g.y, g[f]) for _, g in Y.groupby("uid") if g.y.nunique() == 2]
    print(f"mean within-user AUC of {f}: {np.mean(aucs):.2f} over {len(aucs)} users")
# does breadth explain human disagreement on shared users?
S = X[X.uid.isin(["U01","U02"])].pivot_table(index=["uid","mid"], columns="annotator", values="keep").dropna().join(B.set_index(["uid","mid"])[["top","multi"]])
S["disagree"] = (S.Yijun != S.Yuchen).astype(int)
print("\nshared: disagreement rate by multi:\n", S.groupby("multi").disagree.agg(["mean","size"]).round(2))
print("shared: mean top-sim, agree-keep / agree-drop / disagree:",
      S[(S.disagree==0)&(S.Yijun==1)].top.mean().round(3), S[(S.disagree==0)&(S.Yijun==0)].top.mean().round(3), S[S.disagree==1].top.mean().round(3))
X.to_csv("joined_scope.csv", index=False)
