# Writes the running total of both videos into PROGRESS.md every 15 minutes, until cache/talk short/stop.txt exists or six hours are over.
import collections, os, sys, time
sys.path.insert(0, "engine"); sys.path.insert(0, os.path.join("research", "inside the app", "style")); import bench as B; from go import run_of
P = os.path.join("research", "inside the app", "talk", "PROGRESS.md"); LIST = os.path.join("cache", "talk short", "videos.json"); T0 = t = time.time()
while time.time() - T0 < 21600 and not os.path.exists(os.path.join("cache", "talk short", "stop.txt")):
    if time.time() - t >= 900:
        t = time.time(); L, whole = [], 0
        for k, v in B.safe.read_json(LIST, {}).items():
            try: r = run_of(v)
            except (SystemExit, OSError): continue
            whole += r["credits"]; w = [q for q, s in r["steps"].items() if s["state"] == "working"]; C = B.lines(os.path.join("cache", "talk short", os.path.basename(v), "maker"), "calls.jsonl") or B.lines(os.path.join("cache", "talk short", os.path.basename(v), "editor"), "calls.jsonl"); c = collections.Counter(x["tool"] for x in C)
            L.append(f"{k}: {', '.join(w) or 'nothing at work'}, {r['credits']:,} credits, {round(sum(s['seconds'] for s in r['steps'].values()) / 60)} min of work, calls " + " ".join(f"{q} {n}" for q, n in c.most_common(7)))
        with open(P, "a", encoding="utf-8") as h: h.write(f"{time.strftime('%H:%M')} | RUNNING TOTAL | {whole:,.0f} credits | " + "; ".join(L) + "\n")
    time.sleep(10)
