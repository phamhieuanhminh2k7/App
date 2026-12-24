# FINDING A FAULT, the film: the kit's make.py (research/raw to short/kit) with four things it did not have. Called like it:
#   python film.py check base.mp4 edit.json | look base.mp4 edit.json out.jpg [word or second ...] | film base.mp4 edit.json out.mp4 [from to]
# New rows of "things":
#   lens   a small piece of the picture, enlarged beside the whole; both are seen and both move
#          {"thing": "lens", "from": "words", "to": "words", "at": [x0, y0, x1, y1] (0-1 of the CUT film's whole upright picture), "seen": second of the cut film at which you measured it,
#           "say": "at most 22 letters", "say on": the word it comes on (never tell the answer before they do), "still": true (the enlarged piece stands: for a moment that is sharp only once), "follow": false (the piece does not move)}
#   tries  the attempts, numbered; each gets its answer: "cross" (it did not work: struck through) | "tick" (it did) | "open" (nobody knows yet)
#          {"thing": "tries", "points": [{"t": "same again", "on": "turn it back on", "mark": "tick", "mark on": "proved me wrong"}, ...], "where": "top left" | [x, y] of its upper left corner}
#   python film.py looks look.json whole.json      a person's look ({"base": .., "change": ..}) written out whole and looked over; "look" in edit.json names the whole one
#   python film.py grid base.mp4 out [step]        the cut film as sheets "out 1.jpg" ... : a still every 2 seconds with a grid of tenths, to read places off for "at"
#   python film.py phone short.mp4 copy.mp4         a copy under 25 MB. (The film itself is made as loud as phone apps play: one gain for the whole of their own sound.)
# Every row may use seconds of the cut film where nobody speaks: "secs": [a, b] instead of from/to, and a number instead of a word in "on", "mark on".
# New looks (a look file): captions.ground "typed" (a typed paper strip, letter by letter) | "glow" (bare white letters with a coloured glow, colour "glow"); surface.strip "embossed" (labels, lists: white capitals pressed into tape);
#   surface.window "mat" (the ground under a wide film is the workbench's mat, colour "mat").
import os, sys; HERE_ = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE_, "..", "..", "kit"); sys.path.insert(0, KIT)
import make as MK
from core import *
import core, thing, things as TH, things_ground as TG, things_more as TM, captions as CP, moves as MV
from things_ground import Laid, Part, pre, onto, bgr, text, soft, fat, lum, spun, cap, fibres, round_mask, line_pic, wide
from things_track import Spot
SKIN = {}                                                                      # the look of the film being made

# ---------- seconds where nobody speaks ----------
_times = Show.times
def times(s, it, what="item"):
    if not it.get("secs"): return _times(s, it, what)
    a, b = it["secs"]; f0, f1 = clampi(a * FPS, 0, s.n - 1), clampi(b * FPS, 1, s.n)
    if f1 <= f0: raise Wrong(f"{what}: \"secs\" {it['secs']} lie outside the film ({s.n / FPS:.1f} s)")
    W_ = s.words; i = next((k for k, w in enumerate(W_) if w["e"] >= a), max(0, len(W_) - 1)); j = max(i, max([k for k, w in enumerate(W_) if w["s"] <= b] or [i])); return f0, f1, i, j
Show.times = times
_on = thing.Thing.on
thing.Thing.on = lambda s, word, default=None: clampi(word * FPS, 0, s.show.n - 1) if isinstance(word, (int, float)) else _on(s, word, default)

# ---------- keri's skin: capitals pressed into tape, card with straight sides ----------
_tape, _scrap = TG.tape, TG.scrap
def tape(w, h, seed, col, alpha=.96):
    if SKIN.get("strip") != "embossed": return _tape(w, h, seed, col, alpha)
    w, h, pad = int(w), int(h), 14; m = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8); r = np.random.default_rng(seed); k = r.uniform(-3, 3, 2); cv2.fillPoly(m, [np.int32([[pad, pad], [pad + w, pad], [pad + w + k[0], pad + h], [pad + k[1], pad + h]])], 255, cv2.LINE_AA)
    a = np.empty((*m.shape, 3), np.float32); a[:] = col; y = np.linspace(-1, 1, m.shape[0])[:, None, None]; a *= 1 + .16 * np.exp(-((y + .55) / .22) ** 2) - .13 * np.clip(y, 0, 1); a += cv2.GaussianBlur(r.normal(0, 14, m.shape).astype(np.float32), (31, 3), 0)[..., None]      # it shines a little along its upper third
    sh = (soft(np.roll(m, 5, 0), 5) * .45).astype(np.uint8); return onto(pre([(sh, (0, 0, 0))]), np.dstack([TG.mul(np.clip(a, 0, 255).astype(np.uint8), cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)), m]), m.shape[1] / 2, m.shape[0] / 2)
