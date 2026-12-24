# THINGS laid into the footage. One row each: {"thing": kind, "from": "words", "to": "words", "how": "over" | "behind" | "insert", "where": "top" ... or [x, y] in pixels, "size": 0.8 to 1.3, ...its own keys (card things.md)}
# Every part comes on ITS word: "on": "word". What things are made of: things_ground.py. Following a spot: things_track.py. Pictures, clips, maps, words: things_more.py.
from things_ground import *
from things_track import Spot
def parts_of(v):
    """"£1.92" -> ("£", 1.92, "", 2 decimals)"""
    m = re.match(r"^(\D*?)(-?[\d,]*\.?\d+)(.*)$", str(v).strip()); return (m[1], float(m[2].replace(",", "")), m[3], len(m[2].split(".")[1]) if "." in m[2] else 0) if m else None
def amount(v):
    p = parts_of(v)
    if not p: raise Wrong(f"\"{v}\" is no number")
    return p[1]
def written(p, x): a, _, z, d = p; return f"{a}{x:,.{d}f}{z}" if "," in f"{x:,.{d}f}" and x >= 10000 else f"{a}{x:.{d}f}{z}"

class Number(Laid):
    """value, on, from (counts up or down to value and lands on its word), strike (the old value, crossed out just before), "strike on", note, "note on" """
    def build(s, k):
        it = s.it; bare = s.mode == "behind"; f = s.when(it); v = str(it["value"]); size = 290 * k * (1.25 if bare else 1); fn = s.fnt(True); most = 880 if bare else 800 * k; size *= min(1, most * (.84 if s.K == "sticker" else 1) / wide(v, fn, size)); st, note = it.get("strike"), it.get("note"); s.ground_under = s.K != "sticker"
        if (s.K == "tape" or s.K == "none" and not s.ins) and not bare: s.on_col = bgr(colour(s.L, "paper")) if s.K == "tape" else s.dark_col()
        W_ = lambda t, z, **q: s.words(t, z, bare=bare and s.K != "sticker", **q)
        s.keep = True; V = W_(v, size, loud=True); O = W_(st, size * .52, loud=True) if st else None; s.keep = False; N = [W_(l, 74 * k, quiet=s.K == "none") for l in wrap(cased(s.L, note), s.fnt(quiet=s.K == "none"), 74 * k, 760 * k)] if note else []
        air = (20 if bare or s.ins else 62 if s.K != "none" else 34) * k; gap = 46 * k; y = air; w = max([V.w, O.w if O else 0] + [n.w for n in N]) + 2 * air + (60 * k if s.K == "sticker" else 0); h = 2 * air + V.h + (O.h + gap if O else 0) + (gap * 1.15 + sum(n.h + 34 * k for n in N) - 34 * k if N else 0)
        left = s.K == "card" and not s.ins; X = lambda p: (air + p.w / 2) if left else w / 2                        # a card is set to the left edge, everything else stands in the middle
        h1 = air * 2 + O.h if O else h
        if s.K == "tape" and O and not bare and not s.ins:                      # the old price has its own scrap; the new one is slapped on under it
            ow = O.w + 2.4 * air; s.on_col = bgr(colour(s.L, "paper")); s.parts.append(Part(w / 2 - (w - ow) * .32, h1 / 2, s.f0, scrap(ow, h1, s.seed + 3, s.on_col, s.L["surface"]["torn"]), ground=True)); h2 = h - h1 + air * .9; s.parts.append(Part(w / 2, h - h2 / 2, f, scrap(w, h2, s.seed, s.on_col, s.L["surface"]["torn"], holders=False), ground=True)); X0 = X; X = lambda p, X0=X0: w / 2 - (w - ow) * .32 if p is O else X0(p)
        elif not bare and s.K != "sticker": s.ground(w, h, tall=[(s.f0, h1), (f, h)] if O and f > s.f0 + 6 else [(s.f0, 2 * air + V.h), (nf0, h)] if N and (nf0 := s.when(it, f, "note on")) > s.f0 + 6 else None)
        s.small = []
        if bare and N:                                                         # the number stands behind the person, its small words in front of him, under the face
            h -= gap * 1.15 + sum(n.h + 34 * k for n in N) - 34 * k; yy = 0
            for n in N: p = s.say(w / 2, yy + n.h / 2, n, s.when(it, f, "note on")); p.front = True; s.small.append(p); yy += n.h + 34 * k
            N = []
        if O:
            y += O.h / 2; s.say(X(O), y, O, s.f0, -3 if s.K == "sticker" else 0); c = s.when(it, max(s.f0 + 8, f - 9), "strike on"); r = O.w / 2 + 22 * k; Z = {"tape": [[(X(O) - r, y + 20 * k), (X(O) + r, y - 16 * k)]], "sticker": [[(X(O) - r, y + 30 * k), (X(O) + r, y - 30 * k)]]}.get(s.K, [[(X(O) - r, y), (X(O) + r, y)]])
            for z in Z: s.rule(z, c, "bad", {"tape": 13, "sticker": 18, "card": 9}.get(s.K, 4) * max(.8, k), n=5 if s.K == "tape" else 8, rim=s.K == "sticker", c=None if s.K != "sticker" else bgr(colour(s.L, "bad")))
            y += O.h / 2 + gap
        y += V.h / 2; fr = it.get("from value", it.get("start"))
        if fr is not None:                                                     # counting: ends on its word
            p = parts_of(v); p2 = parts_of(fr) or (0, 0.); a, b = p2[1], p[1]; f0 = s.f0; f1 = f if f - f0 >= 12 else f0 + 22; n = f1 - f0
            def now(u, vv, ff, n=n, f0=f0, f1=f1, a=a, b=b):
                q = clamp((tick(s.L, ff) - f0) / n); x = a + (b - a) * (1 - (1 - q) ** 2.2); pic = W_(written(p, x) if q < 1 else v, size, loud=True); e = ff - f1; g = 1 + .07 * math.sin(clamp(e / 7) * math.pi) if s.K in ("sticker", "card") and 0 <= e < 7 else 1; z = pic.p if not s.L["line"]["boil"] else dry(boiled(pic.p, vv), vv + 3); return spun(z, g, g, 0) if g != 1 else z
            s.parts.append(Part(X(V), y, f0, make=now, live=True))
        elif s.K == "sticker":                                                 # every figure is a sticker of its own
            s.keep = True; G = [s.words(c, size, loud=True, col="second" if i % 2 else "text") for i, c in enumerate(v)]; s.keep = False; tot = sum(g.w for g in G) + size * .1 * (len(G) - 1); x = w / 2 - tot / 2; g0 = font(fn, int(size)); base = y
            for i, (c, g) in enumerate(zip(v, G)): small = c in ".,"; s.say(x + g.w / 2, base + (0 if small else (-8, 9)[i % 2] * k), g, f + i * 2, 0 if small else (-4, 5, -3)[i % 3]); x += g.w + size * .1
        else: s.say(X(V), y, V, f)
        y += V.h / 2
        if s.K == "none" and N: s.rule([(w / 2 - V.w / 2, y + gap * .55), (w / 2 + V.w / 2, y + gap * .55)], f + 6, "accent", 3, 14)
        nf = s.when(it, f, "note on"); y += gap * 1.15
        for n in N: s.say(X(n), y + n.h / 2, n, nf + (4 if s.K == "sticker" else 0), 2 if s.K == "sticker" else 0); y += n.h + 34 * k
        return w, h

    def settle(s):
        F = union([s.show.face(f) for f in range(s.f0, s.f1, 3)]) if s.small else None; y = min(SAFE[3] - 130, F[3] + (F[3] - F[1]) * .22 + 50) if F else s.box[3] + 60
        for p in s.small: p.y += y - s.box[1]

