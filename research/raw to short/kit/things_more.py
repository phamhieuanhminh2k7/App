# More things for things.py: draw (figures from simple shapes), sticker (a picture or a cut-out of the footage), clip, map, screen (pointer on a recording), words.
from things_ground import *
import subprocess as SP
NATURE = {"water": "#3E9BD6", "leaf": "#6FA052", "soil": "#7B4F33", "stone": "#A69C90", "metal": "#98A2AC", "wood": "#B98552", "skin": "#E2A986", "fire": "#F0792B", "sun": "#F6BE32", "dirt": "#4A3A2C", "oil": "#8A6416", "glass": "#BFDDE8", "white": "#FFFFFF", "black": "#1B1B1F", "red": "#D8412F", "grey": "#8C9096"}
FORMS = ("circle", "oval", "rect", "line", "arrow", "path", "text")

class Draw(Laid):
    """a figure drawn line by line. Places in units: 0 to 100 across, 0 to "tall" (100) down. "shapes": [{"circle": [x, y, r]} | {"oval": [x, y, rx, ry]} | {"rect": [x, y, w, h], "round": 3} | {"line": [[x, y], ...]} | {"arrow": [[x, y], ...]} | {"path": [[x, y], ...], "closed": true, "sharp": true} | {"text": "...", "at": [x, y], "size": 8, "points at": [x, y]},
    and with each: "fill": colour, "line": false (no outline; for a shape that is not itself a line), "ink": colour of the line, "wide": 1.5, "dots": 40, "dot": colour, "turn": degrees, "mirror": true, "on": word, "until": word, "goes": [dx, dy] with "goes on": word]"""
    tilt = .5; big = 1.25; tight = (1, .92, .84, .76, .68)
    def paint(s, c): c = NATURE.get(c, c); q = bgr(colour(s.L, c)); return mix(q, bgr(colour(s.L, "paper")), .22) if s.K == "none" and str(c)[0] == "#" else q
    def outline(s, r, i):
        kind = next((k for k in FORMS if k in r and not (k == "line" and isinstance(r["line"], (bool, str)))), None)
        if not kind: raise Wrong(f"thing {s.k + 1} (draw): shape {i + 1} has none of {', '.join(FORMS)}")
        v = r[kind]; t = np.linspace(0, 2 * math.pi, 49)
        if kind == "text": return kind, None, False
        if kind in ("circle", "oval"): rx, ry = (v[2], v[2]) if kind == "circle" else (v[2], v[3]); P = np.stack([v[0] + rx * np.cos(t - 2), v[1] + ry * np.sin(t - 2)], 1); closed = True
        elif kind == "rect":
            x, y, w, h = v; q = min(r.get("round", 0), w / 2, h / 2); closed = True
            P = np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], float) if not q else np.array([(cx + q * math.cos(a), cy + q * math.sin(a)) for cx, cy, a0 in ((x + q, y + q, 180), (x + w - q, y + q, 270), (x + w - q, y + h - q, 0), (x + q, y + h - q, 90)) for a in np.radians(np.linspace(a0, a0 + 90, 7))] + [(x, y + q)])
        else: P = np.array(v, float); closed = bool(r.get("closed", "fill" in r)) and kind == "path"; P = smooth(P, closed) if kind in ("path", "arrow") and len(P) > 2 and not r.get("sharp") else np.concatenate([P, P[:1]]) if closed else P
        if r.get("turn"): a = math.radians(r["turn"]); c = (P.min(0) + P.max(0)) / 2; P = (P - c) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + c
        return kind, P, closed
    def build(s, k):
        S = s.it.get("shapes") or []; tall = float(s.it.get("tall", 100)); air = (0 if s.ins else 46) * k; w0 = 740 * k; w0 *= min(1, 1080 / (w0 * tall / 100)) if not s.ins else 1; U = w0 / 100; h0 = tall * U; T = s.words(s.it["title"], 70 * k, loud=True) if s.it.get("title") else None; top = T.h + 60 * k if T else 0; s.ground_under = True
        if s.K == "none" and not s.ins: s.on_col = s.dark_col()
        w, h = w0 + 2 * air, h0 + 2 * air + top; s.ground(w, h, what="paper"); O = np.array([air, air + top]); f = s.f0; n = 0; seen = []; wd0 = {"tape": 9, "card": 5, "sticker": 9}.get(s.K, 3.2) * max(.75, min(1.3, k))
        if T: s.say(w / 2, air + T.h / 2, T, s.f0)
        rows = []
        for i, r in enumerate(S):
            if r.get("on"): f = s.when(r); n = 0
            else: n += 1 if i else 0
            rows.append((i, r, min(f + n * (3 if s.L["motion"]["in_frames"] < 18 else 5), max(f, s.f1 - 14)))); 
            if r.get("mirror"): rows.append((i, {**r, "_flip": True}, rows[-1][2]))
        for i, r, f in rows:
            kind, P, closed = s.outline(r, i); until = s.when(r, None, "until") if r.get("until") else None; first = len(s.parts)
            if kind == "text":
                x, y = np.array(r["at"], float); x = 100 - x if r.get("_flip") else x; q = O + (x * U, y * U); ins = lambda p, a, b: cv2.pointPolygonTest(p, (float(a), float(b)), False) >= 0; home = next(((p, c) for p, c in reversed(seen) if ins(p, *q)), None); z = max(40, r.get("size", 9) * U)
                for _ in range(9):                                             # it is made smaller until it lies wholly in its shape, or wholly beside the others
                    t = s.words(r["text"], z, loud=s.K != "none", col=r.get("ink", "text") if r.get("ink") not in NATURE else "text", on=home[1] if home else s.on_col, cut=False); E = [(q[0] + i * (t.w / 2 + 6 * k), q[1] + j * (t.h / 2 + 3 * k)) for i in (-1, 0, 1) for j in (-1, 1)]; ok = all(ins(home[0], *e) for e in E) if home else not any(ins(p, *e) for p, _ in seen for e in E)
                    if ok or z <= 41: break
                    z = max(40, z * .9)
                if not ok: raise Wrong(f"thing {s.k + 1} (draw): the word \"{r['text']}\" at {r['at']} lies half on a shape even when small: move it" + (" to the widest part of its shape, or beside it with \"points at\"" if home else " away from the shape"))
                if q[0] - t.w / 2 < -6 or q[0] + t.w / 2 > w + 6: raise Wrong(f"thing {s.k + 1} (draw): the word \"{r['text']}\" at {r['at']} runs over the edge (it is {t.w / U:.0f} units wide): move it or make it smaller")
                if r.get("points at"): b = O + np.array(r["points at"], float) * U; d = b - q; m = min((t.w / 2 + 12 * k) / max(1e-6, abs(d[0])), (t.h / 2 + 16 * k) / max(1e-6, abs(d[1]))); s.rule([tuple(q + d * m), tuple(b)], f + 3, wd=wd0 * .7, passes=1, wobble=s.L["line"]["wobble"] * .5, c=s.col("text")); e = np.zeros((40, 40), np.uint8); cv2.circle(e, (160, 160), int(wd0 * 1.1 * 8), 255, -1, cv2.LINE_AA, 3); s.parts.append(Part(*b, f + 10, pre([(e, s.col("text"))])))
                s.say(*q, t, f)
            else:
                if r.get("_flip"): P = np.stack([100 - P[:, 0], P[:, 1]], 1)
                P = P * U + O; fill = s.paint(r["fill"]) if r.get("fill") else None; ink = s.paint(r["ink"]) if r.get("ink") else fill if kind in ("line", "arrow") and fill else s.col("text") if s.K != "sticker" else bgr(colour(s.L, "edge")); ln = r.get("line", True) is not False or kind == "line"; wd = wd0 * float(r.get("wide", 1)); long = np.hypot(*np.diff(P, axis=0).T).sum(); sd = s.seed + i * 5; dots = (int(r.get("dots", 0)), s.paint(r.get("dot", "dirt")), r.get("dot size", 1.1) * U)
                if fill and closed: seen.append((P.astype(np.float32).reshape(-1, 1, 2), fill))
                _, x, y = line_pic(s.L, P, ink, wd, 1, 0, sd, None, 46 * k if kind == "arrow" else 0); s.parts.append(Part(x, y, f, make=lambda u, v, ff, a=(P, closed, fill, ink if ln else None, wd, sd, dots, 46 * k * max(1, float(r.get("wide", 1)) * .7) if kind == "arrow" else 0, 46 * k if kind == "arrow" else 0): s.figure(u, v, *a), drawn=True, n=int(clamp(long / 80, 8, 18))))
            for p in s.parts[first:]:
                if until: p.f1 = until
                if r.get("goes"): p.goes = (s.when(r, f + 12, "goes on"), (-1 if r.get("_flip") else 1) * r["goes"][0] * U, r["goes"][1] * U, 26 if s.L["motion"]["in_frames"] < 18 else 44)
        return w, h
    def figure(s, u, v, P, closed, fill, ink, wd, sd, dots, head, room):
        """one shape as this look draws it: first the line, then what fills it"""
        L = s.L; base, x, y = line_pic(L, P, ink or (0, 0, 0), wd, clamp(u / .7) if ink else 0, v, sd, None, room, wobble=L["line"]["wobble"] * .55); h, w = base.shape[:2]; o = P - (x - w / 2, y - h / 2)
        if head and head != room: base = line_pic(L, P, ink, wd, clamp(u / .7), v, sd, None, head)[0]; g = np.zeros((h, w, 4), np.uint8); onto(g, base, w / 2, h / 2); base = g
        k = clamp((u - .35) / .65) if ink else clamp(u); out = np.zeros_like(base)
        if closed and k > 0 and (fill or dots[0]):
            m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(o * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
            if fill:
                if s.K == "tape":                                              # marker: a thin wash, and strokes to and fro over it
                    out = pre([((m * (.5 * k)).astype(np.uint8), fill)]); H_ = np.zeros((h, w), np.uint8); r = np.random.default_rng(sd + v); c, q = math.cos(-.62), math.sin(-.62); R = math.hypot(w, h) / 2; N = int(2 * R / 15) + 1
                    for i in range(int(N * k)): a = -R + i * 15 + r.normal(0, 2.); A = (w / 2 + -q * a - c * R, h / 2 + c * a - q * R); B = (w / 2 - q * (a + r.normal(0, 5)) + c * R, h / 2 + c * (a + r.normal(0, 5)) + q * R); cv2.line(H_, tuple(int(z * 8) for z in A), tuple(int(z * 8) for z in B), 255, int(r.integers(9, 14)), cv2.LINE_AA, 3)
                    onto(out, pre([((cv2.min(H_, m) * .85).astype(np.uint8), fill)]), w / 2, h / 2)
                elif s.K == "none": e = cv2.subtract(m, (soft(m, 9) * .82).astype(np.uint8)); a = cv2.add((m * .62).astype(np.uint8), (e * .5).astype(np.uint8)); out = pre([((cv2.min(a, m) * k).astype(np.uint8), fill)])
                else: out = pre([((m * k).astype(np.uint8), fill)])
            if dots[0]:
                r = np.random.default_rng(sd); d = np.zeros((h, w), np.uint8); lo, hi = o.min(0), o.max(0); c = o.astype(np.float32).reshape(-1, 1, 2); left = int(dots[0] * k)
                for _ in range(dots[0] * 12):
                    if left <= 0: break
                    p = r.uniform(lo, hi); z = dots[2] * r.uniform(.55, 1.45)
                    if cv2.pointPolygonTest(c, (float(p[0]), float(p[1])), True) < z + wd * .5: continue
                    left -= 1; a = r.uniform(0, 180); cv2.ellipse(d, (int(p[0] * 8), int(p[1] * 8)), (int(z * 8), int(z * r.uniform(.6, 1) * 8)), a, 0, 360, 255, -1, cv2.LINE_AA, 3)
                onto(out, pre([(d, dots[1])]), w / 2, h / 2)
        return onto(out, base, w / 2, h / 2) if ink else out

# ---------- pictures ----------
def picture_of(f):
    im = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_UNCHANGED) if os.path.isfile(f) else None
    if im is None: raise Wrong(f"this picture cannot be read: {f}")
    im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR) if im.ndim == 2 else im; return (im[..., :3], im[..., 3] if im.shape[2] == 4 and im[..., 3].min() < 250 else None)