def scrap(w, h, seed, col, torn=7, card=False, squares=0, holders=True):
    if SKIN.get("strip") != "embossed": return _scrap(w, h, seed, col, torn, card, squares, holders)
    pad = 34; w, h = int(w), int(h); m = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8); m[pad:pad + h, pad:pad + w] = 255; c = bgr(colour({"colours": SKIN["colours"]}, "card")) if "card" in SKIN["colours"] else col; a = fibres(m.shape[1], m.shape[0], np.random.default_rng(seed), c, 3)
    return onto(pre([((soft(np.roll(m, 9, 0), 9) * .5).astype(np.uint8), (0, 0, 0))]), np.dstack([TG.mul(a, cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)), m]), m.shape[1] / 2, m.shape[0] / 2)
for _m in (TG, TH, TM): _m.tape, _m.scrap = tape, scrap
_words = Laid.words
def words(s, t, size, *a, **k):
    """on a drawing the ground is the white card, on a label the tape: the letters are chosen for what is really under them"""
    if SKIN.get("strip") == "embossed" and s.it["thing"] == "draw" and "card" in s.L["colours"]: q, s.on_col = s.on_col, bgr(colour(s.L, "card")); k["on"] = s.on_col; k.pop("bare", None); p = _words(s, t, size, *a[:2], col="ink", on=s.on_col); s.on_col = q; return p
    return _words(s, t, size, *a, **k)
Laid.words = words

