import sys, os, json
sys.path.insert(0, os.path.abspath("tools")); D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from role_run import call
from job import ONE_ORDER
from check import check
from extra import look_checks, wish, diff
WISH = "THE USER ASKS FOR A CHANGE: the drawbridge is heavy. It takes at least 3.5 seconds to come down (still inside line 5), and the horse does not start moving until the bridge is completely down."
for way, src in (("a", "v2"), ("b", "v3")):
    old = open(f"{D}/out/{way}/{src}.json", encoding="utf-8").read(); run = f"{D}/runs/fix_{way}"; out = f"{D}/out/{way}"
    p = ONE_ORDER + "\n\nYOUR FILE FROM BEFORE:\n" + old + "\n\n" + WISH + "\n\nChange only what this needs and keep every rule. Answer with the whole file."
    r = call(run, "all", "haiku", p, out + "/fix1.json")
    f = check(r["text"]) + wish(r["text"]); print(way, "fix1", r["ok"], len(f), r["dollars"], r["seconds"], f)
    if f:
        q = p + "\n\nYOUR FIRST ANSWER:\n" + r["text"] + "\n\nA CODE CHECK FOUND THESE FAULTS:\n" + "\n".join(b for a, b in f) + "\nAnswer with the whole file."
        r = call(run, "repair", "haiku", q, out + "/fix2.json"); f = check(r["text"]) + wish(r["text"]); print(way, "fix2", r["ok"], len(f), r["dollars"], r["seconds"], f)
    ch, dr, sh = diff(old, r["text"]); print(way, "rows changed", ch, "drawings changed", dr, "show lines changed", sh)