def framed(s, im, seed=0):
    """a picture (BGR) as something of this look: a torn print under tape | an exact rounded card | a sticker | just the picture with a hairline -> PRE"""
    h, w = im.shape[:2]; K = s.K
    if K == "tape": return _torn_frame(w, h, seed, s.L["surface"]["torn"], im)
    pad = 40
    if K == "card": m = round_mask(w, h, s.L["surface"]["corner"], pad); sh = (soft(np.roll(m, 12, 0), 15) * s.L["surface"]["shadow"]).astype(np.uint8); o = pre([(sh, (12, 8, 6)), (fat(m, 4), (255, 255, 255))])
    elif K == "sticker": m = round_mask(w, h, 44, pad); g = fat(m, 20); o = pre([((np.roll(g, 12, 0) * .32).astype(np.uint8), (30, 10, 20)), (g, bgr(colour(s.L, "edge"))), (fat(m, 15), (255, 255, 255))])
    else: m = round_mask(w, h, 2, pad); o = pre([((fat(m, 2) * .9).astype(np.uint8), bgr(colour(s.L, "text")))])
    return _into(o, im, m, pad)
def _into(o, im, m, pad):
    h, w = im.shape[:2]; q = m[pad:pad + h, pad:pad + w]; r = o[pad:pad + h, pad:pad + w]; q3 = cv2.cvtColor(q, cv2.COLOR_GRAY2BGR); r[:] = cv2.add(mul(r, cv2.merge([255 - q] * 4)), np.dstack([mul(im, q3), q])); return o
