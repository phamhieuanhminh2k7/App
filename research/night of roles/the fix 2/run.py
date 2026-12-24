# python run.py path|plain [round]   every note once
from common import *
import sys, json, time, traceback
from concurrent.futures import ThreadPoolExecutor
import path as P, plain as Q
way = sys.argv[1]; rnd = sys.argv[2] if len(sys.argv) > 2 else "t"
run = f"{HERE}/runs/{way}_{rnd}"; os.makedirs(run, exist_ok=True)
notes = J(f"{HERE}/notes.json"); V = {n: Video(n) for n in JOBS}
for v in V.values(): v.page("page.html")
ROWS = {n: P.rows_of(v) for n, v in V.items()}
def one(x):
    out = f"{run}/{x['id']}.json"
    if os.path.exists(out): return
    v = V[x["video"]]; t = time.time()
    try: r = (P.run_note if way == "path" else Q.run_note)(v, ROWS[x["video"]], x["note"], x["at"], run, x["id"])
    except Exception as e: r = {"refused": True, "why": f"CRASH {type(e).__name__}: {e}", "crash": traceback.format_exc()[-600:]}
    r["clock"] = time.time() - t; r.pop("drawings", None)
    json.dump(r, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(x["id"], "refused" if r["refused"] else "applied", str(r.get("why", ""))[:80], flush=True)
with ThreadPoolExecutor(6) as pool: list(pool.map(one, notes))
print("done")
