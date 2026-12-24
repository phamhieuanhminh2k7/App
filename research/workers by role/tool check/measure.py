# measures the fixed cost of one empty call, with and without the lean flags
import sys, os, json
sys.path.insert(0, "tools")
from role_run import call
run = "research/workers by role/tool check/fixed"
for model in ("haiku", "sonnet"):
    for name, kw in (("plain", dict(plain=True)), ("plain-again", dict(plain=True)), ("lean", {}), ("lean-again", {}), ("lean-nocache", dict(cache=False)), ("lean-think", dict(think=True))):
        r = call(run, f"{model}-{name}", model, "Reply with the single word ok.", f"{run}/{model}-{name}.txt", timeout=180, tries=1, **kw)
        print(r["role"], r["ok"], r["error"], repr(r["text"][:40]), r["dollars"], r["seconds"])
for l in open(run + "/ledger.jsonl", encoding="utf-8"):
    x = json.loads(l); print(x["role"], x["model_ids"], "in", x["in"], "out", x["out"], "cw", x["cache_written"], "cr", x["cache_read"], x["dollars"], x["seconds"])
