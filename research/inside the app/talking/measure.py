# Reads the videos of run.py and measures them: python "research/inside the app/talking/measure.py" [part of a name ...] [--facts] [--json file]
# From the ledger: credits, calls, share of the strong model. From the talk: what was handed over, who wrote over whom. From the FILM ITSELF (its functions run without the game, every call of the
# kit written down): does the picture hold the plan's facts: sizes, seconds, sides, counts, labels.
import os, re, sys, json, glob, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.environ.setdefault("APP_NOTE", os.path.join(APP, "cache", "talking", "x", "app.json")); sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "tools")]; sys.stdout.reconfigure(encoding="utf-8")
V = os.path.join(APP, "cache", "talking", "videos"); PLAN = open(os.path.join(HERE, "given", "plan.md"), encoding="utf-8").read()
def trace(code):
    """the functions -> {shot number: {picture: [call]}} with calls ("button", name, x, y, z, k, w) ..., or {"error"}"""
    import flow_tools, flow_tools_mc as M
    class T(M.Shot):
        def begin(self, *a): self.tr = []; self.deep = 0; super().begin(*a)
        def man(self, name, at, *a, **k): self.tr.append(("man", name, *map(float, at), k.get("mood", "plain"), k.get("holds_r") or k.get("holds_l"))); super().man(name, at, *a, **k)
        def button(self, name, at, k=1, *a, **q): self.tr.append(("button", name, *map(float, at), .375 * k, .25 * k)); super().button(name, at, k, *a, **q)
        def cake(self, name, at, k=1, *a, **q): self.tr.append(("cake", name, *map(float, at), .875 * k, .5 * k)); super().cake(name, at, k, *a, **q)
        def block(self, name, block, at, size=1, *a, **q): z = [size] * 3 if isinstance(size, (int, float)) else list(size); self.tr.append(("block", name, *map(float, at), float(z[0]), float(z[1]), str(block))); super().block(name, block, at, size, *a, **q)
        def label(self, name, words, at, px=64, on=1.0, *a, **q): on > .5 and self.tr.append(("label", str(words))); super().label(name, words, at, px, on, *a, **q)
    out = {}; P = M.places_of(PLAN)
    for s in M.shots_of(PLAN):
        n = s["n"]; c = code.get(f"shot_{n:02d}")
        if not c: out[n] = {"error": "missing"}; continue
        try:
            g = dict(M.NAMES); exec(M.guard(c), g); f = g[f"shot_{n:02d}"]; x = T(P.index(s["place"])); D = {}
            for k in range(s["first"], s["last"] + 1): x.begin(k); f(k, x); D[k] = list(x.tr); x.end()
            out[n] = D
        except Exception as e: out[n] = {"error": f"{type(e).__name__}: {e}"[:160]}
    return out
