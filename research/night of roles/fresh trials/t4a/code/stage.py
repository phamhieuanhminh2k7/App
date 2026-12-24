# THE CARRIER'S STAGE (code, written once, no subject in it). One thing is drawn by one function over the whole video.
# The table says WHAT it is at which frame; code springs every number (so place, size, speed and direction carry over every join),
# keeps neighbours at TRUE scale, adds depth, shadows, the ground, and prints labels. The drawing file only draws the thing.
import json, math, os, sys, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
P = _load("paints_d", os.path.join(HERE, "../../../../kinds by skill/words on screen/tool/paints.py"))
W, H, FPS = 1080, 1920, 30
# thing box, words zone
PLACES = {"low":   ((60, 800, 1020, 1450), (90, 300, 950, 750)),
          "high":  ((60, 300, 1020, 1000), (90, 1050, 950, 1440)),
          "left":  ((50, 330, 450, 1430),  (500, 340, 955, 1400)),
          "right": ((630, 330, 1030, 1430), (90, 340, 580, 1400)),
          "small": ((340, 1130, 740, 1440), (90, 300, 950, 1070)),
          "full":  ((60, 260, 1020, 1460), (170, 560, 910, 1260)),
          "off":   ((400, 2150, 680, 2450), (90, 320, 950, 1420))}
GROUNDS = {"paper": "#F3EEE2", "night": "#12131A", "blue": "#1E37D8", "green": "#0E3B2E", "black": "#0A0A0A", "cream": "#F9E7C8", "brown": "#3B1C12", "orange": "#B93A0B", "wine": "#6B1526", "sky": "#8FC7FF"}
COLOURS = {"white": "#F4F0E6", "cream": "#F4E9CC", "yellow": "#FFD23F", "orange": "#F2771F", "red": "#E0402A", "blue": "#2F62FF", "lightblue": "#6FB7FF", "green": "#2FA35A", "brown": "#8A5A32", "grey": "#9BA0AA", "black": "#20222B", "snow": "#EAF3FF", "gold": "#E9B22E"}
SPEED = {"slow": 4.5, "normal": 10.0, "snap": 22.0}
def rgb(c): c = COLOURS.get(c, c).lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def tone(c, a):
    c = rgb(c) if isinstance(c, str) else c
    return tuple(v + ((255 - v) * a if a > 0 else v * a) for v in c)
def lum(c): return (.2126 * c[0] + .7152 * c[1] + .0722 * c[2]) / 255

class D:
    """what a drawing gets. All places are picture pixels. main = the thing's colour (never write a colour for the thing itself)."""
    def __init__(d, k, main, ground, ink, turn, t):
        d.k, d.main, d.ground, d.ink, d.turn, d.t = k, rgb(main), ground, ink, turn, t
        d.dark = (32, 34, 43) if lum(d.main) > .45 else (250, 248, 240)          # reads on the thing's own colour
    tone = staticmethod(tone)
    def poly(d, pts, colour, alpha=1.0):
        if alpha > .004: P.poly(d.k, pts, colour, alpha)
    def rect(d, cx, cy, w, h, colour, round=0, alpha=1.0, turn=0): d.k.rect(cx, cy, w, h, colour, turn=turn, alpha=alpha, round=round)
    def circle(d, x, y, r, colour, alpha=1.0): d.k.circle(x, y, r, colour, alpha)
    def ring(d, x, y, rx, ry, thick, colour, alpha=1.0): d.k.ring(x, y, rx, ry, thick, colour, alpha=alpha)
    def line(d, x1, y1, x2, y2, thick, colour, alpha=1.0): d.k.line(x1, y1, x2, y2, thick, colour, alpha=alpha)
    def shadow(d, x, base, w):
        for i, a in ((1.18, .10), (1.0, .12), (.8, .14)): d.k.rect(x, base + 6, w * i + 16, 30 * i, "#000000", alpha=a, round=15 * i)
    def slab(d, cx, base, w, h, colour, depth=None):
        """a solid box standing on base: front face, lighter top, darker side; turns a little. -> the front face (cx, cy, w, h)"""
        if w <= 0 or h <= 0: return (cx, base, 0, 0)
        dp = depth if depth is not None else min(w * .14, 70); dx = dp * (.75 + .25 * d.turn); dy = dp * .55
        x0, x1, y0 = cx - w / 2, cx + w / 2, base - h
        d.poly([(x1 - 1, y0), (x1 + dx, y0 - dy), (x1 + dx, base - dy), (x1 - 1, base)], tone(colour, -.34))
        d.poly([(x0, y0 + 1), (x0 + dx, y0 - dy), (x1 + dx, y0 - dy), (x1, y0 + 1)], tone(colour, .38))
        d.k.rect(cx, base - h / 2, w, h, colour)
        d.k.rect(x0 + w * .06, base - h / 2, w * .09, h, tone(colour, .3), alpha=.55)          # a soft light down the left
        d.k.rect(x1 - w * .07, base - h / 2, w * .14, h, tone(colour, -.2), alpha=.5)
        return (cx, base - h / 2, w, h)
    def ball(d, cx, cy, r, colour):
        """a round solid: dark side lower right, a light spot upper left"""
        if r <= 0: return
        d.k.circle(cx, cy, r, tone(colour, -.3)); d.k.circle(cx - r * .09, cy - r * .10, r * .88, colour)
        d.k.circle(cx - r * (.24 - .05 * d.turn), cy - r * .27, r * .5, tone(colour, .22), .75); d.k.circle(cx - r * (.36 - .06 * d.turn), cy - r * .4, r * .17, tone(colour, .7), .85)
    def text(d, t, x, y, size, colour=None, maxw=None, alpha=1.0, turn=0):
        if not t or alpha <= .01: return
        K = P.tool(d.k); l, tp, r, b = K.ink(t, "impact", -.01)
        if maxw: size = min(size, maxw / max(.1, r - l))
        d.k.text(t, x, y, size, colour or d.ink, font="impact", alpha=alpha, turn=turn)

