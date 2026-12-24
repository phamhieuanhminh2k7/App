# makes the three ways up to code green (or one repair)
import sys, os, json
HERE = os.path.dirname(__file__); sys.path[:0] = [HERE, "tools"]
from concurrent.futures import ThreadPoolExecutor
from role_run import call
from common import *
import orders as O, build as B

def save(name, d): json.dump(d, open(os.path.join(HERE, name), "w", encoding="utf-8"), indent=1)
def say(*a): print(*a, flush=True)
def parsed(text):
    try: d = load(text); return d, check(d)
    except Exception as e: return None, [f"file does not parse as JSON ({str(e)[:80]})"]

def alone(way, model):
    run = os.path.join(HERE, way)
    r = call(run, "whole", model, O.PLAIN, os.path.join(run, "answer1.txt"), timeout=600)
    d, f = parsed(r["text"]); say(way, "first:", len(f), f[:12])
    hist = [len(f)]
    if f:
        r2 = call(run, "repair", model, O.repair(O.PLAIN, r["text"], f), os.path.join(run, "answer2.txt"), timeout=600)
        d2, f2 = parsed(r2["text"]); say(way, "after repair:", len(f2), f2[:12]); hist.append(len(f2))
        if d2 is not None and len(f2) <= len(f): d, f, r = d2, f2, r2
    save(way + ".json", d); save(way + ".faults.json", {"history": hist, "faults": f})

def skill():
    run = os.path.join(HERE, "b"); hist = []
    r = call(run, "drawer", "sonnet", O.DRAW, os.path.join(run, "parts.txt"), timeout=600)
    parts = load(r["text"])["parts"]
    bad = [f"part {n}, shape {i+1}: {shape_fault(s)}" for n, sh in parts.items() for i, s in enumerate(sh) if shape_fault(s)]
    say("b drawer:", {n: len(s) for n, s in parts.items()}, bad)
    p = call(run, "placer", "haiku", O.PLACE, os.path.join(run, "place1.txt"), timeout=600)
    rows = load(p["text"])["items"]
    first = check(B.build(parts, rows)); say("b first (before tidy):", len(first), first)
    d, rows2, under = B.tidy(parts, rows); f = check(d); say("b after code tidy:", len(f), f, "under", under)
    hist = [len(first), len(f)]
    if f:
        p2 = call(run, "placer-repair", "haiku", O.repair(O.PLACE, p["text"], f), os.path.join(run, "place2.txt"), timeout=600)
        d2, rows3, u2 = B.tidy(parts, load(p2["text"])["items"]); f2 = check(d2); say("b after repair:", len(f2), f2); hist.append(len(f2))
        if len(f2) <= len(f): d, f, rows2, under = d2, f2, rows3, u2
    save("b_green.json", d); save("b_rows.json", {"rows": rows2, "under": under}); save("b_parts.json", parts); save("b.faults.json", {"history": hist, "faults": f})

with ThreadPoolExecutor(3) as pool:
    for x in [pool.submit(alone, "a", "haiku"), pool.submit(alone, "c", "sonnet"), pool.submit(skill)]: x.result()
