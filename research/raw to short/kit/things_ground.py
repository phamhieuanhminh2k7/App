# WHAT THINGS ARE MADE OF, for things.py: letters, grounds (torn paper and tape | glass | sticker | nothing but a shade), strokes, fills, and Laid, the thing whose parts come one by one.
# The KIND of material hangs on look["surface"]["kind"]: "tape" (raw), "card" (clean), "sticker" (playful), "none" (calm). A new look picks one of the four.
# All pictures here are BGRA with the colour already multiplied by the alpha (PRE): lines get no dark rim that way and laying is fast.
from thing import *
import hashlib
from collections import namedtuple
Pic = namedtuple("Pic", "p w h")                                               # picture, width of the ink, height of a capital; the picture's middle = the middle of the capitals
bgr = lambda c: tuple(int(v) for v in c[::-1])
def lum(c): return sum(k * ((v / 255 / 12.92) if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4) for k, v in zip((.0722, .7152, .2126), c))
def contrast(a, b): a, b = sorted((lum(a), lum(b))); return (b + .05) / (a + .05)
mix = lambda a, b, k: tuple(int(round(x + (y - x) * k)) for x, y in zip(a, b))
def readable(c, on, least=4.5):
    """the colour made darker or lighter until it can be read on `on`"""
    if contrast(c, on) >= least: return c
    to = (0, 0, 0) if contrast((0, 0, 0), on) > contrast((255, 255, 255), on) else (255, 255, 255)
    return next((m for k in range(1, 20) if contrast(m := mix(c, to, k / 20), on) >= least), to)
mul = lambda a, b: cv2.convertScaleAbs(cv2.multiply(a, b, dtype=cv2.CV_16U), alpha=1 / 255.)       # three times faster than one multiply with a scale
def lay(img, p, cx, cy, sx=1., sy=1., turn=0., alpha=1., mask=None):
    """lays a PRE picture with its middle at cx, cy on a BGR picture, in place"""
    if alpha <= .004 or sx <= .01 or sy <= .01: return img
    h, w = p.shape[:2]
    if abs(sx - 1) > .002 or abs(sy - 1) > .002 or abs(turn) > .05: p = spun(p, sx, sy, turn); h, w = p.shape[:2]
    x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); x0, y0, x1, y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return img
    s = p[y0 - y:y1 - y, x0 - x:x1 - x]
    if alpha < .996: s = cv2.convertScaleAbs(s, alpha=alpha)
    if mask is not None: s = (s * mask[y0:y1, x0:x1, None]).astype(np.uint8)
    r = img[y0:y1, x0:x1]; r[:] = cv2.add(mul(r, 255 - cv2.cvtColor(cv2.extractChannel(s, 3), cv2.COLOR_GRAY2BGR)), s[..., :3]); return img
def spun(p, sx, sy, turn):
    h, w = p.shape[:2]; t = math.radians(turn); c, s = math.cos(t), math.sin(t); nw, nh = int(abs(w * sx * c) + abs(h * sy * s)) + 3, int(abs(h * sy * c) + abs(w * sx * s)) + 3; A = np.array([[c * sx, -s * sy, 0], [s * sx, c * sy, 0]], np.float32); A[:, 2] = (nw / 2 - A[0, 0] * w / 2 - A[0, 1] * h / 2, nh / 2 - A[1, 0] * w / 2 - A[1, 1] * h / 2)
    return cv2.warpAffine(p, A, (nw, nh), flags=cv2.INTER_LINEAR if min(sx, sy) > .6 else cv2.INTER_AREA)
def pre(M, c=None):
    """[(mask, colour)...] from the lowest to the highest -> one PRE picture"""
    out = None
    for m, c in M:
        l = np.empty((*m.shape, 4), np.uint8); f = cv2.cvtColor(m, cv2.COLOR_GRAY2BGR); l[..., :3] = mul(f, np.full_like(f, c)); l[..., 3] = m
        if out is None: out = l
        else: q = 255 - m; out = cv2.add(mul(out, cv2.merge([q] * 4)), l)
    return out
def onto(big, p, cx, cy, alpha=1.):
    """a PRE picture on a PRE picture"""
    h, w = p.shape[:2]; x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); x0, y0, x1, y1 = max(0, x), max(0, y), min(big.shape[1], x + w), min(big.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return big
    s = p[y0 - y:y1 - y, x0 - x:x1 - x]; s = cv2.convertScaleAbs(s, alpha=alpha) if alpha < .996 else s; r = big[y0:y1, x0:x1]; q = 255 - s[..., 3]; r[:] = cv2.add(mul(r, cv2.merge([q] * 4)), s); return big
soft = lambda m, s: cv2.GaussianBlur(m, (0, 0), s)
def fat(m, r): return m if r < 1 else soft(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r) + 1,) * 2)), .8)

