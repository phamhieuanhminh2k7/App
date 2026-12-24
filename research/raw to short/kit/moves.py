# MOVES on the footage itself. Each is one row of the edit: {"do": ..., "from": "words", "to": "words", "near": second} ("to" left out = as long as the words of "from"; "hold": seconds after).
#   punch   closer, at once or softly as the look says, on the first word; stays until the last.  "by" 1.05 to 1.6;  "on" "face" (usual) | [x, y] 0-1 | "hands"
#   push    slowly closer from the first word to the last, back at the end ("back": false = it stays until the next cut).  "by"
#   pull    begins close and goes slowly out
#   jolt    the picture is knocked on the first word and calms down.  "by" pixels
#   by hand a standing picture gets the small drift of a hand.  "by" pixels
#   steady  takes the trembling out of a hand-held stretch (needs 6 % of the edge)
#   freeze  the picture stands while the voice goes on; "mark": "circle" | "arrow" | "cut out" | "underline" | "cross";  "at" "face" | "hands" | [x0, y0, x1, y1] 0-1 of the finished picture;  "say": a few words beside it
#   split   the frame is shared:  "with": {"raw": second} | {"file": "x.mp4 or .png", "start": s},  "side" "top" | "bottom" (where the new one is)
#   dim     everything but one thing gets dark.  "at" as in freeze
# "speed" is done by the cut (cut.py), because it changes the length.
from core import *
class Move:
    kind = ""; paints = False
    def __init__(s, show, it, k): s.show, s.it, s.k, s.L = show, it, k, show.look; s.f0, s.f1, s.a, s.b = show.times(it, f"move {k + 1} ({it.get('do')})"); s.f1 = max(s.f1, s.f0 + 6); s.ready()
    def ready(s): pass
    def zoom(s, f): return None                                                # (zoom, x, y, dx, dy, turn) in the base picture
    def target(s, what=None, f=None):
        """a point of the BASE picture to go closer to"""
        w = what or s.it.get("on", "face")
        if isinstance(w, list): return w[0] * W, w[1] * H
        F = [b for b in s.show.faces[s.f0:s.f1:3] if b]
        if not F: return W / 2, H * .45
        b = np.median(np.array(F), 0); return float(b[0] + b[2]) / 2, float(b[1] * .4 + b[3] * .6) + 60 * (b[3] - b[1]) / 500
    def box(s, f):
        """what a mark goes round, in the FINISHED picture"""
        w = s.it.get("at", "face")
        if isinstance(w, list): return [w[0] * W, w[1] * H, w[2] * W, w[3] * H]
        return s.show.face(f) or [W * .3, H * .3, W * .7, H * .6]
    def tell(s, box=None, **k): s.show.note("move", s.it["do"], s.f0, s.f1, box, words=" ".join(w["w"] for w in s.show.words[s.a:s.b + 1])[:80], **k)
