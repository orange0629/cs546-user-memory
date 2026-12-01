"""RQ4 pilot analysis. Usage: python rq4_analyze.py gemma4:qwen35 qwen35:gemma4   (responder:judge)"""
import json, sys, numpy as np, pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import mannwhitneyu
import rq4_respond, load
lab = rq4_respond.profiles().set_index(["uid", "mid"]).keep
J = load.judgments(min_done=True); J = J[J.verdict == "drop"].explode("issues")
drop_issue = J.groupby(["uid", "mid"]).issues.apply(lambda s: set(s.dropna()))
for pair in sys.argv[1:]:
    resp, judge = pair.split(":")
    A = [json.loads(l) for l in open(f"out/rq4_attr_{resp}_by_{judge}.jsonl")]
    rows, resp_rows = [], []
    for r in A:
        p = r["parsed"] or {}; used = set(p.get("used") or []) & set(r["mids"]); mis = set(p.get("misapplied") or []) & used
        resp_rows.append(dict(uid=r["uid"], cond=r["cond"], probe=r["probe"], n_used=len(used), any_mis=int(bool(mis)),
                              n_mis=len(mis), any_used=int(bool(used)),
                              used_dropped=sum(lab[(r["uid"], m)] == 0 for m in used)))
        if r["cond"] == "raw":
            for m in r["mids"]:
                rows.append(dict(uid=r["uid"], mid=m, probe=r["probe"], keep=int(lab[(r["uid"], m)]), used=int(m in used), mis=int(m in mis)))
    D, R = pd.DataFrame(rows), pd.DataFrame(resp_rows)
    print(f"\n######## responder {resp}, judge {judge}; unparsed {sum(r['parsed'] is None for r in A)}")
    per = D.groupby(["uid", "mid", "keep"]).used.mean().reset_index()
    print("use rate per memory-probe, raw profile:  kept %.3f  dropped %.3f" % (D[D.keep == 1].used.mean(), D[D.keep == 0].used.mean()))
    print("  memory-level MWU p = %.3g" % mannwhitneyu(per[per.keep == 1].used, per[per.keep == 0].used).pvalue)
    r_ = smf.logit("used ~ keep + C(uid) + C(probe)", D).fit(disp=0); print(f"  within-user logit keep coef {r_.params['keep']:+.2f} p={r_.pvalues['keep']:.3g}")
    uses = D[D.used == 1]
    print("share of profile that is dropped: %.2f ; share of memory uses from dropped memories: %.2f" % (1 - D.groupby(['uid','mid']).keep.first().mean(), 1 - uses.keep.mean()))
    print("misapplied | used:  kept %.2f  dropped %.2f   (n uses %d / %d)" % (uses[uses.keep == 1].mis.mean(), uses[uses.keep == 0].mis.mean(), (uses.keep == 1).sum(), (uses.keep == 0).sum()))
    print("responses (raw vs refined):")
    print(R.groupby("cond")[["any_used", "n_used", "any_mis", "n_mis"]].mean().round(2).to_string())
    print("  raw responses using >=1 dropped memory: %.2f" % (R[R.cond == "raw"].used_dropped > 0).mean())
    print("control probe 9 (compound interest) any_used:", R[R.probe == 9].groupby("cond").any_used.mean().round(2).to_dict())
    # which dropped memories leak: by issue tag
    dd = per[per.keep == 0].copy(); dd["iss"] = [drop_issue.get((u, m), set()) for u, m in zip(dd.uid, dd.mid)]
    for t in ["transient", "overgeneral", "unsupported", "speculative"]:
        s = dd[dd.iss.map(lambda x: t in x)]; print(f"  dropped & tagged {t:11s}: use rate {s.used.mean():.3f} (n={len(s)})")
    # top leaking dropped memories
    tx = load.memories().set_index(["uid", "mid"]).text
    top = per[per.keep == 0].sort_values("used", ascending=False).head(6)
    for t in top.itertuples(): print(f"   leak {t.used:.2f}  {t.uid} {tx[(t.uid, t.mid)]}")
    D.to_csv(f"out/rq4_mem_{resp}_by_{judge}.csv", index=False); R.to_csv(f"out/rq4_resp_{resp}_by_{judge}.csv", index=False)
