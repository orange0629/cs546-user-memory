"""RQ1: how many of the user's conversations support each memory? (embedding similarity, Qwen3-Embedding-0.6B)
Writes out/breadth.csv with per-memory similarity to every conversation of its user."""
import json, numpy as np, pandas as pd, load
from sentence_transformers import SentenceTransformer
m = SentenceTransformer("Qwen/Qwen3-Embedding-0.6B", device="cuda")
d = load.items(); rows = []
for u in d["users"]:
    docs = []
    for c in u["conversations"]:
        t = "\n".join(x["content"] for x in c["messages"] if x["role"] == "user")
        docs.append(t[:6000])   # user turns only: what the user revealed
    E = m.encode(docs, normalize_embeddings=True, batch_size=8)
    Q = m.encode([x["text"] for x in u["memories"]], prompt="Instruct: Given a statement about a user, retrieve the user's messages that support it\nQuery: ", normalize_embeddings=True)
    S = Q @ E.T
    for x, s in zip(u["memories"], S):
        rows.append(dict(uid=u["uid"], mid=x["id"], sims=json.dumps([round(float(v), 4) for v in s]), n_conv=len(docs)))
pd.DataFrame(rows).to_csv("out/breadth.csv", index=False); print("done", len(rows))
