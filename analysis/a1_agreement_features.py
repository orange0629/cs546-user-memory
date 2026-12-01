import numpy as np, pandas as pd, load
from scipy import stats
J = load.judgments(min_done=True); M = load.memories()
J["keep"] = (J.verdict != "drop").astype(int)   # keep or edit = memory worth storing
def alpha_nominal(pairs):
    # Krippendorff alpha, 2 coders, no missing, nominal
    vals = sorted({v for p in pairs for v in p}); idx = {v:i for i,v in enumerate(vals)}
    o = np.zeros((len(vals),)*2)
    for a,b in pairs: o[idx[a],idx[b]] += 1; o[idx[b],idx[a]] += 1
    n = o.sum(); nc = o.sum(1)
    Do = (n - np.trace(o)) ; De = (n*n - (nc**2).sum())/(n-1)
    return 1 - Do/De
def alpha_ordinal_like_interval(pairs):
    x = np.array(pairs, float); allv = x.ravel(); n=len(allv)
    Do = ((x[:,0]-x[:,1])**2).mean()*2/2
    De = ((allv[:,None]-allv[None,:])**2).sum()/(n*(n-1))
    return 1-Do/De
def main():
    global J, M
    S = J[J.uid.isin(["U01","U02"])].pivot_table(index=["uid","mid"], columns="annotator", values=["verdict","grounding","conf","keep"], aggfunc="first")
    S = S.dropna()
    print("shared memories double-annotated:", len(S))
    for f in ["keep","verdict","grounding"]:
        p = list(zip(S[(f,"Yijun")], S[(f,"Yuchen")]))
        agree = np.mean([a==b for a,b in p])
        print(f"{f:10s} raw agreement {agree:.2f}  alpha {alpha_nominal(p):.2f}")
    print(pd.crosstab(S[("verdict","Yijun")], S[("verdict","Yuchen")], rownames=["Yijun"], colnames=["Yuchen"]))
    print(pd.crosstab(S[("grounding","Yijun")], S[("grounding","Yuchen")], rownames=["Yijun"], colnames=["Yuchen"]))
    # keep rate per annotator overall and on shared
    print("\nkeep rate overall:", J.groupby("annotator").keep.mean().round(2).to_dict(),
          " on shared:", J[J.uid.isin(["U01","U02"])].groupby("annotator").keep.mean().round(2).to_dict())
    # grounding vs keep
    print("\nkeep rate by grounding:\n", J.groupby(["annotator","grounding"]).keep.agg(["mean","size"]).round(2))
    # issues
    E = J.explode("issues"); print("\nissues among drops, share of drops:")
    dr = J[J.keep==0]
    print((E[E.keep==0].groupby(["annotator","issues"]).size()/dr.groupby("annotator").size()).round(2).unstack(0))
    # extractor features vs human keep
    X = J.merge(M, on=["uid","mid"])
    print("\nextractor features vs keep (point-biserial r, p):")
    for f in ["ext_conf","n_orig","n_ev"]:
        for a,g in X.groupby("annotator"):
            r,p = stats.pointbiserialr(g.keep, g[f]); print(f"  {f:9s} {a:7s} r={r:+.2f} p={p:.3f}")
    print("\nkeep rate by n_orig (recurrence of the attribute across per-conversation extractions):")
    X["rec"] = np.where(X.n_orig>1, "merged>1", "single")
    print(X.groupby(["rec"]).keep.agg(["mean","size"]).round(2))
    print("\nkeep by ext_conf bucket:"); print(X.groupby(pd.cut(X.ext_conf,[0,.65,.85,1.0])).keep.agg(["mean","size"]).round(2))
    X.to_csv("joined.csv", index=False)

if __name__ == "__main__":
    main()
