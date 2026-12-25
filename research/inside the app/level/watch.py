# Writes the running total into PROGRESS.md every 15 minutes while the maker works; ends when it does.
import os, sys, time
sys.path.insert(0, "engine"); sys.path.insert(0, os.path.join("research", "inside the app", "style"))
import bench as B, go as G, bench_work as W
v = open(os.path.join("cache", "level test", "video.txt"), encoding="utf-8").read().strip(); d = B.home(v); P = os.path.join("research", "inside the app", "level", "PROGRESS.md"); t0 = 0
while True:
    try: r = G.run_of(v)
    except (SystemExit, OSError): time.sleep(20); continue
    s = r["steps"]; busy = any(x["state"] == "working" for x in s.values()); L = B.lines(d, "log.jsonl")
    if time.time() - t0 >= 900 or not busy:
        t0 = time.time(); C = B.lines(d, "calls.jsonl"); K, S = W.ledger(d); n = {k: sum(c["tool"] == k for c in C) for k in ("reference", "write", "change", "draw", "look", "film")}
        with open(P, "a", encoding="utf-8") as h: h.write(f"{time.strftime('%H:%M')} | the maker {'works' if busy else 'has stopped or is done'}: " + ", ".join(f"{k} {x}" for k, x in n.items()) + f", {len(L)} entries in its record | RUNNING TOTAL {r['credits']:,} credits, {round(sum(x['seconds'] for x in s.values()) / 60)} minutes of work | " + ("; ".join(x["error"][:120] for x in s.values() if x["error"]) or "nothing") + "\n")
    if not busy: break
    time.sleep(20)
