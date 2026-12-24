# Paint functions for words that act. They are always there: name one on a screen ("paint": "fold_sheet"),
# and give its wishes in the screen's "note" (the tool lets a note through unread): no frame is written here, only moments ("fold+4").
# A word the function draws itself stands in a line of its own with "painted": true: the tool then neither draws nor checks it
import math, sys
import numpy as np
from PIL import Image, ImageDraw
def tool(k): return sys.modules[type(k).__module__]
def clamp(t): return max(0.0, min(1.0, t))
def soft(t): t = clamp(t); return t * t * (3 - 2 * t)
def out(t): return 1 - (1 - clamp(t)) ** 3
def into(t): return clamp(t) ** 2.4
def back(t): t = clamp(t); return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2
def mix(k, a, b, p): return tuple(i + (j - i) * p for i, j in zip(k.colour(a), k.colour(b)))
def wish(s, **usual): return {**usual, **(s.q.get("note") or {})}
def pop(f, at, over=8): return max(0.0, back((f - at) / over)) if f >= at else 0.0

# ---------- drawing in depth ----------
def _pix(k, pts): P = k.M @ np.array([[p[0] for p in pts], [p[1] for p in pts], [1] * len(pts)], float); return P[:2].T
def _area(k, P): a = np.maximum(np.floor(P.min(0)).astype(int) - 1, 0); b = np.minimum(np.ceil(P.max(0)).astype(int) + 2, [k.w, k.h]); return (*a, *b) if (b > a).all() else None
def poly(k, pts, colour, alpha=1.0):
    """a filled shape through any points"""
    P = _pix(k, pts); r = _area(k, P)
    if not r: return
    x0, y0, x1, y1 = r; n = 3; im = Image.new("L", ((x1 - x0) * n, (y1 - y0) * n)); ImageDraw.Draw(im).polygon([((x - x0) * n, (y - y0) * n) for x, y in P], fill=255)
    k._lay(x0, y0, np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255, colour, alpha)
def quad(k, im, pts, colour, alpha=1.0):
    """a mask laid on four points (top left, top right, bottom right, bottom left): letters on a tilted sheet"""
    P = _pix(k, pts); r = _area(k, P)
    if not r or im.width < 2 or im.height < 2: return
    x0, y0, x1, y1 = r; w, h = im.size; A, b = [], []
    for (x, y), (u, v) in zip(P - [x0, y0], [(0, 0), (w, 0), (w, h), (0, h)]): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    try: c = np.linalg.solve(np.array(A, float), np.array(b, float))
    except np.linalg.LinAlgError: return
    m = im.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, tuple(c), Image.BICUBIC); k._lay(x0, y0, np.asarray(m, np.float32) / 255, colour, alpha)
def letters_on(k, text, place, w, h, colour, part=(0, 0, 1, 1), fit=(.8, .5), font=None):
    """a text in the middle of a sheet w x h; place(u, v) says where a point of the sheet (0 to 1) lies in the picture; only the part of the sheet named is drawn"""
    if not text: return
    K = tool(k); name = font or k.look["font"]; l, t, r, b = K.ink(text, name, -.01); px = min(w * fit[0] / (r - l), h * fit[1] / (b - t)); im, ox, oy = K.sprite(text, name, -.01, 420); z = px / 420; W, H = im.width * z / w, im.height * z / h
    u0, v0 = .5 - ((l + r) / 2 * 420 + ox) * z / w, .5 - ((t + b) / 2 * 420 + oy) * z / h; a, c = max(u0, part[0]), max(v0, part[1]); d, e = min(u0 + W, part[2]), min(v0 + H, part[3])
    if d <= a or e <= c: return
    q = [round((a - u0) / W * im.width), round((c - v0) / H * im.height), round((d - u0) / W * im.width), round((e - v0) / H * im.height)]; quad(k, im.crop(q), [place(a, c), place(d, c), place(d, e), place(a, e)], colour)

