# every note, twice, both ways; judged by the notes' own expectations.   python run.py plain|path ROUND [ids]  |  judge plain|path ROUND  |  table
import os, sys, json, copy, time, pickle
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.relpath(os.path.abspath(__file__))) or "."
sys.path[:0] = [HERE, "tools"]
import model as M, path as P
from notes import NOTES, T
SET = os.environ.get("SET", "")
if SET == "held": from heldout import NOTES
ROUNDS = {"r0": {}, "r1": {"echo": True, "playhead": True}, "r2": {"echo": True, "playhead": True, "guard": True, "rows": True}, "r3": {"echo": True, "playhead": True, "guard": True, "rows": True}}
def before_of(n):
    B = M.base(n["wf"])
    B["prev"] = copy.deepcopy(B["V"])                                        # the version before the earlier note: the app keeps versions
    if n["before"]: n["before"](B["V"])
    return B
def one(method, rnd, n, k):
    run = f"{HERE}/runs/{method}_{rnd}{SET}"; os.makedirs(run, exist_ok=True); name = f"{n['id']}_{k}"; t = time.time(); B = before_of(n)
    try: r = (P.run_note if method == "path" else P.plain)(B, n["note"], n["at"], n["earlier"], run, name)
    except Exception as e: r = dict(V=copy.deepcopy(B["V"]), refused=f"crash {type(e).__name__}: {e}", says="", form={}, crash=True)
    r["seconds"] = time.time() - t
    json.dump(r, open(f"{run}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
def judge(n, B, V1):
    B0 = M.base(n["wf"]); tb, ta = M.trace(B, B["V"]), M.trace(B, V1); ch = P.diff(tb, ta)
    if not ch: return ("right" if n["type"] == "missing" else "nothing"), ""
    bad = P.outside(B, ch, [(rx, at, ms) for rx, at, ms in n["may"]])
    off = P.off_screen(B, tb, ta)
    try: done = bool(n["done"](T(B, tb, ta)))
    except Exception as e: done = False; off = off or f"judge: {e!r}"
    if done and not bad and not off: return "right", ""
    return "wrong", ("not done; " if not done else "") + off + " ".join(f"{k}.{q}" for k, q in list(bad)[:5])
def judged(method, rnd):
    run = f"{HERE}/runs/{method}_{rnd}{SET}"; out = []
    cost = {}
    for l in open(f"{run}/ledger.jsonl", encoding="utf-8"):
        x = json.loads(l); nm = x["role"].split("|")[1]; key = nm.split()[0]; c = cost.setdefault(key, [0, 0, 0, set()]); c[0] += x["dollars"]; c[1] += x["seconds"]; c[2] += 1; c[3].add(x["model"])
    for n in NOTES:
        for k in (1, 2):
            f = f"{run}/{n['id']}_{k}.json"
            if not os.path.exists(f): continue
            r = json.load(open(f, encoding="utf-8")); v, why = judge(n, before_of(n), r["V"])
            if v == "nothing": v = "refused" if (r["refused"] or method == "path") else "wrong"; why = why or (r["refused"] or "nothing changed")
            elif v == "wrong" and r["refused"]: v = "refused"
            c = cost.get(f"{n['id']}_{k}", [0, 0, 0, set()])
            out.append(dict(id=n["id"], k=k, type=n["type"], wf=n["wf"], verdict=v, why=why, dollars=c[0], seconds=c[1], calls=c[2], sonnet="sonnet" in c[3], says=r["says"]))
    return out
def table(rows):
    def line(name, r):
        c = lambda v: sum(x["verdict"] == v for x in r)
        return f"| {name} | {c('right')} | {c('refused')} | {c('wrong')} | {sum(x['dollars'] for x in r) / len(r):.4f} | {sum(x['seconds'] for x in r) / len(r):.1f} |"
    types = list(dict.fromkeys(n["type"] for n in NOTES))
    out = ["| type (results) | right | refused | WRONG AND PASSED | $ a fix | model s a fix |", "|---|---|---|---|---|---|"]
    out += [line(f"{t} ({sum(x['type'] == t for x in rows)})", [x for x in rows if x["type"] == t]) for t in types if any(x["type"] == t for x in rows)]
    out += [line(f"workflow {w}", [x for x in rows if x["wf"] == w]) for w in "DRE" if any(x["wf"] == w for x in rows)]
    out.append(line(f"ALL ({len(rows)})", rows)); return "\n".join(out)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); cmd = sys.argv[1]
    if cmd in ("plain", "path"):
        rnd = sys.argv[2]; P.OPT.update(ROUNDS[rnd]); ids = sys.argv[3].split(",") if len(sys.argv) > 3 else None
        jobs = [(cmd, rnd, n, k) for n in NOTES for k in (1, 2) if not ids or n["id"] in ids]
        for k in "DRE": M.base(k)
        M._mod("drawer", f"{M.R}/drawer.py"); t = time.time()
        with ThreadPoolExecutor(8) as ex: list(ex.map(lambda j: one(*j), jobs))
        print(f"{len(jobs)} results in {time.time() - t:.0f} s")
    elif cmd == "judge":
        rows = judged(sys.argv[2], sys.argv[3]); json.dump(rows, open(f"{HERE}/runs/{sys.argv[2]}_{sys.argv[3]}{SET}.judged.json", "w"), indent=0)
        print(table(rows))
        for x in rows:
            if x["verdict"] != "right": print(x["id"], x["k"], x["verdict"], x["type"], "|", x["why"][:150])