# ---------- the table becomes numbers for every frame ----------
def spring(start, targets, n, omega, z=.82, kicks=None):
    """targets[f], omega[f] -> value[f]; the speed is carried, so nothing ever jumps"""
    out = np.zeros(n); x, v = start, 0.0; h = 1 / FPS / 4
    for f in range(n):
        if kicks: v += kicks.get(f, 0)
        for _ in range(4):
            w = omega[f]; v += (w * w * (targets[f] - x) - 2 * z * w * v) * h; x += v * h
        out[f] = x
    return out

class Track:
    def __init__(tr, file):
        tr.d = d = json.load(open(file, encoding="utf-8")); tr.n = n = d["frames"]; here = os.path.dirname(os.path.abspath(file))
        tr.m = _load("drawing_" + str(abs(hash(d["drawing"]))), os.path.normpath(os.path.join(here, d["drawing"])))
        S = sorted(d["states"], key=lambda s: s["at"]); K = tr.m.KNOBS
        om = np.zeros(n); place = []; cur = {k: v["start"] for k, v in K.items()}; want = {k: np.zeros(n) for k in K}; beside = {b: np.zeros(n) for b in tr.m.BESIDE}; ground = [None] * n; label = [""] * n
        labelat = [0] * n; i = -1; st = {"place": S[0]["place"], "beside": [], "ground": S[0]["ground"], "label": "", "speed": "normal"}; lab_at = 0
        for f in range(n):
            while i + 1 < len(S) and S[i + 1]["at"] <= f:
                i += 1; s = S[i]
                for k, v in (s.get("knobs") or {}).items():
                    if k in K: cur[k] = min(K[k]["max"], max(K[k]["min"], float(v)))
                if s.get("label", st["label"]) != st["label"]: lab_at = f
                st.update({k: v for k, v in s.items() if k not in ("at", "knobs")})
            for k in K: want[k][f] = cur[k]
            om[f] = SPEED.get(st.get("speed"), 10.0); place.append(st["place"]); ground[f] = st["ground"]; label[f] = st["label"]; labelat[f] = lab_at
            for b in beside: beside[b][f] = 1.0 if b in st["beside"] else 0.0
        tr.k = {k: spring(S[0].get("knobs", {}).get(k, K[k]["start"]), want[k], n, om, .9) for k in K}
        for k in K: tr.k[k] = np.clip(tr.k[k], K[k]["min"], K[k]["max"])
        box = np.array([PLACES[p][0] for p in place], float)
        bom = np.maximum(om, 9.0)                                              # the camera never dawdles
        tr.box = np.stack([spring(box[0][j], box[:, j], n, bom, .9) for j in range(4)], 1)
        tr.beside = {b: np.clip(spring(beside[b][0], beside[b], n, om * .9, .85), 0, 1.06) for b in beside}
        kick = {}; jump = {}
        for a in d.get("acts", []):
            if a["do"] == "press": kick[a["at"]] = kick.get(a["at"], 0) + 4.6
            if a["do"] == "hit": kick[a["at"]] = kick.get(a["at"], 0) + 2.8
            if a["do"] == "spring": kick[a["at"] - 8] = kick.get(a["at"] - 8, 0) + 4.0; kick[a["at"]] = kick.get(a["at"], 0) - 9.0; jump[a["at"]] = -1900.0
        for s in S[1:]:                                                        # every change lands with a little weight
            if s.get("knobs"): kick[s["at"] + 3] = kick.get(s["at"] + 3, 0) + 1.3
        tr.squash = spring(0, np.zeros(n), n, np.full(n, 17.0), .28, kick)
        tr.jump = spring(0, np.zeros(n), n, np.full(n, 11.0), .5, jump)
        tr.seed_scale = float(d.get("seed_scale", 1)); tr.added = [(a, _load("added_" + str(n) + str(abs(hash(here))), os.path.normpath(os.path.join(here, a["drawing"])))) for n, a in enumerate(d.get("added", []))]
        tr.ground = ground; tr.label = label; tr.labelat = labelat; tr.acts = d.get("acts", []); tr.main = d["colour"]
    def at(tr, a, f):
        i = min(tr.n - 1, max(0, int(f))); j = min(tr.n - 1, i + 1); q = max(0.0, f - i) if i < tr.n - 1 else 0
        return a[i] + (a[j] - a[i]) * q
    def layout(tr, f):
        """-> knobs, x of the thing, the base line, px per unit, neighbours [(name, x, presence)]"""
        k = {n: float(tr.at(a, f)) for n, a in tr.k.items()}; w, h = tr.m.size(k); w, h = max(w, 1e-9), max(h, 1e-9); x0, y0, x1, y1 = tr.at(tr.box, f)
        N = [(n, float(tr.at(a, f))) for n, a in tr.beside.items()]; N = [(n, p) for n, p in N if p > .012]
        def fit_in(n, p):                                                       # a neighbour comes in only as the thing grows towards its size, so the thing never shrinks to nothing
            return p * min(1.0, max(0.0, (h / tr.m.BESIDE[n]["size"][1] - 1 / 14) / (1 / 3 - 1 / 14)))
        N = [(n, fit_in(n, p)) for n, p in N]; N = [(n, p) for n, p in N if p > .012]
        tall = max([h] + [h * (max(h, tr.m.BESIDE[n]["size"][1]) / h) ** min(1, p) for n, p in N]); wide = w + sum((tr.m.BESIDE[n]["size"][0] + w * .12) * min(1, p) for n, p in N)
        s = min((x1 - x0) / wide, (y1 - y0) / tall); x = (x0 + x1) / 2 - (wide - w) * s / 2; base = y1
        if tr.seed_scale != 1:                                                   # holds while the seed shell is there
            q = min(1.0, max(0.0, (k.get("grow", 0) - 2))); s *= tr.seed_scale + (1 - tr.seed_scale) * q * q * (3 - 2 * q)
        pos = []; right = x + w * s / 2
        for n, p in N:
            bw = tr.m.BESIDE[n]["size"][0] * s; right += 26; pos.append((n, right + bw / 2 + (1 - min(1.06, p)) * 800, p)); right += bw * min(1, p)
        return k, x, base, s, pos