# ---------- 1. THE HERO: a sheet with a word on it that folds in half, again and again, and gets thicker ----------
def fold_sheet(k, f, s):
    """note: faces [[word, moment], ...]: the first stands from the start, each next one is on the back of the flap that comes over at its moment.
    x, y the middle, box [w, h] the room it may take, sheet [w, h] and mm (its thickness) in millimetres: the thickness is TRUE from the 5th fold on."""
    n = wish(s, faces=[["fold", "start"]], x=540, y=860, box=[760, 900], sheet=[210, 297], mm=.1, over=11, zoom=10, paper="#F2EEE6", edge="#B9B1A0", line="#6E685B", ink="ink", least=5, first=0)
    F = [(w, s.at(m)) for w, m in n["faces"]]; w, h = n["sheet"]; L = 1; bx, by = n["box"]; size = lambda w, h: min(bx / w, by / h); S = size(w, h); cx = cy = 0.0; done = 0
    for i in range(n["first"]): (w, h) = (w, h / 2) if h >= w else (w / 2, h); L *= 2
    S = size(w, h); p = 0
    for i, (word, at) in enumerate(F[1:]):                                       # folds that are over, or going on
        if f < at: break
        p = clamp((f - at) / n["over"]); z = soft((f - at - n["over"] * .55) / n["zoom"]); lying = h >= w; w2, h2 = (w, h / 2) if lying else (w / 2, h); S += (size(w2, h2) - S) * z
        if p < 1: cx, cy = cx + (0 if lying else -w / 4 * z), cy + (-h / 4 * z if lying else 0); break
        cx, cy = cx + (0 if lying else -w / 4 * z), cy + (-h / 4 * z if lying else 0); X, Y = (0, -h / 4) if lying else (-w / 4, 0); w, h = w2, h2; L *= 2; done += 1; cx -= X; cy -= Y; p = 0
    thick = lambda L: max(L * n["mm"] * S * .62, min(L, 8) * n["least"]); Tn = thick(L); x0, y0 = n["x"] - (w / 2 + cx) * S, n["y"] - (h / 2 + cy) * S; Wp, Hp = w * S, h * S; flap = p > 0; lying = h >= w
    bw, bh = (Wp, Hp / 2) if flap and lying else (Wp / 2, Hp) if flap else (Wp, Hp); y0 -= Tn * .5
    def slab(x, y, bw, T, L):
        poly(k, [(x, y - 1), (x + bw, y - 1), (x + bw, y + T), (x, y + T)], n["edge"]); m = min(L, max(1, int(T / 11)))
        for j in range(1, m): k.line(x, y + T * j / m, x + bw, y + T * j / m, 2.4, n["line"], round=False)
    k.rect(x0 + bw / 2, y0 + bh + Tn + 14, bw * .96, 26, "#000000", alpha=.35, round=13)
    slab(x0, y0 + bh, bw, Tn, L); poly(k, [(x0, y0), (x0 + bw, y0), (x0 + bw, y0 + bh), (x0, y0 + bh)], n["paper"]); flat = lambda u, v: (x0 + u * Wp, y0 + v * Hp); letters_on(k, F[done][0].upper(), flat, Wp, Hp, n["ink"], (0, 0, bw / Wp, bh / Hp))
    if not flap: return
    a = math.pi * (soft(p) * .35 + into(p) * .65); d = bh if lying else bw; D = d * 3.4; lift = Tn * soft((a / math.pi - .5) * 2)
    def turn(u, q):                                                             # q = how far from the crease, u = along it
        z = q * d * math.sin(a); m = D / (D - z)
        if lying: return x0 + Wp / 2 + (u - .5) * Wp * m, y0 + bh + q * d * math.cos(a) * m - z * .25 - lift
        return x0 + bw + q * d * math.cos(a) * m, y0 + Hp / 2 + (u - .5) * Hp * m - z * .25 - lift
    pts = [turn(0, 0), turn(1, 0), turn(1, 1), turn(0, 1)]; dark = .32 * math.sin(a); face = mix(k, n["paper"], "#000000", dark); over = a > math.pi / 2; steps = max(1, int(Tn / 6))
    side = lambda d: [(x, y + d * (1 if over else abs(math.cos(a)))) for x, y in pts]; m = min(L, max(1, int(Tn / 11)))
    for j in range(steps, 0, -1): poly(k, side(Tn * j / steps), n["edge"])
    for j in range(1, m): q = side(Tn * j / m); u = q if lying else [q[1], q[2], q[2], q[1]]; e = (q[0], q[1]) if lying and over else (q[3], q[2]) if lying else (q[1], q[2]); k.line(*e[0], *e[1], 2.4, n["line"], round=False)
    poly(k, pts, face); ink = mix(k, n["ink"], n["paper"], 0)
    if not over: letters_on(k, F[done][0].upper(), (lambda u, v: turn(u, (v - .5) * 2)) if lying else (lambda u, v: turn(v, (u - .5) * 2)), Wp, Hp, ink, (0, .5, 1, 1) if lying else (.5, 0, 1, 1))
    else: letters_on(k, F[done + 1][0].upper(), (lambda u, v: turn(u, 1 - v)) if lying else (lambda u, v: turn(v, 1 - u)), bw, bh, ink)

