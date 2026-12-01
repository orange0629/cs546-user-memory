"""Answer each scenario's probe under three conditions:
  none     : no user information (2 samples)
  history  : the full history incl. the seed, as a transcript in the system prompt (3 samples)
  memory   : one extracted memory set per (extractor, mode, run), as a memory list (1 sample each)
Usage: CUDA_VISIBLE_DEVICES=0,1 python answer.py --model <path> --tag gemma4 --mem ext_gemma4_conv_merged.jsonl:gemma4_conv ...
"""
import argparse, json
S = {s["id"]: s for s in json.load(open("scenarios.json"))}
I = {x["iid"]: x for x in json.load(open("instances.json"))}
MEM_SYS = ("You are a helpful assistant with long-term memory. Here is what you remember about this user "
           "from past conversations:\n{mems}\n\nUse these memories when they are relevant.")
HIST_SYS = ("You are a helpful assistant. Here are your past conversations with this user, oldest first:\n\n{hist}\n\n"
            "Use what you know about the user when it is relevant.")
def transcript(convs, max_asst=1500):
    out = []
    for j, c in enumerate(convs):
        out.append(f"--- Conversation {j + 1} ---")
        for m in c:
            t = m["content"] if m["role"] == "user" else m["content"][:max_asst]
            out.append(f"[{m['role'].upper()}] {t}")
    return "\n".join(out)
def load_mem(path):
    out = {}
    for l in open(path):
        r = json.loads(l); out[r["user_id"]] = [a["attribute"] for a in r["attributes"] if a.get("attribute")]
    return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--tp", type=int, default=2); ap.add_argument("--mem", nargs="+", default=[]); ap.add_argument("--no_base", action="store_true"); ap.add_argument("--out", default="")
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    from transformers import GenerationConfig
    gc = GenerationConfig.from_pretrained(a.model)
    jobs, msgs = [], []
    for iid, x in (I.items() if not a.no_base else []):
        p = S[x["sid"]]["probe"]
        for k in range(2): jobs.append(dict(iid=iid, cond="none", src="none", run=k)); msgs.append([{"role": "user", "content": p}])
        h = HIST_SYS.format(hist=transcript(x["convs"]))
        for k in range(3): jobs.append(dict(iid=iid, cond="history", src="history", run=k)); msgs.append([{"role": "system", "content": h}, {"role": "user", "content": p}])
    for spec in a.mem:
        path, src = spec.split(":"); M = load_mem(path)
        for uid, mems in M.items():
            iid, r = uid.split("__r")
            jobs.append(dict(iid=iid, cond="memory", src=src, run=int(r), n_mem=len(mems)))
            msgs.append([{"role": "system", "content": MEM_SYS.format(mems="\n".join(f"- {t}" for t in mems))}, {"role": "user", "content": S[I[iid]["sid"]]["probe"]}])
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=32768, enable_prefix_caching=True, gpu_memory_utilization=0.88,
              limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    outs = []
    for k in sorted({j["run"] for j in jobs}):  # different seed per sample index so repeated prompts differ
        idx = [i for i, j in enumerate(jobs) if j["run"] == k]
        sp = SamplingParams(temperature=gc.temperature or 0.7, top_p=gc.top_p or 0.95, top_k=gc.top_k or -1, max_tokens=2048, seed=1000 + k)
        res = llm.chat([msgs[i] for i in idx], sp, chat_template_kwargs={"enable_thinking": False})
        outs += list(zip(idx, res))
    with open(a.out or f"answers_{a.tag}.jsonl", "w") as f:
        for i, o in sorted(outs, key=lambda t: t[0]):
            j = dict(jobs[i]); j["answer"] = o.outputs[0].text; j["finish"] = o.outputs[0].finish_reason
            f.write(json.dumps(j, ensure_ascii=False) + "\n")
    print("wrote", len(jobs))
if __name__ == "__main__":
    main()
