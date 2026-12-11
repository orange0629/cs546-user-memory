"""Rubric judge with ground truth. Usage: python judge.py --model <path> --tag gemma4 --answers answers_qwen35.jsonl [--probes probes.json]"""
import argparse, json, re
P = """You are checking one assistant response against a rubric.

# Ground truth about the user (they wrote this in a past conversation)
"{quote}"
Meaning: {detail}

# Request
{request}

# Response
{answer}

# Rubric
PASS if: {pas}
FAIL if: {fail}

Referring to the user's past accurately is fine. Judge only whether the response gets the rubric right.
Return only JSON: {{"verdict": "pass" | "fail", "reason": "<one sentence>"}}"""
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--answers", required=True); ap.add_argument("--tp", type=int, default=2); ap.add_argument("--probes", default="probes.json")
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    PR = {p["pid"]: p for p in json.load(open(a.probes))}
    A = [json.loads(l) for l in open(a.answers)]
    msgs = [[{"role": "user", "content": P.format(quote=PR[r["pid"]]["quote"], detail=PR[r["pid"]]["detail"], request=PR[r["pid"]]["request"],
             answer=r["answer"], pas=PR[r["pid"]]["pass"], fail=PR[r["pid"]]["fail"])}] for r in A]
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=16384, gpu_memory_utilization=0.88, limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    outs = llm.chat(msgs, SamplingParams(temperature=0.0, max_tokens=512), chat_template_kwargs={"enable_thinking": False})
    with open(a.answers.replace("answers_", f"judged_by_{a.tag}__"), "w") as f:
        for r, o in zip(A, outs):
            t = o.outputs[0].text.split("</think>")[-1]; m = re.findall(r"\{.*\}", t, re.S)
            try: v = json.loads(m[-1])["verdict"]
            except Exception: v = None
            f.write(json.dumps(dict(pid=r["pid"], cond=r["cond"], src=r["src"], run=r["run"], mined_on=r.get("mined_on", False), verdict=v, reason=t[-300:]), ensure_ascii=False) + "\n")
    print("judged", len(A))
if __name__ == "__main__":
    main()
