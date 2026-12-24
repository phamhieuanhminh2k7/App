"""blind sheets: python blind.py make <job...>  -> pictures/blind/<job>_1.png .. ; the key is kept in runs/<job>/blind_key.json (not to be opened before judging)
python blind.py open  -> joins scores.json {job: {letter: score}} with the keys"""
import sys, os, json, random, statistics as st
sys.path[:0] = ["research/foundation/designs", "engine", "tools"]; sys.stdout.reconfigure(encoding="utf-8")
import block_design as B, bench; from stills import sheet
H = bench.H
def make(job, per=2):
    J = bench.load(job); items = []; rnd = random.Random(job + "x7")
    for d in B.DESIGNS:
        r = [(i, x) for i, x in enumerate(bench.rows(job, d)) if x["ok"] and x["rung"] in ("first", "retry")]; c = bench.cell(job, d)
        if d != "strong" and (not c or c["one"] < c["n"] * .7): continue
        for i, x in rnd.sample(r, min(per + (d == "strong"), len(r))): items.append((d, i, x["result"]))
    rnd.shuffle(items); L = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"; json.dump({L[k]: [d, i] for k, (d, i, _) in enumerate(items)}, open(f"{H}/runs/{job}/blind_key.json", "w"))
    if J.svg(items[0][2], J.STILLS[0]) is None:
        os.makedirs(f"{H}/pictures/blind", exist_ok=True); open(f"{H}/runs/{job}/blind.txt", "w", encoding="utf-8").write("\n\n".join(f"=== {L[k]}\n{J.text(B.copy(r))}" for k, (_, _, r) in enumerate(items))); print(job, len(items), "text"); return
    for n in range(0, len(items), 7): print(sheet(J, [r for _, _, r in items[n:n + 7]], L[n:n + 7], f"{H}/pictures/blind/{job}_{n // 7 + 1}.png", high=300 if J.H > J.W else 170))
if __name__ == "__main__":
    if sys.argv[1] == "make":
        for j in sys.argv[2:]: 
            try: make(j)
            except Exception as e: print("failed", j, repr(e))
    else:
        S = json.load(open(f"{H}/scores.json", encoding="utf-8")); out = {}
        for job, sc in S.items():
            K = json.load(open(f"{H}/runs/{job}/blind_key.json")); by = {}
            for l, v in sc.items(): by.setdefault(K[l][0], []).append(v)
            out[job] = {d: round(st.mean(v), 1) for d, v in by.items()}
        print(f"{'':<15}" + "".join(f"{d[:11]:>12}" for d in B.DESIGNS))
        for j, o in out.items(): print(f"{j:<15}" + "".join(f"{o.get(d, '-'):>12}" for d in B.DESIGNS))
        json.dump(out, open(f"{H}/looks.json", "w"))
