# LOOKING AT THE RESULT BESIDE THE ORIGINAL, and the numbers a person's limits are held against.
#   python compare.py sheet out.jpg short.mp4 [short2.mp4 ...]    one still every 2 seconds; above each row of a short the ORIGINAL picture of the same moment
#   python compare.py count short.mp4                             seconds with no move at all, events a minute, share without a word, against the look's limits
#   python compare.py look look.json                              is this file a look the kit can use? (a full look, or {"base": "calm", "change": {...}} -> written out whole as look.json)
from core import *
def pieces_of(base):
    t = open(base[:-4] + ".cut.txt", encoding="utf-8").read(); return [tuple(map(float, m)) for m in re.findall(r"^\s*([\d.]+) to\s+([\d.]+) s\s+=\s+raw ([\d.]+) to ([\d.]+)", t, re.M)]
def one(f, t, w, h): return next(iter(frames(f, w, h, start=max(0, t), n=1)), np.zeros((h, w, 3), np.uint8))
def sheet_of(out, shorts, step=2.0, wide=150, across=16):
    R = []
    for s in shorts:
        P = load(s[:-4] + ".places.json"); base = P["base"]; D = load(base[:-4] + ".json"); raw, Q, I = D["source"], pieces_of(base), D["film"]; T = np.arange(1, P["n"] / FPS, step); rh = round(wide * I["h"] / I["w"]) if I["w"] > I["h"] else round(wide * 1.2); h = round(wide * H / W)
        for a in range(0, len(T), across):
            row = np.full((22 + rh + 6 + h + 14, across * (wide + 4), 3), 24, np.uint8)
            for k, t in enumerate(T[a:a + across]):
                q = next((q for q in Q if q[0] <= t < q[1]), Q[-1]); r = q[2] + (t - q[0]) * (q[3] - q[2]) / max(.01, q[1] - q[0]); x = k * (wide + 4); row[22:22 + rh, x:x + wide] = one(raw, r, wide, rh); row[28 + rh:28 + rh + h, x:x + wide] = one(s, t, wide, h)
                cv2.putText(row, f"{t:.0f} s", (x + 2, 16), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA)
            R.append(row)
        R.append(np.full((14, across * (wide + 4), 3), 90, np.uint8))
    cv2.imencode(".jpg", np.vstack(R[:-1]), [cv2.IMWRITE_JPEG_QUALITY, 86])[1].tofile(out); return out
def count(short):
    P = load(short[:-4] + ".places.json"); n, L = P["n"], P["look"]["limits"]; words = load(P["base"][:-4] + ".json")["words"]; E = [(r["f0"], r["f1"]) for r in P["log"] if r["what"] in ("move", "thing", "turn") and r.get("kind") not in ("cut", "soft", "zoom cut")]; G = [(r["f0"], r["f1"]) for r in P["log"] if r["what"] == "step"]; busy = np.zeros(n, bool)
    for a, b in E + G: busy[max(0, a):b] = True
    talk = np.zeros(n, bool)
    for w in words: talk[int(w["s"] * FPS):int(w["e"] * FPS) + 8] = True
    runs, a = [], None
    for i, b in enumerate([*busy, True]):
        if not b and a is None: a = i
        if b and a is not None: runs.append((i - a, a)); a = None
    m = n / FPS / 60; far = max(runs or [(0, 0)]); lo, hi = L["moves_a_minute"]
    return f"{n / FPS:.1f} s long. No move, thing, turn or step for {(~busy).sum() / FPS:.1f} s together; longest {far[0] / FPS:.1f} s, from {far[1] / FPS:.1f} s (this look allows {L['still_at_most']:.0f}).\n{len(E) / m:.1f} moves, things and turns a minute (this look wants {lo} to {hi}); the lower part grew {len(G)} times.\nWithout a word: {(~talk).sum() / n:.0%} of the time."
def look_file(f):
    d = load(f)
    if "change" in d or "base" in d:
        full = look(d.get("base", "calm"), d.get("change")); known = look(d.get("base", "calm"))
        bad = [f"{k}.{q}" if isinstance(v, dict) else k for k, v in (d.get("change") or {}).items() for q in (v if isinstance(v, dict) else [None]) if k not in known or q is not None and k != "colours" and q not in known.get(k, {}) and (k, q) not in (("surface", "window"), ("type", "stamp"), ("type", "swell"), ("type", "rim"), ("captions", "font"), ("captions", "colours"), ("captions", "only"), ("captions", "solid"))]
        if bad: raise Wrong("a look has no such settings: " + ", ".join(bad))
        d = full; save(f, d)
    for k, v in d["colours"].items():
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(v)): raise Wrong(f"colour {k}: \"{v}\" is not of the form #RRGGBB")
    for k, v in d["type"].items():
        if k == "swell" and not 0 <= float(v) <= .06: raise Wrong("type.swell (how much fatter the loud letters get) goes from 0 to 0.06")
        if k == "rim" and not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(v)): raise Wrong(f"type.rim: \"{v}\" is not of the form #RRGGBB")
        if k not in ("case", "swell", "rim") and v not in FONTS and not os.path.isfile("C:/Windows/Fonts/" + str(v)): raise Wrong(f"letters {k}: \"{v}\" is not there; there are: {', '.join(FONTS)}")
    ks = ("none", "tape", "card", "sticker")
    if d["surface"]["kind"] not in ks: raise Wrong(f"surface.kind is one of {', '.join(ks)}")
    lo, hi = d["limits"]["moves_a_minute"]
    if not 0 <= lo < hi <= 40: raise Wrong("limits.moves_a_minute wants [least, most]")
    import turns as TU
    base = [k for n in ("raw", "clean", "playful", "calm") for v in look(n)["turns"].values() if isinstance(v, (str, list)) for k in ([v] if isinstance(v, str) else v)] + ["cut", "zoom cut", "soft"]
    for k, v in d["turns"].items():
        for q in (v if isinstance(v, list) else [v]):
            if isinstance(q, str) and q not in base: raise Wrong(f"turns.{k}: there is no \"{q}\"; there are: {', '.join(dict.fromkeys(base))}")
    return "a look the kit can use"
if __name__ == "__main__":
    a = sys.argv[1:]
    try: print(sheet_of(a[1], a[2:]) if a[:1] == ["sheet"] and len(a) > 2 else count(a[1]) if a[:1] == ["count"] and len(a) == 2 else look_file(a[1]) if a[:1] == ["look"] and len(a) == 2 else open(__file__, encoding="utf-8").read().split("\nfrom")[0])
    except (Wrong, KeyError, TypeError, ValueError) as e: print("WRONG:", e if isinstance(e, Wrong) else f"{type(e).__name__} {e}"); sys.exit(1)
