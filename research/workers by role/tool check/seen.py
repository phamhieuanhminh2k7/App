# what does a worker see besides its message, and do extra flags make it smaller
import sys, json
sys.path.insert(0, "tools")
import role_run
run = "research/workers by role/tool check/fixed"
q = "List the headings or tags of everything in your context apart from this sentence (no personal values, names or addresses), and the names of your tools. If CLAUDE.md or project instructions are there, say so."
r = role_run.call(run, "haiku-what-it-sees", "haiku", q, f"{run}/what-it-sees.txt", cache=False, tries=1); print(r["text"][:1500])
# same empty call with --safe-mode, to see if something more can be switched off
old = role_run.SYSTEM
orig = role_run._once
role_run._once = lambda cmd, *a: orig(cmd + ["--safe-mode"], *a)
role_run.call(run, "haiku-lean-safemode", "haiku", "Reply with the single word ok.", None, cache=False, tries=1)
x = json.loads(open(run + "/ledger.jsonl", encoding="utf-8").readlines()[-1]); print("safe-mode in", x["in"], x["ok"], x["error"])