class Punch(Move):
    def ready(s): s.by = s.it.get("by") or s.L["camera"]["punch"]; s.p = s.target(); s.how, s.n = s.L["camera"]["punch_in"], s.L["camera"]["punch_frames"]; s.f0 = max(0, s.f0 - (2 if s.n < 4 else s.n // 2)); s.cut = any(abs(j["f"] - s.f1) < 9 for j in s.show.joins); s.f1 = next((j["f"] for j in s.show.joins if abs(j["f"] - s.f1) < 9), s.f1); s.tell()
    def zoom(s, f): k = 1. if s.n < 2 else ease((f - s.f0 + 1) / s.n, s.how); k = min(k, 1. if s.cut or s.n < 2 else ease((s.f1 - f) / s.n, "soft")); return 1 + (s.by - 1) * max(0, k), *s.p
class Push(Move):
    def ready(s): s.by = s.it.get("by") or max(1.05, s.L["camera"]["push"]); s.p = s.target(); s.j = next((j["f"] for j in s.show.joins if -6 < j["f"] - s.f1 < 24), None); s.f1 = s.j or s.f1; s.back = 0 if s.j else 10; s.end = s.f1; s.f1 += s.back; s.tell()
    def zoom(s, f):
        u = (f - s.f0) / max(1, s.end - s.f0); u = 1 - u if s.it["do"] == "pull" else u; k = .5 * clamp(u) + .5 * ease(u, "sine")
        if f >= s.end and s.back and s.it["do"] == "push": k = 1 - ease((f - s.end) / s.back, "soft")
        if s.it["do"] == "pull" and f < s.f0 + 1: k = 1
        return 1 + (s.by - 1) * k, *s.p
class Jolt(Move):
    def ready(s): s.f1 = s.f0 + 14; s.r = np.random.default_rng(s.k + 3); s.v = s.r.uniform(-1, 1, (20, 3)); s.by = s.it.get("by") or s.L["camera"]["shake"] or 8; s.tell()
    def zoom(s, f): i = f - s.f0; a = s.by * 2.2 * math.exp(-i / 4.); q = s.v[i // 2 * 1 % 20] * [1 if i % 2 else -1, 1, 1]; return 1.0 + min(.07, a / 500), W / 2, H / 2, q[0] * a, q[1] * a, q[2] * a / 14
class ByHand(Move):
    def ready(s): s.by = s.it.get("by") or 7; r = np.random.default_rng(s.k + 11); s.ph = r.uniform(0, 6.28, (3, 3)); s.tell()
    def zoom(s, f): t = f / FPS; g = lambda i, a: sum(math.sin(t * w * 6.28 + s.ph[i][q]) * z for q, (w, z) in enumerate(((.23, 1), (.61, .45), (1.7, .16)))) * a; e = ease((f - s.f0) / 12, "soft") * ease((s.f1 - f) / 12, "soft"); return 1 + .028 * e * s.by / 7, W / 2, H / 2, g(0, s.by) * e, g(1, s.by) * e, g(2, .22) * e
class Steady(Move):
    def ready(s):
        s.f0 = max([0] + [j["f"] for j in s.show.joins if j["f"] <= s.f0 + 3]); s.f1 = min([s.show.n] + [j["f"] for j in s.show.joins if j["f"] >= s.f1 - 3]); w, h = 270, 480; was, p, path = None, np.zeros(3), []; cuts = {j["f"] for j in s.show.joins}
        for i, g in enumerate(frames(s.show.base, w, h, start=s.f0 / FPS, n=s.f1 - s.f0, gray=True)):
            if was is not None and s.f0 + i not in cuts:
                m = np.full(g.shape, 255, np.uint8); b = s.show.faces[min(s.show.n - 1, s.f0 + i)]
                if b: b = [v / 4 for v in grown(b, .5)]; m[int(max(0, b[1])):, int(max(0, b[0])):int(max(0, b[2]))] = 0
                P = cv2.goodFeaturesToTrack(was, 200, .01, 6, mask=m)
                if P is not None and len(P) > 8:
                    Q, st, _ = cv2.calcOpticalFlowPyrLK(was, g, P, None, winSize=(15, 15), maxLevel=3); st = st.ravel() == 1; M = cv2.estimateAffinePartial2D(P[st], Q[st], ransacReprojThreshold=1.)[0] if st.sum() > 6 else None
                    if M is not None: c = M @ np.array([w / 2, h / 2, 1.]); p = p + [(c[0] - w / 2) * 4, (c[1] - h / 2) * 4, math.degrees(math.atan2(M[1, 0], M[0, 0]))]
            was = g; path.append(p.copy())
        P = np.array(path); k = 31; Z = np.pad(P, ((k // 2, k // 2), (0, 0)), "edge"); G = np.hanning(k + 2)[1:-1]; sm = np.stack([np.convolve(Z[:, i], G / G.sum(), "valid") for i in range(3)], 1); s.d = np.clip(sm - P, [-34, -58, -1.4], [34, 58, 1.4]); before = np.abs(np.diff(P[:, :2], 2, axis=0)).mean() if len(P) > 3 else 0; q = P + s.d; after = np.abs(np.diff(q[:, :2], 2, axis=0)).mean() if len(P) > 3 else 0; s.tell(trembling=[round(float(before), 2), round(float(after), 2)])
    def zoom(s, f): d = s.d[clampi(f - s.f0, 0, len(s.d) - 1)]; return 1.07, W / 2, H / 2, float(d[0]), float(d[1]), float(d[2])
class Dim(Move):
    paints = True
    def ready(s): s.tell()
    def paint(s, img, f):
        k = ease((f - s.f0) / 6, "soft") * ease((s.f1 - f) / 6, "soft"); b = grown(s.box(f), .22); m = np.zeros((H // 4, W // 4), np.float32); c = (int((b[0] + b[2]) / 8), int((b[1] + b[3]) / 8)); cv2.ellipse(m, c, (max(4, int((b[2] - b[0]) / 8 * 1.2)), max(4, int((b[3] - b[1]) / 8 * 1.2))), 0, 0, 360, 1., -1, cv2.LINE_AA); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 2 if s.L["line"]["wobble"] > 3 else 16), (W, H))[..., None]; return (img * (1 - .68 * k * (1 - m))).astype(np.uint8)
def mark(img, L, kind, b, part, seed, f, col="accent"):
    """a drawn mark round a box of the finished picture, in the hand of the look (img BGR, in place)"""
    lay = blank(W, H); c = colour(L, col); wd = L["line"]["wide"]; x0, y0, x1, y1 = b; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; e = colour(L, "edge"); f = tick(L, f)
    for p in range(L["line"]["passes"]):
        u = clamp(part * L["line"]["passes"] - p); sd = seed * 7 + p
        if u <= 0: continue
        if kind == "circle": a = np.linspace(-2.2, -2.2 + 6.28 * (1.08 if L["line"]["wobble"] else 1.), 60); gr = 1 + .05 * p; P = [(cx + math.cos(t) * (x1 - x0) * .62 * gr, cy + math.sin(t) * (y1 - y0) * .62 * gr) for t in a]
        elif kind == "underline": P = [(x0 - 20, y1 + 24 + 16 * p), (x1 + 20, y1 + 14 + 16 * p)]
        elif kind == "cross": P = [(x0, y0), (x1, y1)] if p == 0 else [(x1, y0), (x0, y1)]
        else:                                                                  # an arrow that comes from the emptier side
            sx = -1 if cx > W / 2 else 1; tx, ty = (x1 + 14 if sx > 0 else x0 - 14), cy; q = (clamp(tx + sx * 250, 60, W - 60), clamp(ty - 210, SAFE[1], SAFE[3])); t = np.linspace(0, 1, 30); P = [((1 - v) ** 2 * q[0] + 2 * v * (1 - v) * (q[0] + tx) / 2 + v * v * tx, (1 - v) ** 2 * q[1] + 2 * v * (1 - v) * (ty - 20) + v * v * ty) for v in t]
        Q = hand(P, L, sd, f)
        if not L["line"]["rough"]: stroke(lay, Q, e, wd + 6, u, None, sd, 120)
        stroke(lay, Q, c, wd, u, L, sd)
        if kind == "arrow" and u >= .98: d = np.array(Q[-1]) - np.array(Q[-min(8, len(Q))]); d = d / max(1e-6, np.hypot(*d)); n = np.array([-d[1], d[0]]); [stroke(lay, hand([Q[-1], Q[-1] - d * 62 + n * 40 * z], L, sd + 9, f, wobble=L["line"]["wobble"] * .4), c, wd, 1, L, sd) for z in (-1, 1)]
    return paste(img, lay)
class Freeze(Move):
    paints = True; wants_person = True
    def ready(s): s.f1 = max(s.f1, s.f0 + 21); s.still = s.f0; s.pic = None; s.m = s.it.get("mark", "circle"); s.seg = None; s.bx = s.box(s.f0); s.note_ = None; s.tell(None); s.say_box()
    def say_box(s):
        s.txt = None
        if s.it.get("say"):
            s.txt = letters(s.it["say"], s.L, 84, "accent", s.L["type"]["loud"], "edge", thick=9); k = min(1., (SAFE[2] - SAFE[0]) / s.txt.shape[1]); s.txt = cv2.resize(s.txt, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else s.txt; h, w = s.txt.shape[:2]; q = free_box([grown(s.bx, .14)], w, h, like="top") or free_box([s.bx], w, h, like="bottom"); s.q = q
            if not q: raise Wrong(f"move {s.k + 1} (freeze): no room for \"{s.it['say']}\" beside what is marked")
            s.show.note("thing", "words of a freeze", s.f0, s.f1, q)
    def pick(s, f): return s.still
    def face(s, f): return s.show.seen_at(s.show.faces[s.still], s.still)
    def paint(s, img, f):
        i = f - s.f0; u = i / 8.
        if s.pic is None:                                                      # the picture that stands, made once
            s.pic = img.copy(); g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            if s.m == "cut out" and (s.seg is None or not s.show.faces[s.still]): s.m = "circle"; s.bx = s.box(s.still)      # nobody there: the outline finder then cuts out nonsense
            y0 = s.show.d.get("window")
            if s.m == "cut out" and y0: s.seg = s.seg.copy(); s.seg[y0 + 20:] = 0; under = img[y0 - 18:].copy()
            if s.m == "cut out": m = s.seg; hard = (cv2.GaussianBlur(m, (0, 0), 3) > .5).astype(np.uint8); rim = cv2.dilate(hard, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); rim = cv2.GaussianBlur(rim.astype(np.float32), (0, 0), 1.4)[..., None]; fine = cv2.GaussianBlur(hard.astype(np.float32), (0, 0), 1.2)[..., None]; back = np.full_like(img, 0) + np.array(colour(s.L, "second" if s.L["name"] == "playful" else "paper")[::-1], np.uint8); back = (back * .78 + g * .22).astype(np.uint8); s.pic = (np.clip((back * (1 - rim) + 255 * rim) * (1 - fine) + img * fine, 0, 255)).astype(np.uint8)
            else: s.pic = cv2.addWeighted(img, .55, g, .35, 0)
            if s.m == "cut out" and y0: s.pic[y0 - 18:] = under                # the ground of a window is no part of the picture that is cut out
        z = 1 + .03 * ease(i / max(1, s.f1 - s.f0), "line") if s.L["motion"]["steps"] > 15 else 1.; a = s.pic.copy() if z == 1 else cv2.warpAffine(s.pic, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H))
        if i < 2 and s.L["name"] != "calm": a = cv2.addWeighted(a, .45, np.full_like(a, 255), .55, 0)
        if s.m != "cut out": mark(a, s.L, s.m, s.bx, ease((i - 3) / 9, "soft"), s.k + 2, f)
        if s.txt is not None and i > 5: k = ease((i - 5) / max(1, s.L["motion"]["in_frames"]), s.L["motion"]["in"]) if s.L["motion"]["in"] != "none" else 1; put(a, s.txt, (s.q[0] + s.q[2]) / 2, (s.q[1] + s.q[3]) / 2, k if s.L["motion"]["in"] in ("bounce", "back") else 1, -s.L["motion"]["turned"] * .6, min(1, max(0, k)))
        return a
class Split(Move):
    paints = True
    def ready(s):
        w = s.it.get("with") or {}; s.top = s.it.get("side", "top") == "top"; s.n = max(1, s.L["motion"]["in_frames"] if s.L["motion"]["in"] != "none" else 1); s.pic = None; f = w.get("file") or s.show.d["source"]; s.F = str(f); hh = H // 2
        if s.F.lower().endswith((".png", ".jpg", ".jpeg", ".webp")): im = cv2.imdecode(np.fromfile(s.F, np.uint8), cv2.IMREAD_COLOR); s.pic = cv2.resize(im, None, fx=(k := max(W / im.shape[1], hh / im.shape[0])), fy=k); y, x = (s.pic.shape[0] - hh) // 2, (s.pic.shape[1] - W) // 2; s.pic = s.pic[y:y + hh, x:x + W]
        else:
            I = probe(s.F); t0 = float(w.get("raw", w.get("start", 0))); room = 1e6
            if "raw" in w:                                                     # it stays inside one shot of the raw film: begins earlier when the shot ends too soon, and its last picture stands if even that is too short
                C = [0.] + s.show.d.get("cuts", []) + [I["long"]]; a, b = next(((a, b) for a, b in zip(C, C[1:]) if a <= t0 < b), (0, I["long"])); need = (s.f1 - s.f0 + 3) / FPS; t0 = max(a + .07, min(t0, b - need - .07)); room = b - .07 - t0
            k = max(W / I["w"], hh / I["h"]); s.wh = (math.ceil(I["w"] * k / 2) * 2, math.ceil(I["h"] * k / 2) * 2); s.g = frames(s.F, *s.wh, start=t0, n=min(s.f1 - s.f0 + 2, int(room * FPS)), hdr=I["hdr"])
        s.tell([0, 0, W, hh] if s.top else [0, hh, W, H], open=False)
    def shift(s): b = [b for b in s.show.faces[s.f0:s.f1:3] if b]; c = float(np.median([(q[1] + q[3]) / 2 for q in b])) if b else H * .45; return clampi(c - H * .27, 0, H // 2)
    def face(s, f): b = s.show.seen_at(s.show.faces[clampi(f, 0, s.show.n - 1)], f); d = (H // 2 if s.top else 0) - s.shift(); return [b[0], b[1] + d, b[2], b[3] + d] if b else None
    def paint(s, img, f):
        hh = H // 2; new = s.pic
        if new is None: a = next(s.g, None); s.last = a if a is not None else getattr(s, "last", None); y, x = (s.wh[1] - hh) // 2, (s.wh[0] - W) // 2; new = s.last[y:y + hh, x:x + W]
        y = s.shift(); mine = img[y:y + hh]; k = ease((f - s.f0 + 1) / s.n, s.L["motion"]["in"] if s.L["motion"]["in"] != "none" else "line"); q = int(clamp(k, 0, 1.0) * hh); o = img.copy()
        if s.top: o[hh:] = mine; o[:hh] = img[:hh] if q < hh else new; o[:q] = new[hh - q:]
        else: o[:hh] = mine; o[hh:] = img[hh:] if q < hh else new; o[H - q:] = new[:q]
        lay = blank(W, 60); stroke(lay, hand([(-10, 30), (W + 10, 30)], s.L, s.k + 4, tick(s.L, f)), colour(s.L, "accent" if s.L["line"]["wobble"] > 1 else "text"), s.L["line"]["wide"] + 2, 1, s.L, 3); paste(o, lay, 0, (q if s.top else H - q) - 30); return o
MOVES = {"punch": Punch, "push": Push, "pull": Push, "jolt": Jolt, "by hand": ByHand, "steady": Steady, "freeze": Freeze, "split": Split, "dim": Dim}
