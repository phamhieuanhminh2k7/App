# THE STAGE CHECKS. No model. They read one thing only, the TRACE: ten pictures a second, each with what is on screen
# (words with box, spoken-word number, how much of it can be seen; the drawing's box and fingerprint; named states) and
# what the pixels say (share used, share changed). Any surface that can write this can be checked.
#   python "research/night of roles/the stage/stage_checks.py" table [--md]        all traces, counts by fault type
#   python ".../stage_checks.py" show NAME                                        every fault with its seconds
#   python ".../stage_checks.py" diff BEFORE AFTER [--words 3,4] [--screens 2] [--attrs colour,size]   what a fix changed
#   python ".../stage_checks.py" video NAME FILE.mp4                              pixel checks only, any video
import sys, os, json, gzip, re, glob, statistics
H = "research/night of roles/the stage"
T = dict(EMPTY_USED=.13, EMPTY_EXT=.30, EMPTY_S=1.0, STILL_S=3.0, DRAWING_STILL_S=4.0, STILL_CHG=.004, EARLY=.45, LATE=.45, SHORT=.35, STAYS=3.5, TINY=55, LITTLE_LONE=.3, COVER=.8, LEFT=.3)
TYPES = ["EMPTY", "LONE", "STILL", "TIMING", "DOUBLE", "LEFTOVER", "BLANK", "STATE", "TINY", "OVER", "CUT"]
LITTLE = set("a an and as at be but by for from he i if in is it its me my no of on or our she so than that the their then they this to was we were with you your".split())
def norm(s): return re.sub(r"[^\w%]", "", str(s).lower().replace("’", "").replace("'", ""))
def load(name):
    p = name if os.path.exists(name) else f"{H}/traces/{name}.json.gz"
    with gzip.open(p, "rt", encoding="utf-8") as f: return json.load(f)
def runs(flags, dt, least):
    """flags: [(t, value or None)] -> [(t0, t1, first value)] for stretches at least `least` long"""
    out, start, val, last = [], None, None, None
    for t, v in flags + [(None, None)]:
        if v is not None and t is not None:
            if start is None: start, val = t, v
            last = t
        elif start is not None:
            if last + dt - start >= least - 1e-6: out.append((round(start, 1), round(last + dt, 1), val))
            start = None
    return out
def area(b): return max(0, b[2] - b[0]) * max(0, b[3] - b[1])
def inter(a, b): return area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])
def seen(w, a=.5): return w["a"] >= a and w.get("vis", 1) >= .25 and w["b"][2] > 20 and w["b"][3] > 20 and w["b"][0] < w.get("W", 1e9) and w["b"][1] < w.get("H", 1e9)

