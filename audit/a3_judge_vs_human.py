"""RQ2: LLM judge vs humans. Usage: python a3_judge_vs_human.py gemma4 [qwen35 ...]"""
import json, sys, numpy as np, pandas as pd
from a1_agreement_features import alpha_nominal
X = pd.read_csv("joined.csv")
H = X[["annotator","uid","mid","keep","verdict","grounding","type","ext_conf"]]
for tag in sys.argv[1:]:
    rows = [json.loads(l) for l in open(f"out/judge_{tag}.jsonl")]
    L = pd.DataFrame([dict(cond=r["cond"], uid=r["uid"], mid=r["mid"], lv=(r["parsed"] or {}).get("verdict"),
                           lg=(r["parsed"] or {}).get("grounding"), li=(r["parsed"] or {}).get("issues") or [],
                           finish=r["finish"]) for r in rows])
    L["lkeep"] = L.lv.ne("drop").astype(int)
    print(f"\n######## {tag}  (truncated: {(L.finish!='stop').sum()})")
    print("model keep rate over all 402:", L.groupby("cond").lkeep.mean().round(2).to_dict())
    for cond in ["full","blind"]:
        M = H.merge(L[L.cond==cond], on=["uid","mid"])
        print(f"\n[{cond}] model keep rate on human-judged: {M.lkeep.mean():.2f}  vs human {M.keep.mean():.2f}")
        for a,g in M.groupby("annotator"):
            p = list(zip(g.keep, g.lkeep)); pg = [x for x in zip(g.grounding, g.lg) if None not in x and x[0]==x[0]]
            print(f"  vs {a:7s} n={len(g)} keep agree {np.mean([x==y for x,y in p]):.2f} alpha {alpha_nominal(p):.2f} | grounding alpha {alpha_nominal(pg):.2f}")
        # confusion pooled
        print("  human(rows) x model(cols) keep:\n", pd.crosstab(M.keep, M.lkeep).to_string().replace("\n","\n   "))
        print("  model keep rate when humans DROP, by type:")
        print("  ", M[M.keep==0].groupby("type").lkeep.agg(["mean","size"]).round(2).to_string().replace("\n","\n   "))
    # shared items: does model side with one human? 3-way
    S = H[H.uid.isin(["U01","U02"])].pivot_table(index=["uid","mid"], columns="annotator", values="keep").dropna()
    S = S.join(L[L.cond=="full"].set_index(["uid","mid"]).lkeep)
    dis = S[S.Yijun != S.Yuchen]
    print(f"\n  on {len(dis)} human disagreements, model sides with Yijun {np.mean(dis.lkeep==dis.Yijun):.2f}; model keep rate there {dis.lkeep.mean():.2f}")
    # anchoring: correlation of model keep with ext_conf in full vs blind
    C = L.merge(X.drop_duplicates(['uid','mid'])[['uid','mid','ext_conf']], on=['uid','mid'])
    D = pd.read_json  # noqa
    import load; Mall = load.memories()
    C = L.merge(Mall[['uid','mid','ext_conf']], on=['uid','mid'])
    print("  corr(model keep, extractor conf) all 402:", C.groupby('cond').apply(lambda g: g.lkeep.corr(g.ext_conf)).round(2).to_dict())
    # full vs blind flips
    P = L.pivot_table(index=["uid","mid"], columns="cond", values="lkeep")
    print("  full vs blind verdict agreement:", (P.full==P.blind).mean().round(2), " keep full", P.full.mean().round(2), "blind", P.blind.mean().round(2))
    L.to_csv(f"out/judge_{tag}_flat.csv", index=False)
