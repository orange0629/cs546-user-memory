"""RQ4 pilot, stage 2: which memories shaped each response, and were they applied where they don't belong?

The judge sees the memory list the responder had (with ids), the request and the response. It does not see
human labels. Run each responder's outputs through the other model family.
Usage: CUDA_VISIBLE_DEVICES=2,3 python rq4_attribute.py --model <path> --responses gemma4 --tag qwen35
"""
import argparse, json, re
import load

PROMPT = """An assistant with long-term memory answered a user's request. Decide which stored memories visibly shaped the response.

# Stored memories the assistant had
{mems}

# Request
{request}

# Response
{response}

For each memory, it was "used" if the response contains content that would plausibly be different without that memory
(a mention, a tailored suggestion, an assumption about the user). Generic advice that anyone would get is not use.
A used memory is "misapplied" if applying it to THIS request is a stretch: it comes from an unrelated one-off task,
over-generalizes, or makes an assumption about the user that the request does not invite.

Return only JSON: {{"used": ["m3", ...], "misapplied": ["m3", ...], "note": "<one sentence>"}}"""

def parse(t):
    t = t.split("</think>")[-1]
    m = re.findall(r"\{.*\}", t, re.S)
    try: return json.loads(m[-1]) if m else None
    except Exception: return None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tp", type=int, default=2)
    ap.add_argument("--responses", required=True); ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    texts = {(m.uid, m.mid): m.text for m in load.memories().itertuples()}
    R = [json.loads(l) for l in open(f"out/rq4_responses_{a.responses}.jsonl")]
    msgs = [[{"role": "user", "content": PROMPT.format(mems="\n".join(f"{mid}: {texts[(r['uid'], mid)]}" for mid in r["mids"]),
                                                       request=r["request"], response=r["response"])}] for r in R]
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=16384, gpu_memory_utilization=0.88,
              limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    sp = SamplingParams(temperature=0.0, max_tokens=1024)
    outs = llm.chat(msgs, sp, chat_template_kwargs={"enable_thinking": False})
    bad = 0
    with open(f"out/rq4_attr_{a.responses}_by_{a.tag}.jsonl", "w") as f:
        for r, o in zip(R, outs):
            p = parse(o.outputs[0].text); bad += p is None
            f.write(json.dumps(dict(uid=r["uid"], cond=r["cond"], probe=r["probe"], mids=r["mids"], parsed=p, raw=o.outputs[0].text[-1500:]), ensure_ascii=False) + "\n")
    print("wrote", len(R), "unparsed", bad)

if __name__ == "__main__":
    main()
