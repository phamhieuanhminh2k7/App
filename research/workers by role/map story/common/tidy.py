# free experiment, no model: code places the names (side) and takes them away at a sentence's end, kept only if the checker finds fewer faults
import json, re, subprocess, os, sys, time
from concurrent.futures import ThreadPoolExecutor
BASE = "research/workers by role/map story"; C = BASE + "/common"
UNTIL = ["after India", "after line", "after Atlantic", "after Hope", "after pilot"]
def check(film, path):
    open(path, "w", encoding="utf-8").write(json.dumps(film))
    r = subprocess.run(["node", C + "/check.mjs", path], capture_output=True, text=True, encoding="utf-8", timeout=300)
    return json.loads(r.stdout.strip().split("\n")[-1])["faults"]
def one(run):
    t0 = time.time(); film = json.load(open(f"{BASE}/{run}/film final.json", encoding="utf-8")); path = f"{BASE}/{run}/film tidy.json"
    best = check(film, path); first = len(best)
    for round_ in range(1):
        named = sorted({int(n) - 1 for f in best for n in re.findall(r"thing (\d+)", f["text"])})
        for i in named:
            if i >= len(film["things"]) or film["things"][i].get("do") not in ("dot", "label", "measure"): continue
            for field, values in (("side", ["left", "right", "up", "down"]), ("until", UNTIL)):
                if field == "side" and film["things"][i]["do"] != "dot": continue
                for v in values:
                    if not best: break
                    new = json.loads(json.dumps(film)); new["things"][i][field] = v
                    got = check(new, path)
                    if len(got) < len(best): film, best = new, got
    json.dump(film, open(path, "w", encoding="utf-8"), indent=1)
    out = {"run": run, "before": first, "after": len(best), "seconds": round(time.time() - t0), "left": [f["kind"] for f in best]}
    json.dump(out, open(f"{BASE}/{run}/tidy.json", "w", encoding="utf-8"), indent=1); print(json.dumps(out), flush=True)
with ThreadPoolExecutor(3) as pool: list(pool.map(one, sys.argv[1:]))