_T = {}
def track(file):
    if file not in _T: _T[file] = Track(file)
    return _T[file]
def _ground(k, tr, f):
    i = min(tr.n - 1, int(f)); g = tr.ground[i]; a = next((j for j in range(i, max(-1, i - 8), -1) if tr.ground[j] != g), None)
    c = rgb(GROUNDS[g])
    if a is not None: q = (f - a) / 7; o = rgb(GROUNDS[tr.ground[a]]); c = tuple(u + (v - u) * min(1, max(0, q)) for u, v in zip(o, c))
    k.fill(c)
    if g in ("night", "black"):
        for n in range(44): k.circle((n * 397 + 61) % 1080, (n * 733 + 140) % 1900, 2.2 + (n * 7) % 4, "#F2EEE6", .35 + .35 * math.sin(f / 9 + n))
    return c
def thing(k, tr, f, only=False):
    """the carrier alone at frame f"""
    i = min(tr.n - 1, int(f)); kn, x, base, s, pos = tr.layout(f); c = rgb(GROUNDS[tr.ground[i]]); ink = (20, 21, 28) if lum(c) > .5 else (242, 238, 230)
    turn = math.sin(f / 46); d = D(k, tr.main, c, ink, turn, f / FPS); q = float(tr.at(tr.squash, f)); jy = float(tr.at(tr.jump, f)); jy = min(0, jy)
    w, h = tr.m.size(kn); bx0, by0, bx1, by1 = tr.at(tr.box, f)
    if by0 > 1950: return None
    shake = 0.0
    for a in tr.acts:
        if a["do"] == "shake" and a["at"] <= f < a["at"] + 18: shake = 22 * (1 - (f - a["at"]) / 18) * math.sin(f * 2.4)
    if tr.ground[i] not in ("night", "black") and by1 - by0 < 1150: k.rect(540, base + 1000, 1200, 2000, "#000000", alpha=.09)   # a floor: it stands somewhere
    for n, nx, p in pos:
        nw, nh = tr.m.BESIDE[n]["size"]
        if nx - nw * s / 2 < 1080 and min(nw, nh) * s > 1.5:
            d.shadow(nx, base, nw * s); keep = k.M
            top = max(0, int((by0 - 90) * k.k)); saved = k.a[:top].copy(); tr.m.draw_beside(d, n, nx, base, s); k.a[:top] = saved
            if min(1, p) > .8 and nw * s > 40: d.text(tr.m.BESIDE[n].get("say", n).upper(), nx, base + 46, 62, ink, maxw=max(230, nw * s), alpha=min(1, (p - .8) * 6))
    d.shadow(x + shake, base, w * s * max(.4, 1 - abs(jy) / 600))
    keep = k.M
    q = max(-.3, min(.3, q)); K = P.tool(k)
    k.M = k.M @ K.T(x + shake, base + jy) @ K.S(1 + q * .55, 1 - q) @ K.T(-(x + shake), -(base + jy))
    face = tr.m.draw(d, kn, x + shake, base + jy, s)
    lab = tr.label[i]
    if lab and face:
        fx, fy, fw, fh = face
        fy2 = min(max(fy, 340), 1400); fh = min(fh, 2 * (fy + fh / 2 - 300)) if fy - fh / 2 < 300 else fh
        px = min(330, fh * .72); a = min(1.0, (f - tr.labelat[i] + 1) / 3)
        if px > 34 and fw > 60: d.text(lab, fx, fy2, px * (1 + .25 * math.exp(-max(0, f - tr.labelat[i]) / 3)), d.dark, maxw=fw * .84, alpha=a)
    for a, am in tr.added:                                                    # hangs on the thing: place and size are shares of the thing's box
        if a["from"] <= f < a["to"]:
            bw = a["w"] * w * s; am.draw(d, x + a["dx"] * w * s, base - a["dy"] * h * s, bw / am.SIZE[0], a["colour"])
    k.M = keep
    return (x, base, s, w * s, h * s, pos)
