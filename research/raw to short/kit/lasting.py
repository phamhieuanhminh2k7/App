# THE LASTING LOWER PART: one thing that stands under the picture for the whole film and GROWS on the person's own words. One row of the edit:
#   "lasting": {"show": "strip" | "route" | "list", "title": "Where do I sleep tonight?", "steps": [...], "room": [x0, y0, x1, y1] (left out = under the window)}
#   strip  small stills of what happened so far; each is the running picture itself, which steps down into its place
#   route  a real map with the way so far; the stills stand along it (steps need "place"; "turned": 90 = north to the right, for a way that goes up a coast)
#   list   what is tried and what came of it, a row for each: a sign, words, a time
# A step: "on" (words said; "near": second) or "at" (second of the cut film) | "say" (at most 22 letters) | "stamp" (a time or number, as said or seen) | "shot": {"word": ..} or {"at": second of the cut film}
#   (left out = the picture at that moment; false = none) | "mark": "tick" | "cross" | "?" with "mark on" / "mark at" (left out = at once) | "place": [LONGITUDE, latitude] | "via": [[lon, lat], ...] points of the way before it
# strip: let a still come when its scene is OVER ("on": the first words of the next one, "shot": a word of its own): while it runs it would only show the same picture twice.
# Nothing empty is shown, nothing leaves: what came stays to the end. Drawn in the look: a photograph with a thin white rim | torn paper and a hand's letters (surface tape).
from core import *
DATA = os.path.join(APP, "research", "kinds by skill", "map story", "tool", "data", "ne_50m_admin_0_countries.geojson"); COME = 22
def small_caps(t, size, col, L, fnt):
    """his kind of tag letters: capitals, the small ones lower -> RGBA"""
    a, b = font(fnt, size), font(fnt, size * .8); x = 0; P = []
    for ch in t: f = a if ch.isupper() or not ch.isalpha() else b; P.append((x, ch.upper(), f)); x += f.getlength(ch.upper())
    im = Image.new("RGBA", (int(x) + 6, int(size * 1.35)), (*col, 0)); d = ImageDraw.Draw(im); [d.text((3 + x, size * 1.02), c, font=f, fill=(*col, 255), anchor="ls") for x, c, f in P]; return np.array(im)
def plain_words(t, size, col, L, fnt):
    f = font(fnt, size); im = Image.new("RGBA", (int(f.getlength(t)) + 10, int(size * 1.4)), (*col, 0)); ImageDraw.Draw(im).text((4, size * 1.05), t, font=f, fill=(*col, 255), anchor="ls"); return np.array(im)
def sign(kind, s, L):
    """a small sign in a black square: pin, clock, tick, cross, ? -> RGBA"""
    k = 4; S = s * k; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, S - 1, S - 1), S * .16, fill=(*{"tick": colour(L, "good"), "cross": colour(L, "bad")}.get(kind, colour(L, "ink")), 255)); w = (255, 255, 255, 255); n = int(S * .1)
    if kind == "tick": d.line([(S * .25, S * .52), (S * .43, S * .7), (S * .76, S * .32)], fill=w, width=n, joint="curve")
    elif kind == "cross": d.line([(S * .3, S * .3), (S * .7, S * .7)], fill=w, width=n); d.line([(S * .7, S * .3), (S * .3, S * .7)], fill=w, width=n)
    elif kind == "?": d.text((S / 2, S * .52), "?", font=font("clean", S * .72), fill=w, anchor="mm")
    elif kind == "clock": d.ellipse((S * .24, S * .24, S * .76, S * .76), outline=w, width=int(S * .06)); d.line([(S * .5, S * .34), (S * .5, S * .5), (S * .62, S * .56)], fill=w, width=int(S * .06))
    else: c = (*colour(L, "bad"), 255); d.ellipse((S * .3, S * .16, S * .7, S * .56), fill=c); d.polygon([(S * .325, S * .45), (S * .675, S * .45), (S * .5, S * .86)], fill=c); d.ellipse((S * .43, S * .29, S * .57, S * .43), fill=w)
    return np.array(im.resize((s, s), Image.LANCZOS))
