"""Puts many shots in the line at once (each its own job) and waits for them. all.py <name> ... | everything  [big]"""
import threading
from shots import *
a = sys.argv[1:]; big = "big" in a; a = [q for q in a if q != "big"]; ts = []
for name, (p, q, fn, tod) in SHOTS.items():
    if a != ["everything"] and not any(name.startswith(w) for w in a): continue
    t = threading.Thread(target=film, args=(name, p, q, fn, tod), kwargs=dict(big=big)); t.start(); ts.append(t); time.sleep(.3)
for t in ts: t.join()
