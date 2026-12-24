# line (b): the skill's way. First try and repair are the calls of line (a) (one Haiku, green); then one Sonnet look and its changes.
import sys, os, json
sys.path.insert(0, os.path.abspath("tools")); D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from role_run import call
from job import ONE_ORDER
from check import check, parse
run = D + "/runs/b"; out = D + "/out/b"; old = open(D + "/out/a/v2.json", encoding="utf-8").read()
ask = ("You judge a plan of a drawn animation. It is never rendered for you: read the order and the file. The code checks already pass.\n\nTHE ORDER:\n" + ONE_ORDER +
       "\n\nTHE FILE:\n" + old + '\n\nUp to three things a viewer would notice as wrong. Answer only with a JSON list: [{"role":"all","change":"what to change, exactly"}] or [].')
r = call(run, "look", "sonnet", ask, out + "/look.json"); print(r["ok"], r["dollars"], r["seconds"]); print(r["text"])
t = r["text"]; items = json.loads(t[t.find("["):t.rfind("]") + 1])
if items:
    p = (ONE_ORDER + "\n\nYOUR FILE FROM BEFORE:\n" + old + "\n\nA VIEWER WOULD NOTICE THESE AS WRONG:\n" + "\n".join("- " + i["change"] for i in items) +
         "\n\nChange only what these need and keep every rule. Answer with the whole file.")
    r2 = call(run, "all", "haiku", p, out + "/v3.json"); f = check(r2["text"]); print("v3", r2["ok"], len(f), r2["dollars"], r2["seconds"])
    for a, b in f: print(" ", a, b)
