"""Run the original extractor script unchanged, adding only model-loading kwargs that vLLM needs for
multimodal checkpoints such as Gemma-4 (text-only use: no image/audio/video inputs).
Usage: python run_extractor.py <args for extract_user_attributes.py>"""
import runpy, sys
import pandas, torch  # load conda libstdc++ before vllm (system one is too old)
import vllm
_LLM = vllm.LLM
def LLM(*a, **k):
    k.setdefault("limit_mm_per_prompt", {"image": 0, "audio": 0, "video": 0}); k.setdefault("gpu_memory_utilization", 0.93)
    return _LLM(*a, **k)
vllm.LLM = LLM
import os
SCRIPT = os.environ.get("EXTRACTOR_SCRIPT", os.path.expanduser("~/llm-personalization/scripts/extract_user_attributes.py"))
sys.argv = [SCRIPT] + sys.argv[1:]
runpy.run_path(SCRIPT, run_name="__main__")