def _acts(k, tr, f):
    """a word that falls on the thing and presses it, or is thrown off it"""
    for a in tr.acts:
        if a["do"] not in ("press", "spring") or not a.get("word"): continue
        if a["do"] == "press":
            start, land = a["at"] - 7, a["at"]
            if not start <= f < a["until"]: continue
            kn, x, base, s, _ = tr.layout(f); w, h = tr.m.size(kn); top = base - h * s * (1 - float(tr.at(tr.squash, f)))
            px = 230; K = P.tool(k); l, t, r, b = K.ink(a["word"], "impact", -.01); px = min(px, 760 / (r - l)); hh = (b - t) * px
            p = min(1, (f - start) / (land - start)); y = max(560 + hh / 2 + 12, top - hh / 2 + 4) - (1 - p * p) * 600
            c = rgb(a["colour"]); off = f - a.get("thrown", 10 ** 9)
            X, g = x, 0.0
            if off >= 0: X = x + 16 * off + .6 * off * off; y += -48 * off + 2.6 * off * off; g = 7 * off
            if -300 < y < 2200 and X < 1500: k.text(a["word"], X, y, px, c, font="impact", turn=g)

# ---------- called by the tool for every picture ----------
def carried(k, f, s):
    tr = track(os.path.join(HERE, s.q["note"]["track"])); _ground(k, tr, f); thing(k, tr, f); _acts(k, tr, f)
def fast(f, film):
    q = film.screens[0].q.get("note") or {}
    if "track" not in q: return False
    tr = track(os.path.join(HERE, q["track"])); i = min(tr.n - 2, max(1, int(f)))
    if np.abs(tr.box[i + 1] - tr.box[i - 1]).max() > 60: return True
    a, b = tr.layout(i - 1), tr.layout(i + 1); wa = tr.m.size(a[0]); wb = tr.m.size(b[0])
    return abs(wa[1] * a[3] - wb[1] * b[3]) > 70 or abs(wa[0] * a[3] - wb[0] * b[3]) > 70 or abs(a[1] - b[1]) > 60
