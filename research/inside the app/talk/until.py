# waits until something changes for the user: a stop at a gate, a failure, a video finished, or a step done. until.py [minutes]
import os, sys, time
sys.path.insert(0, "engine"); sys.path.insert(0, os.path.join("research", "inside the app", "style")); sys.stdout.reconfigure(encoding="utf-8"); import safe; from go import run_of
L = safe.read_json(os.path.join("cache", "talk short", "videos.json")); was = None; t0 = time.time()
while time.time() - t0 < float(sys.argv[1] if len(sys.argv) > 1 else 60) * 60:
    now = {}
    for k, v in L.items():
        try: r = run_of(v)
        except (SystemExit, OSError): now = None; break
        now[k] = (r["state"], tuple(q for q, s in r["steps"].items() if s["state"] == "working"), tuple(f"{q}: {s['error'][:300]}" for q, s in r["steps"].items() if s["state"] == "failed"), tuple(i for i, q in r["resources"].items() if q["state"] == "approval"), str(r["hold"]))
    if now and was and now != was: print(time.strftime("%H:%M"), now); break
    was = now or was; time.sleep(5)
else: print("nothing changed", was)
