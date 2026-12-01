"""RQ3: can cheap extractor-side signals filter bad memories? Leave-one-user-out logistic regression."""
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
X = pd.read_csv("joined.csv")
# majority over annotators per memory (ties -> keep) so each memory counts once
y = X.groupby(["uid","mid"]).keep.mean().ge(0.5).astype(int).rename("y")
F = X.drop_duplicates(["uid","mid"]).set_index(["uid","mid"])[["ext_conf","n_orig","hedged","type"]].join(y).reset_index()
F["log_orig"] = np.log1p(F.n_orig)
feats = {"confidence": ["ext_conf"], "recurrence": ["log_orig"], "type": None, "all": None}
D = pd.get_dummies(F[["ext_conf","log_orig","hedged","type"]], columns=["type"], dtype=float).assign(hedged=lambda d: d.hedged.astype(float))
cols = {"confidence": ["ext_conf"], "recurrence": ["log_orig"],
        "type+hedge": [c for c in D if c.startswith("type_")]+["hedged"], "all": list(D.columns)}
res = {}
for name, cs in cols.items():
    p = np.zeros(len(F))
    for u in F.uid.unique():
        tr, te = F.uid != u, F.uid == u
        m = LogisticRegression(max_iter=1000, C=1.0).fit(D.loc[tr, cs], F.y[tr]); p[te.values] = m.predict_proba(D.loc[te, cs])[:,1]
    res[name] = p; print(f"{name:11s} LOUO AUC {roc_auc_score(F.y, p):.3f}")
print("n memories", len(F), "base keep rate", F.y.mean().round(2))
p = res["all"]; o = np.argsort(p)
print("\nfilter by 'all' score: drop the lowest k%  ->  share of bad removed / share of good lost")
for k in [10,20,30,40,50]:
    n = int(len(F)*k/100); cut = o[:n]
    bad = (F.y.values[cut]==0).sum()/(F.y==0).sum(); good = (F.y.values[cut]==1).sum()/(F.y==1).sum()
    print(f"  {k:2d}%: bad removed {bad:.2f}, good lost {good:.2f}, precision of removed {(F.y.values[cut]==0).mean():.2f}")
# calibration of raw extractor confidence
print("\ncalibration: extractor confidence vs human keep rate"); print(F.groupby("ext_conf").y.agg(["mean","size"]).round(2))
pd.DataFrame({"uid":F.uid,"mid":F.mid,"y":F.y,"p_all":res["all"],"p_conf":res["confidence"]}).to_csv("out/filter_scores.csv",index=False)
