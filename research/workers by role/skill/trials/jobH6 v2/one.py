# line (a) or (c): one model, the whole job, the checks, one repair.  python one.py a haiku
import sys, os, json
sys.path.insert(0, os.path.abspath("tools")); D=os.path.dirname(__file__); sys.path.insert(0, D)
from role_run import call
from job import ONE_ORDER
from check import check
way, model = sys.argv[1], sys.argv[2]; run = D + "/runs/" + way; out = D + "/out/" + way
os.makedirs(out, exist_ok=True)
def go(n, prompt):
    r = call(run, "all" if n == 1 else "repair", model, prompt, f"{out}/v{n}.json", timeout=600)
    f = check(r["text"]) if r["ok"] else [("form", r["error"])]
    open(f"{out}/faults{n}.txt", "w", encoding="utf-8").write("\n".join(f"{a}: {b}" for a, b in f))
    print(way, n, r["ok"], len(f), "faults", r["dollars"], r["seconds"]); return r["text"], f
t, f = go(1, ONE_ORDER)
if f:
    go(2, ONE_ORDER + "\n\nYOUR FILE FROM BEFORE:\n" + t + "\n\nA CODE CHECK FOUND THESE FAULTS:\n" + "\n".join(b for a, b in f) + "\n\nChange only what these need. Answer with the whole file.")