# ---------- letters ----------
SIGNS = str.maketrans({"-": "\u2212", "*": "\u00d7"})
def cased(L, t):
    """a look that shouts leaves numbers with letters alone: 8p stays 8p"""
    c = L["type"]["case"]; t = str(t); return " ".join(w if re.search(r"\d", w) else w.upper() if c == "upper" else w.lower() if c == "lower" else w for w in t.split(" "))
@functools.lru_cache(300)
def cap(name, size): b = font(name, size).getbbox("H", anchor="ls"); return -b[1]
@functools.lru_cache(2000)
def wide(t, name, size): b = font(name, int(size)).getbbox(t, anchor="ls"); return b[2] - b[0]
@functools.lru_cache(600)
def text(t, name, size, col, edge=None, e=0, rim=None, r=0, drop=0):
    """one line of letters. edge: outline e wide; rim: a second one round it, r wide (a sticker cut out); drop: a hard shadow that far down"""
    size = int(size); f = font(name, size); b = f.getbbox(t or " ", anchor="ls"); c = cap(name, size); pad = int(e + r + drop + 6); w = b[2] - b[0]; up = max(c / 2 + (-b[1] - c), b[3] + c / 2) + pad; W0, H0 = int(w + 2 * pad), int(2 * up); o = (pad - b[0], H0 / 2 + c / 2)
    def m(k):
        im = Image.new("L", (W0, H0)); ImageDraw.Draw(im).text(o, t, font=f, fill=255, anchor="ls", stroke_width=int(k)); return np.array(im)
    M = []
    if rim:
        k = m(e + r)
        if drop: M.append(((np.roll(k, drop, 0) * .38).astype(np.uint8), (20, 10, 20)))
        M.append((k, rim))
    if edge: M.append((m(e), edge))
    M.append((m(0), col)); return Pic(pre(M), w, c)
def wrap(t, name, size, most):
    out = [""]
    for w in str(t).split():
        q = (out[-1] + " " + w).strip()
        if out[-1] and wide(q, name, size) > most: out.append(w)
        else: out[-1] = q
    return out
