# haiku still writes hidden tokens with thinking "off": which switch really stops them
import sys, json
sys.path.insert(0, "tools"); sys.stdout.reconfigure(encoding="utf-8")
import role_run
run = "research/workers by role/tool check/fixed"
q = "A ball starts at x=100 moving 137 px per second between walls at x=0 and x=1000, bouncing. Where is it at seconds 7, 23 and 41? Answer only the three numbers."
def go(name, model, **kw):
    r = role_run.call(run, name, model, q, None, **kw); x = json.loads(open(run + "/ledger.jsonl", encoding="utf-8").readlines()[-1]); print(x["role"], "out", x["out"], x["dollars"], x["seconds"], repr(r["text"][-60:]), x["error"])
env0 = role_run._environment
for model in ("haiku", "sonnet"):
    for var in ("CLAUDE_CODE_DISABLE_THINKING", "CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING"):
        role_run._environment = lambda t, c, v=var: {**env0(t, c), v: "1"}; go(f"{model}-{var[12:]}", model)
    role_run._environment = env0
    go(f"{model}-low", model, effort="low"); go(f"{model}-think", model, think=True); go(f"{model}-high-think", model, think=True, effort="high")
r = role_run.call(run, "forced-timeout", "haiku", "Count to 500, one number per line.", None, timeout=1); print(r["ok"], r["error"], r["try"])
for l in open(run + "/ledger.jsonl", encoding="utf-8").readlines()[-2:]: print(l.strip())