class Lasting:
    def __init__(s, show, it, still):
        """still(frame) -> the finished footage at that frame without anything laid on it (BGR, whole upright picture)"""
        s.show, s.it, s.L, s.still = show, it, show.look, still; s.paper = s.L["surface"]["kind"] == "tape"; s.kind = it.get("show", "strip"); T = show.words; wy = show.d.get("window")
        if s.kind not in ("strip", "route", "list"): raise Wrong(f"lasting: there is no \"{s.kind}\"; there are: strip, route, list")
        if not wy and not it.get("room"): raise Wrong("lasting: the film fills the whole upright picture; give \"room\": [x0, y0, x1, y1], or cut with \"frame\": \"window\"")
        s.room = R = it.get("room") or [40, wy + 150, 1040, 1640]; s.steps = []
        if R[3] - R[1] < 200: raise Wrong(f"lasting: only {R[3] - R[1]} lines are left under the picture; cut with \"window\": 810 or 608 in the plan")
        def frame(q, a, b, n, far=None):
            if q.get(b) is not None: return clampi(q[b] * FPS, 0, show.n - 1)
            if not q.get(a): return far
            i = find(T, q[a], q.get("near"))
            if i is None: raise Wrong(f"lasting step {n}: \"{q[a]}\" is not said")
            return show.at(i)
        for n, q in enumerate(it.get("steps") or [], 1):
            f = frame(q, "on", "at", n)
            if f is None: raise Wrong(f"lasting step {n}: when does it come? \"on\": words, or \"at\": second")
            if len(q.get("say", "")) > 22: raise Wrong(f"lasting step {n}: \"{q['say']}\" is longer than 22 letters")
            if s.kind == "route" and not q.get("place"): raise Wrong(f"lasting step {n}: a route needs \"place\": [longitude, latitude]")
            sh = q.get("shot"); g = None if sh is False else frame(sh, "word", "at", n) if sh else f; s.steps.append({**q, "f": f, "g": g, "mf": frame(q, "mark on", "mark at", n, f) if q.get("mark") else None})
        if not 2 <= len(s.steps) <= 6: raise Wrong(f"lasting: {len(s.steps)} steps; it grows with 2 to 6")
        if any(b["f"] < a["f"] for a, b in zip(s.steps, s.steps[1:])): raise Wrong("lasting: the steps are not in the order of the film")
        s.first = min(s.steps[0]["f"], frame(it, "title on", "title at", 0, s.steps[0]["f"]) if it.get("title") else 9 ** 9); s.parts = []; s.lines = []; s.kept = {}; s.bake = None; s.laid_out()
        show.note("lasting", s.kind, s.first, show.n, R, mode="lasting", words=it.get("title", ""))
        for q in s.steps: show.note("step", s.kind, q["f"], min(show.n, q["f"] + COME), None, words=" ".join(str(q.get(k, "")) for k in ("stamp", "say", "mark")).strip())
    # ----- parts: (first frame, how: "fade" | "fly" | "slide", make() -> RGBA, middle x, middle y)
    def add(s, f, how, make, x, y, turn=0): s.parts.append({"f": f, "how": how, "make": make, "x": x, "y": y, "turn": turn if s.paper else 0, "k": len(s.parts)})
    def ink(s): return colour(s.L, "text")
    def words(s, t, size, col=None): L = s.L; return plain_words(t, size * 1.1, col or s.ink(), L, L["type"]["loud"]) if s.paper else small_caps(t, size, col or s.ink(), L, L["type"]["font"])
    def stamp(s, t, size, col=None): return plain_words(t, size, col or colour(s.L, "accent"), s.L, s.L["type"].get("stamp") or s.L["type"]["quiet"])
    def photo(s, g, w, h):
        a = s.still(g); wy = s.show.d.get("window") or H; a = a[:wy]; k = max(w / a.shape[1], h / a.shape[0]); b = cv2.resize(a, (math.ceil(a.shape[1] * k), math.ceil(a.shape[0] * k)), interpolation=cv2.INTER_AREA); F = s.show.face(g); mx = (F[0] + F[2]) / 2 * k if F else b.shape[1] / 2
        x = clampi(mx - w / 2, 0, b.shape[1] - w); y = clampi((b.shape[0] - h) * .5, 0, b.shape[0] - h); rim = 12 if s.paper else 5; out = np.zeros((h + 2 * rim, w + 2 * rim, 4), np.uint8); out[..., :3] = colour(s.L, "paper"); out[..., 3] = 255; out[rim:-rim, rim:-rim, :3] = b[y:y + h, x:x + w, ::-1]; return out
    def tag(s, t, icon, size, wide=None):
        """a white rounded tag with a sign in a black square (paper: a torn strip) -> RGBA"""
        T = s.words(t, size, colour(s.L, "ink")); q = int(size * 1.35); w = wide or T.shape[1] + q + 46; h = q + 22; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = (*colour(s.L, "paper"), 255)
        if s.paper: r = np.random.default_rng(w); up = [(x, r.uniform(0, 7)) for x in range(0, w + 1, 18)]; lo = [(x, h - r.uniform(1, 8)) for x in range(w, -1, -18)]; d.polygon(up + lo, fill=p)
        else: d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=p)
        a = np.array(im); paste_rgba(a, sign(icon, q, s.L), 11, 11); paste_rgba(a, T, q + 28, (h - T.shape[0]) // 2 + 2); return a
    def laid_out(s):
        x0, y0, x1, y1 = s.room; S = s.steps; n = len(S); y = y0; r = random.Random(3)
        if s.it.get("title"):
            tg = s.tag(s.it["title"], s.it.get("sign", "?"), 40); k = min(1, (x1 - x0) / tg.shape[1]); tg = cv2.resize(tg, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else tg; s.add(s.first, "title", lambda: tg, x0 + tg.shape[1] / 2, y + tg.shape[0] / 2, -1); big = min(1.7, (x1 - x0 - 20) / tg.shape[1]); s.parts[-1].update(big=big, mx=(x0 + x1) / 2, my=y + (y1 - y) * .36, till=max(s.first, S[0]["f"] - COME) if s.kind != "route" else s.first)      # it makes room BEFORE the first step comes; y += tg.shape[0] + 22
        if s.kind == "list":
            h = min(136, (y1 - y) / n); z = int(min(58, h * .5)); s.row, s.head = h, y - y0
            for i, q in enumerate(S):
                cy = y + h * (i + .5); sg = int(h * .66); s.add(q["f"], "slide", lambda q=q, z=z: s.words(q.get("say", ""), z), None, cy); s.parts[-1]["left"] = x0 + sg + 26
                if q.get("mark"):
                    if q["mf"] > q["f"]: s.add(q["f"], "fade", lambda sg=sg: sign("?", sg, s.L), x0 + sg / 2, cy)
                    s.add(q["mf"], "fade", lambda q=q, sg=sg: sign(q["mark"], sg, s.L), x0 + sg / 2, cy)
                else: s.add(q["f"], "fade", lambda sg=sg: sign("clock" if q.get("stamp") else "pin", sg, s.L), x0 + sg / 2, cy)
                if q.get("stamp"): s.add(q["f"], "fade", lambda q=q, z=z: s.stamp(q["stamp"], z * .86, s.ink()), None, cy); s.parts[-1]["right"] = x1
            return
        if s.kind == "strip":
            cols = n if n <= 3 else 3 if n != 4 else 2; rows = math.ceil(n / cols); cw, ch = (x1 - x0) / cols, (y1 - y) / rows; below = 104 if any(q.get("stamp") for q in S) else 70; ph = int(ch - below - 18); pw = int(min(cw - 34, ph * 1.6)); ph = int(min(ph, pw * .72))
            slots = [(x0 + cw * (i % cols + .5), y + ch * (i // cols) + ph / 2 + 6) for i in range(n)]
            for i, (q, (cx, cy)) in enumerate(zip(S, slots)): s.one(q, cx, cy, pw, ph, r.uniform(-4, 4))
            return
        # route
        P = [q["place"] for q in S]; allp = [p for q in S for p in [*(q.get("via") or []), q["place"]]]; la = math.radians(sum(p[1] for p in allp) / len(allp)); tn = s.it.get("turned", 0); raw = lambda p: ((p[1], -p[0] * math.cos(la)) if tn == 90 else (p[0] * math.cos(la), p[1])); xy = lambda p: (lambda a, b: (a, -b))(*raw(p))
        ph = int(min(240, (y1 - y) * .34)) if any(q["g"] is not None for q in S) else 0; pw = int(min((x1 - x0) / n - 18, ph * 1.5)); ph = int(min(ph, pw / 1.3)) if ph else 0; top = y + (ph + 18 if ph else 0); Q = [xy(p) for p in allp]; w0, w1, h0, h1 = min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)
        m = 90; mt, mb = top + 60, y1 - 190; k = min((x1 - x0 - 2 * m) / max(w1 - w0, 1e-6), (mb - mt) / max(h1 - h0, 1e-6)); mx, my = (w0 + w1) / 2, (h0 + h1) / 2; s.at = lambda p: (lambda a, b: ((x0 + x1) / 2 + (a - mx) * k, (mt + mb) / 2 + (b - my) * k))(*xy(p)); s.panel = (x0, y, x1, y1); s.k = k
        s.add(s.first, "fade", s.land, (x0 + x1) / 2, (y + y1) / 2); used = []; seen = {}
        O = sorted((i for i in range(n) if S[i]["g"] is not None), key=lambda i: (round(s.at(P[i])[0] / 30), i)); X = []; gap = pw + 26      # the stills stand above their places, side by side, in the map's order: few lines cross
        for i in O: X.append(max(clamp(s.at(P[i])[0], x0 + gap / 2, x1 - gap / 2), X[-1] + gap if X else -1e9))
        for j in range(len(X) - 1, -1, -1): X[j] = min(X[j], x1 - gap / 2 - (len(X) - 1 - j) * gap)
        slot = dict(zip(O, X))
        for i, q in enumerate(S):
            a = s.at(q["place"]); back = seen.get(tuple(q["place"])); way = [s.at(p) for p in [S[i - 1]["place"], *(q.get("via") or []), q["place"]]] if i else None
            if way: s.lines.append({"f": q["f"], "n": 40, "pts": hand(way, s.L, i, 0) if len(way) > 1 else way, "again": back is not None})
            f = q["f"] + (30 if way else 0); s.add(f, "fade", lambda: s.dot(), *a)
            if q["g"] is not None and pw > 60:
                cx = slot[i]; cy = y + ph / 2 + 8; s.lines.append({"f": f, "n": 12, "pts": np.array([(cx, cy + ph / 2 + 8), a], float), "thin": True}); s.add(f, "fly", lambda q=q: s.photo(q["g"], pw, ph), cx, cy, r.uniform(-3, 3)); s.parts[-1]["g"] = q["g"]
                if q.get("mark"): s.add(max(f, q["mf"]), "fade", lambda q=q: sign(q["mark"], 46, s.L), cx + pw / 2 - 18, cy + ph / 2 - 16)
            if q.get("say") and back is None or q.get("stamp"):
                W_ = s.under(q, 42, say=back is None); w, h = W_.shape[1], W_.shape[0]; b = None
                for dy in (20, 20 + h * 1.02, -h - 24, 20 + 2.04 * h):
                    for dx in (0, -w / 3, w / 3, -w / 2 - 20, w / 2 + 20):
                        c = [clamp(a[0] - w / 2 + dx, x0 + 8, x1 - w - 8), a[1] + dy]; c = [c[0], c[1], c[0] + w, c[1] + h]
                        if c[3] > y1 - 4 or c[1] < top or any(over(c, u) for u in used): continue
                        b = c; break
                    if b: break
                if b: used.append(b); s.add(f, "fade", lambda W_=W_: W_, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            seen[tuple(q["place"])] = i
    def under(s, q, size, say=True):
        """time and name, one under the other"""
        P = [p for p in (s.stamp(q["stamp"], size * .92) if q.get("stamp") else None, s.words(q["say"], size) if say and q.get("say") else None) if p is not None]
        w = max(p.shape[1] for p in P); h = sum(int(p.shape[0] * .92) for p in P) + 4; a = blank(w, h); y = 0
        for p in P: paste_rgba(a, p, (w - p.shape[1]) // 2, y); y += int(p.shape[0] * .92)
        return a
    def one(s, q, cx, cy, pw, ph, turn):
        if q["g"] is not None: s.add(q["f"], "fly", lambda: s.photo(q["g"], pw, ph), cx, cy, turn); s.parts[-1]["g"] = q["g"]
        if q.get("say") or q.get("stamp"):
            def t():
                a = s.under(q, 36); return a if a.shape[1] <= pw + 26 else cv2.resize(a, (pw + 26, round(a.shape[0] * (pw + 26) / a.shape[1])), interpolation=cv2.INTER_AREA)
            A = t(); s.add(q["f"] + 14, "fade", lambda: A, cx, cy + ph / 2 + 10 + A.shape[0] / 2)
        if q.get("mark"): s.add(max(q["f"] + 14, q["mf"]), "fade", lambda: sign(q["mark"], 52, s.L), cx + pw / 2 - 16, cy - ph / 2 + 16)
    def dot(s): im = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((24, 24, 96, 96), fill=(255, 255, 255, 255)); d.ellipse((38, 38, 82, 82), fill=(*colour(s.L, "bad"), 255)); return np.array(im.resize((36, 36), Image.LANCZOS))
    def land(s):
        """sea and land of today (Natural Earth, public domain; coarse: a bend of the coast every 10 to 20 km)"""
        x0, y0, x1, y1 = s.panel; w, h = int(x1 - x0), int(y1 - y0); im = Image.new("RGBA", (w, h), (*colour(s.L, s.L["colours"].get("season 1") and "season 1" or "second"), 255)); d = ImageDraw.Draw(im); g = (*colour(s.L, s.L["colours"].get("season 2") and "season 2" or "good"), 255); C = json.load(open(DATA, encoding="utf-8"))
        for c in C["features"]:
            G = c["geometry"]; 
            for poly in (G["coordinates"] if G["type"] == "MultiPolygon" else [G["coordinates"]]):
                Q = [s.at(p) for p in poly[0]]; X, Y = [q[0] for q in Q], [q[1] for q in Q]
                if max(X) < x0 or min(X) > x1 or max(Y) < y0 or min(Y) > y1: continue
                q = [(clamp(a - x0, -9999, 9999), clamp(b - y0, -9999, 9999)) for a, b in Q]; d.polygon(q, fill=g); d.line(q + q[:1], fill=(255, 255, 255, 150), width=3)
        if s.paper: a = np.array(im.convert("RGB")).astype(np.float32); a = a * .5 + np.array(colour(s.L, "paper"), np.float32) * .5; im = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
        n = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(n).rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), 2 if s.paper else 28, fill=255); im.putalpha(n.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(im); tn = s.it.get("turned", 0); cx, cy = w - 40, h - 40; v = (22, 0) if tn == 90 else (0, -22)      # which way north is
        d.line((cx - v[0], cy - v[1], cx + v[0], cy + v[1]), fill=(255, 255, 255, 255), width=4); d.polygon([(cx + v[0] * 1.5, cy + v[1] * 1.5), (cx + v[0] * .6 - v[1] * .45, cy + v[1] * .6 - v[0] * .45), (cx + v[0] * .6 + v[1] * .45, cy + v[1] * .6 + v[0] * .45)], fill=(255, 255, 255, 255)); f = font("clean", 24); d.text((cx - v[0] * 1.9, cy - v[1] * 1.9), "N", font=f, fill=(255, 255, 255, 255), anchor="mm"); return np.array(im)
    def pic(s, p):
        if p["k"] not in s.kept: s.kept[p["k"]] = p["make"]()
        return s.kept[p["k"]]
    def lay(s, a, p, u):
        im = s.pic(p); h, w = im.shape[:2]; x = p["left"] + w / 2 if "left" in p else p["right"] - w / 2 if "right" in p else p["x"]; y = p["y"]
        if p["how"] == "fly" and u < 1:                                        # the running picture itself steps down into its place
            wy = s.show.d.get("window") or H; k = W / w; z = k + (1 - k) * u; put(a, im, W / 2 + (x - W / 2) * u, wy / 2 + (y - wy / 2) * u, z, p["turn"] * u, min(1, u * 5))
        elif p["how"] == "slide" and u < 1: q = blank(w, h); c = max(1, int(w * u)); q[:, :c] = im[:, :c]; paste(a, q, x - w / 2, y - h / 2)
        elif p["how"] == "title":                                              # large in the empty room until the first step comes, then it goes up and makes place
            v = ease((s.now - p["till"] + 1) / COME, "soft") if p["till"] > p["f"] else 1.; put(a, im, p["mx"] + (x - p["mx"]) * v, p["my"] + (y - p["my"]) * v, p["big"] + (1 - p["big"]) * v, p["turn"], u)
        else: put(a, im, x, y, 1, p["turn"], u)
    def line(s, a, l, u):
        if l.get("thin"): im = a; cv2.line(im, *[tuple(int(v * 8) for v in q) for q in (l["pts"][0], l["pts"][0] + (l["pts"][1] - l["pts"][0]) * u)], (235, 235, 235), 2, cv2.LINE_AA, 3); return
        c = colour(s.L, "accent")[::-1]; pts = np.asarray(l["pts"], float) + ((0, 12) if l["again"] else (0, 0)); lay = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]).copy(); stroke(lay, pts, (20, 20, 20), 15, u); stroke(lay, pts, c, 9, u); a[:] = lay[..., :3]
    def band(s, f, how):
        """how tall the dark band is: it grows by a row with each step of a list"""
        R = s.room; n = len(s.steps)
        if s.kind != "list": return R[3] - R[1] + 60
        return s.head + 40 + sum(s.row * ease((f - q["f"] + 1) / COME, how) for q in s.steps)
    def draw(s, a, f):
        """lays it on the picture, in place"""
        if f < s.first: return
        s.now = f
        m = s.L["motion"]; hard = m["in"] == "none"; n = 1 if hard else COME; how = "sine" if m["in"] == "sine" else "soft"; E = [("p", p, p["f"], n) for p in s.parts] + [("l", l, l["f"], 10 if hard else l["n"]) for l in s.lines]; order = lambda e: (0 if e[0] == "p" and e[1]["how"] == "fade" and e[1]["make"] == s.land else 1 if e[0] == "l" else 2); E.sort(key=order)
        done = tuple(id(e[1]) for e in E if f >= e[2] + e[3]); x0, y0, x1, y1 = [int(v) for v in s.room]; x0, x1 = 0, W; y0 = max(0, y0 - 30); y1 = min(H, y1 + 40); live = [e for e in E if e[2] <= f < e[2] + e[3] or "till" in e[1] and e[1]["till"] <= f < e[1]["till"] + COME]; done += (any("till" in e[1] and f >= e[1]["till"] + COME for e in E),)
        whole = bool(s.show.d.get("window"))
        if whole and not live and s.bake and s.bake[0] == done: a[y0:y1] = s.bake[1]; return
        if not whole:                                                          # over a picture that fills the frame: a dark band, only as tall as what stands in it now
            tall = s.band(f, how); q = a[y0:int(y0 + tall)].astype(np.float32); u = ease((f - s.first + 1) / COME, how); q *= 1 - .62 * u; a[y0:int(y0 + tall)] = q.astype(np.uint8)
        for kind, e, f0, k in E:
            if f < f0: continue
            u = ease((f - f0 + 1) / k, how); s.line(a, e, u) if kind == "l" else s.lay(a, e, u)
        if whole and not live: s.bake = (done, a[y0:y1].copy())
def paste_rgba(a, b, x, y):
    """lays one RGBA picture on another, in place"""
    h, w = min(b.shape[0], a.shape[0] - y), min(b.shape[1], a.shape[1] - x); s = b[:h, :w].astype(np.float32); d = a[y:y + h, x:x + w].astype(np.float32); al = s[..., 3:] / 255.; bl = d[..., 3:] / 255.; o = al + bl * (1 - al); a[y:y + h, x:x + w, :3] = np.where(o > 0, (s[..., :3] * al + d[..., :3] * bl * (1 - al)) / np.maximum(o, 1e-4), 0); a[y:y + h, x:x + w, 3] = (o * 255)[..., 0]
