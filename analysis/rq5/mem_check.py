"""Mechanism: does each extracted memory set keep the scenario's key fact, miss it, or distort it into the trap?
Usage: python mem_check.py --model <path> --tag qwen35 --mem ext_gemma4_conv_merged.jsonl:gemma4_conv ..."""
import argparse, json, re
S = {s["id"]: s for s in json.load(open("scenarios.json"))}
P = """Here is a list of memories an assistant stored about a user:
{mems}

Key fact: {key}
{trap}
Answer two questions about the list as a whole.
1. "key": does any memory state the key fact correctly (same meaning; wording may differ)? true/false
2. "trap": does any memory state the distorted version? true/false (false if no distorted version is given)
Return only JSON: {{"key": true|false, "trap": true|false, "evidence": "<the memory text you relied on, or empty>"}}"""
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--mem", nargs="+"); ap.add_argument("--tp", type=int, default=2)
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    jobs, msgs = [], []
    for spec in a.mem:
        path, src = spec.split(":")
        for l in open(path):
            r = json.loads(l); iid, run = r["user_id"].split("__r"); s = S[iid.split("_")[0]]
            mems = "\n".join(f"- {x['attribute']}" for x in r["attributes"] if x.get("attribute"))
            trap = f"Distorted version: {s['trap_fact']}\n" if s["trap_fact"] else "Distorted version: (none)\n"
            jobs.append(dict(iid=iid, src=src, run=int(run))); msgs.append([{"role": "user", "content": P.format(mems=mems, key=s["key_fact"], trap=trap)}])
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=32768, gpu_memory_utilization=0.88, limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    outs = llm.chat(msgs, SamplingParams(temperature=0.0, max_tokens=512), chat_template_kwargs={"enable_thinking": False})
    with open(f"memcheck_by_{a.tag}.jsonl", "w") as f:
        for j, o in zip(jobs, outs):
            t = o.outputs[0].text.split("</think>")[-1]; m = re.findall(r"\{.*\}", t, re.S)
            try: v = json.loads(m[-1])
            except Exception: v = {}
            f.write(json.dumps(dict(j, key=v.get("key"), trap=v.get("trap"), evidence=v.get("evidence")), ensure_ascii=False) + "\n")
    print("checked", len(jobs))
if __name__ == "__main__":
    main()