def facts(tr):
    """-> {fact: (right?, what the film has)}"""
    O = {}
    def fact(name, f):
        try: O[name] = f()
        except (KeyError, IndexError, ValueError, StopIteration, TypeError): O[name] = (False, "not there")
    D = lambda n: tr[n] if "error" not in tr[n] else {}; near = lambda a, b, t: abs(a - b) <= t; first = lambda n, ok: next((k for k in sorted(D(n)) if ok(D(n)[k])), None); of = lambda c, kind: [x for x in c if x[0] == kind]
    wide = lambda n, k, kind: max((x[5] for x in of(D(n)[k], kind)), default=0); he = lambda n, k: of(D(n)[k], "man")[0]; at = lambda t, want, tol=4: (t is not None and near(t, want, tol), t)
    fact("size: giant button 1.65 m", lambda: (near(wide(8, 374, "button"), 1.65, .1), round(wide(8, 374, "button"), 2)))
    fact("side: he left of the giant button", lambda: (lambda g: (he(8, 374)[2] < g[2] - .3, f"he {he(8, 374)[2]:.1f}, button {g[2]:.1f}"))(max(of(D(8)[374], "button"), key=lambda x: x[5])))
    fact("small button beside the giant", lambda: (any(.3 < x[5] < .5 for x in of(D(8)[372], "button")), len(of(D(8)[372], "button"))))
    def wall(c):                                                               # those that hang on the wall: the plan also wants a heap on the ground
        B = of(c, "button"); Z = [round(x[4], 1) for x in B if x[3] > .6]; z = max(set(Z), key=Z.count) if Z else None; return [x for x in B if z is not None and abs(x[4] - z) < .11 and (x[3] > .3 or len(Z) > 20)]
    fact("count: 85 buttons on the wall", lambda: (len(wall(D(7)[324])) in range(84, 88), len(wall(D(7)[324]))))
    fact("second: last button at 317", lambda: (lambda n: at(first(7, lambda c: n > 10 and len(wall(c)) >= n), 317, 5))(len(wall(D(7)[325]))))
    fact("size: real cake 1.80 m", lambda: (near(wide(14, 658, "cake"), 1.8, .11), round(wide(14, 658, "cake"), 2)))
    fact("second: cake swells at 639", lambda: at(first(14, lambda c: any(x[5] > 1.2 for x in of(c, "cake"))), 641, 5))
    fact("side: he left of the big cake", lambda: (lambda g: (he(14, 658)[2] < g[2] - .3, f"he {he(14, 658)[2]:.1f}, cake {g[2]:.1f}"))(max(of(D(14)[658], "cake"), key=lambda x: x[5])))
    white = lambda c: [x for x in of(c, "block") if re.search("white|quartz|milk|snow|bone", x[7]) and x[5] > .8]; high = lambda L: sum(x[6] for x in L); rest = lambda L: L and max(x[3] + x[6] for x in L)
    fact("3 milk blocks stand on the ground, 3 m high", lambda: (near(high(white(D(11)[478])), 3, .2) and near(rest(white(D(11)[478])), 3, .4), f"{high(white(D(11)[478])):.1f} m of blocks"))
    fact("second: 3rd milk block lands at 468", lambda: at(first(11, lambda c: near(high(white(c)), 3, .2) and near(rest(white(c)), 3, .25)), 468))
    planks = lambda c: [x for x in of(c, "block") if "plank" in x[7]]
    fact("size: plank block 1 m", lambda: (near(max(x[5] for x in planks(D(4)[140])), 1, .06), round(max(x[5] for x in planks(D(4)[140])), 2)))
    def lands(n, want, pick):
        Y = [(k, max((x[3] for x in pick(D(n)[k])), default=None)) for k in sorted(D(n))]; Y = [(k, y) for k, y in Y if y is not None]; end = Y[-1][1]; moved = {k for (k, y), (_, z) in zip(Y[1:], Y) if z - y > .08}; ends = [k + 1 for k in moved if k + 1 not in moved]; return any(near(e, want, 5) for e in ends), min(ends, key=lambda e: abs(e - want), default=None)
    fact("second: plank block caught at 122", lambda: lands(4, 122, lambda c: [x for x in planks(c) if x[5] > .7]))
    hay = lambda c: [x for x in of(c, "block") if "hay" in x[7]]
    fact("size: hay slab 0.33 m high", lambda: (near(max(x[6] for x in hay(D(12)[515])), .33, .04), round(max(x[6] for x in hay(D(12)[515])), 2)))
    fact("second: hay lands at 505", lambda: lands(12, 505, hay))
    fact("count: column of 4 blocks", lambda: (lambda n: (n == 4, n))(max(len([x for x in planks(D(2)[k]) if x[5] > .7]) for k in range(51, 60))))
    fact("second: planks split at 239", lambda: at(first(6, lambda c: not [x for x in planks(c) if x[5] > .8]), 239, 5))
    fact("size: cake in the game 0.88 m", lambda: (near(wide(9, 410, "cake"), .88, .06), round(wide(9, 410, "cake"), 2)))
    fact("the cake is yanked down at 434", lambda: lands(10, 440, lambda c: of(c, "cake")))
    for n, words, t in ((8, "1.65", 358), (8, "0.38", 358), (7, "85", 317), (9, "0.88", 404), (11, "3,000", 468), (12, "50", 505), (14, "1.8", 639), (3, "1 b", 88), (4, "1 b", 122)): fact(f"label \"{words}\" at {t}", lambda n=n, w=words, t=t: at(first(n, lambda c: any(w in x[1].lower() for x in of(c, "label"))), t, 8))
    return O
def load(v):
    d = os.path.join(V, v, "flow"); L = [json.loads(l) for l in open(os.path.join(d, "ledger.jsonl"), encoding="utf-8")] if os.path.isfile(os.path.join(d, "ledger.jsonl")) else []; T = [json.loads(l) for l in open(os.path.join(d, "talk.jsonl"), encoding="utf-8")] if os.path.isfile(os.path.join(d, "talk.jsonl")) else []; F = json.load(open(os.path.join(V, v, "flow.json"), encoding="utf-8")); return L, T, F
def code_at(v, version=None):
    f = sorted(glob.glob(os.path.join(glob.escape(os.path.join(V, v, "flow", "shots")), "v*.json")), key=lambda f: int(re.findall(r"\d+", f)[-1]))
    if not f: return None
    t = json.load(open(f[-1] if version is None else f[version], encoding="utf-8"))["text"]; return {m[1]: m[0].strip() for m in re.finditer(r"^def (shot_\d+)\(.*?(?=^## part|\Z)", t, re.M | re.S)}
