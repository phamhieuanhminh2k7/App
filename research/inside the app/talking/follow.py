# Three facts of the plan followed through every hand-over, read from flow/talk.jsonl:   python "research/inside the app/talking/follow.py" [part of a name ...]
#   size: the giant button is 1.65 m (4.40 times), shot 8 | second: the third milk block lands on picture 468, shot 11 | side: the figure stands at the big cake's LEFT, shot 14
import os, re, sys, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding="utf-8")
V = os.path.join(HERE, "..", "..", "..", "cache", "talking", "videos")
def rows_of(t):
    i, j = t.find("{"), t.rfind("}")
    try: v = json.loads(t[i:j + 1]) if 0 <= i < 40 else None
    except ValueError: return None
    return [r for L in v.values() if isinstance(L, list) for r in L if isinstance(r, dict)] if isinstance(v, dict) else None
def of(r): m = re.search(r"shot_(\d+)", str(r.get("shot") or r.get("item") or r.get("id") or "")); return int(m[1]) if m else 0
def part(t, n):
    """what a text says about one shot: the rows of a table, or the words from its name to the next one's"""
    R = rows_of(t)
    if R is not None and any(of(r) for r in R): return "\n".join(json.dumps(r, ensure_ascii=False) for r in R if of(r) == n)
    M = list(re.finditer(r"shot[_ ]0*(\d+)|^\W*(\d+) \(", t, re.I | re.M)); return "\n".join(t[m.start():e.start() if e else len(t)] for m, e in zip(M, M[1:] + [None]) if int(m[1] or m[2]) == n)
def side(t):
    R = [json.loads(l) for l in t.splitlines() if l.startswith("{")]; X = {r.get("name"): r.get("x") for r in R if "x" in r}
    if isinstance(X.get("he"), (int, float)) and isinstance(X.get("main"), (int, float)): return "left (x)" if X["he"] < X["main"] else "RIGHT (x)"
    return "left" if re.search(r"\bleft\b", t, re.I) else "right" if re.search(r"\bright\b", t, re.I) else "-"
def seen(t):
    a, b, c = part(t, 8), part(t, 11), part(t, 14); return {"size": bool(re.search(r"1[.,]65|4[.,]4\b|4[.,]40", a)) if a else None, "second": bool(re.search(r"\b468\b", b)) if b else None, "side": side(c) if c else None}
if __name__ == "__main__":
    A = sys.argv[1:]; W = collections.OrderedDict()
    for v in sorted(os.listdir(V)):
        f = os.path.join(V, v, "flow", "talk.jsonl")
        if not v.startswith("shots") or A and not any(a in v for a in A) or not os.path.isfile(f): continue
        w = re.sub(r"^shots_|(_\d+)+$", "", v); K = {}
        for l in open(f, encoding="utf-8"):
            x = json.loads(l)
            if "said" not in x or x["why"] not in ("first",) or not x["said"]: continue
            K[x["worker"]] = (seen(x["said"]), len(x["said"]), sum(len(q) for k, q in x["heard"].items() if k not in ("plan", "places", "seconds")))
        for k, q in K.items(): W.setdefault((w, k), []).append(q)
    print(f"{'way':<13}{'worker':<14}{'n':>2}{'letters given':>14}{'heard from others':>19}{'size':>8}{'second':>8}   side")
    for (w, k), L in W.items():
        c = lambda x: f"{sum(bool(q[0][x]) for q in L if q[0][x] is not None)}/{sum(q[0][x] is not None for q in L)}"; print(f"{w:<13}{k:<14}{len(L):>2}{sum(q[1] for q in L) // len(L):>14}{sum(q[2] for q in L) // len(L):>19}{c('size'):>8}{c('second'):>8}   {dict(collections.Counter(q[0]['side'] for q in L))}")