# ---------- 2. a word whose letters are as thick as you say ----------
def thick_word(k, f, s):
    """note: word, at [moments]: its depth doubles at each; first = the depth before, colour of the side. The word itself is the tool's own (it lies on top)"""
    n = wish(s, word="thick", at=["thick+4"], first=6, over=6, colour="#8E1F0E", to=[.35, 1]); t = s.key(n["word"]); d = 0 if f < t.born + 3 else n["first"] * out((f - t.born - 3) / 4); step = 3
    for i, m in enumerate(n["at"]): d += n["first"] * 2 ** i * back((f - s.at(m)) / n["over"]) if f >= s.at(m) else 0
    for j in range(int(d / step), 0, -1): k.text(t.text, t.x + n["to"][0] * j * step, t.y + n["to"][1] * j * step, t.px, mix(k, n["colour"], "#000000", .35 * j * step / max(d, 1)), t.font)

# ---------- 3. doubling: the whole pile is copied and set on itself; the camera steps back when it does not fit ----------
def double_pile(k, f, s):
    """note: at [moments], x, base (y of the floor), w and t (one sheet), top = the tallest it may look, count = the number on it"""
    n = wish(s, at=[], x=540, base=1400, w=560, t=34, top=800, over=9, count=True, paper="accent", line="paper", ink="ink"); A = [s.at(a) for a in n["at"]]; N = 1; z = 1.0; fly = None
    for i, a in enumerate(A):
        if f < a: break
        v = min(n["over"], A[i + 1] - a) if i + 1 < len(A) else n["over"]; z += (min(1, n["top"] / (2 * N * n["t"])) - z) * soft((f - a) / v * 2.2)
        if f >= a + v: N *= 2
        else: fly = (f - a) / v
    x, w, t = n["x"], n["w"] * max(z, .16), n["t"] * z
    def pile(y, N):                                                             # y = its lower edge
        H = N * t; g = min(5, t * .18); k.rect(x, y - H / 2, w, H - g, n["paper"])
        if t > 5:
            for j in range(1, N): k.line(x - w / 2 - 1, y - j * t, x + w / 2 + 1, y - j * t, g, s.ground, round=False)
    pile(n["base"], N); top = n["base"] - N * t
    if fly is not None: p = fly; y = top - math.sin(math.pi * min(1, p)) * 90 * (1 - p * .3) + N * t * (1 - out(p * 1.1)); pile(y, N); top = y - N * t
    if n["count"]: v = N * 2 if fly is not None and fly > .45 else N; b = pop(f, A[min(len(A) - 1, int(math.log2(v)) - 1)] + n["over"] * .45, 7) if v > 1 else 1; k.text(f"{v:,}", x, top - 110, 190 * (.7 + .3 * b), n["ink"])

