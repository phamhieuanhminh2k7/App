"""python run_choose.py <breakdowns folder> <out folder> <times each> <models with commas> r1 r2 ...     the chooser on every breakdown, by every model"""
import concurrent.futures as F, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import agents as A
sys.stdout.reconfigure(encoding="utf-8"); src, out, n, models, *L = sys.argv[1:]; os.makedirs(out, exist_ok=True)
def one(j):
    r, m, k = j; to = f"{out}/{r} {m} {k}.json"
    if os.path.exists(to): d = json.load(open(to, encoding="utf-8"))
    else:
        try: a, c, s, _ = A.choose(json.load(open(f"{src}/{r}.json", encoding="utf-8"))["breakdown"], m); d = {"credits": c, "seconds": s, "choice": a}; json.dump(d, open(to, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        except Exception as e: return f"{r} {m} {k}: FAILED {e!r}"
    a = d["choice"]; return f"{r} {m:6} {k} {d['credits']:>3}c {d['seconds']}s  {a['base']} ({a.get('fit')}) second {(a.get('second') or {}).get('id')} +{[p['id'] for p in a.get('parts') or []]} -{[x['agent'] for x in a.get('drop') or []]} new {len(a.get('new') or [])} | {a.get('say')}"
with F.ThreadPoolExecutor(6) as P: [print(x, flush=True) for x in P.map(one, [(r, m, k) for r in L for m in models.split(",") for k in range(1, int(n) + 1)])]