# ---------- the magnifier ----------
class Lens(thing.Thing):
    N = 11                                                                     # frames until it has grown out of its piece
    def ready(s):
        S, it = s.show, s.it; wy = S.d.get("window") or H; a = it.get("at")
        if not a or len(a) != 4: raise Wrong(f"thing {s.k + 1} (lens): \"at\" wants [x0, y0, x1, y1], 0 to 1 of the cut film's upright picture")
        x0, y0, x1, y1 = a[0] * W, a[1] * H, a[2] * W, a[3] * H
        if x1 - x0 < 50 or y1 - y0 < 40 or y0 < 0 or y1 > wy + 4 or x0 < 0 or x1 > W: raise Wrong(f"thing {s.k + 1} (lens): the piece {a} is too small or lies outside the picture (0 to 1 across, 0 to {wy / H:.3f} down)")
        s.w0, s.h0, s.c = x1 - x0, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2); seen = it.get("seen"); at = s.f0 if seen is None else clampi(seen * FPS, 0, S.n - 1) if isinstance(seen, (int, float)) else s.on(seen); s.at = at; s.way = None; s.told = ""
        if it.get("still"): s.pic = None
        elif it.get("follow", True):
            q = Spot(S, s.c[0] / W, s.c[1] / H, min(at, s.f0), max(s.f1, at + 1), at, r=int(clamp(max(s.w0, s.h0) / 4, 45, 120))); a0, b0 = max(s.f0, q.first), min(s.f1, q.last)
            if b0 - a0 < 24: raise Wrong(f"thing {s.k + 1} (lens): {'; '.join(q.why)}; only {max(0, b0 - a0) / FPS:.1f} s are left. Take a second in which it is seen (\"seen\"), \"follow\": false for a thing that lies still, or \"still\": true")
            s.told = "; ".join(q.why) if a0 > s.f0 or b0 < s.f1 else ""; s.f0, s.f1 = a0, b0; s.way = q
        s.j = [j["f"] for j in S.joins if s.f0 + 6 < j["f"] < s.f1 - 6 and (j["kind"] == "take" or j["gone"] > 6)]
        if s.j and not it.get("still") and s.way is None: s.told = f"another place begins at {s.j[0] / FPS:.1f} s"; s.f1 = s.j[0]        # what lies still on the bench does so over small cuts, not into another scene
        k = 1.; r = s.w0 / s.h0
        if wy < H: X0, Y0, X1, Y1 = it.get("room") or (60, wy + (178 if not it.get("say") else 160), 1020, 1610); w = min(X1 - X0, (Y1 - Y0) * r); h = w / r; s.box = [(X0 + X1) / 2 - w / 2, (Y0 + Y1) / 2 - h / 2, (X0 + X1) / 2 + w / 2, (Y0 + Y1) / 2 + h / 2]
        else:
            R = union([s.region(f) for f in range(s.f0, s.f1, 5)]); T = S.taken(s.f0, s.f1, .06) + [grown(R, .1)]; s.box = None
            for w in (760, 660, 560, 470):
                w = min(w, 640 * r); h = w / r
                if b := free_box(T, w, h, SAFE, it.get("where", "bottom")): s.box = b; break
            if not s.box: raise Wrong(f"thing {s.k + 1} (lens): no free place beside the piece: take a smaller piece or other words")
        s.by = (s.box[2] - s.box[0]) / s.w0
        if s.by < 1.7: raise Wrong(f"thing {s.k + 1} (lens): enlarged only {s.by:.1f} times; take a smaller piece, or a push on the whole picture")
        s.tag = None
        if it.get("say"):
            if len(it["say"]) > 22: raise Wrong(f"thing {s.k + 1} (lens): \"{it['say']}\" is longer than 22 letters")
            s.tag = s.name(it["say"]); s.tag0 = s.on(it["say on"]) if it.get("say on") is not None else s.f0
    def name(s, t):
        L = s.L; K = SKIN.get("strip"); z = 58
        if K == "embossed": p = pressed(t, z, L); g = tape(p.shape[1] + 34, z * 1.5, 3 + s.k, bgr(colour(L, "paper"))); return onto(g, p, g.shape[1] / 2, g.shape[0] / 2)
        return glow_pic(t, z, L) if L["captions"]["ground"] == "glow" else (lambda p: onto(tape(p.w + 60, z * 1.4, 3, bgr(colour(L, "paper"))), p.p, (p.w + 88) / 2, z * .7 + 14))(text(t, L["type"]["font"], z, bgr(colour(L, "ink"))))
    def region(s, f):
        """the piece in the BASE picture at frame f"""
        x, y, k = s.c[0], s.c[1], 1.
        if s.way: q = s.way.way[clampi(f - s.way.f0, 0, len(s.way.way) - 1)]; x, y, k = q if q else (x, y, k)
        wy = s.show.d.get("window") or H; w, h = s.w0 * k, s.h0 * k; x = clamp(x, w / 2, W - w / 2); y = clamp(y, h / 2, wy - h / 2); return [x - w / 2, y - h / 2, x + w / 2, y + h / 2]
    def crop(s, base, f):
        R = s.region(f); w, h = int(s.box[2] - s.box[0]), int(s.box[3] - s.box[1]); k = w / (R[2] - R[0]); a = cv2.warpAffine(base, np.float32([[k, 0, -R[0] * k], [0, h / (R[3] - R[1]), -R[1] * h / (R[3] - R[1])]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.GaussianBlur(a, (0, 0), max(1.2, k * .6)); return cv2.addWeighted(a, 1.45, b, -.45, 0)
    def draw(s, img, f, mask=None):
        M = MAKER[0]; L = s.L
        if s.it.get("still"):
            if s.pic is None:
                for b in frames(s.show.base, W, H, start=max(0, s.at / FPS - .004), n=1): s.pic = s.crop(b, s.at)
            a = s.pic
        else: a = s.crop(M.now, f)
        u = ease((f - s.f0 + 1) / s.N, "soft"); u = min(u, ease((s.f1 - f) / 6, "soft")) if s.f1 < s.show.n else u; R = s.show.seen_at(s.region(f), f); B = s.box; q = [R[i] + (B[i] - R[i]) * u for i in range(4)]; acc = colour(L, "lens" if "lens" in L["colours"] else "accent")
        shown = not (s.it.get("still") and abs(f - s.at) > 45 and any(min(f, s.at) < j["f"] <= max(f, s.at) for j in s.show.joins))      # the piece stands from another shot: no frame is drawn where it is not
        glow = L["captions"]["ground"] == "glow"; g = colour(L, "glow") if glow else None
        def line(p, c, w): cv2.polylines(img, [np.round(np.array(p) * 8).astype(np.int32)], False, c[::-1], int(w), cv2.LINE_AA, 3)
        if shown:
            box = [(R[0], R[1]), (R[2], R[1]), (R[2], R[3]), (R[0], R[3]), (R[0], R[1])]; down = B[1] > R[3]; up = B[3] < R[1]; E = [((R[0], R[3]), (q[0], q[1])), ((R[2], R[3]), (q[2], q[1]))] if down else [((R[0], R[1]), (q[0], q[3])), ((R[2], R[1]), (q[2], q[3]))] if up else [((R[2], R[1]), (q[0], q[1])), ((R[2], R[3]), (q[0], q[3]))] if B[0] > R[2] else [((R[0], R[1]), (q[2], q[1])), ((R[0], R[3]), (q[2], q[3]))]
            for c, w in ((g or (12, 14, 14), 9), (acc, 4)): line(box, c, w); [line(e, c, max(2, w - 1)) for e in E] if u > .05 else None
        h, w = int(q[3] - q[1]), int(q[2] - q[0])
        if h > 8 and w > 8:
            p = a if u >= 1 else cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA if w < a.shape[1] else cv2.INTER_LINEAR); rim = 9 if not glow else 5; c = acc; x, y = int(q[0]), int(q[1]); X0, Y0, X1, Y1 = max(0, x - rim), max(0, y - rim), min(W, x + w + rim), min(H, y + h + rim)
            if glow: z = np.zeros((H // 4, W // 4), np.uint8); cv2.rectangle(z, (X0 // 4, Y0 // 4), (X1 // 4, Y1 // 4), 255, 5); z = cv2.resize(soft(z, 4), (W, H))[..., None].astype(np.float32) / 255 * .85; img[:] = (img * (1 - z) + np.float32(g[::-1]) * z).astype(np.uint8)
            img[Y0:Y1, X0:X1] = c[::-1]; x2, y2 = min(W, x + p.shape[1]), min(H, y + p.shape[0]); img[max(0, y):y2, max(0, x):x2] = p[max(0, -y):y2 - y, max(0, -x):x2 - x]
        if s.tag is not None and u >= 1 and f >= s.tag0: th, tw = s.tag.shape[:2]; TG.lay(img, s.tag, clamp(B[0] + tw / 2 - 6, tw / 2, W - tw / 2), B[1] + 4 if (s.show.d.get("window") or H) < H else B[3] - 4, turn=-1.2 if SKIN.get("strip") == "embossed" else 0)
MAKER = [None]
def pressed(t, z, L, ink=None):
    """white capitals pressed into plastic tape: wide apart, a little uneven, whiter in the middle -> PRE picture"""
    f = font("narrow", z); t = t.upper(); gap = z * .16; w = int(sum(f.getlength(c) + gap for c in t)) + 20; im = Image.new("L", (w, int(z * 1.4)), 0); d = ImageDraw.Draw(im); x = 10; r = random.Random(len(t) * 7 + ord(t[0]))
    for c in t: d.text((x, z * 1.05 + r.uniform(-1.2, 1.2)), c, font=f, fill=int(r.uniform(215, 255)), anchor="ls", stroke_width=1); x += f.getlength(c) + gap
    m = np.array(im); return pre([((np.roll(m, 2, 0) * .5).astype(np.uint8), (10, 20, 10)), (m, bgr(ink or colour(L, "text")))])
def glow_pic(t, z, L, col=None, strike=0):
    """bare letters with a glow -> PRE picture"""
    f = font(L["captions"].get("font") or L["type"]["font"], z); w = int(f.getlength(t)); p = 30; im = Image.new("L", (w + 2 * p, int(z * 1.4) + 2 * p), 0); ImageDraw.Draw(im).text((p, p + z * 1.05), t, font=f, fill=255, anchor="ls"); m = np.array(im); e = fat(m, max(3, z // 14)); g = np.clip(soft(e, z / 7).astype(np.float32) * 1.7, 0, 255).astype(np.uint8); q = pre([(g, bgr(colour(L, "glow"))), (e, bgr(colour(L, "edge"))), (m, bgr(col or colour(L, "text")))])
    if strike: c = np.zeros_like(m); y = int(p + z * .72); cv2.line(c, (p - 8, y + 4), (p - 8 + int((w + 16) * strike), y - 4), 255, max(5, z // 9), cv2.LINE_AA); q = onto(q, pre([(fat(c, 3), bgr(colour(L, "edge"))), (c, bgr(colour(L, "bad")))]), q.shape[1] / 2, q.shape[0] / 2)
    return q

# ---------- the attempts ----------
class Tries(thing.Thing):
    """numbered attempts, small and always there; the one at work shows its words, a failed one is struck through, a finished one keeps only number and mark"""
    def __init__(s, show, it, k):
        s.show, s.it, s.k, s.L = show, it, k, show.look; P = it.get("points") or []; T = show.words; s.mode = "over"; s.seed = k; who = f"thing {k + 1} (tries)"; s.P = []; s.a, s.b = 0, len(T) - 1
        if not 2 <= len(P) <= 6: raise Wrong(f"{who}: 2 to 6 attempts, not {len(P)}")
        def frame(v, a, name, n):
            if isinstance(v, (int, float)): return clampi(v * FPS, 0, show.n - 1)
            i = find(T, v or "", None, a)
            if i is None: raise Wrong(f"{who}, attempt {n}: \"{v}\" ({name}) is not said after the attempt before")
            return show.at(i)
        a = 0
        for n, p in enumerate(P, 1):
            if len(p.get("t", "")) > 20: raise Wrong(f"{who}: \"{p['t']}\" is longer than 20 letters")
            if p.get("mark") not in ("tick", "cross", "open"): raise Wrong(f"{who}, attempt {n}: \"mark\" is tick (it worked), cross (it did not) or open")
            f = frame(p.get("on"), a, "on", n); a = next((i for i, w in enumerate(T) if show.at(i) >= f), a); m = frame(p.get("mark on"), a, "mark on", n) if p["mark"] != "open" else None
            if m is not None and m <= f: raise Wrong(f"{who}, attempt {n}: its answer comes before it is begun")
            if s.P and f < (s.P[-1]["m"] or s.P[-1]["f"]): raise Wrong(f"{who}, attempt {n} begins before attempt {n - 1} has its answer")
            s.P.append({**p, "f": f, "m": m, "n": n})
        s.f0 = max(0, s.P[0]["f"] - (0 if not it.get("title") else 6)); s.f1 = show.n if not it.get("until") else frame(it["until"], 0, "until", 0); s.cell = 92; w = max(s.cell * len(P) + 20, 560); h = 200; q = it.get("where", "top left"); q = {"top left": (SAFE[0], SAFE[1]), "top right": (SAFE[2] - w, SAFE[1]), "bottom left": (SAFE[0], SAFE[3] - h)}.get(q, q) if isinstance(q, str) else q
        if isinstance(q, str): raise Wrong(f"{who}: \"where\" is top left, top right, bottom left or [x, y]")
        s.box = [q[0], q[1], q[0] + w, q[1] + h]; s.kept = {}
        if s.box[0] < 40 or s.box[2] > W - 40 or s.box[1] < 200 or s.box[3] > 1640: raise Wrong(f"{who}: it does not fit there ({[round(v) for v in s.box]})")
        show.note("lasting", "tries", s.f0, s.f1, s.box, mode="lasting", words=it.get("title", "")); [show.note("step", "tries", p["f"], min(show.n, p["f"] + 20), None, words=p.get("t", "")) for p in s.P]; [show.note("step", "tries", p["m"], min(show.n, p["m"] + 20), None, words=p["mark"]) for p in s.P if p["m"]]
    def once(s, k, make):
        if k not in s.kept: s.kept[k] = make()
        return s.kept[k]
    def write(s, t, z, strike=0.):
        L = s.L
        if SKIN.get("strip") == "embossed":
            p = pressed(t, z, L); g = tape(p.shape[1] + 24, z * 1.45, len(t), bgr(colour(L, "paper"))); g = onto(g, p, g.shape[1] / 2, g.shape[0] / 2)
            if strike: c = np.zeros(g.shape[:2], np.uint8); cv2.line(c, (10, g.shape[0] // 2 + 5), (10 + int((g.shape[1] - 20) * strike), g.shape[0] // 2 - 6), 255, 9, cv2.LINE_AA); g = onto(g, pre([(c, bgr(colour(L, "bad")))]), g.shape[1] / 2, g.shape[0] / 2)
            return g
        return glow_pic(t, z, L, strike=strike)
    def badge(s, n, mark, u, now):
        """the number, and its answer over it"""
        S = 84; c = np.zeros((S, S, 4), np.uint8); L = s.L; good, bad = bgr(colour(L, "good")), bgr(colour(L, "bad")); e = bgr(colour(L, "edge")); m = np.zeros((S, S), np.uint8); cv2.circle(m, (S // 2, S // 2), 33, 255, -1, cv2.LINE_AA); fill = good if mark == "tick" and u > 0 else bgr(colour(L, "paper")) if now or SKIN.get("strip") == "embossed" else e; ink = (255, 255, 255) if lum(fill) < .4 else (20, 20, 20)
        q = pre([(fat(m, 4), (255, 255, 255) if now else e), (m, fill)]); t = text(str(n), L["type"]["font"], 46, ink); q = onto(q, t.p, S / 2, S / 2, .45 if mark == "tick" and u > 0 else 1)
        if u > 0:
            z = np.zeros((S * 4, S * 4), np.uint8); P = [[(20, 44), (36, 60), (66, 22)]] if mark == "tick" else [[(16, 16), (68, 68)], [(68, 16), (16, 68)]]
            for i, p in enumerate(P): v = clamp(u * len(P) - i); a = np.array(p, float); d = a[-1] - a[0]; pts = a if len(a) > 2 else np.array([a[0], a[0] + d * v]); cv2.polylines(z, [np.int32(pts * 4)], False, 255 if v > 0 else 0, 40 if mark == "cross" else 34, cv2.LINE_AA)
            z = cv2.resize(z, (S, S), interpolation=cv2.INTER_AREA); q = onto(onto(q, pre([(fat(z, 3), e)]), S / 2, S / 2), pre([(z, (255, 255, 255) if mark == "tick" else bad)]), S / 2, S / 2)
        return q
    def draw(s, img, f, mask=None):
        x0, y0 = s.box[:2]; P = s.P; now = next((p for p in reversed(P) if p["f"] <= f), P[0])
        for i, p in enumerate(P):
            if f < p["f"]: break                                               # how many attempts there will be is not told before
            u = 0. if p["m"] is None or f < p["m"] else ease((f - p["m"] + 1) / 8, "line"); u = round(u * 8) / 8; live = p is now and u < 1; q = s.once(("b", i, u, live), lambda: s.badge(p["n"], p["mark"], u, live)); k = 1 + .35 * (1 - ease((f - p["f"] + 1) / 7, "soft")); TG.lay(img, q, x0 + 46 + i * s.cell, y0 + 46, k, k)
        u = 0. if now["m"] is None or f < now["m"] or now["mark"] != "cross" else round(ease((f - now["m"] - 5) / 8, "line") * 8) / 8
        if now.get("t") and f >= now["f"] and (now["m"] is None or f < now["m"] + 75): w = s.once(("w", now["n"], u), lambda: s.write(now["t"], 54, u)); TG.lay(img, w, x0 + w.shape[1] / 2 - (26 if SKIN.get("strip") != "embossed" else 8), y0 + 146, alpha=1. if now["m"] is None else ease((now["m"] + 75 - f) / 8, "soft"))
        return img
TH.THINGS.update({"lens": Lens, "tries": Tries})

# ---------- captions in the two persons' own hands ----------
KitCaptions, KitMaker = CP.Captions, MK.Maker
class Captions(KitCaptions):
    def __init__(s, show, settings=None, things=()):
        g = merged(show.look["captions"], settings or {})["ground"]; s.own = g if g in ("typed", "glow") else None
        if s.own: settings = {**(settings or {}), "ground": {"typed": "tape", "glow": "none"}[g]}
        KitCaptions.__init__(s, show, settings, things)
    def inks(s): return [s.C["ink"]] if s.own == "typed" else KitCaptions.inks(s)
    def draw(s, img, f):
        if not s.own: return KitCaptions.draw(s, img, f)
        for q in s.G:
            if q.f0 <= f < q.f1: getattr(s, "draw_" + s.own)(img, q, f)
        return img
    def draw_typed(s, img, q, f):
        """a slip of paper with straight sides; the letters are struck one after another while the word is said"""
        q.turn = 0; T = s.show.words; n = []
        for w in q.W: a, b = s.show.at(w["i"]), s.show.at(w["i"], True); u = 1. if s.o.get("unspoken") == "full" else clamp((f - a + 2) / clamp(b - a, 3, 9)); n.append(math.ceil(len(w["t"]) * u) if f >= a - 1 else 0)
        def make():
            h, w = int(math.ceil(q.h)), int(math.ceil(q.w)); a = np.zeros((h, w, 4), np.uint8); c = fibres(w, h, np.random.default_rng(q.k), bgr(colour(s.L, "slip" if "slip" in s.L["colours"] else "card")), 3); a[..., :3] = c[..., ::-1]; m = np.zeros((h, w), np.uint8); dx, dy = (q.w - q.w0) / 2, (q.h - q.h0) / 2
            for b in q.lines: cv2.rectangle(m, (int(b[0] + dx - 22), int(b[1] + dy - 12)), (int(b[2] + dx + 22), int(b[3] + dy + 10)), 255, -1)
            a[..., 3] = m; im = Image.fromarray(a); d = ImageDraw.Draw(im); r = random.Random(q.k)
            for w_, k in zip(q.W, n):
                if k: d.text((w_["x"] + dx, w_["y"] + dy + r.uniform(-1.3, 1.3)), w_["t"][:k], font=w_["f"], fill=(*s.C["ink"], 255), anchor="ls", stroke_width=1 if w_["stress"] else 0, stroke_fill=(*s.C["ink"], 255))
            return np.array(im)
        s.stick(img, s.once(q, ("typed", tuple(n)), make), q.x, q.y)
    def draw_glow(s, img, q, f):
        """bare white letters with a glow; a word comes when it is said"""
        for k, w in enumerate(q.W):
            i = f - s.show.at(w["i"])
            if i < -1 and s.o["arrive"] == "word": continue
            c = colour(s.L, "accent") if w["stress"] and s.o["stress"] == "colour" else None; key = (q.k, "glow", k)
            if key not in s.kept:
                if len(s.kept) > 40: s.kept = {a: b for a, b in s.kept.items() if a[0] == q.k}
                p = 30; f_ = w["f"]; im = Image.new("L", (int(w["w"]) + 2 * p, int(f_.size * 1.4) + 2 * p), 0); ImageDraw.Draw(im).text((p, p + f_.size * 1.05), w["t"], font=f_, fill=255, anchor="ls"); m = np.array(im); e = fat(m, 4); g = np.clip(soft(e, f_.size / 7).astype(np.float32) * 1.8, 0, 255).astype(np.uint8); s.kept[key] = (pre([(g, bgr(s_glow(s.L)))]), pre([(e, bgr(s.C["edge"])), (m, bgr(c or s.C["text"]))]), p)
            g, m, p = s.kept[key]; x = q.x + (q.w - q.w0) / 2 + w["x"] - p + g.shape[1] / 2; y = q.y + (q.h - q.h0) / 2 + w["y"] - p - w["f"].size * 1.05 + g.shape[0] / 2; TG.lay(img, g, x, y); w["at"] = (m, x, y)
        for w in q.W:
            if w.get("at"): TG.lay(img, *w.pop("at"))
s_glow = lambda L: colour(L, "glow")

# ---------- the film ----------
class Maker(KitMaker):
    def __init__(s, base, edit, tell=print):
        L = look(edit.get("look", "raw"), edit.get("adjust")); SKIN.clear(); SKIN.update(strip=L["surface"].get("strip"), colours=L["colours"]); MAKER[0] = s; s.now = None; KitMaker.__init__(s, base, edit, tell)
        for t in s.things:
            if isinstance(t, Lens) and t.told: tell(f"lens at {t.f0 / FPS:.1f} s is shorter than its words: {t.told}")
    def picture(s, base, f): s.now = base; return KitMaker.picture(s, base, f)
    def film(s, out, *a): KitMaker.film(s, out, *a); s.tell(louder(out))
    def stand(s, a, f):
        y0 = s.show.d.get("window")
        if not y0 or s.L["surface"].get("window") != "mat": return KitMaker.stand(s, a, f)
        if not hasattr(s, "mat"):
            hg = H - y0; c = np.float32(colour(s.L, "mat")[::-1]); g = fibres(W, hg, np.random.default_rng(4), tuple(c), 2).astype(np.float32); x = np.arange(W); y = np.arange(hg)
            for n, step in enumerate((36, 180)): g[:, (x % step) < 2] += (4, 12)[n]; g[(y % step) < 2] += (4, 12)[n]
            g[:10] *= np.linspace(.35, 1, 10)[:, None, None]; s.mat = np.clip(g, 0, 255).astype(np.uint8)
        a[y0:] = s.mat; return a
def louder(f, want=-16., most=18.):
    """their own sound, only louder: one gain for the whole film (silences stay as quiet beside the voice as they were), peaks held at -1.5 dB -> what was done"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace", **QUIET).stderr; m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    if not m or float(m[-1]) < -60: return "no loudness measured"
    g = clamp(want - float(m[-1]), -6, most); tmp = f[:-4] + ".loud.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", f, "-c:v", "copy", "-af", f"volume={g:.1f}dB,alimiter=limit=0.84:level=false", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp], check=True, **QUIET); os.replace(tmp, f); return f"loudness {m[-1]} LUFS, {g:+.1f} dB"
def phone(f, out, rate=3300):
    """a copy for a phone: small enough to send"""
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", f, "-threads", "6", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", f"{rate}k", "-bufsize", f"{2 * rate}k", "-c:a", "copy", "-movflags", "+faststart", out], check=True, **QUIET); return f"DONE {out}: {os.path.getsize(out) / 1e6:.1f} MB"
CP.Captions = Captions; MK.CP.Captions = Captions; MK.Maker = Maker
def whole_look(src, dst):
    """{"base", "change"} -> a look written out whole, looked over by the kit's own check; the settings only this film knows are looked over here"""
    import compare; d = load(src); ch = d.get("change") if "change" in d else d; sf = ch.setdefault("surface", {}); strip, win = sf.pop("strip", None), sf.get("window"); C = ch.get("colours", {}); g = (ch.get("captions") or {}).get("ground")
    if strip not in (None, "embossed"): raise Wrong(f"surface.strip: there is only \"embossed\", not \"{strip}\"")
    if win not in (None, "mat", "line"): raise Wrong(f"surface.window: mat or line, not \"{win}\"")
    for want, on, why in (("glow", g == "glow", "captions.ground glow"), ("mat", win == "mat", "surface.window mat"), ("slip", g == "typed", "captions.ground typed"), ("card", strip == "embossed", "surface.strip embossed")):
        if on and want not in C: raise Wrong(f"{why} needs a colour \"{want}\"")
    if g not in (None, "tape", "marker", "card", "shade", "none", "typed", "glow"): raise Wrong(f"captions.ground: tape, marker, card, shade, none, typed or glow, not \"{g}\"")
    save(dst, d); compare.look_file(dst); q = load(dst); q["surface"]["strip"] = strip; q["name"] = os.path.splitext(os.path.basename(src))[0]; save(dst, q); return f"a look this film can use: {dst}"
def grid(base, out, step=2.0):
    """the cut film as sheets of numbered stills with a faint grid of tenths, so that eyes can read places off -> the files"""
    d = load(base[:-4] + ".json"); hh = d.get("window") or H; up = hh == H; w = 400 if up else 520; h = round(w * hh / W); T = np.arange(.6, d["long"] - .2, step); per, across = (8, 4) if up else (9, 3); R = []
    for n in range(0, len(T), per):
        S = T[n:n + per]; rows = math.ceil(len(S) / across); a = np.full((rows * (h + 34), across * (w + 34), 3), 24, np.uint8)
        for k, t in enumerate(S):
            x, y = k % across * (w + 34) + 30, k // across * (h + 34) + 28; p = next(iter(frames(base, W, H, start=t, n=1)))[:hh]; p = cv2.resize(p, (w, h), interpolation=cv2.INTER_AREA)
            for i in range(1, 10):
                g = p.copy(); X = round(i * w / 10); cv2.line(g, (X, 0), (X, h), (255, 255, 255), 1); p = cv2.addWeighted(p, .72, g, .28, 0); cv2.putText(a, f".{i}", (x + X - 7, y - 4), cv2.FONT_HERSHEY_SIMPLEX, .36, (170, 170, 170), 1, cv2.LINE_AA)
            for i in range(1, int(hh / H * 20) + 1):
                Y = round(i / 20 * H * w / W)
                if Y >= h - 2: break
                g = p.copy(); cv2.line(g, (0, Y), (w, Y), (255, 255, 255), 1); p = cv2.addWeighted(p, .72, g, .28, 0)
                if i % 2 == 0 or not up: cv2.putText(a, f"{i / 20:.2f}"[1:], (x - 29, y + Y + 4), cv2.FONT_HERSHEY_SIMPLEX, .34, (170, 170, 170), 1, cv2.LINE_AA)
            a[y:y + h, x:x + w] = p; cv2.putText(a, f"second {t:.1f}", (x + 2, y - 15), cv2.FONT_HERSHEY_SIMPLEX, .45, (120, 230, 255), 1, cv2.LINE_AA)
        f = f"{out} {n // per + 1}.jpg"; cv2.imencode(".jpg", a, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(f); R.append(f)
    return R
if __name__ == "__main__":
    if sys.argv[1:2] == ["phone"] and len(sys.argv) == 4: print(phone(sys.argv[2], sys.argv[3])); sys.exit(0)
    if sys.argv[1:2] == ["grid"] and len(sys.argv) in (4, 5): print("\n".join(grid(sys.argv[2], sys.argv[3], *map(float, sys.argv[4:])))); sys.exit(0)
    if sys.argv[1:2] == ["looks"] and len(sys.argv) == 4:
        try: print(whole_look(sys.argv[2], sys.argv[3])); sys.exit(0)
        except (Wrong, KeyError, TypeError, ValueError, AttributeError) as e: print("WRONG:", e); sys.exit(1)
    if len(sys.argv) < 4: print(open(__file__, encoding="utf-8").read().split("\nimport")[0]); sys.exit(0)
    try: MK.main(sys.argv[1:])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