# ---------- 4. doubling with words: one word becomes 2, 4, 8 ... until they are the whole picture ----------
def double_words(k, f, s):
    """note: word, at [moments], first [x, y, w, h] = the room of the first word, all = the room of the last (the whole picture)"""
    n = wish(s, word="fold", at=[], first=[540, 960, 860, 500], all=[540, 960, 1080, 1920], over=7, colour="accent", other=None); A = [s.at(a) for a in n["at"]]; m = sum(f >= a for a in A); q = soft(m and (f - A[m - 1]) / n["over"]) if m else 1
    K = tool(k); name = k.look["font"]; W = n["word"].upper(); l, t, rr, b = K.ink(W, name, -.01); size = lambda c, r, g: min(g[2] / c * .93 / (rr - l), g[3] / r * .82 / (b - t))
    def cells(m):                                                               # each doubling cuts the room of a word where the letters stay larger
        c = r = 1; g = [a + (b - a) * min(1, m / max(1, min(3, len(A)))) for a, b in zip(n["first"], n["all"])]
        for _ in range(m): (c, r) = (c, r * 2) if size(c, r * 2, n["all"]) >= size(c * 2, r, n["all"]) else (c * 2, r)
        return c, r, g
    c, r, g = cells(m); C, R, G = cells(m - 1) if m else (c, r, g); px = size(C, R, G) + (size(c, r, g) - size(C, R, G)) * q
    at = lambda i, j, c, r, g: (g[0] + ((i + .5) / c - .5) * g[2], g[1] + ((j + .5) / r - .5) * g[3])
    new = lambda i, j: m and (i % 2 if c > C else j % 2)                          # the copies are born in the other colour and turn into the first
    for i, j in sorted(((i, j) for i in range(c) for j in range(r)), key=lambda v: not new(*v)): a, z = at(i * C // c, j * R // r, C, R, G), at(i, j, c, r, g); k.text(W, a[0] + (z[0] - a[0]) * q, a[1] + (z[1] - a[1]) * q, px, mix(k, n["other"], n["colour"], q) if new(i, j) and n["other"] else n["colour"])

# ---------- 5. giving up: the letters let go one after the other, drop and lie ----------
def give_up(k, f, s):
    """note: words [..], at, floor (y), every (frames between letters), turn = how far they tip. Hide the words from `at` on with the act fade"""
    n = wish(s, words=[], at="start", floor=1400, every=2, over=15, tilt=80); K = tool(k); at = s.at(n["at"]); i = 0
    if f < at: return
    for w in n["words"]:
        t = s.key(w); xs, _ = K.places(t.text, t.font, t.track); l, _, r, _ = K.ink(t.text, t.font, t.track)
        for c, x in zip(t.text, xs):
            a, b, d, e = K.ink(c, t.font, 0); cx = t.x + (x / 200 + (a + d) / 2 - (l + r) / 2) * t.px; cy = t.y; v = math.sin(i * 12.9 + 4); g = n["tilt"] * (.35 + .65 * abs(v)) * (1 if v > 0 else -1); q = max(0, f - at - i * n["every"]) / n["over"]; sag = soft(q * 2.2) * 9 * (1 if v > 0 else -1)
            p = clamp(q - .35) / .65 if q > .35 else 0; fall = K.EASE["bounce"](clamp(p)) if p < 1 else 1; gr = math.radians(g); half = (abs((d - a) * math.sin(gr)) + abs((e - b) * math.cos(gr))) / 2 * t.px; k.text(c, cx + g * .5 * fall, cy + (n["floor"] - half - cy) * fall, t.px, k.colour(t.colour), t.font, turn=sag + (g - sag) * out(p * 1.3)); i += 1

# ---------- 6. nothing, nothing ... everything: a level that really doubles ----------
def level(k, f, s):
    """note: at [moments]; the filled part of the picture is 1 at the last of them, half at the one before, a quarter before that ..."""
    n = wish(s, at=[], over=5, colour="accent", height=1920); A = [s.at(a) for a in n["at"]]; v = 0
    for i, a in enumerate(A):
        if f >= a: v += (2.0 ** (i + 1 - len(A)) - v) * out((f - a + 1) / n["over"])
    h = n["height"] * v; k.rect(540, 1920 - h / 2, 1090, h, n["colour"]) if h > .5 else None

# ---------- 7. passing something: the hero climbs, the world runs down past it ----------
def climb(k, f, s):
    """note: at [[value, moment], ...] = where the hero is; marks [[value, name, "line" or "disc"], ...]; step = points per 1 of the value; the hero shows its value"""
    n = wish(s, at=[], marks=[], step=120, y=760, x=300, w=330, over=22, ink="paper", soft="soft", colour="accent", text="{:.0f}", near=None); v = n["at"][0][0]
    for (a, m) in n["at"][1:]: v += (a - v) * soft((f - s.at(m)) / n["over"])
    if n["near"]: n["step"] += (n["near"][0] - n["step"]) * soft((f - s.at(n["near"][1])) / 16)      # near [points per 1, moment]: the camera comes nearer, a small lead becomes a clear one
    y = lambda m: n["y"] - (m - v) * n["step"]
    for m, name, how in n["marks"]:
        Y = y(m); done = clamp((v - m) * 3)
        if -500 < Y < 2400:
            if how == "disc": k.circle(780, Y, 210, n["ink"], 1 - .45 * done); k.text(name, 780, Y, 92, s.ground)
            else: k.line(n["x"] + n["w"] / 2 + 30, Y, 950, Y, 8, n["soft"], round=False); L = name.split("|"); [k.text(a, 720, Y + 62 + 74 * j, 66, n["ink"], alpha=1 - .4 * done) for j, a in enumerate(L)]
    k.rect(n["x"], (n["y"] + 2100) / 2, n["w"], 2100 - n["y"], n["colour"])
    j = math.ceil((n["y"] - 2100) / n["step"] + v)
    j = math.ceil(j)
    while y(j) > n["y"] + 8: k.line(n["x"] - n["w"] / 2, y(j), n["x"] + n["w"] / 2, y(j), 5, s.ground, round=False) if y(j) < 2000 else None; j += 1
    k.text(n["text"].format(v), n["x"], n["y"] - 120, 230, n["ink"])

# ---------- 8. nearly falling, and getting up again: a word that tips over its own foot ----------
def tip(k, f, s):
    """note: word, at = it starts to tip, up = it catches itself, far = degrees. Hide the word with the act fade"""
    n = wish(s, word="", at="start", up=None, far=34, over=16, back=9); t = s.key(n["word"]); a = s.at(n["at"]); b = s.at(n["up"]) if n["up"] else 1e9
    if f < t.born: return
    g = n["far"] * into((f - a) / n["over"]); g += 1.6 * math.sin(f * 1.9) if a + n["over"] <= f < b else 0
    if f >= b: q = (f - b) / n["back"]; g = n["far"] * (1 - out(q)) - 6 * math.sin(math.pi * clamp((q - .55) / 1.1)) if q < 1.7 else 0
    side = 1 if g >= 0 else -1; fx, fy = t.x + side * t.w / 2, t.y + t.h / 2; r = math.radians(g); dx, dy = t.x - fx, t.y - fy; e = pop(f, t.born, 7); k.text(t.text, fx + dx * math.cos(r) - dy * math.sin(r), fy + dx * math.sin(r) + dy * math.cos(r), t.px * (.72 + .28 * e), k.colour(t.colour), t.font, turn=g)

# ---------- 9. the bare letters fold: the lower half comes up over the upper half, twice as thick ----------
def fold_word(k, f, s):
    """note: word, at, over, back = the colour of the back, thick = depth of one layer. Hide the word with the act fade from the start"""
    n = wish(s, word="fold", at="fold+8", over=10, back="#8E1F0E", side="#5E1409", thick=16); t = s.key(n["word"]); a = s.at(n["at"])
    if f < t.born: return
    K = tool(k); e = .72 + .28 * pop(f, t.born, 7); p = clamp((f - a) / n["over"]); g = math.pi * (soft(p) * .35 + into(p) * .65); w, h = t.w * e, t.h * e; x0, y0 = t.x - w / 2, t.y - h / 2; im, ox, oy = K.sprite(t.text, t.font, t.track, 420); m = 6; W, H = im.size; up, low = im.crop((0, 0, W, H // 2)), im.crop((0, H // 2, W, H)); sink = h / 4 * soft((f - a - n["over"] * .6) / 8); y0 += sink
    flat = lambda ya, yb: [(x0, ya), (x0 + w, ya), (x0 + w, yb), (x0, yb)]; mid = y0 + h / 2; deep = n["thick"] * (1 + soft(p * 2 - 1))
    for d in range(int(deep), 0, -3): quad(k, up, [(x + d * .3, y + d) for x, y in flat(y0, mid)], n["side"]); p == 0 and quad(k, low, [(x + d * .3, y + d) for x, y in flat(mid, y0 + h)], n["side"])
    quad(k, up, flat(y0, mid), t.colour); D = h * 2.2; z = h / 2 * math.sin(g); q = D / (D - z); Y = mid + h / 2 * math.cos(g) * q - z * .2; c = x0 + w / 2; pts = [(x0, mid), (x0 + w, mid), (c + w / 2 * q, Y), (c - w / 2 * q, Y)]; quad(k, low, pts, mix(k, t.colour, "#000000", .35 * math.sin(g)) if g < math.pi / 2 else mix(k, n["back"], "#000000", .35 * math.sin(g)))

# ---------- 10. a burst: copies of a word leave it upwards and downwards and stay as a wall ----------
def burst(k, f, s):
    """note: word, at, n = how many to each side, every = frames between them, colours of the copies in turn"""
    n = wish(s, word="everything", at=None, n=8, every=2, over=5, colours=["#FF8A6B", "#B82A12"]); t = s.key(n["word"]); a = s.at(n["at"] or f"{n['word']}+3")
    for i in range(1, n["n"] + 1):
        p = (f - a - n["every"] * (i - 1)) / n["over"]
        if p > 0: p = out(p); [k.text(t.text, t.x, t.y + g * t.h * 1.32 * (i - 1 + p), t.px, n["colours"][i % len(n["colours"])], t.font, alpha=min(1, p * 2)) for g in (-1, 1)]