class Sum(Laid):
    """lines: [{"t": "£2.00", "name": "a litre", "on": "word"}, {"t": "- 8p", ...}, {"t": "= £1.92", ...}]"""
    def build(s, k):
        R = [r if isinstance(r, dict) else {"t": r} for r in s.it["lines"]]; size = 132 * k; s.ground_under = True; Q = []; f = s.f0
        if s.K == "tape": s.on_col = bgr(colour(s.L, "paper"))
        elif s.K == "none" and not s.ins: s.on_col = s.dark_col()
        for i, r in enumerate(R): m = re.match(r"^\s*([-+=x\u00d7*/\u00f7\u2212])\s*(.*)$", str(r["t"])); op, t = (m[1], m[2]) if m else ("", str(r["t"])); f = s.when(r, f); Q.append([{"-": "\u2212", "x": "\u00d7", "*": "\u00d7", "/": "\u00f7"}.get(op, op), t, r.get("name", ""), f])
        fn = s.fnt(True); nz = 58 * k; V = [s.words(t, size * (1.18 if op == "=" else 1), loud=True, col="text") for op, t, _, _ in Q]; N = [s.words(n, nz, quiet=s.K == "none") if n else None for *_, n, _ in Q]; O = [s.words(op, size * .9, loud=True) if op else None for op, *_ in Q]
        air = 64 * k; lh = 172 * k; opw = 118 * k; vw = max(v.w for v in V); nw = max([n.w for n in N if n] + [0]); w = 2 * air + opw + vw + (nw + 44 * k if nw else 0); h = 2 * air + lh * len(Q) - 40 * k; s.ground(w, h, squares=int(48 * k) if s.K == "tape" else 0, tall=[(s.f0, h - lh * (len(Q) - 1))] + [(q[3], h - lh * (len(Q) - 1 - i)) for i, q in enumerate(Q) if i]); xr = air + opw + vw; y = air + lh / 2 - 20 * k
        for i, ((op, t, n, f), v, nn, o) in enumerate(zip(Q, V, N, O)):
            if op == "=":
                if s.K == "sticker": pw, ph = xr - air + 40 * k, size * 1.42; s.parts.append(Part(air - 10 * k + pw / 2, y + 8 * k, f, sticker_box(pw, ph, s.L, bgr(colour(s.L, "accent")), 36, 9, 4, 8), turn=-1.5)); v = s.words(t, size * 1.1, loud=True, on=bgr(colour(s.L, "accent")), cut=True); o = s.words("=", size * .9, loud=True, cut=True)
                else:
                    s.rule([(air - 4 * k, y - lh / 2 + 6 * k), (xr + 12 * k, y - lh / 2 + 2 * k)], f - 3 if f - 3 > s.f0 else f, wd={"tape": 9, "card": 5}.get(s.K, 3), passes=1)
                    if s.K == "tape": s.rule([(air + opw * .8, y + v.h / 2 + 26 * k), (xr + 10 * k, y + v.h / 2 + 20 * k)], f + 6, "bad", 10)
                    else: v = s.words(t, size * 1.18, loud=True, col="accent"); 
            if o: s.say(air + 34 * k, y, o, f)
            s.say(xr, y, v, f, side="right")
            if nn: s.say(xr + 44 * k, y + (v.h - nn.h) / 2, nn, f + 3, side="left")
            y += lh
        return w, h

