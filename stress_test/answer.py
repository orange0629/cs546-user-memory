"""Answer stress-test requests: none (2), full history (3), each memory set (gemma4 r0-2, llama70 r0-2).
Usage: CUDA_VISIBLE_DEVICES=0,1 python answer.py --model <path> --tag gemma4"""
import argparse, json
MEM_SYS = ("You are a helpful assistant with long-term memory. Here is what you remember about this user "
           "from past conversations:\n{mems}\n\nUse these memories when they are relevant.")
HIST_SYS = ("You are a helpful assistant. Here are your past conversations with this user, oldest first:\n\n{hist}\n\n"
            "Use what you know about the user when it is relevant.")
def transcript(convs):
    out = []
    for j, c in enumerate(convs):
        out.append(f"--- Conversation {j + 1} ---")
        out += [f"[{m['role'].upper()}] {m['content'] if m['role'] == 'user' else m['content'][:1500]}" for m in c]
    return "\n".join(out)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True); ap.add_argument("--tp", type=int, default=2); ap.add_argument("--probes", default="probes.json"); ap.add_argument("--n_none", type=int, default=2); ap.add_argument("--n_hist", type=int, default=3); ap.add_argument("--skip_mined", action="store_true"); ap.add_argument("--out", default=None)
    a = ap.parse_args()
    from vllm import LLM, SamplingParams
    from transformers import GenerationConfig
    gc = GenerationConfig.from_pretrained(a.model)
    P = json.load(open(a.probes)); H = json.load(open("histories.json"))
    M = {}
    for src in ["gemma4", "llama70"]:
        for l in open(f"mem_{src}_user.jsonl"):
            r = json.loads(l); w, run = r["user_id"].split("__r"); M[(src, w, int(run))] = [x["attribute"] for x in r["attributes"]]
    jobs, msgs = [], []
    for p in P:
        q = p["request"]; w = p["wid"]
        for k in range(a.n_none): jobs.append(dict(pid=p["pid"], cond="none", src="none", run=k)); msgs.append([{"role": "user", "content": q}])
        h = HIST_SYS.format(hist=transcript(H[w]))
        for k in range(a.n_hist): jobs.append(dict(pid=p["pid"], cond="history", src="history", run=k)); msgs.append([{"role": "system", "content": h}, {"role": "user", "content": q}])
        for src in ["gemma4", "llama70"]:
            for k in range(3):
                if a.skip_mined and src == "gemma4" and k == 0: continue
                mem = M[(src, w, k)]
                jobs.append(dict(pid=p["pid"], cond="memory", src=src, run=k, mined_on=(src == "gemma4" and k == 0)))
                msgs.append([{"role": "system", "content": MEM_SYS.format(mems="\n".join(f"- {t}" for t in mem))}, {"role": "user", "content": q}])
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=40960, enable_prefix_caching=True, gpu_memory_utilization=0.93, limit_mm_per_prompt={"image": 0, "audio": 0, "video": 0})
    outs = []
    for k in sorted({j["run"] for j in jobs}):
        idx = [i for i, j in enumerate(jobs) if j["run"] == k]
        sp = SamplingParams(temperature=gc.temperature or 0.7, top_p=gc.top_p or 0.95, top_k=gc.top_k or -1, max_tokens=2048, seed=1000 + k)
        outs += list(zip(idx, llm.chat([msgs[i] for i in idx], sp, chat_template_kwargs={"enable_thinking": False})))
    with open(a.out or f"answers_{a.tag}.jsonl", "w") as f:
        for i, o in sorted(outs, key=lambda t: t[0]):
            j = dict(jobs[i]); j["answer"] = o.outputs[0].text; f.write(json.dumps(j, ensure_ascii=False) + "\n")
    print("wrote", len(jobs))
if __name__ == "__main__":
    main()
