# The kit's cut.py with TWO differences. "middle": 0.72 in a row of "keep" = where in the wide picture (0 left, 1 right) the middle of the frame stands for this stretch (the kit follows faces and hands, and there are none it finds here). And: a stretch given in seconds, {"at": [from, to]}, stays whole, with every silence in it. (The kit takes pauses over 0.95 s out of it and begins it at the first word: the wait for the light was lost.)
#   python cutting.py check SEEN plan.json | cutting.py SEEN plan.json base.mp4 | cutting.py again base.mp4
#   python cutting.py rows SEEN plan.json out      wide films: sheets "out 1.jpg" ... with three stills for each kept row and a scale of tenths, to read off "middle"
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from core import *
import cut as C
_pieces, _framed = C.pieces, C.framed
def framed(S, p, how, high=H): return _framed(S, p, float(p["middle"]) if p.get("middle") is not None else how, high)
C.framed = framed
class Quiet(C.Source):
    """the loudness of the raw film alone, kept beside what was seen: a plan is checked without decoding a sound"""
    def __init__(s, seen):
        f = os.path.join(seen, "levels.npz")
        if not os.path.isfile(f): C.Source.__init__(s, seen); np.savez(f, lev=s.lev, one=[s.talk, s.long, s.floor]); return
        s.d = load(os.path.join(seen, "seen.json")); s.T, s.I, s.f = s.d["words"], s.d["film"], s.d["source"]; q = np.load(f); s.lev = q["lev"]; s.talk, s.long, s.floor = map(float, q["one"])
def edge(S, t):
    """the quietest moment within 0.12 s, so that the join is not heard"""
    return (t, S.level(t)) if S.clean(S.level(t)) else S.quietest(max(0, t - .12), min(S.long, t + .12))
def pieces(S, plan):
    K = plan.get("keep") or []
    if not K: return _pieces(S, plan)
    for n, k in enumerate(K, 1):
        if k.get("middle") is not None and not 0 <= k["middle"] <= 1: raise Wrong(f"keep {n}: \"middle\" is 0 (left) to 1 (right)")
    at = {n: k["at"] for n, k in enumerate(K) if k.get("at")}
    P, log = _pieces(S, {**plan, "keep": [{**k, "why": f"\0{n}\0{k.get('why', '')}"} for n, k in enumerate(K)]}); out, done = [], set()
    for p in P:
        _, n, why = p["why"].split("\0", 2); n = int(n); p = {**p, "why": why, "middle": K[n].get("middle")}
        if n not in at: out.append(p); continue
        if n in done: continue
        done.add(n); a, da = edge(S, max(0, at[n][0])); b, dd = edge(S, min(S.long, at[n][1])); W_ = [i for i, w in enumerate(S.T) if a - .05 <= (w["s"] + w["e"]) / 2 <= b + .02]; out.append({"a": a, "b": b, "da": da, "dd": dd, "w": W_, "why": why, "new": True, "by": p["by"], "middle": p["middle"]})
        half = [w["w"] for w in S.T if not S.clean(S.level(a)) and w["s"] < a - .05 < w["e"] - .1 or not S.clean(S.level(b)) and w["s"] < b - .1 and w["e"] > b + .08]
        if half: raise Wrong(f"keep {n + 1}: {at[n]} begins or ends inside the word \"{half[0]}\"; take a second in a pause")
    inside = lambda r: any(r["from"] >= a - .3 and r["to"] <= b + .3 for a, b in at.values()); return out, [r for r in log if not inside(r)]
C.pieces = pieces
def rows(seen, plan, out):
    """for a WIDE film: three stills of the raw film for each row of "keep" (near its beginning, middle, end) with a scale of tenths, so that eyes can say where the thing stands -> sheets"""
    S = Quiet(seen); I = S.I; K = plan["keep"]; w = 480; h = round(w * I["h"] / I["w"]); R = []
    for n0 in range(0, len(K), 6):
        Q = K[n0:n0 + 6]; a = np.full((len(Q) * (h + 40), 3 * (w + 10) + 60, 3), 24, np.uint8)
        for r, k in enumerate(Q):
            if k.get("at"): x, y = k["at"]
            else: i, j = span(S.T, k, f"keep {n0 + r + 1}"); x, y = S.T[i]["s"], S.T[j]["e"]
            Y = r * (h + 40) + 34; cv2.putText(a, str(n0 + r + 1), (6, Y + h // 2), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (120, 230, 255), 2, cv2.LINE_AA)
            for c, u in enumerate((.12, .5, .88)):
                p = next(iter(frames(S.f, w, h, start=x + (y - x) * u, n=1, hdr=I["hdr"]))).copy(); X = 60 + c * (w + 10)
                for i in range(1, 10): cv2.line(p, (i * w // 10, 0), (i * w // 10, h), (255, 255, 255), 1); cv2.putText(a, f".{i}", (X + i * w // 10 - 7, Y - 4), cv2.FONT_HERSHEY_SIMPLEX, .4, (190, 190, 190), 1, cv2.LINE_AA)
                a[Y:Y + h, X:X + w] = p
        f = f"{out} {n0 // 6 + 1}.jpg"; cv2.imencode(".jpg", a, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(f); R.append(f)
    return R
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if len(a) == 2 and a[0] == "again": C.again(a[1])
        elif len(a) == 4 and a[0] == "rows": print("\n".join(rows(a[1], load(a[2]), a[3])))
        elif len(a) == 3 and a[0] == "check":
            S = Quiet(a[1]); P, log = pieces(S, load(a[2])); t = 0
            for p in P: d = (p["b"] - p["a"]) / p["by"]; print(f"{t:6.2f}  raw {p['a']:.2f} to {p['b']:.2f}  " + (" ".join(S.T[i]["w"] for i in p["w"]) or "(no words)")); t += d
            print(f"TOGETHER {t:.1f} s in {len(P)} pieces; gone:", *[f"  {r['from']:.1f} to {r['to']:.1f} {r['why']}: {r['words'][:90]}" for r in log if r["words"] and r["why"] != "not among what is kept"], sep="\n")
        elif len(a) == 3: C.cut(a[0], load(a[1]), a[2])
        else: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
