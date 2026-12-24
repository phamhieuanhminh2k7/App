# ONE PERSON EXPLAINS: the kit's film maker with a STAGE (where the person stands and where the subject is shown) and three more things (subject, page, folder).
#   python explain.py words base.mp4 folder              the words of the cut film as times.json for the drawing kit (one line = one sentence)
#   python explain.py check | look | film  base.mp4 edit.json [out] [word or second ...]        the same calls as the kit's make.py
#   python explain.py cutout base.mp4 out.jpg [second ...]                                       how clean is the person's outline? (picture, outline on green, numbers)
# edit.json, beside the kit's own keys:
#   "stage": {"show": "whole", "top": 180}                                    the person's picture alone on the look's ground ("edge" colour); "top" = where it begins
#            {"show": "cut out", "film": "subject.mp4", "person": [ROW, ...]}  the person cut out in front of the subject
#            {"show": "split", "film": "subject.mp4", "top": 0}                the person above, the subject (the lower part of its film) below
#   ROW = {"on": "word" | "at": second, "x": middle 0-1, "foot": bottom edge 0-1, "size": 0.3 to 1.2, "room": true}   what is left out stays as before; room = the real picture behind him comes back
#   thing "subject": {"thing": "subject", "film": "subject.mp4", "from": .., "to": ..}                                 the drawn film as the whole picture, at the same second
#   thing "page":    {"thing": "page", "from": .., "to": .., "title": "..", "source": "..", "line": "the words quoted", "mark": "words of the line", "on": "word", "how": "over" | "insert"}
#   thing "folder":  the keys of page and "papers": 3 to 9, "say": "on the folder", "open on", "comes on", "lies": "folder" (fans out) | "pile" (thrown on each other) | "row" (runs past) | "stack" (laid aside one by one); left out = the look's own
# Only the quoted line stands on a page in letters; every other line is a grey stroke: we do not have the real page and do not pretend to.
import os, sys; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(os.path.join(HERE_, "..", "..", "kit")))
from core import *
import make as MK, things as TH
from thing import Thing

# ---------- the drawn film, read in step ----------
class Roll:
    """a film of 1080 x 1920 at 30 pictures a second, asked for by frame number; going on is cheap, jumping is allowed"""
    def __init__(s, f):
        if not os.path.isfile(f): raise Wrong(f"there is no drawn film {f}")
        I = probe(f); s.f, s.n = f, round(I["long"] * FPS); s.it, s.k, s.a = None, -9, None
        if (I["w"], I["h"]) != (W, H): raise Wrong(f"{f} is {I['w']} x {I['h']}; the subject's film is {W} x {H}")
    def at(s, f):
        f = clampi(f, 0, s.n - 1)
        if f == s.k: return s.a
        if s.it is None or not s.k < f <= s.k + 45: s.it = frames(s.f, W, H, start=max(0, f / FPS - .004)); s.k = f - 1
        while s.k < f:
            b = next(s.it, None); s.k += 1
            if b is None: break
            s.a = b
        return s.a
# ---------- the outline of the person ----------
def guided(I, p, r, eps):
    """a soft mask p drawn to the edges of the picture I (guided filter, He 2010)"""
    m = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1)); a, b = m(I), m(p); v = m(I * I) - a * a; k = (m(I * p) - a * b) / (v + eps); return m(k) * I + m(b - k * a)
