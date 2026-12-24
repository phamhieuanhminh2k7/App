"""the big run. python research/foundation/designs/bench.py run --jobs a,b --designs x,y --n 20 [--full 5] [--at 40]  |  fixes ...  |  table
Every run is one file runs/<job>/<design>_<nn>.json (kept, so the same call goes on where it stopped)."""
import sys, os, json, time, importlib, threading, argparse, glob
sys.path[:0] = ["research/foundation/designs", "engine", "tools"]; sys.stdout.reconfigure(encoding="utf-8")
from concurrent.futures import ThreadPoolExecutor
import block_design as B, role_run
H = "research/foundation/designs"; NAMES = {"cheap": "haiku", "strong": "sonnet"}
JOBS = "character_act drawing_states diagram transition chart_anim ready_motion camera_path effects words_screen captions long_cut sound_choice look_choice".split()
FRESH = "fresh_icons fresh_zooms fresh_map fresh_lines".split(); gate = None
def load(n): return importlib.import_module("jobs." + n)
def caller(job, what):
    def call(role, model, prompt):
        with gate: return role_run.call(f"{H}/runs/{job}", f"{what}: {role}", NAMES[model], prompt, None, timeout=420)
    return call
def file(job, d, i): return f"{H}/runs/{job}/{d}_{i:02d}.json"
def one(a):
    job, d, i, until = a; f = file(job, d, i)
    if os.path.exists(f): return
    J = load(job); part = None
    if d == "strongfirst":
        with LOCKS[(job, i % 4)]:                                             # the strong layer is made 4 times, each used by 5 runs
            p = f"{H}/runs/{job}/strongpart_{i % 4}.json"
            if not os.path.exists(p):
                l = next(l for l in J.LAYERS if l["name"] == J.STRONG); u = B.Run("strongfirst", J, None).layer_unit(l, "strong"); r = caller(job, "strongpart")("part", "strong", u["prompt"])
                try: v = B.read(r["text"]); json.dump(dict(value={k: v[k] for k in l["keys"]}, dollars=r["dollars"], seconds=r["seconds"]), open(p, "w", encoding="utf-8"))
                except Exception as e: print("strong part failed", job, e)
            if os.path.exists(p): part = json.load(open(p, encoding="utf-8"))
    try: r = B.run(d, J, caller(job, d), until, part and part["value"])
    except Exception as e: print("CRASH", job, d, i, repr(e)); return
    if any(not x["ok"] for x in r["ledger"]): print("call failed", job, d, i)
    if part: r["part_dollars"] = part["dollars"]; r["part_seconds"] = part["seconds"]
    json.dump(r, open(f, "w", encoding="utf-8"), ensure_ascii=False)
def rows(job, d): return [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(f"{H}/runs/{job}/{d}_[0-9][0-9].json"))]
def cell(job, d):
    r = rows(job, d); n = len(r)
    if not n: return None
    led = lambda x, rungs: sum(c["dollars"] for c in x["ledger"] if c["rung"] in rungs)
    return dict(n=n, first=sum(x["rung"] == "first" and x["ok"] for x in r), one=sum(x["ok"] and x["rung"] in ("first", "retry") for x in r), piece=sum(x["ok"] and x["rung"] == "strong piece" for x in r), whole=sum(x["ok"] and x["rung"] == "strong whole" for x in r),
        gone=sum(x["rung"] == "given up" for x in r), cheap=sum(led(x, ("first", "retry")) for x in r) / n, part=sum(x.get("part_dollars", 0) for x in r) / n, dollars=sum(x["dollars"] for x in r) / n, seconds=sum(x["seconds"] for x in r) / n)
def table(jobs, designs):
    print("pass at first try / after one repair, of n ; cents a run (first+retry)")
    print(f"{'':<15}" + "".join(f"{d[:11]:>16}" for d in designs))
    for j in jobs:
        s = f"{j:<15}"
        for d in designs: c = cell(j, d); s += f"{'-' if not c else str(c['first']) + '/' + str(c['one']) + ' of ' + str(c['n']) + ' ' + format(c['cheap'] * 100, '.2f'):>16}"
        print(s)
def fixes(a):
    job, way, src, i, k = a; f = f"{H}/runs/{job}/fix_{way}_{src}_{i:02d}_{k}.json"
    if os.path.exists(f): return
    J = load(job); made = json.load(open(file(job, src, i), encoding="utf-8")); note = J.NOTES[k]
    try: r = B.fix(J, made, note["text"], caller(job, "fix " + way), way)
    except Exception as e: print("CRASH fix", job, way, i, k, repr(e)); return
    if r["ok"]:
        may = note["may"](B.copy(made["result"])) if callable(note["may"]) else note["may"]
        try: r["done"] = bool(note["done"](B.copy(made["result"]), B.copy(r["result"])))
        except Exception: r["done"] = False
        r["damage"] = [c for c in r["changed"] if not any(c.startswith(m) for m in may)]
    json.dump(r, open(f, "w", encoding="utf-8"), ensure_ascii=False)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("do"); a.add_argument("--jobs", default="all"); a.add_argument("--designs", default=",".join(B.DESIGNS)); a.add_argument("--n", type=int, default=20); a.add_argument("--full", type=int, default=0); a.add_argument("--at", type=int, default=36); a.add_argument("--survivors", action="store_true"); a = a.parse_args()
    jobs = JOBS if a.jobs == "all" else FRESH if a.jobs == "fresh" else a.jobs.split(","); ds = a.designs.split(","); gate = threading.Semaphore(a.at)
    LOCKS = {(j, i): threading.Lock() for j in jobs for i in range(4)}
    if a.do == "table": table(jobs, ds); sys.exit()
    for j in jobs: os.makedirs(f"{H}/runs/{j}", exist_ok=True); load(j)
    t = time.time()
    if a.do == "run": todo = [(j, d, i, "given up" if i < a.full else "retry") for i in range(a.n) for d in ds for j in jobs if not (d == "strong" and i >= 10)]; work = one
    if a.do == "run" and a.survivors:                                            # two failures can never become 19 of 20: such a cell stops at 8
        c = {(j, d): cell(j, d) for j in jobs for d in ds}; todo = [t for t in todo if c[t[:2]] and c[t[:2]]["n"] - c[t[:2]]["one"] <= 1]
    if a.do != "run":
        todo = []; work = fixes; ok = lambda j, d, i: os.path.exists(file(j, d, i)) and json.load(open(file(j, d, i), encoding="utf-8"))
        for j in jobs:
            good = [(d, i) for i in range(20) for d in ("strong", "strongfirst", "layers", "side", "selfcheck", "tries", "one", "steps", "reviewer") if (ok(j, d, i) or {}).get("ok")][:a.n]
            form = [("form", i) for i in range(20) if (ok(j, "form", i) or {}).get("ok") and ok(j, "form", i)["choice"]][:a.n]
            todo += [(j, w, d, i, k) for w in ("cells", "maker") for d, i in good for k in range(3)] + [(j, "choice", d, i, k) for d, i in form for k in range(3)]
    with ThreadPoolExecutor(a.at) as p: list(p.map(work, todo))
    print("done", len(todo), "in", round(time.time() - t), "s")
    if a.do == "run": table(jobs, ds)
