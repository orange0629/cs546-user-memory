#!/usr/bin/env python3
"""Merge annotation folders from several site deployments into one.

Each folder holds <Annotator>.json = {history_uid: record}. For every (annotator, uid) the record with the
latest `updated_at` wins. Prints where each kept record came from.

Usage: python merge_annotations.py OUT_DIR SRC_DIR [SRC_DIR ...]
"""
import json
import sys
from pathlib import Path


def main():
    out, srcs = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
    merged, origin = {}, {}
    for src in srcs:
        for f in sorted(src.glob("*.json")):
            name = f.stem
            for uid, rec in json.loads(f.read_text()).items():
                cur = merged.setdefault(name, {}).get(uid)
                if cur is None or (rec.get("updated_at") or "") > (cur.get("updated_at") or ""):
                    merged[name][uid] = rec
                    origin[(name, uid)] = src
    out.mkdir(parents=True, exist_ok=True)
    for name, recs in merged.items():
        recs = dict(sorted(recs.items()))
        (out / f"{name}.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1))
    for (name, uid), src in sorted(origin.items()):
        r = merged[name][uid]
        k = sum(1 for j in (r.get("judgments") or {}).values() if j.get("verdict"))
        print(f"{name:9s} {uid}  {k:3d} judged  done={bool(r.get('done'))!s:5s}  {r.get('updated_at')}  <- {src}")


if __name__ == "__main__":
    main()