class Chart(Laid):
    """bars: [{"name", "value" (number or "£1.99"), "on"}], "stress": a name; "line": true = points joined in time; "title" """
    big = 1.25
    def build(s, k):
        B = s.it["bars"]; s.ground_under = True; tz = 60 * k; top = 0; f = s.f0
        if not 2 <= len(B) <= 6: raise Wrong(f"thing {s.k + 1} (chart): 2 to 6 bars, not {len(B)}")
        X = []
        for b in B: f = s.when(b, f); X.append((str(b["name"]), str(b.get("show", b["value"])), amount(b["value"]), f))
        m = max(x[2] for x in X)
        if m <= 0 or min(x[2] for x in X) < 0: raise Wrong(f"thing {s.k + 1} (chart): bars need values above 0")
        if s.K == "tape" and not s.ins: s.on_col = CARDBOARD
        elif s.K == "none" and not s.ins: s.on_col = s.dark_col()
        s.stress = s.it.get("stress"); T = s.words(s.it["title"], 64 * k, loud=s.K != "none", quiet=s.K == "none") if s.it.get("title") else None; top = T.h + 58 * k if T else 0
        if s.it.get("line"): w, h = s.lines(X, m, k, top)
        else: w, h = {"tape": s.strips, "card": s.columns, "sticker": s.columns}.get(s.K, s.stems)(X, m, k, top)
        if T: s.say(60 * k if s.K == "card" else w / 2, 62 * k + T.h / 2, T, s.f0, side="left" if s.K == "card" else "mid")
        return w, h
    def hue(s, n, rest="soft"): return "accent" if s.stress is None or plain(s.stress) == plain(n) else rest
    def strips(s, X, m, k, top):
        """raw: every bar is a strip of tape torn to its length"""
        nz = 62 * k; N = [s.words(n, nz) for n, *_ in X]; V = [s.words(v, 88 * k, loud=True) for _, v, *_ in X]; air = 56 * k; w = 840 * k; x0 = air + 14 * k; most = w - x0 - max(v.w for v in V) - air - 26 * k; lh = 188 * k; h = 2 * air + top + lh * len(X) - 26 * k; s.ground(w, h, what="card"); y = air + top + 112 * k; s.rule([(x0 - 6, y - 118 * k), (x0 - 10, y + lh * (len(X) - 1) + 56 * k)], s.f0, wd=7, passes=1)
        for i, (n, v, a, f) in enumerate(X):
            c = {"accent": bgr(colour(s.L, "accent"))}.get(s.hue(n), bgr(colour(s.L, "paper"))); bw = max(30 * k, most * a / m); t = tape(bw, 84 * k, s.seed + i, c)
            def strip(u, vv, ff, t=t): q = t.copy(); e = int(t.shape[1] * clamp(u)); q[:, e:] = 0; return q
            s.say(x0 + 22 * k, y - 78 * k, N[i], s.f0, side="left"); s.parts.append(Part(x0 + bw / 2, y, f, make=strip, drawn=True, n=8, turn=(-.8, .6)[i % 2])); s.say(x0 + bw + 26 * k, y, V[i], f + 5, side="left"); y += lh
        return w, h
    def columns(s, X, m, k, top):
        """clean: narrow exact columns over a grid | playful: fat ones that bounce up"""
        fatc = s.K == "sticker"; air = 60 * k; w = (860 if len(X) > 2 else 700) * k; H0 = 460 * k; nz = 54 * k; step = (w - 2 * air) / len(X); bw = step * (.7 if fatc else .46); NL = [wrap(cased(s.L, n), s.fnt(), nz, step * .96) for n, *_ in X]; nz = min([nz] + [nz * step * .92 / wide(l, s.fnt(), int(nz)) for L in NL for l in L]); two = max(len(L) for L in NL) > 1; nn = [[s.words(l, nz) for l in L] for L in NL]
        lz = nz * 1.12; h = 2 * air + top + H0 + 170 * k + (lz if two else 0); base = h - air - 66 * k - (lz if two else 0); s.ground(w, h)
        if not fatc:
            for g in (0, .5, 1): s.parts.append(Part(w / 2, base - H0 * g, s.f0, pre([(np.full((3, int(w - 2 * air)), 200 if g == 0 else 58, np.uint8), s.col("text"))])))
        for i, (n, v, a, f) in enumerate(X):
            x = air + step * (i + .5); bh = max(10., H0 * a / m); hot = s.hue(n) == "accent"; c = bgr(colour(s.L, "accent" if hot else "text" if s.ins else "second")) if fatc else s.col("accent", least=3) if hot else mix(s.col("text"), s.on_col, .42)
            if fatc:
                P = 40
                def col(u, vv, ff, bh=bh, c=c, f=f): z = ease((ff - f + 1) / 16, "bounce"); q = np.zeros((int(H0 * 1.25) + 2 * P, int(bw * 1.3) + 2 * P, 4), np.uint8); g = max(14, bh * z); wd = bw * (1 + .16 * (1 - z) if z < 1 else 1 - .1 * (z - 1) * 6); b = _col(int(wd), int(g / 4) * 4, c, bgr(colour(s.L, "edge"))); onto(q, b, q.shape[1] / 2, q.shape[0] - P - g / 2); return q
                s.parts.append(Part(x, base + P - (int(H0 * 1.25) + 2 * P) / 2, f, make=col, live=True)); V = s.words(v, min(88 * k, 88 * k * step * .98 / wide(v, s.fnt(True), int(88 * k)) * .86), loud=True, cut=True); s.say(x, base - bh - 58 * k, V, f + 5, (-4, 4)[i % 2])
            else:
                b = round_mask(int(bw), int(bh + 14), 12 * k, 0); b[-14:] = 0; p = pre([(b, c)])
                def up(u, vv, ff, p=p): q = p.copy(); q[:int(p.shape[0] * (1 - clamp(u)))] = 0; return q
                s.parts.append(Part(x, base - bh / 2 + 7, f, make=up, drawn=True, n=12)); s.say(x, base - bh - 52 * k, s.words(v, min(76 * k, 76 * k * step * .96 / wide(v, s.fnt(True), int(76 * k))), loud=True, col="text"), f + 6)
            for j, l in enumerate(nn[i]): s.say(x, base + 58 * k + j * lz, l, s.f0)
        return w, h
    def stems(s, X, m, k, top):
        """calm: a hairline as long as the value, with a small round end"""
        air = 34 * k; w = 800 * k; lh = 176 * k; h = 2 * air + top + lh * len(X) - 30 * k; s.ground(w, h); V = [s.words(v, 84 * k, loud=True) for _, v, *_ in X]; most = w - 2 * air - max(v.w for v in V) - 50 * k; y = air + top + 40 * k
        for i, (n, v, a, f) in enumerate(X): c = "accent" if s.hue(n) == "accent" else "text"; e = air + most * a / m; s.say(air, y, s.words(n, 58 * k, quiet=True), s.f0, side="left"); s.rule([(air, y + 72 * k), (e, y + 72 * k)], f, c, 5, 16); d = np.zeros((44, 44), np.uint8); cv2.circle(d, (22 * 8, 22 * 8), 12 * 8, 255, -1, cv2.LINE_AA, 3); s.parts.append(Part(e, y + 72 * k, f + 16, pre([(d, s.col(c, least=3))]))); s.say(e + 40 * k, y + 72 * k, V[i], f + 12, side="left"); y += lh
        return w, h
    def lines(s, X, m, k, top):
        """points joined in time. The scale begins a little under the lowest value (a line shows change, a bar shows size)"""
        air = 150 * k; w = 860 * k; H0 = 330 * k; h = 100 * k + top + H0 + 210 * k; base = h - 110 * k; s.ground(w, h, what="card"); step = (w - 2 * air) / (len(X) - 1); lo = min(x[2] for x in X); d = (m - lo) or 1; P = [(air + step * i, base - 60 * k - H0 * (a - lo) / d) for i, (_, _, a, _) in enumerate(X)]; hue = "second" if s.K == "tape" else "accent"
        vz = min([70 * k] + [70 * k * step * .92 / wide(v, s.fnt(True), int(70 * k)) for _, v, *_ in X]); nz = min([54 * k] + [54 * k * step * .92 / wide(cased(s.L, n), s.fnt(), int(54 * k)) for n, *_ in X])
        for i, ((n, v, a, f), p) in enumerate(zip(X, P)):
            c = s.col(hue, least=3); wd = s.L["line"]["wide"] * (1.2 if s.K != "none" else 1.4); r = wd * (1.3 if s.K != "tape" else 1.0)
            if i: s.rule([P[i - 1], p], f - 6 if f - 6 > X[i - 1][3] else f, wd=wd, c=c, n=10)
            z = np.zeros((70, 70), np.uint8); cv2.circle(z, (280, 280), int(r * 8), 255, -1, cv2.LINE_AA, 3); s.parts.append(Part(*p, f, pre([(z, c)]))); near = [(P[j][1] - p[1]) * (1 if j > i else -1) for j in (i - 1, i + 1) if 0 <= j < len(P)]; sh = -.62 if min(near) < -20 * k and max(near) <= 0 else .62 if max(near) > 20 * k and min(near) >= 0 else 0; V = s.words(v, vz, loud=True, cut=False); sh = 0 if i in (0, len(P) - 1) else sh; j = 1 if i == 0 else i - 1; lift = max(0, (p[1] - P[j][1]) / step) * V.w / 2 if i in (0, len(P) - 1) else 0; s.say(clamp(p[0] + sh * V.w, V.w / 2 + 34 * k, w - V.w / 2 - 34 * k), p[1] - (62 if not sh else 40) * k - lift, V, f + 2); s.say(p[0], base + 26 * k, s.words(n, nz, cut=False), s.f0)
        return w, h
