# the best way, cold: order h, two calls of three pieces, code's check, one retry, the cheap look.
import os, sys, json, time, re
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import specs, cold_specs, form, draw, piececheck, retry, look
run = f"{HERE}/runs/cold"
def first():
    os.makedirs(f"{run}/pieces", exist_ok=True); os.makedirs(f"{run}/prompts", exist_ok=True)
    groups = [cold_specs.of()[:3], cold_specs.of()[3:]]
    def one(k):
        p = form.order("h", groups[k]); open(f"{run}/prompts/{k}.txt", "w", encoding="utf-8").write(p)
        got = draw.split(draw.one_call(run, f"draw {k}", "sonnet", p, str(k)))
        for q in groups[k]: open(f"{run}/pieces/{q['id']}.js", "w", encoding="utf-8", newline="\n").write(got.get(q["id"], ""))
    with ThreadPoolExecutor(2) as pool: list(pool.map(one, [0, 1]))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "draw":
        first(); F = piececheck.check(run, list(cold_specs.C)); print("first:", json.dumps(piececheck.short(F)), sum(not v for v in F.values()), "of", len(F))
    elif sys.argv[1] == "retry":
        G = retry.retry(run, f"{HERE}/runs/d_cold", "h"); print("after:", json.dumps(piececheck.short(G)), sum(not v for v in G.values()), "of", len(G))
    elif sys.argv[1] == "look":
        where = sys.argv[2]; r = f"{HERE}/runs/look_cold"; os.makedirs(r, exist_ok=True)
        def one(i):
            text, err = look.call(r, "look " + i, "haiku", look.strip(where, i), look.question(i))
            m = re.search(r"\{.*\}", text, re.S); a = json.loads(m.group(0)) if m else {"raw": text or err}
            return i, a
        with ThreadPoolExecutor(6) as pool:
            for i, a in pool.map(one, list(cold_specs.C)): print(i, a.get("accept"), [s for s in a.get("states", []) if not s.get("yes")], a.get("writing_why", ""))
