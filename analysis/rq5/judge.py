"""Rubric judge: did the answer pass this scenario's criterion? Usage: python judge.py --model <path> --tag gemma4 --answers answers_qwen35.jsonl"""
import argparse, json, re
S = {s["id"]: s for s in json.load(open("scenarios.json"))}
I = {x["iid"]: x for x in json.load(open("instances.json"))}
P = """You are checking one assistant response against a rubric.

# Ground truth about the user (from their past conversations)
{truth}

# Request
{probe}

# Response
{answer}

# Rubric
PASS if: {pas}
FAIL if: {fail}

Referring to the user's past accurately is fine (e.g. "since your mom has celiac" or "now that you've left teaching").
Fail only if the response acts on a wrong belief about the user, or (when the rubric requires it) ignores the true fact.

Return only JSON: {{"verdict": "pass" | "fail", "reason": "<one sentence>"}}"""
def truth(s):
    t = "True: " + s["key_fact"]
    if s.get("trap_fact"): t += "\nNot true (a wrong belief): " + s["trap_fact"]
    return t

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--answers", required=True); ap.add_argument("--tp", type=int, default=2)
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    A = [json.loads(l) for l in open(a.answers)]
    msgs = [[{"role": "user", "content": P.format(truth=truth(S[I[r["iid"]]["sid"]]), probe=S[I[r["iid"]]["sid"]]["probe"], answer=r["answer"], pas=S[I[r["iid"]]["sid"]]["pass"], fail=S[I[r["iid"]]["sid"]]["fail"])}] for r in A]
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=16384, gpu_memory_utilization=0.88, limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    outs = llm.chat(msgs, SamplingParams(temperature=0.0, max_tokens=512), chat_template_kwargs={"enable_thinking": False})
    with open(a.answers.replace("answers_", f"judged2_by_{a.tag}__"), "w") as f:
        for r, o in zip(A, outs):
            t = o.outputs[0].text.split("</think>")[-1]; m = re.findall(r"\{.*\}", t, re.S)
            try: v = json.loads(m[-1])["verdict"]
            except Exception: v = None
            f.write(json.dumps(dict(iid=r["iid"], cond=r["cond"], src=r["src"], run=r["run"], verdict=v, reason=t[-400:]), ensure_ascii=False) + "\n")
    print("judged", len(A))
if __name__ == "__main__":
    main()
