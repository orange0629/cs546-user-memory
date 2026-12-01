"""Normalize extractor outputs to {user_id, attributes:[{attribute, confidence}]}.
merged per-conversation output -> merged_attributes; per-user output -> attributes as is."""
import json, sys
src, dst = sys.argv[1], sys.argv[2]
with open(dst, "w") as f:
    for l in open(src):
        r = json.loads(l); A = r.get("merged_attributes") or r["attributes"]
        f.write(json.dumps(dict(user_id=r["user_id"], attributes=[dict(attribute=a["attribute"], confidence=a.get("confidence")) for a in A]), ensure_ascii=False) + "\n")