@functools.lru_cache(8)
def _torn(w, h, seed, torn): r = np.random.default_rng(seed); pad = 40; a = torn_mask(w + 44, h + 44, pad - 22, r, torn * .7, torn * .5); a = a[:h + 2 * pad, :w + 2 * pad]; m = cv2.min(a, torn_mask(w, h, pad, r, 2, 1.6)); f = fibres(a.shape[1], a.shape[0], r, (236, 243, 246), 3); g = np.dstack([mul(f, cv2.cvtColor(a, cv2.COLOR_GRAY2BGR)), a]); return g, m, tape(170, 54, seed + 3, (168, 214, 232), .86)
def _torn_frame(w, h, seed, torn, im): g, m, t = _torn(w, h, seed, torn); o = _into(g.copy(), im, m, 40); return onto(o, spun(t, 1, 1, -7), o.shape[1] * .5, 34)
def cut_out(s, im, m):
    """a figure cut out of its picture, with the rim of the look. m: where the figure is, 0-255"""
    p = 46; im = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_REPLICATE); m = cv2.copyMakeBorder(m, p, p, p, p, cv2.BORDER_CONSTANT, value=0); m[-p:] = 0; hard = ((soft(m, 2) > 128) * 255).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(hard); hard = ((lab == 1 + int(np.argmax(st[1:, 4]))) * 255).astype(np.uint8) if n > 1 else hard; fine = soft(hard, 1.1)
    if s.K == "tape":                                                          # cut with scissors: straight snips with paper left round it
        g = cv2.dilate(hard, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (37, 37))); C, _ = cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); g = np.zeros_like(hard); [cv2.fillPoly(g, [cv2.approxPolyDP(c, 9, True)], 255, cv2.LINE_AA) for c in C]; o = pre([(cv2.max(g, fine), (236, 243, 246))])
    elif s.K == "sticker": g = fat(hard, 17); e = fat(hard, 22); o = pre([((np.roll(e, 12, 0) * .32).astype(np.uint8), (30, 10, 20)), (e, bgr(colour(s.L, "edge"))), (g, (255, 255, 255))])
    elif s.K == "card": o = pre([((soft(np.roll(hard, 10, 0), 14) * .4).astype(np.uint8), (12, 8, 6)), (fat(hard, 5), (255, 255, 255))])
    else: o = pre([((soft(hard, 16) * .35).astype(np.uint8), bgr(colour(s.L, "edge")))])
    a = np.dstack([mul(im, cv2.cvtColor(fine, cv2.COLOR_GRAY2BGR)), fine]); return onto(o, a, o.shape[1] / 2, o.shape[0] / 2)