def check(tr, plan=None, merge=True):
    F = tr["frames"]
    for f in F:
        for w in f["words"]: w["W"], w["H"] = tr["w"] - 20, tr["h"] - 20
    dt = F[1]["t"] - F[0]["t"]; W = tr.get("words") or []; out = {k: [] for k in TYPES}; SIZE = tr["w"] * tr["h"]
    def add(k, t0, t1, what): out[k].append((t0, t1, what))
    def stretch(kind, key, least, what=lambda v: str(v)):
        for a, b, v in runs([(f["t"], key(f)) for f in F], dt, least): add(kind, a, b, what(v))
    end = F[-1]["t"]
    # ---- from pixels alone
    stretch("EMPTY", lambda f: None if f["t"] < .5 or f["used"] < .005 else (f"used {f['used']:.0%}" if f["used"] < T["EMPTY_USED"] or not f["ext"] or area(f["ext"]) < T["EMPTY_EXT"] else None), T["EMPTY_S"])
    stretch("BLANK", lambda f: "nothing on screen" if f["used"] < .005 and .2 < f["t"] < end - .3 else None, .2)
    stretch("STILL", lambda f: "whole picture" if f["chg"] is not None and f["chg"] < T["STILL_CHG"] and f["t"] < end - 1.2 else None, T["STILL_S"])
    prev = None; flags = []
    for f in F:
        p = f.get("pic"); same = p and prev and p["h"] == prev["h"] and area(p["b"]) > .04 * SIZE and f["t"] < end - 1.2
        flags.append((f["t"], "the drawing" if same else None)); prev = p
    for a, b, v in runs(flags, dt, T["DRAWING_STILL_S"]):
        if not any(a < y and x < b for x, y, _ in out["STILL"]): add("STILL", a, b, v)
    if not any(f.get("words") for f in F): return out
    # ---- from the words
    shown = {}                                    # spoken number -> [times it can be seen]
    for f in F:
        for w in f["words"]:
            if not seen(w): continue
            i = w["i"]
            if i is None and W:                   # a word painted by a piece: give it to the nearest spoken word of the same text
                c = [j for j, x in enumerate(W) if norm(x["w"]) == norm(w["txt"]) and x["s"] - 1.5 <= f["t"] <= x["e"] + 3]
                past = [j for j in c if W[j]["s"] <= f["t"] + .3]                 # a word on screen is the last one SAID; only else one to come
                i = max(past) if past else (min(c) if c else None)
                w["i2"] = i
            if i is not None: shown.setdefault(i, []).append(f["t"])
    for i, x in enumerate(W):
        ts = shown.get(i)
        if x["s"] > end - .2 or len(norm(x["w"])) == 0 or (i in tr.get("painted", []) and i not in shown): continue
        if not ts: add("TIMING", round(x["s"], 1), round(x["e"], 1), f"'{x['w']}' is never seen"); continue
        if ts[0] < x["s"] - T["EARLY"]: add("TIMING", round(ts[0], 1), round(x["s"], 1), f"'{x['w']}' {x['s'] - ts[0]:.1f} s before it is heard")
        elif ts[0] > x["s"] + T["LATE"]: add("TIMING", round(x["s"], 1), round(ts[0], 1), f"'{x['w']}' {ts[0] - x['s']:.1f} s late")
        stint = [t for t in ts if t - ts[0] < 30]; run_end = stint[0]
        for t in stint[1:]:
            if t - run_end > dt * 1.5: break
            run_end = t
        if run_end + dt - ts[0] < T["SHORT"] and x["s"] < end - 1: add("TIMING", round(ts[0], 1), round(run_end + dt, 1), f"'{x['w']}' is gone after {run_end + dt - ts[0]:.1f} s")
        if run_end > x["e"] + T["STAYS"] and run_end < end - 1.5: add("TIMING", round(x["e"], 1), round(run_end, 1), f"'{x['w']}' stays {run_end - x['e']:.1f} s after it is heard")
    # doubles: two copies of one text that can both be seen (another colour, or another place)
    def doubles(f):
        G = {}
        for w in f["words"]:
            if seen(w) and w.get("seen", 1) > 150 and (len(norm(w["txt"])) >= 3 and norm(w["txt"]) not in LITTLE or any(c.isdigit() for c in w["txt"])) and w["txt"] == (w.get("full") or w["txt"]): G.setdefault(norm(w["txt"]), []).append(w)
        for k, L in G.items():
            if len(L) < 2: continue
            said = sum(norm(x["w"]) == k and x["s"] - 1.5 <= f["t"] <= x["e"] + 2 for x in W)
            L = sorted(L, key=lambda w: -w.get("seen", 0)); top = L[0].get("seen", 1); other = []
            for w in L:
                if w.get("seen", top) < .12 * top: continue
                col = lambda a, b: sum(abs(x - y) for x, y in zip(a["col"], b["col"]))
                if all(col(w, o) > 90 or inter(w["b"], o["b"]) < .3 * min(area(w["b"]), area(o["b"])) for o in other): other.append(w)
            row = len(other) >= 4                  # four or more in a row is a drawn pattern (x2 x2 x2 x2), not a mistake
            if not row and len(other) > max(1, said): yield k, other
    keys = {}
    for f in F:
        for k, L in doubles(f): keys.setdefault(k, {})[f["t"]] = L
    for k, m in keys.items():
        for a, b, v in runs([(f["t"], "x" if f["t"] in m else None) for f in F], dt, .2):
            L = next(m[t] for t in m if t >= a - .05); add("DOUBLE", a, b, f"'{k}' {len(L)} times (screen {L[0]['s']})")
    # lone small word opening a screen; leftovers; covered; tiny; cut
    n = {}
    for f in F:
        for k in {(w["txt"], tuple(v // 40 for v in w["b"])) for w in f["words"]}: n[k] = n.get(k, 0) + 1
    mark = {k for k, c in n.items() if c > .6 * len(F)}       # a fixed corner mark is not a word of the film
    def lone(f):
        V = [w for w in f["words"] if seen(w) and (w["txt"], tuple(v // 40 for v in w["b"])) not in mark]
        if len({(w["s"], w["tid"], w["txt"]) for w in V}) != 1: return None
        w = V[0]
        if not (norm(w["txt"]) in LITTLE or len(norm(w["txt"])) <= 3) or area(w["b"]) > .06 * SIZE: return None
        return f"'{w['txt']}' alone"
    stretch("LONE", lone, T["LITTLE_LONE"])
    def left(f):
        V = [w for w in f["words"] if w["a"] >= .35 and w.get("vis", 1) >= .2 and w["s"]]
        ids = sorted({w["s"] for w in V})
        if len(ids) < 2: return None
        return "'" + " ".join(w["txt"] for w in V if w["s"] == ids[0])[:30] + f"' of screen {ids[0]} still there"
    stretch("LEFTOVER", left, T["LEFT"])
    def per_word(kind, least, test, label):
        seenk = {}
        for f in F:
            for w in f["words"]:
                v = test(f, w)
                if v is not None: seenk.setdefault((w["s"], norm(w["txt"])), {})[f["t"]] = v
        done = set()
        for k, m in seenk.items():
            if kind == "TINY" and k[1] in done: continue       # one small word said once, not once a screen
            done.add(k[1])
            for a, b, v in runs([(f["t"], m.get(f["t"])) for f in F], dt, least): add(kind, a, b, label(k, v))
    def covered(f, w):
        if w["a"] < .8 or w.get("vis", 1) >= T["COVER"] or w.get("seen", 1) < 50: return None
        if any(o is not w and norm(o["txt"]) == norm(w["txt"]) and inter(o["b"], w["b"]) > .3 * area(w["b"]) for o in f["words"]): return None   # that is a double
        return f"{1 - w['vis']:.0%} of it hidden"
    per_word("OVER", .3, covered, lambda k, v: f"'{k[1]}' {v}")
    def onword(f, w):
        if w["a"] < .6 or w.get("vis", 1) < .25: return None
        for o in f["words"]:
            if o is w or norm(o["txt"]) == norm(w["txt"]) or o["a"] < .6 or o.get("vis", 1) < .25 or len(o["txt"]) < 2 or len(w["txt"]) < 2: continue
            if inter(o["b"], w["b"]) > .2 * min(area(o["b"]), area(w["b"])) and area(w["b"]) <= area(o["b"]): return o["txt"]
        return None
    per_word("OVER", .3, onword, lambda k, v: f"'{k[1]}' on the word '{v}'")
    size = {}
    def tiny(f, w):
        if w["a"] < .9 or w.get("vis", 1) < .5 or not re.search(r"[A-Za-z0-9]", w["txt"]): return None
        h = w["b"][3] - w["b"][1]
        return f"{h} px high" if h < T["TINY"] * tr["h"] / 1920 else None
    per_word("TINY", .5, tiny, lambda k, v: f"'{k[1]}' {v}")
    def cut(f, w):
        if w["a"] < .8: return None
        b = w["b"]; wid = max(1, b[2] - b[0]); hi = max(1, b[3] - b[1])
        o = max(-b[0], b[2] - tr["w"], 0) / wid + max(-b[1], b[3] - tr["h"], 0) / hi
        if inter(b, [0, 0, tr["w"], tr["h"]]) <= .05 * area(b): return None          # wholly off the picture: not shown at all
        return f"{o:.0%} outside" if o > .08 and w.get("vis", 1) > 0 else None
    per_word("CUT", .5, cut, lambda k, v: f"'{k[1]}' {v}")
    if plan: states(tr, plan, add, dt)
    for k in ("TINY", "CUT", "OVER") if merge else ():              # one stretch of time is one fault, however many words it holds
        M = []
        for a, b, w in sorted(out[k]):
            if M and a <= M[-1][1] + .15: M[-1] = (M[-1][0], max(M[-1][1], b), M[-1][2] if w in M[-1][2] else M[-1][2] + "; " + w)
            else: M.append((a, b, w))
        out[k] = M
    return out

OPPOSITE = [("empty", "fill full filled fills filling"), ("full", "empty empties drain"), ("closed shut", "open opens opened"), ("open opened", "close closed shut"), ("dead", "alive live lives born"),
            ("down low fallen fall", "up rise rises grow grows climb climbs"), ("small shrunk gone", "grow grows bigger more huge double doubles"), ("off dark", "on light lights")]
def states(tr, plan, add, dt):
    W = tr["words"]; P = json.load(open(plan, encoding="utf-8"))
    for d in P["drawings"]:
        for s, wi in d["goes"]:
            if s >= len(d["states"]) or wi >= len(W): continue
            name = d["states"][s]["name"].lower(); near = [norm(W[j]["w"]) for j in range(max(0, wi - 2), min(len(W), wi + 2))]
            for state_words, against in OPPOSITE:
                hit = [x for x in near if x in against.split()]
                if any(k in re.split(r"\W+", name) for k in state_words.split()) and hit:
                    add("STATE", round(W[wi]["s"], 1), round(W[wi]["s"] + 1, 1), f"{d['name']} turns '{name}' while the voice says '{hit[0]}'")
        series = [(f["t"], None if d["name"] not in f["names"] or abs(f["names"][d["name"]] - round(f["names"][d["name"]])) > .06 else int(round(f["names"][d["name"]]))) for f in tr["frames"]]   # settled states only
        S = []
        for t, v in series:
            if v is None: S.append(None); continue
            if S and S[-1] and S[-1][0] == v: S[-1][2] = t
            else: S.append([v, t, t])
        for i, x in enumerate(S):
            if x and x[2] + dt - x[1] < 1.0 and x[2] < tr["frames"][-1]["t"] - 1: add("STATE", round(x[1], 1), round(x[2] + dt, 1), f"{d['name']} state {x[0]} ('{d['states'][min(x[0], len(d['states'])-1)]['name']}') seen only {x[2] + dt - x[1]:.1f} s")

# ---------- a fix: everything that changed, against what the note named ----------
def profile(tr):
    words, pics = {}, {}
    for f in tr["frames"]:
        for w in f["words"]:
            if w["a"] < .5 or w.get("vis", 1) < .25: continue
            k = (w["s"], norm(w["txt"]), w["i"]); words.setdefault(k, []).append((f["t"], w["b"], tuple(w["col"])))
        sc = 0
        for s in tr.get("screens", []):
            if s["t0"] <= f["t"] + 1e-6: sc = s["n"]
        if f.get("pic"): pics.setdefault(sc, []).append(f["pic"])
    def med(L, i): return statistics.median(x[i] for x in L)
    wp = {k: {"from": v[0][0], "to": v[-1][0], "x": med([x[1] for x in v], 0) / 2 + med([x[1] for x in v], 2) / 2, "y": med([x[1] for x in v], 1) / 2 + med([x[1] for x in v], 3) / 2,
              "size": med([x[1] for x in v], 3) - med([x[1] for x in v], 1), "colour": v[len(v) // 2][2]} for k, v in words.items()}
    pp = {s: {"area": statistics.median(area(p["b"]) for p in v), "shape": sorted({p["h"] for p in v}), "places": sorted({p.get("hs", p["h"]) for p in v})} for s, v in pics.items()}
    return wp, pp
def diff(a, b, words=(), screens=(), attrs=()):
    """-> (every change [(screen, what, attribute, detail)], those the note did not name)"""
    wa, pa = profile(a); wb, pb = profile(b); C = []
    for k in sorted(set(wa) | set(wb), key=lambda k: (k[0], str(k[2]), k[1])):
        x, y = wa.get(k), wb.get(k); s, txt, i = k
        if not x: C.append((s, txt, "appeared", "new on screen")); continue
        if not y: C.append((s, txt, "gone", "no longer shown")); continue
        if abs(x["from"] - y["from"]) > .15 or abs(x["to"] - y["to"]) > .25: C.append((s, txt, "time", f"{x['from']:.1f}-{x['to']:.1f} -> {y['from']:.1f}-{y['to']:.1f} s"))
        if abs(x["size"] - y["size"]) > .08 * max(x["size"], 1): C.append((s, txt, "size", f"{x['size']:.0f} -> {y['size']:.0f} px ({y['size'] / max(x['size'], 1):.2f}x)"))
        elif abs(x["x"] - y["x"]) > 25 or abs(x["y"] - y["y"]) > 25: C.append((s, txt, "place", f"moved {y['x'] - x['x']:.0f},{y['y'] - x['y']:.0f}"))
        if sum(abs(i - j) for i, j in zip(x["colour"], y["colour"])) > 40: C.append((s, txt, "colour", f"{x['colour']} -> {y['colour']}"))
    for s in sorted(set(pa) | set(pb)):
        x, y = pa.get(s), pb.get(s)
        if not x or not y: C.append((s, "(drawing)", "gone" if x else "appeared", "drawing"))
        elif x["shape"] != y["shape"]:
            C.append((s, "(drawing)", "colour" if x["places"] == y["places"] else "drawing", f"area {x['area'] / 1e3:.0f}k -> {y['area'] / 1e3:.0f}k"))
    idx = {k[1]: k[2] for k in wa}
    def named(c):
        s, what, at, _ = c
        if screens and s not in screens: return False
        if words and what != "(drawing)" and not any(k[0] == s and k[1] == what and k[2] in words for k in wa): return False
        if attrs and at not in attrs: return False
        return bool(screens or words or attrs)
    return C, [c for c in C if not named(c)]

def counts(out): return {k: len(v) for k, v in out.items()}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); cmd = sys.argv[1]; R = json.load(open(H + "/results.json", encoding="utf-8"))
    if cmd == "table":
        rows = []
        print("| result | lead | s | " + " | ".join(TYPES) + " |\n|---|---|---|" + "---|" * len(TYPES)); total = {k: 0 for k in TYPES}; secs = dict(total); hit = dict(total); full = {}
        for r in R:
            if not os.path.exists(f"{H}/traces/{r['name']}.json.gz"): continue
            tr = load(r["name"]); o = check(tr, r.get("plan")); full[r["name"]] = o; c = counts(o)
            for k in TYPES: total[k] += c[k]; secs[k] += sum(b - a for a, b, _ in o[k]); hit[k] += bool(c[k])
            na = "" if any(f.get("words") for f in tr["frames"]) else "-"
            print(f"| {r['name']} | {r['lead']} | {tr['frames'][-1]['t']:.0f} | " + " | ".join(str(c[k]) if not (na and k in ('LONE','TIMING','DOUBLE','LEFTOVER','TINY','OVER','CUT')) else "-" for k in TYPES) + " |")
        print("| **all** | | | " + " | ".join(str(total[k]) for k in TYPES) + " |")
        print("| seconds | | | " + " | ".join(f"{secs[k]:.0f}" for k in TYPES) + " |")
        print("| results with it | | | " + " | ".join(str(hit[k]) for k in TYPES) + " |")
        json.dump(full, open(H + "/faults.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    elif cmd == "show":
        r = next(r for r in R if r["name"] == sys.argv[2]); o = check(load(r["name"]), r.get("plan"))
        for k in TYPES:
            for a, b, w in sorted(o[k]): print(f"{k:9} {a:5.1f}-{b:5.1f}  {w}")
    elif cmd == "diff":
        opt = {}
        for i, a in enumerate(sys.argv):
            if a in ("--words", "--screens"): opt[a[2:]] = tuple(int(v) for v in sys.argv[i + 1].split(","))
            if a == "--attrs": opt["attrs"] = tuple(sys.argv[i + 1].split(","))
        C, un = diff(load(sys.argv[2]), load(sys.argv[3]), **opt)
        print(f"{len(C)} things changed, {len(un)} of them not named by the note" if opt else f"{len(C)} things changed")
        for s, w, a, d in C: print(f"  screen {s:2} {w:14} {a:8} {d}{'   <- not asked' if opt and (s, w, a, d) in un else ''}")
    elif cmd == "video":
        import video_trace
        o = check(video_trace.trace(sys.argv[3]))
        for k in ("EMPTY", "STILL", "BLANK"):
            for a, b, w in o[k]: print(f"{k:9} {a:5.1f}-{b:5.1f}  {w}")