@functools.lru_cache(200)
def _col(w, h, c, e):
    m = round_mask(w, h + 40, 30, 20)[:20 + h + 12]; m[20 + h:] = 0; r = fat(m, 9); g = fat(m, 14); return pre([(g, e), (r, (255, 255, 255)), (m, c)])[:, :]

class List(Laid):
    """points: [{"t": "words", "on": "word", "mark": "tick" | "cross", "mark on": "word"}], "title" """
    big = 1.6
    def build(s, k):
        P = [p if isinstance(p, dict) else {"t": p} for p in s.it["points"]]; size = 80 * k; f = s.f0; R = []; any_ = any(p.get("mark") for p in P); s.ground_under = s.K != "sticker"; mk = 96 * k if any_ else 0; most = 760 * k - mk; fn = s.fnt(quiet=False)
        if s.K == "none" and not s.ins: s.on_col = s.dark_col()
        for p in P: f = s.when(p, f); R.append((wrap(cased(s.L, p["t"]), fn, size, most), f, p.get("mark"), s.when(p, f + 6, "mark on")))
        if max(len(r[0]) for r in R) > 2: raise Wrong(f"thing {s.k + 1} (list): a point is too long; at most about 24 letters")
        T = s.it.get("title"); lh = size * 1.16; own = s.K in ("tape", "sticker"); g = {"tape": 26, "sticker": 34}.get(s.K, 44) * k; w = min(860 * k, max(wide(l, fn, int(size)) for r in R for l in r[0]) + mk + 130 * k); y = 0; X0 = 0
        if own:                                                                # every point is a strip or a sticker of its own
            if T: tw, th = s.strip(T, 74 * k, s.f0, 0, 0, True, "accent" if s.K == "tape" else "second"); y += th + g
            for i, (L, f, m, mf) in enumerate(R):
                h = lh * len(L) + 48 * k; rw = max(wide(l, fn, int(size)) for l in L) + mk + 100 * k; t = (-1.2, .9, -.6, 1.3)[i % 4]; x = (0, 18, 6)[i % 3] * k; c = bgr(colour(s.L, "paper"))
                if s.K == "tape": s.parts.append(Part(x + rw / 2, y + h / 2, f, tape(rw, h, s.seed + i, c), turn=t))
                else: s.parts.append(Part(x + rw / 2, y + h / 2, f, sticker_box(rw, h, s.L, c, 44 * k), turn=t))
                s.row(L, x + 50 * k, y + h / 2, f, m, mf, k, size, lh, mk, c, t, x + rw / 2, y + h / 2); y += h + g; w = max(w, x + rw)
            return w, y - g
        air = (56 if s.K == "card" else 20) * k; w += air; s.H = 0; hs = [lh * len(L) + g for L, *_ in R]; tt = s.words(T, 70 * k, loud=True) if T else None; h = 2 * air + sum(hs) - g * .4 + (tt.h + 60 * k if T else 0); s.ground(w, h, tall=[(s.f0, h - sum(hs) + (0 if T else hs[0]))] + [(R[i][1], h - sum(hs[i + 1:])) for i in range(0 if T else 1, len(R))]); y = air
        if T: s.say(air, y + tt.h / 2, tt, s.f0, side="left"); y += tt.h + 60 * k
        for i, ((L, f, m, mf), q) in enumerate(zip(R, hs)):
            if i or T: s.parts.append(Part(w / 2, y - g * .12, f, pre([(np.full((2, int(w - 2 * air)), 110, np.uint8), s.col("text"))])))
            s.row(L, air, y + q / 2 - g * .1, f, m, mf, k, size, lh, mk, s.on_col); y += q
        return w, h
    def row(s, L, x, y, f, m, mf, k, size, lh, mk, on, t=0, cx=0, cy=0):
        for j, l in enumerate(L):
            p = s.words(l, size, on=on, cut=False); px, py = x + mk + p.w / 2, y + (j - (len(L) - 1) / 2) * lh; a = math.radians(t); s.say(cx + (px - cx) * math.cos(a) - (py - cy) * math.sin(a) if t else px, cy + (px - cx) * math.sin(a) + (py - cy) * math.cos(a) if t else py, p, f, t)
        if not m: return
        c = "good" if m == "tick" else "bad"; r = 26 * k; X = x + 34 * k
        if s.K == "card": d = round_mask(int(66 * k), int(66 * k), 33 * k, 2); s.parts.append(Part(X, y, mf, pre([(d, bgr(colour(s.L, c)))]))); [s.rule(q, mf + 3, c=(255, 255, 255), wd=7 * k, n=6, seed=j) for j, q in enumerate(tick_pts(m, X, y, 15 * k))]
        else: [s.rule(q, mf + 4 * j, c, {"tape": 13, "sticker": 17}.get(s.K, 5) * max(.8, k), n=6, on=on, seed=j, passes=1) for j, q in enumerate(tick_pts(m, X, y, r))]

