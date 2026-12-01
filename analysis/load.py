"""Flatten items + annotations into one row per (annotator, memory)."""
import json
from pathlib import Path
import pandas as pd
SITE = Path(__file__).resolve().parent.parent / "annotation/site/data"
def items():
    return json.loads((SITE / "items.json").read_text())
def memories():
    d = items(); rows = []
    for u in d["users"]:
        for m in u["memories"]:
            convs = {e["c"] for e in m["evidence"]}
            rows.append(dict(uid=u["uid"], mid=m["id"], text=m["text"], reason=m["reason"], ext_conf=m["confidence"],
                             n_orig=len(m["originals"]), n_ev=len(m["evidence"]),
                             ev_conv=next(iter(convs)) if convs else None, n_convs_user=len(u["conversations"])))
    return pd.DataFrame(rows)
def judgments(min_done=False):
    rows = []
    for f in sorted((SITE / "annotations").glob("*.json")):
        for uid, r in json.loads(f.read_text()).items():
            if min_done and not r.get("done"): continue
            for mid, j in (r.get("judgments") or {}).items():
                if not j.get("verdict"): continue
                rows.append(dict(annotator=f.stem, uid=uid, mid=mid, verdict=j["verdict"], grounding=j.get("grounding"),
                                 conf=int(j["conf"]) if j.get("conf") else None, issues=j.get("issues") or [],
                                 rewrite=j.get("rewrite") or "", note=j.get("note") or ""))
    return pd.DataFrame(rows)
