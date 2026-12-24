from common import *
import sys, os
import path as P, json
exec(open(f"{HERE}/dev.py", encoding="utf-8").read().split("DEV = ")[1].split("\nfor i")[0].join(["DEV = ", ""]))
run = f"{HERE}/runs/dev"; os.makedirs(run, exist_ok=True)
for i, (n, note, at) in enumerate(DEV):
    v = Video(n)
    if not os.path.exists(v.job.o("rows.json")): continue
    rows = P.rows_of(v); t, s = P.read(v, rows, note, at, run, f"d{i}", 1); print(i, note, "->", " ".join(t.split())[:300], round(s, 1))
if "show" in sys.argv: print(P.index(Video("data"), P.rows_of(Video("data")), 1.0))