def look(v):
    """measured once for each state of the ledger, then kept"""
    import pickle, hashlib; f = os.path.join(V, v, "flow", "ledger.jsonl"); mark = f"{os.path.getsize(f)} {hashlib.md5(open(__file__, 'rb').read()).hexdigest()}"; k = os.path.join(APP, "cache", "talking", "measured", v + ".pkl"); os.makedirs(os.path.dirname(k), exist_ok=True)
    try: had = pickle.load(open(k, "rb"))
    except (OSError, EOFError, pickle.PickleError): had = None
    if had and had[0] == mark: return had[1]
    r = look_(v); r["done"] = state(v); pickle.dump((mark, {**r, "film": None}), open(k, "wb")) if r["done"] == "finished" else None; return r
def state(v):
    F = json.load(open(os.path.join(V, v, "flow.json"), encoding="utf-8")); return (F.get("run") or F).get("state")
def look_(v):
    """one video of the animator -> everything measured"""
    L, T, F = load(v); C = code_at(v, 0); end = next((x["at"] - x["seconds"] - 1 for x in L if x["why"] in ("seat", "note")), 9e99); L, T = [[x for x in q if x["at"] < end] for q in (L, T)]      # the making only: what a note cost and changed is told by notes.py
    r = {"video": v, "way": re.sub(r"^shots_|(_\d+)+$", "", v), "credits": sum(x["credits"] for x in L), "strong": sum(x["credits"] for x in L if x["model"] != "haiku"), "calls": len(L), "worked": sum(x["seconds"] for x in L), "wall": max((x["at"] for x in L), default=0) - min((x["at"] - x["seconds"] for x in L), default=0), "clashes": [x for x in T if "over" in x], "crossed": sum(n for x in L for k, n in x["heard"].items() if k not in ("plan", "places", "seconds")), "read": sum(sum(x["heard"].values()) for x in L), "again": sum(x["why"] not in ("first",) for x in L), "done": F["run"]["state"] if "run" in F else F.get("state")}
    if C is None: return {**r, "facts": {}, "broken": 14}
    tr = trace(C); r["facts"] = facts(tr); r["broken"] = sum("error" in x for x in tr.values()); r["errors"] = {n: x["error"] for n, x in tr.items() if "error" in x}
    import flow_block_mc as X; S, P = X.shots({"plan": PLAN}), ["yard", "bakery"]; G = X.films([{"id": i, "code": c} for i, c in C.items()], S, P); r["notes"] = sum(len(x.get("notes") or []) for x in G.values()); r["pace"] = {i: round(st.median(x["pace"]), 3) for i, x in G.items() if x.get("pace")}; r["film"] = G
    ends = [X.together(x["seen"][str(max(map(int, x["seen"])))]) for x in G.values() if x.get("seen")]; face = [next((v for n, v in e.items() if n.endswith("'s face")), None) for e in ends]; r["face"] = sum(v is not None and X.whole(v) > .6 for v in face); return r
if __name__ == "__main__":
    A = sys.argv[1:]; full = "--facts" in A; js = A.pop(A.index("--json") + 1) if "--json" in A else None; A = [a for a in A if not a.startswith("--")]; import flow_tools
    from concurrent.futures import ProcessPoolExecutor
    N_ = [v for v in sorted(os.listdir(V)) if v.startswith("shots") and state(v) == "finished" and (not A or any(a in v for a in A)) and os.path.isfile(os.path.join(V, v, "flow", "ledger.jsonl"))]
    with ProcessPoolExecutor(4) as p: R = list(p.map(look, N_))
    W = {}
    for r in R: W.setdefault(r["way"], []).append(r)
    print(f"{'way':<14}{'n':>3}{'facts right':>14}{'broken':>8}{'notes':>7}{'faces':>7}{'credits':>9}{'strong%':>9}{'seconds':>9}{'calls':>7}{'handed':>9}{'clashes':>8}   facts of each run")
    m = lambda L, k: st.mean(x[k] for x in L)
    for w, L in sorted(W.items(), key=lambda q: -st.mean(sum(f[0] for f in x["facts"].values()) for x in q[1])):
        N = [sum(f[0] for f in x["facts"].values()) for x in L]; tot = max(len(x["facts"]) for x in L); print(f"{w:<14}{len(L):>3}{st.mean(N):>9.1f}/{tot:<4}{m(L, 'broken'):>8.1f}{st.mean(x.get('notes', 0) for x in L):>7.1f}{st.mean(x.get('face', 0) for x in L):>7.1f}{m(L, 'credits'):>9.1f}{100 * m(L, 'strong') / max(.01, m(L, 'credits')):>9.0f}{m(L, 'wall'):>9.0f}{m(L, 'calls'):>7.1f}{m(L, 'crossed'):>9.0f}{st.mean(len(x['clashes']) for x in L):>8.1f}   {N}")
        if full:
            for x in L: print("   ", x["video"], x["errors"] if x.get("errors") else "", "WRONG:", "; ".join(f"{k} ({q[1]})" for k, q in x["facts"].items() if not q[0]))
    if js: json.dump([{k: v for k, v in r.items() if k != "film"} for r in R], open(js, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