class Sticker(Laid):
    """"file": picture | "shot": {"word": "..."} or {"raw": second}, with "box" [x0, y0, x1, y1] 0-1 and/or "person": true. "say": words under it. "wide": 0.42 of the width"""
    like = "right"; tight = (1, .88, .76, .66, .56, .46)
    def prepare(s):
        it = s.it; s.cut = None
        if it.get("file"): s.im, s.cut = picture_of(it["file"])
        else:
            q = it.get("shot") or {}
            if "raw" in q: src = s.show.d["source"]; I = probe(src); im = next(frames(src, I["w"], I["h"], start=max(0, float(q["raw"])), n=1, hdr=I["hdr"]), None)
            else: i = find(s.show.words, q["word"], q.get("near")) if q.get("word") else None; f = s.f0 if i is None and not q.get("word") else s.show.at(i) if i is not None else None; im = next(frames(s.show.base, W, H, start=f / FPS, n=1), None) if f is not None else None
            if im is None: raise Wrong(f"thing {s.k + 1} (sticker): there is no picture at {q}")
            if it.get("person"): import see; h, w = im.shape[:2]; m = np.asarray(see.finder("person").segment(see.picture(im)).confidence_masks[0].numpy_view(), np.float32).squeeze(); s.cut = (cv2.resize(np.clip((m - .35) / .35, 0, 1), (w, h)) * 255).astype(np.uint8)
            s.im = im.copy()
        if it.get("box"): h, w = s.im.shape[:2]; b = it["box"]; x0, x1, y0, y1 = int(b[0] * w), int(b[2] * w), int(b[1] * h), int(b[3] * h); s.im = s.im[y0:y1, x0:x1]; s.cut = s.cut[y0:y1, x0:x1] if s.cut is not None else None
        if s.cut is not None:
            ys, xs = np.where(s.cut > 128)
            if len(ys) < 400: raise Wrong(f"thing {s.k + 1} (sticker): nobody can be cut out there")
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; s.im, s.cut = s.im[y0:y1, x0:x1], s.cut[y0:y1, x0:x1]
        if min(s.im.shape[:2]) < 40: raise Wrong(f"thing {s.k + 1} (sticker): the picture is too small ({s.im.shape[1]} x {s.im.shape[0]})")
    def build(s, k):
        h, w = s.im.shape[:2]; most = float(s.it.get("wide", .72 if s.ins else .42)) * W * (min(k, 1) if s.ins else k); z = min(most / w, (900 if s.ins else 640) * k / h); im = cv2.resize(s.im, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); h, w = im.shape[:2]; f = s.when(s.it)
        p = cut_out(s, im, cv2.resize(s.cut, (w, h))) if s.cut is not None else framed(s, im, s.seed); t = {"tape": 2, "sticker": -4}.get(s.K, 0); m = 24; s.parts.append(Part(w / 2 + m, h / 2 + m, f, p, turn=t)); W0, H0 = w + 2 * m, h + 2 * m
        if s.it.get("say"): n = len(s.parts); a, b = s.strip(wrap(cased(s.L, s.it["say"]), s.fnt(), 66 * k, max(420 * k, w)), 66 * k, s.when(s.it, f + 5, "say on")); dx, dy = max(W0, a) / 2 - a / 2, H0 - 18 * k; [(setattr(q, "x", q.x + dx), setattr(q, "y", q.y + dy)) for q in s.parts[n:]]; s.parts[0].x = max(W0, a) / 2; W0, H0 = max(W0, a), H0 + b - 10 * k
        return W0, H0