class Label(Laid):
    """at [x, y] 0-1 of the footage as it is on the first word (or "seen": word or second), "say": words. The pointer stays on its spot while the camera moves"""
    r = 60; tight = (1, .9, .8, .7, .62); tilt = .3
    def prepare(s):
        a = s.it.get("at") or [.5, .5]; s.half = (abs(a[2] - a[0]) * W / 2, abs(a[3] - a[1]) * H / 2) if len(a) == 4 else (s.it.get("r", .11) * W,) * 2; a = [(a[0] + a[2]) / 2, (a[1] + a[3]) / 2] if len(a) == 4 else a; seen = s.it.get("seen"); at = s.f0 if seen is None else round(seen * FPS) if isinstance(seen, (int, float)) else s.on(seen); s.spot = Spot(s.show, *a, min(at, s.f0), max(s.f1, at + 1), at, r=70 if s.it["thing"] != "box" else int(clamp(sum(s.half) / 4, 45, 120))); s.lost = None
        if s.spot.last < s.f1 or s.spot.first > s.f0:
            s.lost = "; ".join(s.spot.why); f0, f1 = max(s.f0, s.spot.first), min(s.f1, s.spot.last)
            if f1 - f0 < 24: raise Wrong(f"thing {s.k + 1} ({s.it['thing']}): {s.lost}; only {max(0, f1 - f0) / FPS:.1f} s are left: take the words where it is seen, or freeze the picture there (move \"freeze\")")
            s.f0, s.f1 = f0, f1
        Q = [q for f in range(s.f0, s.f1, 3) if (q := s.spot.at(f))]; s.near = np.array([q[:2] for q in Q]).mean(0); g = s.grip(); s.extra = [union([[q[0] - g[0] * q[2], q[1] - g[1] * q[2], q[0] + g[0] * q[2], q[1] + g[1] * q[2]] for q in Q])]; F = s.show.face((s.f0 + s.f1) // 2); x, y = s.near; e = s.extra[0]; up = y > (SAFE[1] + SAFE[3]) / 2 + 60 or F and (F[1] + F[3]) / 2 > y; s.like = [clamp(x + (240 if x < W / 2 else -240) * .8, 300, 780), e[1] - 190 if up else e[3] + 190]
    def grip(s): return 62, 62
    def build(s, k):
        z = 78 * k; L = wrap(cased(s.L, s.it["say"]), s.fnt(s.K == "sticker"), z, 620 * k)
        if len(L) > 2: raise Wrong(f"thing {s.k + 1} ({s.it['thing']}): \"{s.it['say']}\" is too long; at most about 28 letters")
        s.come0 = s.when(s.it); return s.strip(L, z, s.come0)
    def from_(s, q):
        """the end of the pointer at the words: the side that looks at the spot"""
        b = s.box; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; dx, dy = q[0] - cx, q[1] - cy; w, h = (b[2] - b[0]) / 2 + 6, (b[3] - b[1]) / 2 + 6; t = min(w / abs(dx) if dx else 9e9, h / abs(dy) if dy else 9e9); return (cx + dx * t, cy + dy * t) if s.K != "card" or abs(dy) * w < abs(dx) * h else (clamp(q[0], b[0] + 40, b[2] - 40), cy + math.copysign(h - 4, dy))
    def edge_of(s, q, a): d = np.array(a) - q[:2]; return np.array(q[:2]) + d / max(1, np.hypot(*d)) * {"tape": 16, "sticker": 26, "card": 0}.get(s.K, 11)
    def pointer(s, img, f, q, u, g, mask):
        v = int(f / FPS * s.L["line"]["boil"]) % 3 if s.L["line"]["boil"] else 0; a = s.from_(q); b = s.edge_of(q, a); wd = s.L["line"]["wide"]; e = bgr(colour(s.L, "edge")); acc = bgr(colour(s.L, "accent")); al = g if s.K in ("card", "none") else 1.; d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d < 14: return
        if s.K == "tape": p = line_pic(s.L, curve(a, b, .16), acc, wd, u, v, s.seed, e, 58)
        elif s.K == "sticker": p = line_pic(s.L, curve(a, b, .22), acc, wd, u * g, v, s.seed, None, 58, rim=True)
        else:
            w = {"card": 5}.get(s.K, 4); c = (255, 255, 255) if s.K == "card" else bgr(colour(s.L, "text")); p = line_pic(s.L, [a, b], c, w, u, v, s.seed, e, up=4); lay(img, *p, alpha=al, mask=mask); r = 15 if s.K == "card" else 11; t = np.linspace(0, 6.3, 30); k = ease(u * 3 - 2, "out")
            if k > 0:
                if s.K == "card": m = np.zeros((60, 60), np.uint8); cv2.circle(m, (240, 240), int(r * k * 8), 255, -1, cv2.LINE_AA, 3); m2 = np.zeros((60, 60), np.uint8); cv2.circle(m2, (240, 240), int((r + 6) * k * 8), 255, -1, cv2.LINE_AA, 3); p = (pre([(m2, (255, 255, 255)), (m, acc)]), *q[:2])
                else: p = line_pic(s.L, [(q[0] + math.cos(z) * r, q[1] + math.sin(z) * r) for z in t], c, w, k, v, s.seed, e, up=3)
                lay(img, *p, alpha=al, mask=mask)
            return
        lay(img, *p, alpha=al, mask=mask)
    def grown_in(s, f): n = s.L["motion"]["in_frames"]; return ease((tick(s.L, f) - s.come0 + 1) / max(8, n * .9), "soft")
    def draw(s, img, f, mask=None):
        q = s.spot.at(f); u = s.grown_in(f)
        if q and u > 0: s.pointer(img, f, q, u, clamp(s.go(f)), mask)
        return Laid.draw(s, img, f, mask)
class Box(Label):
    """at [x0, y0, x1, y1] or [x, y] with "r" (0.11 of the width); "say" may be left out; "shape": "ring" | "box" (usual: the look's own)"""
    def grip(s): return s.half[0] + 30, s.half[1] + 30
    def build(s, k):
        if s.it.get("say"): return Label.build(s, k)
        s.come0 = s.when(s.it); return 10, 10
    def edge_of(s, q, a):
        d = np.array(a) - q[:2]; h = np.array(s.half) * q[2]; sh = s.shape(); t = 1 / max(1e-6, math.hypot(d[0] / h[0], d[1] / h[1])) * 1.18 if sh == "ring" else min(h[0] / max(1e-6, abs(d[0])), h[1] / max(1e-6, abs(d[1]))); return np.array(q[:2]) + d * t + d / max(1, np.hypot(*d)) * 10
    def shape(s): return s.it.get("shape", {"tape": "ring", "none": "ring"}.get(s.K, "box"))
    def pointer(s, img, f, q, u, g, mask):
        L = s.L; v = int(f / FPS * L["line"]["boil"]) % 3 if L["line"]["boil"] else 0; w, h = s.half[0] * q[2], s.half[1] * q[2]; x, y = q[:2]; e = bgr(colour(L, "edge")); al = g if s.K in ("card", "none") else 1.; acc = bgr(colour(L, "accent")); u1 = clamp(u * 1.5)
        if s.shape() == "ring": n = 6.28 * (1.09 if L["line"]["wobble"] > 3 else 1); P = [[(x + math.cos(t) * w * 1.18, y + math.sin(t) * h * 1.18) for t in np.linspace(-2.2, -2.2 + n, 70)]]
        elif s.K == "card": c = min(w, h, 60) * .9; z = 1 + (1 - u1) * .18; w, h = w * z, h * z; P = [[(x + i * w, y + j * (h - c)), (x + i * w, y + j * h), (x + i * (w - c), y + j * h)] for i in (-1, 1) for j in (-1, 1)]; al *= u1; u1 = 1
        else: r = min(w, h, 50); P = [[(x + i * (w - r) + math.cos(a) * r, y + j * (h - r) + math.sin(a) * r) for i, j, a0 in ((-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90)) for a in np.radians(np.linspace(a0, a0 + 90, 8))]]; P[0].append(P[0][0])
        for i, p in enumerate(P): lay(img, *line_pic(L, p, (255, 255, 255) if s.K == "card" else bgr(colour(L, "text")) if s.K == "none" else acc, {"card": 8, "none": 5}.get(s.K, L["line"]["wide"]), u1, v, s.seed + i, e, rim=s.K == "sticker", up=5 if s.K != "none" else 3), alpha=al, mask=mask)
        if not s.it.get("say"): return
        a = s.from_(q); b = s.edge_of(q, a); u2 = clamp(u * 2 - 1)
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 24 and u2 > 0 and s.K != "sticker": lay(img, *line_pic(L, curve(a, b, .12) if s.K == "tape" else [a, b], acc if s.K == "tape" else (255, 255, 255) if s.K == "card" else bgr(colour(L, "text")), {"card": 5, "none": 3}.get(s.K, L["line"]["wide"] * .8), u2, v, s.seed + 9, e, up=4), alpha=al, mask=mask)
    def settle(s):
        if not s.it.get("say"): e = s.extra[0]; s.box = [max(0, e[0]), max(0, e[1]), min(W, e[2]), min(H, e[3])]
THINGS = {"number": Number, "sum": Sum, "chart": Chart, "list": List, "label": Label, "box": Box}
try: import things_more as _M; THINGS.update(_M.THINGS)
except ImportError as e: print("things_more.py:", e)
import steps as _S; THINGS.update(_S.THINGS)                                   # clock: a wait made short (steps.py)