def boiled(p, v, by=1.7):
    """the same picture as a hand would draw it once more (v 0..2)"""
    h, w = p.shape[:2]; r = np.random.default_rng(v * 31 + w); g = lambda: cv2.resize(r.normal(0, by, (max(2, h // 42), max(2, w // 42))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); y, x = np.mgrid[0:h, 0:w].astype(np.float32); p = cv2.remap(p, x + g(), y + g(), cv2.INTER_LINEAR)
    return p
def dry(p, seed, by=.5):
    """a marker that runs a little dry: thin light streaks in the letters"""
    h, w = p.shape[:2]; r = np.random.default_rng(seed); n = cv2.resize(r.random((max(2, h // 2), max(2, w // 26))).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR); k = 1 - by * np.clip((n - .8) / .15, 0, 1); return (p * k[..., None]).astype(np.uint8)

# ---------- grounds ----------
def edge_line(n, r, big, small): k = max(3, n // 9); a = np.interp(np.arange(n), np.linspace(0, n, k), r.normal(0, big, k)); return a + np.convolve(r.normal(0, small, n + 4), np.ones(5) / 5, "valid")[:n]
def torn_mask(w, h, pad, r, big, small, shift=0.):
    """a rectangle w x h with four torn sides in a picture with `pad` round it"""
    nx, ny = max(6, int(w / 5)), max(6, int(h / 5)); t, b, l, q = (edge_line(n, r, big, small) for n in (nx, nx, ny, ny)); X, Y = np.linspace(0, w, nx), np.linspace(0, h, ny)
    P = np.concatenate([np.stack([X, t + shift], 1), np.stack([w + q - shift, Y], 1), np.stack([X, h + b - shift], 1)[::-1], np.stack([l + shift, Y], 1)[::-1]]) + pad; m = np.zeros((int(h + 2 * pad), int(w + 2 * pad)), np.uint8); cv2.fillPoly(m, [np.round(P * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); return m
def fibres(w, h, r, col, by=9, card=False, squares=0):
    """the face of paper or cardboard, BGR"""
    a = np.empty((h, w, 3), np.float32); a[:] = col; n = r.normal(0, by, (h, w)).astype(np.float32); n = soft(n, .7) * 1.4 + cv2.resize(r.normal(0, by * .5, (h // 40 + 2, w // 40 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * (.35 if card else 1)
    if card: n += (np.sin(np.arange(h) / 11 * math.pi * 2 / 2)[:, None] * 3.2).astype(np.float32) + cv2.resize(r.normal(0, by * .7, (h, max(2, w // 60))).astype(np.float32), (w, h))
    a += n[..., None]
    if squares:
        for x in range(squares // 2, w, squares): a[:, x:x + 2] = a[:, x:x + 2] * .62 + np.array((190, 150, 110)) * .38
        for y in range(squares // 2, h, squares): a[y:y + 2] = a[y:y + 2] * .62 + np.array((190, 150, 110)) * .38
    return np.clip(a, 0, 255).astype(np.uint8)
CARDBOARD = (112, 158, 200)                                                     # brown card, BGR
def scrap(w, h, seed, col, torn=7, card=False, squares=0, holders=True):
    """a torn piece of paper or cardboard, held by two strips of tape"""
    w, h = int(w), int(h); r = np.random.default_rng(seed); pad = 34; out = torn_mask(w, h, pad, r, torn * .8, torn * .55); inn = cv2.min(out, torn_mask(w, h, pad, r, torn * .8, torn * .8, torn * .9 + 2)); a = fibres(out.shape[1], out.shape[0], r, col, 8 if card else 5, card, squares); core = mix(col, (255, 255, 255), .62)
    face = pre([(out, core)]); q = 255 - inn; top = np.dstack([mul(a, cv2.cvtColor(inn, cv2.COLOR_GRAY2BGR)), inn]); face = cv2.add(mul(face, cv2.merge([q] * 4)), top)
    if holders:
        for i, (x, t) in enumerate(((.16, -24), (.86, 19))): onto(face, spun(tape(130, 46, seed + 5 + i, (168, 214, 232), .86), 1, 1, t), pad + w * x, pad + 6)
    return face
def tape(w, h, seed, col, alpha=.96):
    """a strip of tape torn off by hand: straight sides, toothed ends, creases"""
    w, h = int(w), int(h); pad = 14; r = np.random.default_rng(seed); n = max(4, int(h / 9)); Y = np.linspace(0, h, 2 * n + 1); z = np.where(np.arange(2 * n + 1) % 2, 7, -2) + r.normal(0, 2.2, 2 * n + 1); z2 = np.where(np.arange(2 * n + 1) % 2, -7, 2) + r.normal(0, 2.2, 2 * n + 1); k = r.normal(0, 1.6, 4)
    P = np.concatenate([[[0, k[0]], [w, k[1]]], np.stack([w + z2, Y], 1), [[w, h + k[2]], [0, h + k[3]]], np.stack([z, Y], 1)[::-1]]) + pad; m = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8); cv2.fillPoly(m, [np.round(P * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    a = fibres(m.shape[1], m.shape[0], r, col, 3.5); s = cv2.resize(r.normal(0, 7, (1, max(3, w // 22))).astype(np.float32), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_CUBIC); a = np.clip(a + s[..., None], 0, 255).astype(np.uint8); a[pad:pad + 4] = np.clip(a[pad:pad + 4] * 1.07, 0, 255); a[pad + h - 5:pad + h] = (a[pad + h - 5:pad + h] * .86).astype(np.uint8)
    m = (m * alpha).astype(np.uint8); return np.dstack([mul(a, cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)), m])
def round_mask(w, h, r, pad):
    m = np.zeros((int(h + 2 * pad) * 2, int(w + 2 * pad) * 2), np.uint8); x0, y0, x1, y1 = pad * 2, pad * 2, int(pad + w) * 2, int(pad + h) * 2; r = int(min(r, w / 2, h / 2) * 2); cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1); [cv2.circle(m, (x, y), r, 255, -1) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)]; return cv2.resize(m, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
def shorter(a, h):
    """a ground with straight sides, made less tall: rows are taken out of its middle"""
    cut = int(a.shape[0] - h); m = a.shape[0] // 2 - cut // 2; return a if cut <= 0 else np.concatenate([a[:max(1, m)], a[max(1, m) + cut:]])
class Glass:
    """dark glass: what lies behind it is seen blurred. Laid by its own draw, because it needs the picture under it"""
    def __init__(s, w, h, L, deep=.78):
        s.pad = pad = 46; s.m = round_mask(w, h, L["surface"]["corner"], pad); inner = round_mask(w - 4, h - 4, L["surface"]["corner"] - 2, pad + 2)[:s.m.shape[0], :s.m.shape[1]]; ring = cv2.subtract(s.m, inner); sh = (soft(np.roll(s.m, 12, 0), 16) * L["surface"]["shadow"]).astype(np.uint8); s.col, s.deep = bgr(colour(L, "edge")), deep; s.top = onto(pre([(cv2.min(sh, 255 - s.m), (12, 8, 6))]), pre([((ring * .34).astype(np.uint8), (255, 255, 255))]), s.m.shape[1] / 2, s.m.shape[0] / 2); s.kept = {}
    def draw(s, img, cx, cy, alpha=1., mask=None, less=0):
        """less: that much shorter for now, the upper edge stays"""
        less = int(less)
        if less not in s.kept: s.kept = dict(list(s.kept.items())[-3:]); m = shorter(s.m, s.m.shape[0] - less); s.kept[less] = (cv2.cvtColor(m, cv2.COLOR_GRAY2BGR), shorter(s.top, s.top.shape[0] - less))
        m, top = s.kept[less]; h, w = m.shape[:2]; cy = cy - less / 2; x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0: return
        r = img[y0:y1, x0:x1]; b = cv2.resize(cv2.GaussianBlur(cv2.resize(r, None, fx=1 / 8, fy=1 / 8, interpolation=cv2.INTER_AREA), (0, 0), 3), (x1 - x0, y1 - y0)); b = cv2.convertScaleAbs(b, alpha=1 - s.deep); b = cv2.add(b, tuple(v * s.deep for v in s.col) + (0,)); m = m[y0 - y:y1 - y, x0 - x:x1 - x]; m = cv2.convertScaleAbs(m, alpha=alpha) if alpha < .996 else m
        if mask is not None: m = (m * mask[y0:y1, x0:x1, None]).astype(np.uint8)
        r[:] = cv2.add(mul(r, 255 - m), mul(b, m)); lay(img, top, cx, cy, alpha=alpha, mask=mask)
def sticker_box(w, h, L, col, corner=None, rim=13, edge=5, drop=12):
    """a fat round card with a white rim and a hard shadow"""
    pad = rim + edge + drop + 6; m = round_mask(w, h, L["surface"]["corner"] if corner is None else corner, pad); r = fat(m, rim); e = fat(m, rim + edge); return pre([((np.roll(e, drop, 0) * .32).astype(np.uint8), (30, 10, 20)), (e, bgr(colour(L, "edge"))), (r, (255, 255, 255)), (m, col)])
def shade(w, h, L, alpha):
    """no box: only a darkness with no edge, as strong as the letters need it on this footage"""
    pad = 110; m = np.zeros((int(h + 2 * pad) // 4, int(w + 2 * pad) // 4), np.uint8); cv2.rectangle(m, (pad // 4 - 9, pad // 4 - 9), (m.shape[1] - pad // 4 + 9, m.shape[0] - pad // 4 + 9), int(255 * alpha), -1); m = cv2.resize(soft(m, 9), (int(w + 2 * pad), int(h + 2 * pad)), interpolation=cv2.INTER_CUBIC); return pre([(m, bgr(colour(L, "edge")))])
@functools.lru_cache(6)
def _wall(kind, paper, second, seed):
    r = np.random.default_rng(seed)
    if kind == "tape": return fibres(W, H, r, CARDBOARD, 9, True)
    a = np.empty((H, W, 3), np.uint8); a[:] = paper
    if kind == "card":
        for x in range(60, W, 60): a[:, x] = mix(paper, (150, 120, 90), .16)
        for y in range(60, H, 60): a[y] = mix(paper, (150, 120, 90), .16)
    elif kind == "sticker": a[:] = second
    else: a = fibres(W, H, r, paper, 2.2)
    return a
def wall(L):
    """the whole picture of an insert before anything is on it -> (picture, its colour)"""
    k = L["surface"]["kind"]; p, s = bgr(colour(L, "paper")), bgr(colour(L, "second")); return _wall(k, p, s, 5), {"tape": CARDBOARD, "sticker": s}.get(k, p)

# ---------- strokes ----------
def frame_of(L, v): b = L["line"]["boil"]; return (v + .5) / b * FPS if b else 0
def line_pic(L, pts, col, wd=None, u=1., v=0, seed=0, under=None, head=0, closed=False, rim=False, wobble=None, passes=None, up=6):
    """points of the picture -> (PRE picture, its middle x, y): the line as this look draws it. under: colour of a wider line below it; rim: the white rim of a sticker; head: length of an arrow's head"""
    P = np.asarray(pts, float); wd = wd or L["line"]["wide"]; pad = int(wd * 2 + 22 + head * .8 + L["line"]["wobble"] * 3); x0, y0 = np.floor(P.min(0)).astype(int) - pad; x1, y1 = np.ceil(P.max(0)).astype(int) + pad; out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); f = frame_of(L, v); n = passes or L["line"]["passes"]; Q = []
    for i in range(n):
        q = clamp(u * n - i)
        if q > 0: Q.append((hand(P - (x0, y0) + (i * wd * .35, i * wd * .3), L, seed * 7 + i, f, closed, wobble), q, seed * 7 + i))
    H_ = []
    if head and u >= .97:
        e = Q[-1][0]; d = e[-1] - e[-min(8, len(e))]; d = d / max(1e-6, np.hypot(*d)); m = np.array([-d[1], d[0]]); H_ = [hand([e[-1] - d * head + m * head * .62 * z, e[-1]], L, seed + 9 + z, f, wobble=L["line"]["wobble"] * .3) for z in (-1, 1)]
    def all_(c, w, LL):
        for q, k, sd in Q: stroke(out, q, c, w, k, LL, sd)
        for h in H_: stroke(out, h, c, w, 1, LL, seed)
    if rim: all_(bgr(colour(L, "edge")), wd + 26, None); all_((255, 255, 255), wd + 16, None)
    elif under is not None: all_(under, wd + up, None)
    all_(col, wd, L); return out, (x0 + x1) / 2, (y0 + y1) / 2
def curve(a, b, bend=.18, n=26):
    """a bent way from a to b"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; m = (a + b) / 2 + np.array([d[1], -d[0]]) * bend; t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b
def smooth(P, closed=False, n=14):
    """a round line through all points"""
    P = np.asarray(P, float); m = len(P)
    if m < 3: return P
    g = (lambda i: P[i % m]) if closed else (lambda i: P[min(max(i, 0), m - 1)]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(m if closed else m - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out + ([] if closed else [P[-1:]]))
def tick_pts(kind, x, y, r): return [[(x - r, y), (x - r * .25, y + r * .75), (x + r * 1.1, y - r * .95)]] if kind == "tick" else [[(x - r * .8, y - r * .8), (x + r * .8, y + r * .8)], [(x + r * .8, y - r * .8), (x - r * .8, y + r * .8)]]

# ---------- a thing whose parts come one by one ----------
class Part:
    """pic (PRE) or make(u, v, f) -> PRE picture; its middle x, y; comes at frame f0. drawn: it is a line that draws itself (u is how far), else it arrives in the look's way"""
    def __init__(s, x, y, f0, pic=None, make=None, turn=0, drawn=False, n=None, f1=None, live=False, glass=None, still=False, ground=False, tall=None): s.x, s.y, s.f0, s.pic, s.make, s.turn, s.drawn, s.n, s.f1, s.live, s.glass, s.still, s.ground, s.tall = x, y, f0, pic, make, turn, drawn, n, f1, live, glass, still, ground, tall; s.goes = None; s.front = False; s.kept = {}
class Laid(Thing):
    like = "top"; tight = (1, .92, .84, .76); big = 1.7; tilt = 1.
    def ready(s):
        s.laid(); A = [p.f0 for p in s.parts if not p.ground]
        if A and min(A) > s.f0 + 8: s.f0 = min(A) - 2; s.laid()                # nothing empty stands and waits: the ground comes with the first thing on it
        late = max([p.f0 for p in s.parts] or [0]) + s.read
        if late > s.f1:                                                        # the last part comes with the last word: it stays long enough to be read
            s.f1 = min(s.show.n, max(late, s.f1)); s.laid()
            if s.f1 - max(p.f0 for p in s.parts) < 10: raise Wrong(f"thing {s.k + 1} ({s.it['thing']}): its last part comes at the very end of the film; take earlier words")
    read = 26
    def laid(s):
        s.kind = s.L["surface"]["kind"]; s.K = {"tape": "tape", "card": "card", "sticker": "sticker"}.get(s.kind, "none"); s.ins = s.mode == "insert"; s.parts, s.extra = [], []; m = s.L["motion"]; s.th = 0. if s.ins or s.K != "tape" else m["turned"] * .5 * s.tilt * (1 if s.k % 2 else -1); s.wash = 0
        s.prepare(); own = float(s.it.get("size", 1))
        if s.ins:
            s.wall, s.on_col = wall(s.L); k = s.big * own
            for _ in range(9):
                s.parts = []; w, h = s.build(k)
                if w <= 940 and h <= 1120: break
                k *= max(.6, min(.97, 940 / w, 1120 / h))
            s.box = [W / 2 - w / 2, 850 - h / 2, W / 2 + w / 2, 850 + h / 2]
        else:
            s.on_col = s.over_col(); T = s.show.taken(s.f0, s.f1, .06) + s.extra; b = None
            for q in s.tight:
                s.parts = []; w, h = s.build(q * own)
                if s.mode == "behind": b = s.behind(w, h); break
                if w <= SAFE[2] - SAFE[0] and h <= SAFE[3] - SAFE[1] and (b := free_box(T, w, h, SAFE, s.it.get("where", s.like))): break
            if not b: raise Wrong(f"thing {s.k + 1} ({s.it['thing']}): there is no free place for it between \"{s.it.get('from')}\" and \"{s.it.get('to', s.it.get('from'))}\" (the face or another thing is there): take other words, say less, or make it an insert (\"how\": \"insert\")")
            s.box = b
        s.wh = (w, h); s.settle()
        A = [p for p in s.parts if not p.ground]; s.fixed = len(A) > 2 and not any(p.live or p.goes or p.f1 or p.front for p in s.parts); s.done = max([p.f0 for p in s.parts] or [0]) + 40; s.baked = {}
    def prepare(s): pass
    def settle(s): pass
    def build(s, k): raise NotImplementedError                                 # fills s.parts, 0..w and 0..h -> w, h
    def behind(s, w, h):
        F = union([s.show.face(f) for f in range(s.f0, s.f1, 3)]); y = clamp(F[1] - (F[3] - F[1]) * .35 - h * .7, SAFE[1], SAFE[3] - h) if F else SAFE[1] + 60; return [W / 2 - w / 2, y, W / 2 + w / 2, y + h]
    # ----- colours and letters
    def over_col(s): return {"tape": bgr(colour(s.L, "paper")), "card": mix((255, 255, 255), bgr(colour(s.L, "edge")), .78), "sticker": bgr(colour(s.L, "paper"))}.get(s.K, (100, 100, 100))
    def col(s, name="text", on=None, least=4.5):
        """a colour of the look that can be read on the ground this thing has"""
        g = on or s.on_col; n = {"text": "ink" if lum(g) > .3 else "text"}.get(name, name); return readable(bgr(colour(s.L, n)), g, least)
    def fnt(s, loud=False, quiet=False): t = s.L["type"]; return t["loud"] if loud or s.K == "tape" and not quiet else t["font"] if s.K == "tape" or not quiet else t["quiet"]
    def words(s, t, size, loud=False, quiet=False, col="text", on=None, cut=None, bare=False):
        """letters as this look makes them. cut: on a sticker look every word is cut out with a white rim (usual when nothing is under it)"""
        t = str(t) if s.keep else cased(s.L, t); size = max(40, int(size)); f = s.fnt(loud, quiet); cut = (not s.ground_under) if cut is None else cut
        if s.K == "sticker" and cut and size < 118: e = bgr(colour(s.L, "edge")); k = bgr(colour(s.L, col)) if col != "text" else (255, 255, 255); k = readable(k, e); return text(t, f, size, e, None, 0, k, int(size * .2), max(3, int(size * .07)))       # small ones: dark letters on one white shape, never an outline that eats them
        if s.K == "sticker" and cut: c = bgr(colour(s.L, "text" if col == "text" else col)); e = bgr(colour(s.L, "edge")); return text(t, f, size, c, e, max(4, int(size * .07)), (255, 255, 255), max(5, int(size * .075)), max(3, int(size * .05)))
        if bare: e = bgr(colour(s.L, "edge")); return text(t, f, size, readable(bgr(colour(s.L, col)), e), e, max(4, int(size * .05)))       # straight on the footage: a dark rim keeps it readable
        return text(t, f, size, s.col(col, on))
    def strip(s, L, size, f0, x=0, y=0, loud=False, col=None, tight=0, most=None):
        """a few words on their own ground: tape | glass | a cut-out sticker | a shade. L: lines -> width, height"""
        size = max(40, size); q = s.on_col; g0 = s.ground_under; L = [L] if isinstance(L, str) else L
        if s.K == "tape":
            s.on_col = bgr(colour(s.L, col or "paper")); P = [s.words(l, size, loud) for l in L]; h = size * 1.32; w = max(p.w for p in P) + size * 1.0; Y = 0
            for i, p in enumerate(P): pw = p.w + size * 1.0; r = np.random.default_rng(s.seed + i + len(s.parts)); t = float(r.uniform(-1.4, 1.4)); s.parts.append(Part(x + w / 2, y + Y + h / 2, f0, tape(pw, h, s.seed + i + len(s.parts), s.on_col), turn=t)); s.say(x + w / 2, y + Y + h / 2, p, f0, t); Y += h * .97
            s.on_col = q; return w, Y + h * .03
        if s.K == "sticker":
            s.ground_under = False; P = [s.words(l, size, True, col=col or "text") for l in L]; s.ground_under = g0; w = max(p.w for p in P) + size * .5; h = size * 1.28
            for i, p in enumerate(P): s.say(x + w / 2, y + h * (i + .5), p, f0, (-2.5, 2)[i % 2] if len(L) > 1 else -2)
            return w, h * len(L)
        P = [s.words(l, size, loud, col="text") for l in L]; lh = size * 1.22; px, py = (size * .55, size * .42) if s.K == "card" else (size * .3, size * .2); w, h = max(p.w for p in P) + 2 * px, lh * (len(L) - 1) + max(p.h for p in P) + 2 * py + size * .3
        if s.K == "card" and not s.ins: s.parts.append(Part(x + w / 2, y + h / 2, f0, glass=Glass(w, h, s.L), ground=True))
        elif not s.ins: s.on_col = s.dark_col(); P = [s.words(l, size, loud) for l in L]; s.parts.append(Part(x + w / 2, y + h / 2, f0, make=lambda u, v, f: shade(w, h, s.L, s.dark()), ground=True, still=True))
        for i, p in enumerate(P): s.say(x + w / 2, y + h / 2 + (i - (len(L) - 1) / 2) * lh, p, f0)
        s.on_col = q; return w, h
    ground_under = True; keep = False; wh = (0, 0)
    def say(s, x, y, pic, f0, turn=0, side="mid", **k):
        """puts letters: x is the middle, the left end or the right end of the ink"""
        x = x + pic.w / 2 if side == "left" else x - pic.w / 2 if side == "right" else x
        if s.L["line"]["boil"]: q = [dry(boiled(pic.p, v), v + 3) for v in range(3)]; s.parts.append(Part(x, y, f0, make=lambda u, v, f: q[v], turn=turn, **k))
        else: s.parts.append(Part(x, y, f0, pic.p, turn=turn, **k))
        return s.parts[-1]
    def rule(s, pts, f0, col="text", wd=None, n=10, head=0, closed=False, seed=0, on=None, rim=False, under=None, wobble=None, c=None, passes=None):
        """a line that draws itself, in the thing's own places"""
        c = c or s.col(col, on, 3); sd = s.seed + seed + len(s.parts); _, x, y = line_pic(s.L, pts, c, wd, 1, 0, sd, under, head, closed, rim, wobble, passes); s.parts.append(Part(x, y, f0, make=lambda u, v, f: line_pic(s.L, pts, c, wd, u, v, sd, under, head, closed, rim, wobble, passes)[0], drawn=True, n=n)); return s.parts[-1]
    # ----- the ground of the whole thing
    def ground(s, w, h, f0=None, what="paper", squares=0, tall=None):
        """what the letters stand on: a scrap, glass, a sticker card, or only a shade. tall: [(frame, height)...] = glass and sticker card grow down as things come"""
        f0 = s.f0 if f0 is None else f0
        if s.ins: return
        if s.K == "tape": c = {"paper": bgr(colour(s.L, "paper")), "card": CARDBOARD}[what]; s.parts.append(Part(w / 2, h / 2, f0, scrap(w, h, s.seed, c, s.L["surface"]["torn"], what == "card", squares), ground=True)); s.on_col = c
        elif s.K == "card": s.parts.append(Part(w / 2, h / 2, f0, glass=Glass(w, h, s.L), ground=True, tall=(h, tall)))
        elif s.K == "sticker": s.parts.append(Part(w / 2, h / 2, f0, sticker_box(w, h, s.L, bgr(colour(s.L, "paper"))), ground=True, tall=(h, tall)))
        else: s.shade_part = Part(w / 2, h / 2, f0, make=lambda u, v, f: shade(w, h, s.L, s.dark()), ground=True, still=True); s.parts.append(s.shade_part); s.on_col = s.dark_col()
    def dark_col(s): return (88, 92, 96)                                         # the lightest the ground can get under a shade (see dark)
    def dark(s):
        """how strong the shade has to be: measured on the footage under it, over the whole time"""
        if not s.wash:
            v = under(s.show, s.box, s.f0, s.f1); e = lum(bgr(colour(s.L, "edge"))); want = lum(s.dark_col()) * .92; to = lambda a: lum(mix((v,) * 3, bgr(colour(s.L, "edge")), a)); s.wash = next((a / 20 for a in range(6, 19) if to(a / 20) <= want), .92)
        return s.wash
    # ----- drawing
    def spot_of(s, p):
        x, y = p.x - s.wh[0] / 2, p.y - s.wh[1] / 2; t = math.radians(s.th); return (s.box[0] + s.box[2]) / 2 + x * math.cos(t) - y * math.sin(t), (s.box[1] + s.box[3]) / 2 + x * math.sin(t) + y * math.cos(t)
    def draw(s, img, f, mask=None):
        L, m = s.L, s.L["motion"]; g = s.go(f); b = L["line"]["boil"]; v = int(f / FPS * b) % 3 if b else 0; hop = m["in"] in ("bounce", "back"); hard = m["in"] == "none"; fl = tick(L, f); jx = jy = jt = 0.
        if hard and L["line"]["wobble"]: r = np.random.default_rng(int(f / FPS * 5) % 5 + s.seed); jx, jy, jt = r.normal(0, 1.3), r.normal(0, 1.3), r.normal(0, .22)
        bake = s.fixed and f >= s.done and g >= 1
        if bake and (v, round(jt, 3)) not in s.baked: s.baked[v, round(jt, 3)] = s.whole(v, f, jt)
        for p in s.parts:
            if f < p.f0 or p.f1 and f >= p.f1 or bake and not p.glass: continue
            x, y = s.spot_of(p); u = 1.
            if p.goes and f >= p.goes[0]: q = ease((fl - p.goes[0] + 1) / p.goes[3], "soft"); x += p.goes[1] * q; y += p.goes[2] * q
            u = 1.; sx = sy = 1.; a = 1.; t = p.turn + s.th + jt; x += jx; y += jy
            if p.drawn: n = max(3, p.n or 10); n = n * 1.7 if m["in_frames"] > 18 else n; u = clamp((fl - p.f0 + (3 if hard else 1)) / n); u = u if hard else ease(u, "soft")
            elif p.still or p.live: a = 1. if hard or hop else ease((f - p.f0 + 1) / m["in_frames"], "soft")
            elif hard:
                if f - p.f0 < 3: q = -1 if (p.f0 + len(s.parts)) % 2 else 1; t += 5 * q * (1 if p.pic is None or p.pic.shape[1] < 700 else .4); sx = sy = 1.07; y -= 8
            elif hop:
                q = (f - p.f0 + 1) / m["in_frames"]; e = ease(q, m["in"]); d = ease(q + .06, m["in"]) - e if q < 1 else 0; e = max(.02, e); sx, sy = e * (1 - d * .55), e * (1 + d * .55); t += (1 - min(1, q)) * m["turned"] * (1 if len(s.parts) % 2 else -1)
            else: a = ease((f - p.f0 + 1) / m["in_frames"], m["in"]); y += (1 - a) * (34 if m["in_frames"] < 18 else 10)
            if g < 1:
                if hop: x, y = x + ((s.box[0] + s.box[2]) / 2 - x) * (1 - g), y + ((s.box[1] + s.box[3]) / 2 - y) * (1 - g); sx *= max(.02, g); sy *= max(.02, g)
                else: a *= g; y += (1 - g) * (20 if m["in_frames"] < 18 else 0)
            less = 0
            if p.tall and p.tall[1]:
                full, Z = p.tall; now = Z[0][1]
                for (_, _), (fz, hz) in zip(Z, Z[1:]):
                    if f >= fz - 3: now += (hz - now) * ease((f - fz + 4) / 9, "soft")
                less = max(0, int(full - now))
            if p.glass: p.glass.draw(img, x, y, a, mask, less); continue
            w = p.pic if p.pic is not None else None
            if less: w = shorter(w, w.shape[0] - less); y -= less / 2
            if w is None:
                key = (round(u, 3), v)
                if p.live: w = p.make(u, v, f)
                elif key in p.kept: w = p.kept[key]
                else:
                    w = p.make(u, v, f)
                    if u >= 1 or not p.drawn: p.kept[key] = w
            if abs(sx - 1) < .002 and abs(sy - 1) < .002 and abs(t) > .05 and not p.live and u >= 1:
                k2 = ("t", round(t, 2), v if p.pic is None else 0)
                if k2 not in p.kept: p.kept[k2] = spun(w, 1, 1, t); [p.kept.pop(q) for q in [q for q in p.kept if q[0] == "t"][:-16]]
                w = p.kept[k2]; t = 0
            lay(img, w, x, y, sx, sy, t, a, None if p.front else mask)
        if bake: q, cx, cy = s.baked[v, round(jt, 3)]; lay(img, q, cx + jx, cy + jy, mask=mask)
        return img
    def whole(s, v, f, jt):
        """everything that has come and stands still, as one picture: cheap from then on"""
        P = []
        for p in s.parts:
            if p.glass: continue
            q = p.pic if p.pic is not None else p.kept.get((1., v)); q = p.make(1., v, f) if q is None else q; t = p.turn + s.th + jt; P.append((spun(q, 1, 1, t) if abs(t) > .05 else q, *s.spot_of(p)))
        x0, y0, x1, y1 = (fn(v) for fn, v in ((min, [x - q.shape[1] / 2 for q, x, y in P]), (min, [y - q.shape[0] / 2 for q, x, y in P]), (max, [x + q.shape[1] / 2 for q, x, y in P]), (max, [y + q.shape[0] / 2 for q, x, y in P]))); x0, y0 = int(x0) - 2, int(y0) - 2; b = np.zeros((int(y1) - y0 + 4, int(x1) - x0 + 4, 4), np.uint8)
        for q, x, y in P: onto(b, q, x - x0, y - y0)
        return b, x0 + b.shape[1] / 2, y0 + b.shape[0] / 2
    def picture(s, f): a = s.wall.copy(); s.draw(a, f); return a
    def go(s, f): return 1. if s.ins else Thing.go(s, f)                        # an insert is taken away by its turn
    def when(s, it, default=None, key="on"):
        """the frame of a row's own word; without one: `default` (usually with the row before)"""
        w = it.get(key) if isinstance(it, dict) else None; return max(s.f0, s.on(w)) if w else s.f0 if default is None else default
@functools.lru_cache(200)
def _small(base, f0, n): return [a.copy() for a in frames(base, 54, 96, start=f0 / FPS, n=n, fps=6, gray=True)]
def under(show, box, f0, f1):
    """how light the footage is under a box over that time, 0-255 (nearly the lightest of it). The camera's moves are not reckoned in: a wide edge is taken instead"""
    P = _small(show.base, int(f0), max(1, int((f1 - f0) / 5))); b = [int(v / 20) for v in grown(box, .12)]; v = [float(np.percentile(q, 92)) for p in P if (q := p[max(0, b[1]):b[3] + 1, max(0, b[0]):b[2] + 1]).size]; return min(255., max(v) + 12) if v else 200.