class Outline:
    """of(picture, f) -> 0..1, the person. Small and quick (selfie model of 256 x 256), drawn to the picture's own edges, a little tighter than found, calmed from picture to picture"""
    def __init__(s): s.seg = None; s.kept = (-9, None); s.jump = []
    def of(s, bgr, f):
        if s.kept[0] == f and s.kept[1].shape == bgr.shape[:2]: return s.kept[1]
        import see; s.seg = s.seg or see.finder("person"); h, w = bgr.shape[:2]; m = np.asarray(s.seg.segment(see.picture(bgr)).confidence_masks[0].numpy_view(), np.float32).squeeze(); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
        I = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; m = guided(I, m, max(6, w // 90), 1e-3); m = np.clip((m - .45) / .35, 0, 1); n, L, st, _ = cv2.connectedComponentsWithStats((m > .5).astype(np.uint8))
        if n > 2: big = 1 + int(np.argmax(st[1:, 4])); keep = cv2.dilate((L == big).astype(np.uint8), np.ones((9, 9), np.uint8)); m = m * keep      # islands go
        if s.kept[0] == f - 1 and s.kept[1].shape == m.shape: j = float(np.abs(m - s.kept[1]).mean()); s.jump.append(j); q = .35 * clamp(1 - j / .008); m = (1 - q) * m + q * s.kept[1]      # calm while he sits still; no ghost behind him when he moves
        s.kept = (f, m); return m
# ---------- the stage ----------
class Stage:
    def __init__(s, show, d, T):
        s.d, s.show = d, show; s.kind = d.get("show", "whole"); s.wy = show.d.get("window") or H; s.n = show.n
        if s.kind not in ("whole", "cut out", "split"): raise Wrong(f"stage: there is no \"{s.kind}\"; there are: whole, cut out, split")
        s.roll = Roll(d["film"]) if d.get("film") else None; s.out = Outline(); s.ground = np.array(colour(show.look, d.get("ground", "edge"))[::-1], np.uint8)
        if s.kind != "whole" and not s.roll: raise Wrong(f"stage {s.kind}: name the drawn \"film\"")
        s.top = int(d.get("top", 0 if s.wy == H or s.kind == "split" else 180)); s.keys = []; last = {"x": .5, "foot": 1., "size": 1., "room": False}
        for n, q in enumerate(d.get("person") or [{"at": 0}], 1):
            if q.get("at") is not None: f = round(q["at"] * FPS)
            else:
                i = find(T, q.get("on", ""), q.get("near"))
                if i is None: raise Wrong(f"stage person {n}: \"{q.get('on')}\" is not said")
                f = show.at(i) - 4
            last = {**last, "room": False, **{k: q[k] for k in ("x", "foot", "size", "room") if k in q}}; s.keys.append({"f": f if n > 1 else 0, **last})
        if any(b["f"] <= a["f"] for a, b in zip(s.keys, s.keys[1:])): raise Wrong("stage: the person's rows are not in the order of the film")
        F = show.faces; show.faces = [s.face(F[clampi(f, 0, len(F) - 1)], f) for f in range(show.n)]; show.d["window"] = None
        if s.kind == "cut out":
            for k, a in enumerate(s.keys): show.note("stage", "room" if a["room"] else "cut out", a["f"], s.keys[k + 1]["f"] if k + 1 < len(s.keys) else show.n, None); k and show.note("move", "room" if a["room"] else "steps aside", a["f"], min(show.n, a["f"] + 10), None)
        else: show.note("stage", s.kind, 0, show.n, None)
    def now(s, f):
        """(size, middle x, bottom y, room) at frame f; he walks over in 10 pictures, in twos if the look draws so"""
        k = max(i for i, q in enumerate(s.keys) if q["f"] <= f); b = s.keys[k]; a = s.keys[k - 1] if k else b; a = b if a["room"] or b["room"] else a; u = ease((tick(s.show.look, f) - b["f"] + 1) / 10, s.show.look["motion"]["in"] if s.show.look["motion"]["in"] != "none" else "none"); g = lambda n: a[n] + (b[n] - a[n]) * u; return g("size"), g("x") * W, g("foot") * H, b["room"]
    def move(s, f):
        """how the person's picture (window: W x wy) is laid: scale, x0, y0"""
        if s.kind != "cut out": return 1., 0., float(s.top)
        z, x, y, room = s.now(f)
        if room: k = H / s.wy; return k, W / 2 - W * k / 2, 0.
        return z, x - W * z / 2, y - s.wy * z
    def face(s, b, f):
        if not b: return None
        z, x, y = s.move(f); return [b[0] * z + x, b[1] * z + y, b[2] * z + x, min(b[3], s.wy) * z + y]
    def sides(s, x, w):
        """where his own picture ends inside the phone's picture (not at its edge) his shoulder fades out instead of being cut straight"""
        r = np.ones(W, np.float32); u = np.arange(W, dtype=np.float32) / (W * .13); u = np.clip(u, 0, 1); u = u * u * (3 - 2 * u)
        if x > 6: r *= u
        if x + w < W - 6: r *= u[::-1]
        return r[None]
    def draw(s, base, f):
        P = base[:s.wy]
        if s.kind == "whole":
            if s.wy == H: return base
            a = np.empty((H, W, 3), np.uint8); a[:] = s.ground; h = min(s.wy, H - s.top); a[s.top:s.top + h] = P[:h]; return a
        if s.kind == "split": a = s.roll.at(f).copy(); a[s.top:s.top + s.wy] = P; return a
        z, x, y = s.move(f)
        if s.now(f)[3]: M = np.float32([[z, 0, x], [0, z, y]]); return cv2.warpAffine(P, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        a = s.roll.at(f); m = s.out.of(P, f) * s.sides(x, W * z); M = np.float32([[z, 0, x], [0, z, y]]); q = cv2.INTER_AREA if z < .7 else cv2.INTER_LINEAR; p = cv2.warpAffine(P, M, (W, H), flags=q); m = cv2.warpAffine(m, M, (W, H), flags=q)[..., None]
        return (a * (1 - m) + p * m + .5).astype(np.uint8)
# ---------- things ----------
class Subject(Thing):
    """the drawn film as the whole picture, second for second"""
    mode = "insert"
    def ready(s): s.roll = Roll(s.it["film"]) if s.it.get("film") else None; s.mode = "insert"
    def picture(s, f): return s.roll.at(f).copy()
INK = lambda L: colour(L, "ink")
OWN = {"tape": ("courbd.ttf", "courbd.ttf", "line by hand", "pile"), "sticker": ("round", "black", "ring", "folder"), "card": ("clean", "clean", "marker", "row"), "none": ("serif", "serif bold", "thin line", "stack")}      # by the look's surface: letters, loud letters, how words are marked, how many papers lie. The look's "type": {"page", "page loud"} and the row's "marked", "lies" go first
own = lambda s, k: {0: s.L["type"].get("page"), 1: s.L["type"].get("page loud"), 2: s.it.get("marked"), 3: s.it.get("lies")}[k] or OWN[s.L["surface"]["kind"]][k]
class Page(Thing):
    """a source comes on: title and who as one says them, the quoted line in letters, a marker over the words that count, all the rest as grey strokes"""
    wide = .8
    def lines(s, t, f, most):
        out, now = [], ""
        for w in t.split():
            if f.getlength((now + " " + w).strip()) > most and now: out.append(now); now = w
            else: now = (now + " " + w).strip()
        return out + [now] if now else out
    def sheet(s, k=1.):
        """-> the paper as RGBA and the boxes of the marked words on it"""
        it, L = s.it, s.L; w = int(W * float(it.get("wide", s.wide)) * k); pad = int(w * .085); r = random.Random(s.seed); q = str(it["line"]); fz = int(w * .073); f = font(own(s, 0), fz); ft = font(own(s, 1), int(w * .062)); fs = font(own(s, 0), int(w * .05)); ink = INK(L); grey = tuple(int(c * .28 + p * .72) for c, p in zip(ink, colour(L, "paper")))
        head = s.lines(it["title"], ft, w - 2 * pad) if it.get("title") else []; body = s.lines(q, f, w - 2 * pad); lh = int(fz * 1.45); bar = int(w * .021); step = int(w * .05); up, low = int(it.get("strokes", 3)), int(it.get("strokes", 3)); h = pad + len(head) * int(w * .078) + (int(w * .075) if it.get("source") else 0) + int(w * .03) + up * step + int(w * .02) + len(body) * lh + int(w * .02) + low * step + pad
        im = Image.new("RGBA", (w, h), (*colour(L, "paper"), 255)); d = ImageDraw.Draw(im); y = pad
        for t in head: d.text((pad, y), t, font=ft, fill=(*ink, 255)); y += int(w * .078)
        if it.get("source"): d.text((pad, y), it["source"], font=fs, fill=(*tuple(int(c * .6 + 60) for c in ink), 255)); y += int(w * .075)
        y += int(w * .03)
        def strokes(n):
            nonlocal y
            for j in range(n): d.rounded_rectangle((pad, y, pad + (w - 2 * pad) * (r.uniform(.9, 1) if j < n - 1 else r.uniform(.45, .8)), y + bar), bar // 2, fill=(*grey, 255)); y += step
        strokes(up); y += int(w * .02); want = [plain(x) for x in str(it.get("mark") or "").split() if plain(x)]; flat = [(plain(x), i) for i, t in enumerate(body) for x in t.split()]; at = next((i for i in range(len(flat) - len(want) + 1) if [x for x, _ in flat[i:i + len(want)]] == want), None) if want else None
        if want and at is None: raise Wrong(f"thing {s.k + 1} ({it['thing']}): the words to mark \"{it['mark']}\" do not stand in the line")
        B, n = [], 0
        for i, t in enumerate(body):
            x = pad
            for word in t.split():
                e = x + f.getlength(word)
                if at is not None and at <= n < at + len(want): B.append([x, y, e, y + int(fz * 1.25), i])
                x = e + f.getlength(" "); n += 1
            d.text((pad, y), t, font=f, fill=(*ink, 255)); y += lh
        y += int(w * .02); strokes(low); rows = {}
        for b in B: rows[b[4]] = [min(b[0], rows.get(b[4], b)[0]), b[1], max(b[2], rows.get(b[4], b)[2]), b[3]]
        a = np.array(im); d_ = s.L["surface"]; return s.cutout(a), list(rows.values())
    def cutout(s, a):
        """the paper's edge in the look: torn | a white rim | straight"""
        K = s.L["surface"]["kind"]; h, w = a.shape[:2]
        if K == "tape":
            r = np.random.default_rng(s.seed); e = lambda n: np.convolve(r.normal(0, 7, n + 8), np.ones(9) / 9, "valid") + 6; x, y = np.arange(w), np.arange(h); m = (y[:, None] > e(w)[None, :]) & (y[:, None] < h - e(w)[None, :]) & (x[None, :] > e(h)[:, None]) & (x[None, :] < w - e(h)[:, None]); a[..., 3] = cv2.GaussianBlur(m.astype(np.uint8) * 255, (3, 3), 0)
        if K == "sticker": a = cv2.copyMakeBorder(a, 14, 14, 14, 14, cv2.BORDER_CONSTANT, value=(255, 255, 255, 255))
        return a
    def marked(s, a, B, u):
        """the marker runs over the words, u = 0..1"""
        if u <= 0 or not B: return a
        a = a.copy(); how = own(s, 2); col = colour(s.L, s.it.get("colour", "accent" if how == "marker" else "bad")); c = np.array(col, np.float32); o = 14 if s.L["surface"]["kind"] == "sticker" else 0; tot = sum(b[2] - b[0] for b in B); left = tot * u
        if how == "ring":
            b = union(B); x, y, rx, ry = (b[0] + b[2]) / 2 + o, (b[1] + b[3]) / 2 + o + 2, (b[2] - b[0]) / 2 + 26, (b[3] - b[1]) / 2 + 14; stroke(a, [(x + math.cos(-2 + q * .172) * rx * (1 + q * .0016), y + math.sin(-2 + q * .172) * ry * (1 - q * .002)) for q in range(41)], col, 9, u, s.L, s.seed); return a
        for b in B:
            x1 = b[0] + min(b[2] - b[0], left); left -= b[2] - b[0]
            if x1 > b[0] + 2 and how == "marker": R = a[int(b[1]) + o:int(b[3]) + o, int(b[0]) - 6 + o:int(x1) + 6 + o, :3]; R[:] = (R.astype(np.float32) * (c / 255 * .92 + .08)).astype(np.uint8)
            elif x1 > b[0] + 2: [stroke(a, hand([(b[0] + o - 4, b[3] + o + 2 + 9 * j), (x1 + o + 4 - 22 * j, b[3] + o + 2 + 9 * j)], s.L, s.seed + j), col, 8 if how == "line by hand" else 4, 1, s.L, s.seed + j) for j in range(2 if how == "line by hand" else 1)]
            if left <= 0: break
        return a
    def ready(s):
        s.fm = s.on(s.it["on"], s.f0 + 20) if s.it.get("on") else s.f0 + 20; s.tilt = {"tape": -2.2, "sticker": 2.5}.get(s.L["surface"]["kind"], 0); s.settle()
    def settle(s):
        P, _ = s.sheet()
        if s.mode == "insert": s.z, s.c = min(1, 1180 / P.shape[0]) * (1.12 if s.it.get("wide", s.wide) <= .8 else 1), (W / 2, 800); return
        k = s.place(P.shape[1] + 30, P.shape[0] + 30, "bottom", inside=(20, 60, W - 20, 1560), shrink=(1, .9, .8, .7)); s.z = k; s.c = ((s.box[0] + s.box[2]) / 2, (s.box[1] + s.box[3]) / 2)
    def shadow(s, img, a, x, y, z, turn, u):
        if s.L["surface"]["shadow"] <= 0: return
        q = np.zeros((a.shape[0] + 60, a.shape[1] + 60, 4), np.uint8); q[30:-30, 30:-30, 3] = a[..., 3]; q[..., 3] = cv2.GaussianBlur(q[..., 3], (0, 0), 12); put(img, q, x + 6, y + 14, z, turn, u * s.L["surface"]["shadow"] * 1.6)
    def lay(s, img, f):
        if not hasattr(s, "pap"): s.pap, s.B = s.sheet()
        u = s.come(f) if s.mode != "insert" else 1.; g = s.go(f) if s.mode != "insert" else 1.; a = s.marked(s.pap, s.B, clamp((tick(s.L, f) - s.fm + 1) / 14)); y = s.c[1] + (1 - min(1, u)) * 160; al = clamp(u * 1.4) * g; s.shadow(img, a, s.c[0], y, s.z, s.tilt, al); put(img, a, s.c[0], y, s.z * (1 if u <= 1 else 1 + (u - 1) * .3), s.tilt, al)
    def draw(s, img, f, mask=None): s.lay(img, f)
    def picture(s, f): a = np.empty((H, W, 3), np.uint8); a[:] = np.array(colour(s.L, "edge")[::-1], np.uint8); s.lay(a, f); return a
class Folder(Page):
    """a folder (or a pile) lies there, opens, its papers fan out, and the one that matters comes forward"""
    mode = "insert"
    def ready(s):
        s.n = clampi(s.it.get("papers", 6), 3, 9); s.fo = s.on(s.it["open on"], s.f0 + 12) if s.it.get("open on") else s.f0 + 12; s.fc = max(s.fo + 26, s.on(s.it["comes on"], s.fo + 30) if s.it.get("comes on") else s.fo + 30); super().ready(); s.fm = max(s.fm, s.fc + 16)
        if s.fm + 20 > s.f1: raise Wrong(f"thing {s.k + 1} (folder): it opens, a paper comes, the line is marked: that takes until {(s.fm + 20) / FPS:.1f} s, but the words end at {s.f1 / FPS:.1f} s; take more words")
    def card(s):
        w, h = 560, 700; L = s.L; c = colour(L, "folder" if L["colours"].get("folder") else "second"); im = Image.new("RGBA", (w, h + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((30, 0, 260, 90), 18, fill=(*c, 255)); d.rounded_rectangle((0, 44, w - 1, h + 49), 16, fill=(*c, 255)); return im
    def lay(s, img, f):
        if not hasattr(s, "pap"):
            s.pap, s.B = s.sheet(); s.back = np.array(s.card()); fr = s.card(); d = ImageDraw.Draw(fr); f_ = font(own(s, 1), 58); t = s.it.get("say", ""); z = min(1, 470 / max(1, f_.getlength(t))); f_ = font(own(s, 1), int(58 * z))
            if t: tw = f_.getlength(t); d.rectangle((280 - tw / 2 - 26, 300, 280 + tw / 2 + 26, 400), fill=(*colour(s.L, "paper"), 255)); d.text((280, 350), t, font=f_, fill=(*INK(s.L), 255), anchor="mm")
            s.front = np.array(fr); r = random.Random(s.seed); s.others = []
            for i in range(s.n - 1):
                p = Image.new("RGBA", (500, 640), (*colour(s.L, "paper"), 255)); d = ImageDraw.Draw(p); g = tuple(int(c * .28 + q * .72) for c, q in zip(INK(s.L), colour(s.L, "paper"))); d.rectangle((0, 0, 499, 639), outline=(*g, 255), width=3); d.rounded_rectangle((45, 50, 45 + r.randint(200, 380), 78), 10, fill=(*tuple(int(v * .6) for v in g), 255)); [d.rounded_rectangle((45, 120 + 38 * j, 45 + r.randint(300, 405), 134 + 38 * j), 7, fill=(*g, 255)) for j in range(12)]; s.others.append(np.array(p))
        T = tick(s.L, f); u, v, cx, cy = s.come(f) if s.mode != "insert" else 1., ease((T - s.fo) / 26, "soft"), W / 2, 830; k = ease((T - s.fc) / 20, "soft"); m = len(s.others); how = own(s, 3)
        if how == "folder":                                                    # a folder: its papers fan out of it
            down = 260 * k; put(img, s.back, cx, cy + down, 1.1, 0, min(1, u))
            for i, p in enumerate(s.others): q = (i - (m - 1) / 2) / max(1, (m - 1) / 2); put(img, p, cx + q * 330 * v, cy + down - 250 * v * (1 - .35 * q * q) + 8, 1.02, q * 24 * v, min(1, u))
            put(img, s.front, cx, cy + down + 60 * v, 1.1, 0, min(1, u))
        elif how == "pile":                                                    # loose papers thrown on each other, one after the other; they lie as they fall
            r = random.Random(s.seed + 9)
            for i in range(m * 2):
                q = ease((T - s.f0 - i * 3 + 3) / 5, "in"); x, y, w = r.uniform(-250, 250), r.uniform(-330, 330), r.uniform(-38, 38)
                if q > 0: put(img, s.others[i % m], cx + x, cy + y - (1 - q) * 700, 1.05, w, 1); cv2.convertScaleAbs(img, img, .94, 0) if q >= 1 and i < m * 2 - 1 and i % 3 == 0 else None
        elif how == "row":                                                     # an exact row that runs past and stops
            for i in range(m * 2 + 1): put(img, s.others[i % m], cx + (i - m) * 560 * .72 - (1 - v) * 900, cy, .7, 0, min(1, u) * (1 - .7 * k))
        else:                                                                  # a neat stack: the upper papers are laid aside, one by one
            for i in range(m): q = ease((T - s.fo - (m - 1 - i) * 5) / 14, "soft"); put(img, s.others[i], cx - 5 * i - 760 * q, cy - 7 * i, 1.1, -5 * q, 1)
        if k > 0: a = s.marked(s.pap, s.B, clamp((T - s.fm + 1) / 14)); z = s.z * (.55 + .45 * k); y0 = {"folder": -160, "stack": 0}.get(how, 0); y = cy + y0 + (s.c[1] - cy - y0) * k; s.shadow(img, a, cx, y, z, s.tilt * k, k); put(img, a, cx, y, z, s.tilt * k, clamp(k * 25))
    def settle(s): P, _ = s.sheet(); s.mode = "insert"; s.z, s.c = min(1.05, 1080 / P.shape[0]), (W / 2, 720)
TH.THINGS.update({"subject": Subject, "page": Page, "folder": Folder})

class Explains(MK.Maker):
    def __init__(s, base, edit, tell=print):
        edit = json.loads(json.dumps(edit)); s.stage = None; st = edit.get("stage") or {"show": "whole"}; init = MK.Show.__init__; me = s
        for t in edit.get("things") or []:
            if t.get("thing") == "subject" and not t.get("film"): t["film"] = st.get("film")
        def with_stage(show, b, L, moves=()):
            init(show, b, L, moves); me.stage = Stage(show, st, show.words); by_words = show.times; ix = lambda f: min(range(len(show.words)), key=lambda i: abs(show.at(i) - f))
            show.times = lambda it, what="item": by_words(it, what) if not isinstance(it.get("at"), list) or it.get("from") else (lambda a, b: (a, b, ix(a), ix(b)))(clampi(it["at"][0] * FPS, 0, show.n - 1), clampi(it["at"][1] * FPS, 1, show.n))      # a row may also name seconds: "at": [from, to]
        MK.Show.__init__ = with_stage
        try: super().__init__(base, edit, tell)
        finally: MK.Show.__init__ = init
    def picture(s, base, f): return super().picture(s.stage.draw(base, f), f)
    def film(s, out, t0=None, t1=None): super().film(out, t0, t1); s.tell(louder(out))
    def tail(s, k, side, i): a = super().tail(k, side, i); return None if a is None else s.stage.draw(a, s.show.joins[k]["f"] + (i if side == 0 else i - 12)) if s.stage.kind != "cut out" and k < len(s.show.joins) else None
    def bare(s, f):
        for b in frames(s.base, W, H, start=max(0, f / FPS - .004), n=1): return s.laid(s.stage.draw(b, f), f)
def louder(f, want=-16.):
    """the person's own sound, only its level: a webcam's voice lies 15 to 20 dB under what phones play. The noise behind it rises with it"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace", **QUIET).stderr; m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    if not m or abs(want - float(m[-1])) < 1.5: return "level: as it was"
    g = min(24., want - float(m[-1])); p = f + ".part.mp4"; r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", f, "-c:v", "copy", "-af", f"volume={g:.1f}dB,alimiter=limit=0.89:level=false", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", p], capture_output=True, text=True, **QUIET)
    if r.returncode: raise Wrong("the level could not be set: " + r.stderr[-200:])
    os.replace(p, f); return f"level: {m[-1]} LUFS, raised by {g:.1f} dB"
def words(base, folder):
    d = load(base[:-4] + ".json"); L, now = [], []
    for w in d["words"]:
        now.append(w)
        if re.search(r"[.!?][\"')]*$", w["w"]) and len(now) > 2: L.append(now); now = []
    if now: L.append(now)
    os.makedirs(folder, exist_ok=True); save(os.path.join(folder, "times.json"), {"fps": FPS, "length": d["n"] / FPS, "lines": [{"text": " ".join(w["w"] for w in l), "s": l[0]["s"], "e": l[-1]["e"]} for l in L], "words": [{"w": w["w"], "s": w["s"], "e": w["e"], "line": i} for i, l in enumerate(L, 1) for w in l]})
    return "\n".join(f"{i:2} {l[0]['s']:6.2f} to {l[-1]['e']:6.2f}  {' '.join(w['w'] for w in l)}" for i, l in enumerate(L, 1)) + f"\n{d['n'] / FPS:.2f} s -> {folder}/times.json"
def cutout(base, png, seconds):
    d = load(base[:-4] + ".json"); wy = d.get("window") or H; P, N = [], []; secs = seconds or [d["long"] * (k + .5) / 6 for k in range(6)]
    for t in secs:
        o = Outline(); f = round(t * FPS); g = np.empty((wy, W, 3), np.uint8); g[:] = (70, 200, 60)
        for i, b in enumerate(frames(base, W, H, start=max(0, t - .1), n=6)): p = b[:wy]; m = o.of(p, i)
        q = m[..., None]; P += [p, (g * (1 - q) + p * q).astype(np.uint8)]; half = float(((m > .1) & (m < .9)).mean() / max(1e-6, (m > .5).mean())); N += [f"{t:.1f} s", f"half seen {half:.1%} jump {np.mean(o.jump):.4f}"]
    return sheet(P, N, png, 4, 480)
def main(a):
    if a[:1] == ["words"] and len(a) == 3: print(words(a[1], a[2])); return
    if a[:1] == ["cutout"] and len(a) >= 3: print(cutout(a[1], a[2], list(map(float, a[3:])))); return
    if len(a) < 3 or a[0] not in ("check", "look", "film"): print(open(__file__, encoding="utf-8").read().split("\nimport")[0]); return
    keep = MK.Maker; MK.Maker = Explains
    try: MK.main(a)
    finally: MK.Maker = keep
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
