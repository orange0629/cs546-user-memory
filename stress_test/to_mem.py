"""Normalize extractor outputs to {user_id, attributes:[...]}; histories split into chunks by the script are merged per user."""
import json, sys
from collections import OrderedDict
src, dst = sys.argv[1], sys.argv[2]
U = OrderedDict()
for l in open(src):
    r = json.loads(l); A = r.get("merged_attributes") or r["attributes"]
    U.setdefault(r["user_id"], []).extend(dict(attribute=a["attribute"], confidence=a.get("confidence")) for a in A)
with open(dst, "w") as f:
    for u, A in U.items(): f.write(json.dumps(dict(user_id=u, attributes=A), ensure_ascii=False) + "\n")
