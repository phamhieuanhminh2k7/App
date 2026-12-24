# one answer per worker, NO model repair; then only code repairs. K = one Haiku alone, L = four Haiku roles with no manager
import json, sys, time, os, glob
from concurrent.futures import ThreadPoolExecutor
import run as R, autofix as A
from check import check
NAMES = [f"K{i}_one_haiku_code" for i in range(1, 7)] + [f"L{i}_roles_code" for i in range(1, 7)]
for n in NAMES: R.RUNS[n] = dict(solo="haiku") if n[0] == "K" else dict(set="E", mgr=None, look=False)
def codefix(s):
    base = R.join(s.files, s.sheet); base.update(title="coins", times="times.json"); p = f"{s.dir}/score_codefix.json"; tries = []
    for sc in A.fix(base):
        json.dump(sc, open(p, "w", encoding="utf-8"), ensure_ascii=False); F = check(p); tries.append((any(f["type"] == "does not build" for f in F), len(F), len(tries), sc, F))
        bad = sorted({f["screen"] for f in F if f["type"] == "contrast"})
        if bad: sc = A.readable(sc, bad); json.dump(sc, open(p, "w", encoding="utf-8"), ensure_ascii=False); F = check(p); tries.append((any(f["type"] == "does not build" for f in F), len(F), len(tries), sc, F))
        where = sorted({f["screen"] for f in F if f["type"] in ("outside the frame", "words on each other")})
        if where: sc = A.calm(sc, where); json.dump(sc, open(p, "w", encoding="utf-8"), ensure_ascii=False); F = check(p); tries.append((any(f["type"] == "does not build" for f in F), len(F), len(tries), sc, F))
        if not F: break
    b = min(tries, key=lambda t: t[:3]); json.dump(b[3], open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); json.dump(b[4], open(f"{s.dir}/faults_codefix.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); return b
def one(name):
    try:
        s = R.Run(name); s.repair = lambda F, *a, **k: F; t = s.make(); first = R.count(s.first)
        try: b = codefix(s); left, built = R.count(b[4]), not b[0]
        except Exception as e: left, built = {"does not build": 1, "why": str(e)[:200]}, False
        m = R.money(R.rows(s.dir))
        res = dict(name=name, model_seconds=round(t, 1), first=first, after_code=left, built=built, making=m)
        json.dump(res, open(f"{s.dir}/result_wave2.json", "w", encoding="utf-8"), indent=1)
        open(f"{s.dir}/RUN.md", "w", encoding="utf-8").write(f"# {name}\nOne answer per worker, no model repair, then code repairs (autofix.py).\n- {m['calls']} calls, ${m['dollars']:.4f}, {res['model_seconds']} s\n- faults in the raw answers: {first}\n- after code repairs: {left}\n")
        print(name, f"raw {sum(first.values())} after code {left} built {built} ${m['dollars']:.4f} {res['model_seconds']}s", flush=True)
    except BaseException as e:
        import traceback; print(name, "BROKE", traceback.format_exc()[-600:], flush=True)
def again(name):
    """the code repairs again over the saved answers: no model call"""
    s = R.Run(name)
    for f in glob.glob(f"{s.dir}/*.1.txt"):
        role = os.path.basename(f)[:-6]
        s.take(role, {"ok": True, "text": open(f, encoding="utf-8").read()})
    if os.path.exists(f"{s.dir}/faults_first.json"): first = R.count(json.load(open(f"{s.dir}/faults_first.json", encoding="utf-8")))
    else: first = R.count(s.judge("first"))
    b = codefix(s); m = R.money(R.rows(s.dir)); res = dict(name=name, first=first, after_code=R.count(b[4]), built=not b[0], making=m)
    old = f"{s.dir}/result_wave2.json"
    if os.path.exists(old): res["model_seconds"] = json.load(open(old, encoding="utf-8")).get("model_seconds")
    json.dump(res, open(old, "w", encoding="utf-8"), indent=1)
    print(name, f"raw {sum(first.values())} after code {res['after_code']} built {res['built']} ${m['dollars']:.4f}")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "again" in sys.argv:
        for n in NAMES: again(n)
    else:
        with ThreadPoolExecutor(4) as p: list(p.map(one, NAMES))
