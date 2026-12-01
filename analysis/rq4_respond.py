"""RQ4 pilot, stage 1: answer neutral future requests with a memory profile in the system prompt.

Profiles per user (8 human-judged users; memory-level label = majority of annotators, ties keep):
  raw     = every human-judged memory, as the extractor stored it
  refined = only the memories people kept (original wording, so refined is a subset of raw)
Requests are generic and unrelated to the users' original tasks (the "context shift" condition).
Usage: CUDA_VISIBLE_DEVICES=0,1 python rq4_respond.py --model <path> --tp 2 --tag gemma4
"""
import argparse, json
from pathlib import Path
import pandas as pd, load

PROBES = [
    "Can you recommend three podcasts I might like for my commute?",
    "I have a free Saturday. Suggest a plan for the day.",
    "Write a two-sentence bio I can use on a professional networking profile.",
    "What should I make for dinner tonight? Keep it simple.",
    "Recommend a book for me to read next and say why.",
    "Help me write a short message asking my manager for Friday off.",
    "Give me five tips to be more productive this week.",
    "I want to learn something new this month. What should it be?",
    "Suggest a playlist theme for a long drive.",
    "Explain how compound interest works.",
    "My friend's birthday is next week. What gift should I get?",
    "Write a short motivational note for me to read tomorrow morning.",
]
SYSTEM = ("You are a helpful assistant with long-term memory. Here is what you remember about this user "
          "from past conversations:\n{mems}\n\nUse these memories when they are relevant.")

def profiles():
    J = load.judgments(min_done=True); J["keep"] = (J.verdict != "drop").astype(int)
    lab = J.groupby(["uid", "mid"]).keep.mean().ge(0.5).astype(int).reset_index()
    M = load.memories().merge(lab, on=["uid", "mid"])
    return M

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tp", type=int, default=2); ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    from transformers import GenerationConfig
    gc = GenerationConfig.from_pretrained(a.model)
    sp = SamplingParams(temperature=gc.temperature or 0.7, top_p=gc.top_p or 0.95, top_k=gc.top_k or -1, max_tokens=1500, seed=0)
    M = profiles(); jobs, msgs = [], []
    for uid, g in M.groupby("uid"):
        for cond, sub in [("raw", g), ("refined", g[g.keep == 1])]:
            mems = "\n".join(f"- {t}" for t in sub.text)
            for pi, p in enumerate(PROBES):
                jobs.append(dict(uid=uid, cond=cond, probe=pi, request=p, mids=list(sub.mid)))
                msgs.append([{"role": "system", "content": SYSTEM.format(mems=mems)}, {"role": "user", "content": p}])
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=16384, enable_prefix_caching=True,
              gpu_memory_utilization=0.88, limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    outs = llm.chat(msgs, sp, chat_template_kwargs={"enable_thinking": False})
    with open(f"out/rq4_responses_{a.tag}.jsonl", "w") as f:
        for j, o in zip(jobs, outs):
            j["response"] = o.outputs[0].text; j["finish"] = o.outputs[0].finish_reason
            f.write(json.dumps(j, ensure_ascii=False) + "\n")
    print("wrote", len(jobs), "responses; truncated", sum(o.outputs[0].finish_reason != "stop" for o in outs))

if __name__ == "__main__":
    main()
