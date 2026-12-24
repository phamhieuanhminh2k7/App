# makes the traces of the results in results.json, one short turn at the PC's lock each:  python run.py [part of a name ...]
import sys, os, json, gzip, time
sys.path[:0] = ["research/night of roles/the stage", "engine"]
import safe, trace_words
H = "research/night of roles/the stage"
def save(name, t):
    os.makedirs(H + "/traces", exist_ok=True)
    with gzip.open(f"{H}/traces/{name}.json.gz", "wt", encoding="utf-8") as f: json.dump(t, f)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for r in json.load(open(H + "/results.json", encoding="utf-8")):
        if "score" not in r or (sys.argv[1:] and not any(a in r["name"] for a in sys.argv[1:])): continue
        try:
            with safe.heavy("the stage: trace " + r["name"]):
                t0 = time.time(); t = trace_words.trace(r["score"]); took = time.time() - t0
            save(r["name"], t); print(r["name"], len(t["frames"]), "pictures", f"{took:.0f} s", flush=True)
        except Exception as e:
            import traceback; print(r["name"], "FAILED", e); traceback.print_exc()
