"""LLM-as-judge on the pilot memories, with the same guideline and view the human annotators had.

One request per memory; the history prefix is shared per user (vLLM prefix caching).
Conditions: `full` = history + extractor reason/confidence/evidence (what humans saw);
            `blind` = history only, no extractor reason/confidence/evidence.
Usage: CUDA_VISIBLE_DEVICES=0,1 python llm_judge.py --model <hf path> --tp 2 --tag gemma4
"""
import argparse, json, os, re
from pathlib import Path
import load

GUIDE = (Path(__file__).parent / "judge_guideline.txt").read_text()
SCHEMA = '''Return only a JSON object, no other text:
{"rationale": "<2-4 sentences: which user turns support it, and whether the scope is right>",
 "grounding": "stated" | "inferred" | "none",
 "issues": [zero or more of "unsupported","speculative","overgeneral","missing_qual","transient","not_user","not_useful","duplicate","conflated","vague","sensitive"],
 "verdict": "keep" | "edit" | "drop",
 "rewrite": "<fixed memory if verdict is edit, else empty>"}'''

def render_history(u, max_asst=1500):
    out = []
    for ci, c in enumerate(u["conversations"]):
        out.append(f"=== Conversation {ci}" + (f" ({c['ts']})" if c.get("ts") else "") + " ===")
        for mi, m in enumerate(c["messages"]):
            t = m["content"]
            if m["role"] == "assistant" and len(t) > max_asst:   # humans saw assistant turns collapsed
                t = t[:max_asst] + " […truncated]"
            out.append(f"[c{ci}.t{mi}] {m['role'].upper()}: {t}")
    return "\n".join(out)

def build(u, m, cond):
    others = "\n".join(f"- {x['id']}: {x['text']}" for x in u["memories"])
    s = (f"You are annotating memories that an extractor produced about one WildChat user.\n\n# Guideline\n{GUIDE}\n\n"
         f"# The user's conversation history\n{render_history(u)}\n\n# All memories extracted for this user (for duplicate checks)\n{others}\n\n")
    s += f"# Memory to judge\n{m['id']}: {m['text']}\n"
    if cond == "full":
        s += f"Extractor's reason: {m['reason']}\nExtractor's confidence: {m['confidence']:.2f}"
        if len(m["originals"]) > 1: s += f" (merged from {len(m['originals'])} raw attributes)"
        s += "\nExtractor's evidence: " + ("; ".join(f"c{e['c']}.t{e['m']}" for e in m["evidence"]) or "none") + "\n"
    return s + "\n" + SCHEMA

def parse(txt):
    txt = txt.split("</think>")[-1]   # Qwen's template opens <think> in the prompt, so only the closing tag appears
    mm = re.findall(r"\{.*\}", txt, flags=re.S)
    if not mm: return None
    try: return json.loads(mm[-1])
    except Exception:
        try: return json.loads(re.search(r"\{.*?\"rewrite\".*?\}", mm[-1], re.S).group(0))
        except Exception: return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--tp", type=int, default=1); ap.add_argument("--conds", default="full,blind")
    ap.add_argument("--max_tokens", type=int, default=8192); ap.add_argument("--max_len", type=int, default=40960); ap.add_argument("--think", action="store_true"); ap.add_argument("--uids", default="")
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    from transformers import GenerationConfig
    gc = GenerationConfig.from_pretrained(a.model)
    sp = SamplingParams(temperature=gc.temperature or 0.7, top_p=gc.top_p or 0.95, top_k=gc.top_k or -1,
                        max_tokens=a.max_tokens, seed=0)
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=a.max_len, enable_prefix_caching=True,
              gpu_memory_utilization=0.88, limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    d = load.items(); jobs, msgs = [], []
    for cond in a.conds.split(","):
        for u in d["users"]:
            if a.uids and u["uid"] not in a.uids.split(","): continue
            for m in u["memories"]:
                jobs.append((cond, u["uid"], m["id"])); msgs.append([{"role": "user", "content": build(u, m, cond)}])
    kw = {"chat_template_kwargs": {"enable_thinking": a.think}}
    outs = llm.chat(msgs, sp, **kw)
    path = Path(f"out/judge_{a.tag}.jsonl"); path.parent.mkdir(exist_ok=True)
    bad = 0
    with path.open("w") as f:
        for (cond, uid, mid), o in zip(jobs, outs):
            txt = o.outputs[0].text; j = parse(txt); bad += j is None
            f.write(json.dumps(dict(cond=cond, uid=uid, mid=mid, parsed=j, finish=o.outputs[0].finish_reason,
                                    n_tok=len(o.outputs[0].token_ids), raw=txt[-3000:]), ensure_ascii=False) + "\n")
    print(f"wrote {path}: {len(jobs)} judgments, unparsed {bad}")

if __name__ == "__main__":
    main()