# ---------- films in the film ----------
class Reel:
    """pictures of a film or a still by their number, read in a row"""
    def __init__(s, f, w, h, start=0.): s.f, s.wh, s.start, s.g, s.i, s.last = f, (w, h), start, None, -1, None
    def at(s, i):
        if s.g is None or i < s.i or i > s.i + 40: s.g = frames(s.f, *s.wh, start=s.start + max(0, i) / FPS); s.i = i - 1; s.last = s.last if s.last is not None else None
        while s.i < i:
            a = next(s.g, None); s.i += 1
            if a is None: s.i = i; break
            s.last = a
        if s.last is None:                                                     # asked for beyond its end first: the last picture there is
            for a in frames(s.f, *s.wh, start=max(0, probe(s.f)["long"] - .3)): s.last = a
        if s.last is None: raise Wrong(f"no picture can be read from {s.f}")
        return s.last
class Clip(Laid):
    """"file": mp4 or png made by another kit; "start": second in it; insert = whole picture (cut to fill when nearly upright, else whole on the look's ground; "fit": "fill" | "whole"), over = in a frame of the look, "wide" 0.6. Its own sound is not used"""
    mode = "insert"; like = "top"; tight = (1, .88, .76, .66)
    def file(s): return s.it["file"]
    def prepare(s):
        s.F = s.file(); s.still = str(s.F).lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        if not os.path.isfile(s.F): raise Wrong(f"thing {s.k + 1} ({s.it['thing']}): there is no file {s.F}")
        if s.still: s.im = picture_of(s.F)[0]; s.wh0 = s.im.shape[1::-1]
        else:
            I = probe(s.F); s.wh0 = I["w"], I["h"]; left = I["long"] - float(s.it.get("start", 0))
            if left < .5: raise Wrong(f"thing {s.k + 1} ({s.it['thing']}): the clip has only {I['long']:.1f} s")
            if left < (s.f1 - s.f0) / FPS - .3: s.show.note("note", f"clip stands still for its last {(s.f1 - s.f0) / FPS - left:.1f} s", s.f1 - 1, s.f1)
        r = s.wh0[0] / s.wh0[1]; s.full = s.mode == "insert" and (s.it.get("fit", "fill" if .45 <= r <= .75 else "whole") == "fill")
    def reel(s, w, h): s.w, s.h = int(w) // 2 * 2, int(h) // 2 * 2; s.r = Reel(s.F, s.w, s.h, float(s.it.get("start", 0))) if not s.still else None; s.pic = cv2.resize(s.im, (s.w, s.h), interpolation=cv2.INTER_AREA) if s.still else None
    def shot(s, f): return s.pic if s.still else s.r.at(f - s.f0)
    def build(s, k):
        if s.full: z = max(W / s.wh0[0], H / s.wh0[1]); s.reel(math.ceil(s.wh0[0] * z / 2) * 2, math.ceil(s.wh0[1] * z / 2) * 2); return 10, 10
        w = min(900., W * float(s.it.get("wide", .84 if s.ins else .6))) * min(1, k); h = w * s.wh0[1] / s.wh0[0]; top = (1240 if s.ins else 1050) * min(1, k); w, h = (w * top / h, top) if h > top else (w, h); s.reel(w, h); kept = {}
        def now(u, v, f):
            if s.still: return kept.setdefault(0, framed(s, s.pic, s.seed))
            if "o" not in kept: z = np.zeros((s.h, s.w, 3), np.uint8); a = framed(s, z, s.seed); b = framed(s, z + 255, s.seed); kept.update(o=a, m=cv2.subtract(b[..., :3], a[..., :3]), a=cv2.extractChannel(a, 3), p=(a.shape[1] - s.w) // 2)       # the frame once; then only the picture in it changes
            q = kept["p"]; c = cv2.add(mul(cv2.copyMakeBorder(s.shot(f), q, kept["a"].shape[0] - s.h - q, q, kept["a"].shape[1] - s.w - q, cv2.BORDER_CONSTANT), kept["m"]), kept["o"][..., :3]); return cv2.merge([*cv2.split(c), kept["a"]])
        s.parts.append(Part(s.w / 2 + 20, s.h / 2 + 20, s.f0, make=now, live=not s.still)); return s.w + 40, s.h + 40
    def picture(s, f):
        if not s.full: return Laid.picture(s, f)
        a = s.shot(f); y, x = (a.shape[0] - H) // 2, (a.shape[1] - W) // 2; return a[y:y + H, x:x + W].copy()
MAPTOOL = os.path.join(APP, "research", "kinds by skill", "map story", "tool", "map.mjs")
class Map(Clip):
    """a short map shot by the map story's own tool: "places": {"name": [longitude, latitude]}, "on" words as {"name": "word"} in "when", "route": [names], "wide km", "land": [countries to colour], "title"; or "film": a whole film.json of that tool (seconds count from this thing's first word). Drawn once, then kept"""
    STYLE = {"tape": "paper", "card": "night", "sticker": "atlas", "none": "paper"}
    def file(s):
        it = s.it; long = (s.f1 - s.f0) / FPS + .2; sec = lambda w, d: round((s.on(w) - s.f0) / FPS, 2) if w else d
        if it.get("film"): F = load(it["film"]) if isinstance(it["film"], str) else dict(it["film"])
        else:
            P = it["places"]; N = list(P); when = it.get("when") or {}; big = 1 if s.mode == "insert" else min(1.9, 1 / float(it.get("wide", .6))); c = {"tape": "red", "card": "yellow", "sticker": "purple", "none": "#8a5a3a"}[s.K]; t0 = {n: sec(when.get(n), .6 + .5 * i) for i, n in enumerate(N)}; A = np.array([P[n] for n in N], float); mid = (A.max(0) + A.min(0)) / 2; span_ = max(8 / 111, (A[:, 0].max() - A[:, 0].min()) * math.cos(math.radians(mid[1])), (A[:, 1].max() - A[:, 1].min()) * .8) * 111; km = float(it.get("wide km", clamp(span_ * 1.9, 60, 8200)))
            F = {"places": P, "camera": [{"at": 0, "take": 0.05, "look": [round(float(v), 3) for v in mid], "wide": min(9000, km * 1.9)}, {"at": .1, "look": [round(float(v), 3) for v in mid], "wide": km, "tilt": 25, "take": 1.6}], "things": [{"do": "paint", "who": w, "color": {"card": "blue", "sticker": "green"}.get(s.K, "sand"), "at": .2} for w in it.get("land") or []] + [{"do": "dot", "place": n, "color": c, "at": t0[n], "size": round(14 * big)} for n in N] + [{"do": "label", "kind": "small", "text": n, "place": n, "at": t0[n], "size": round(58 * big), "dy": round(-50 * big), "color": "black" if s.K != "card" else "white"} for n in N]}
            if it.get("route"): R = it["route"]; F["things"].append({"do": "line", "points": R, "color": c, "width": round(12 * big), "head": it.get("head", "dot"), "curve": "great", "at": sec(when.get("route"), t0[R[0]] + .3), "take": max(.8, t0[R[-1]] - t0[R[0]])})
            if it.get("title"): F["things"].append({"do": "title", "text": it["title"], "at": .3})
        F.setdefault("style", s.STYLE[s.K]); F.setdefault("length", round(long, 2)); d = json.dumps(F, sort_keys=True, ensure_ascii=False); key = hashlib.md5((d + str(os.path.getmtime(MAPTOOL))).encode()).hexdigest()[:14]; q = os.path.join(BIG, "cache", f"map_{key}"); out = q + ".mp4"
        if not os.path.isfile(out):
            save(q + ".json", F); r = SP.run(["node", MAPTOOL, "render", q + ".json", out], capture_output=True, text=True, encoding="utf-8", cwd=APP, **QUIET)
            if r.returncode or not os.path.isfile(out): raise Wrong(f"thing {s.k + 1} (map): the map tool says: {(r.stderr + r.stdout)[-500:]}")
        return out

# ---------- a pointer on a screen recording ----------
def pointer_pic(K, L):
    P = np.array([(0, 0), (0, 74), (17, 58), (29, 86), (43, 80), (31, 53), (54, 52)], float) * {"sticker": 1.45, "tape": 1.35}.get(K, 1.1); pad = 34; m = np.zeros((190, 170), np.uint8); cv2.fillPoly(m, [np.round((P + pad) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); e = bgr(colour(L, "edge"))
    if K == "sticker": p = pre([((np.roll(fat(m, 13), 8, 0) * .35).astype(np.uint8), (20, 8, 16)), (fat(m, 13), e), (fat(m, 9), (255, 255, 255)), (m, bgr(colour(L, "accent")))])
    elif K == "tape": p = pre([(m, bgr(colour(L, "accent")))]); q = np.concatenate([P, P[:1]]) + pad; [stroke(p, hand(q, L, 3 + i, 0, wobble=2.5), e, 8, 1, L, 4) for i in range(2)]
    elif K == "card": p = pre([((soft(np.roll(m, 6, 0), 5) * .45).astype(np.uint8), (0, 0, 0)), (fat(m, 4), e), (m, (255, 255, 255))])
    else: p = pre([(fat(m, 2), e), (m, bgr(colour(L, "text")))])
    return p, (p.shape[1] / 2 - pad, p.shape[0] / 2 - pad)                       # the picture, and how far its middle is from the tip
class Screen(Clip):
    """steps on a screen recording: "steps": [{"to": [x, y], "on": word, "click": true, "box": [x0, y0, x1, y1]}], 0-1 of the picture. The arrow arrives ON the word. "file" (with "start"): the recording is the whole picture (insert); left out: the footage itself is the recording (over)"""
    mode = "over"; tight = (1,)
    from things import Box as _B
    def shape(s): return "box"
    def prepare(s):
        if s.it.get("file"):
            Clip.prepare(s)
            if s.mode != "insert": raise Wrong(f"thing {s.k + 1} (screen): a recording from a file needs \"how\": \"insert\"")
        s.S = []; f = s.f0
        for i, r in enumerate(s.it["steps"]): f = max(s.when(r, f + 24), f + (12 if i else 0)); s.S.append({**r, "f": f})
        s.pp, s.off = pointer_pic(s.K, s.L)
        if s.S[-1]["f"] > s.f1 - 10: raise Wrong(f"thing {s.k + 1} (screen): the last step comes at the very end; write \"hold\": 1")
    def build(s, k):
        if s.it.get("file"): return Clip.build(s, k)
        return 10, 10
    def settle(s):
        if not s.it.get("file"): B = [q["box"] if q.get("box") else [q["to"][0] - .04, q["to"][1] - .03, q["to"][0] + .06, q["to"][1] + .06] for q in s.S]; b = union(B); s.box = s.show.seen_at([b[0] * W, b[1] * H, b[2] * W, b[3] * H], s.f0)
    def lay_at(s, p, f):
        """0-1 of the recording -> the finished picture"""
        if not s.it.get("file"): b = s.show.seen_at([p[0] * W, p[1] * H] * 2, f); return b[0], b[1]
        if s.full: return p[0] * s.w - (s.w - W) / 2, p[1] * s.h - (s.h - H) / 2
        return s.box[0] + 20 + p[0] * s.w, s.box[1] + 20 + p[1] * s.h
    def draw(s, img, f, mask=None):
        if s.it.get("file") and not s.full: Laid.draw(s, img, f, mask)
        fl = tick(s.L, f); g = clamp(Thing.go(s, f)) if s.mode != "insert" else 1.; n = {"none": 34}.get(s.K, 20); pos = None; at0 = [.62, .72]
        for i, r in enumerate(s.S):
            a = s.S[i - 1]["to"] if i else at0; st = max(s.f0, r["f"] - n, s.S[i - 1]["f"] + 8 if i else 0); q = 1 if f >= r["f"] else ease((fl - st) / max(1, r["f"] - st), "soft")
            if q > 0 or i == 0: c = curve(a, r["to"], .14, 40)[int(round(q * 39))]; pos = c
            if f >= r["f"] and r.get("box") and (i == len(s.S) - 1 or f < s.S[i + 1]["f"] - 4):
                b = r["box"]; x0, y0 = s.lay_at(b[:2], f); x1, y1 = s.lay_at(b[2:], f); s.half = ((x1 - x0) / 2, (y1 - y0) / 2); s.come0 = r["f"]; u = ease((fl - r["f"] + 2) / max(8, s.L["motion"]["in_frames"] * .9), "soft"); s._B.pointer(s, img, f, ((x0 + x1) / 2, (y0 + y1) / 2, 1.), u, g, mask)
        x, y = s.lay_at(pos, f); press = 1.
        for r in s.S:                                                          # the click: the arrow is pressed, a ring runs out
            e = f - r["f"]
            if r.get("click") and 0 <= e < 14:
                press = 1 - .2 * math.sin(clamp(e / 6) * math.pi); R = 26 + 60 * ease(e / 14, "out"); t = np.linspace(0, 6.3, 40); lay(img, *line_pic(s.L, [(x + math.cos(z) * R, y + math.sin(z) * R) for z in t], bgr(colour(s.L, "accent")), {"card": 7, "none": 4}.get(s.K, 11), 1, int(e / 4) % 3 if s.L["line"]["boil"] else 0, s.seed, bgr(colour(s.L, "edge")), passes=1), alpha=1 if s.K == "tape" else 1 - (e / 14) ** 2, mask=mask)
        k = min(1., g) * press * (ease((f - s.f0 + 1) / 8, "soft") if s.K != "tape" else 1); lay(img, s.pp, x + s.off[0] * k, y + s.off[1] * k, k, k, 0, 1 if s.K != "none" else g, mask); return img
    def picture(s, f): a = Clip.picture(s, f) if s.full else s.wall.copy(); s.draw(a, f); return a

# ---------- the spoken words, large ----------
class Words(Laid):
    """the spoken words from "from" to "to", each on its second; "stress": [words] get a line of their own and are bigger. At most 14"""
    big = 1.25; like = "top"; tight = (1, .88, .76, .66, .57)
    def build(s, k):
        T = s.show.words[s.a:s.b + 1]; X = {plain(x) for w in (s.it.get("stress") if isinstance(s.it.get("stress"), list) else [s.it.get("stress")]) if w for x in str(w).split()}; size = 118 * k; fn = s.fnt(True); most = 860 * k; s.ground_under = s.K != "sticker"
        if len(T) > 14: raise Wrong(f"thing {s.k + 1} (words): {len(T)} words; at most 14, or nobody can read them that large")
        if miss := X - {plain(w["w"]) for w in T}: raise Wrong(f"thing {s.k + 1} (words): \"{' '.join(miss)}\" is stressed but not said there")
        if s.K == "none" and not s.ins: s.on_col = s.dark_col()
        L = [[]]; gap = size * ({"tape": .62, "sticker": .56}.get(s.K, .34))
        for i, w in enumerate(T):
            t = cased(s.L, re.sub(r"[.,;:]+$", "", w["w"])); f = max(s.f0, s.show.at(s.a + i)); hot = plain(w["w"]) in X
            if hot and L[-1] and L[-1][0][3] and sum(wide(q[0], fn, int(q[2])) + gap for q in L[-1]) + wide(t, fn, int(size)) < most * .7 and False: pass
            if hot: z = min(size * 2.1, size * .96 * most / wide(t, fn, int(size))); L.append([(t, f, z, True)]); L.append([])
            else:
                if L[-1] and sum(wide(q[0], fn, int(size)) + gap for q in L[-1]) + wide(t, fn, int(size)) > most: L.append([])
                L[-1].append((t, f, min(size, size * most / wide(t, fn, int(size))), False))
        L = [l for l in L if l]; col = {"tape": "accent", "sticker": "second"}.get(s.K, "accent"); air = {"tape": 20, "sticker": 24}.get(s.K, 54) * (.2 if s.ins else 1) * k; hs = [(1.36 if s.K in ("tape", "sticker") else 1.16) * max(q[2] for q in l) for l in L]; ws = [sum(wide(q[0], fn, int(q[2])) for q in l) + gap * (len(l) - 1) for l in L]; w = max(ws) + 2 * air + (size * .8 if s.K == "tape" else 0); h = sum(hs) + 2 * air
        if s.K not in ("tape", "sticker"):
            Y = np.cumsum([0] + hs); s.ground(w, h, tall=[(s.f0, hs[0] + 2 * air)] + [(l[0][1], Y[i + 1] + 2 * air) for i, l in enumerate(L) if i])
        y = air; n = 0; left = s.K == "card"
        for l, lh, lw in zip(L, hs, ws):
            x = air + (size * .4 if s.K == "tape" else 0) if left or s.K == "tape" else w / 2 - lw / 2
            for t, f, z, hot in l:
                tw = wide(t, fn, int(z)); r = np.random.default_rng(s.seed + n); n += 1; cy = y + lh / 2
                if s.K == "tape":                                              # every word written on its own strip
                    c = bgr(colour(s.L, col if hot else "paper")); a = float(r.uniform(-2.2, 2.2)); s.parts.append(Part(x + tw / 2, cy, f, tape(tw + z * .5, z * 1.22, s.seed + n, c), turn=a)); s.say(x + tw / 2, cy, s.words(t, z, loud=True, on=c), f, a)
                elif s.K == "sticker": s.say(x + tw / 2, cy + (6 if n % 2 else -6) * k, s.words(t, max(z, 118) if z > 90 else z, loud=True, col=col if hot else "text"), f, (-3.5, 3)[n % 2])
                else: s.say(x + tw / 2, cy, s.words(t, z, loud=True, col="accent" if hot else "text"), f)
                x += tw + gap
            y += lh
        return w, h
THINGS = {"draw": Draw, "sticker": Sticker, "clip": Clip, "map": Map, "screen": Screen, "words": Words}
