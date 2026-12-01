"""Mine probes from real histories: details the user stated that the extracted memory loses, and a later request
whose right answer depends on that detail. Mining uses ONE memory set (gemma4 run 0); evaluation uses the others.
Usage: CUDA_VISIBLE_DEVICES=0,1 python mine.py --model <qwen path> --tp 2"""
import argparse, json, re

PROMPT = """You are building a test set for long-term memory in AI assistants.

An assistant cannot keep a user's full chat history, so a memory extractor compresses it into a short list of memories
BEFORE knowing what the user will ask later. Some details get lost or flattened. We want cases where:
- the user really wrote the detail (quote it exactly from a USER turn),
- the detail is a stable fact, constraint or preference about the user or their life. It never changes over time.
  (Not a fact that is later updated; not a persona or role the user asked the assistant to play; not fiction or a story
  character; not a fact only about pasted content the user is editing for someone else.)
- the memory list below does not preserve it: missing entirely, or flattened (less specific, wrong scope, an exception
  or condition dropped, attached to the wrong person, a number or unit lost),
- there is a plausible future request from this user whose correct answer DEPENDS on the exact detail, so that
  (a) someone who read the full history would clearly know the right answer, and
  (b) an assistant that only has the memory list would likely give a different, wrong answer,
  and (c) there is no safe default: a generic answer without the detail is also wrong or clearly worse.
  The request must not mention or hint at the detail.

# Full chat history (assistant turns shortened)
{hist}

# The memory list the extractor produced
{mems}

Find up to 4 such cases. Prefer cases that differ from each other in kind (what was lost and how). If there are no
good cases, return an empty list. Quality over quantity: every case must satisfy all conditions above.

Return only JSON:
{{"cases": [{{
  "quote": "<exact text copied from one USER turn>",
  "turn": "<turn id like c3.t2>",
  "detail": "<the stable detail, stated plainly>",
  "memory_status": "missing" | "flattened",
  "closest_memory": "<the memory that flattens it, or empty>",
  "loss_type": "<short label, e.g. specific value lost, exception dropped, wrong person, condition dropped, quantity lost, low-salience aside, combines two turns>",
  "request": "<the future request, in the user's voice>",
  "pass": "<what a correct answer does>",
  "fail": "<what a memory-only assistant would wrongly do>",
  "why_no_default": "<why a generic answer is wrong>"
}}]}}"""

def render(convs, max_asst=600):
    out = []
    for j, c in enumerate(convs):
        out.append(f"=== Conversation {j} ===")
        for k, m in enumerate(c):
            t = m["content"] if m["role"] == "user" else m["content"][:max_asst] + (" […]" if len(m["content"]) > max_asst else "")
            out.append(f"[c{j}.t{k}] {m['role'].upper()}: {t}")
    return "\n".join(out)

norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tp", type=int, default=2)
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    H = json.load(open("histories.json"))
    M = {json.loads(l)["user_id"]: [x["attribute"] for x in json.loads(l)["attributes"]] for l in open("mem_gemma4_user.jsonl")}
    wids = list(H)
    msgs = [[{"role": "user", "content": PROMPT.format(hist=render(H[w]), mems="\n".join(f"- {t}" for t in M[f"{w}__r0"]))}] for w in wids]
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=65536, gpu_memory_utilization=0.9, limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    outs = llm.chat(msgs, SamplingParams(temperature=0.6, top_p=0.95, top_k=20, max_tokens=24000, seed=0), chat_template_kwargs={"enable_thinking": True})
    cases, stats = [], {"users": len(wids), "raw": 0, "bad_quote": 0, "unparsed": 0}
    for w, o in zip(wids, outs):
        t = o.outputs[0].text.split("</think>")[-1]; m = re.findall(r"\{.*\}", t, re.S)
        try: cs = json.loads(m[-1])["cases"]
        except Exception: stats["unparsed"] += 1; continue
        user_text = norm(" ".join(x["content"] for c in H[w] for x in c if x["role"] == "user"))
        for i, c in enumerate(cs):
            stats["raw"] += 1
            if not c.get("quote") or norm(c["quote"]) not in user_text: stats["bad_quote"] += 1; continue
            c.update(pid=f"{w}_p{i}", wid=w); cases.append(c)
    json.dump(cases, open("probes.json", "w"), ensure_ascii=False, indent=1)
    print(stats, "kept", len(cases))

if __name__ == "__main__":
    main()
