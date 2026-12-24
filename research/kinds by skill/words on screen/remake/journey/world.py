# The world of the film, drawn at true scale: one layer = 20 points, every fold doubles the stack, up to 2^42 layers.
import math, sys, os, importlib.util
import numpy as np
T0 = 20.0
def H(n): return T0 * 2.0 ** n
H42 = H(42); U = H42 * 75 / 1080; X7 = -35 * U                                  # the row of all folds: one step to the side per fold
AIR = H(30) * 100 / 107.374; MOON = H42 * 384400 / 439805
SHEET = (1720.0, 2432.0); LAST = X7 + 5200                                      # where the last sheet stands
def tool(k): return sys.modules[type(k).__module__]
def clamp(t): return max(0.0, min(1.0, t))
def soft(t): t = clamp(t); return t * t * (3 - 2 * t)
def out(t): return 1 - (1 - clamp(t)) ** 3
def back(t): t = clamp(t); return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2
def width(n): return max(1720 / 2 ** min(n, 2), .25 * H(n))
def folds(f, G, s):
    """how many folds the stack has at f; G = [moment, over, folds, ease]"""
    v = 0.0
    for at, over, n, e in G:
        a = s.at(at)
        if f >= a: v += (n - v) * {"soft": soft, "back": back, "out": out}[e]((f - a) / over)
    return v

class Pen:
    """draws in picture points, for a world whose numbers are too large for the tool's own shapes"""
    def __init__(p, k): p.k, p.M = k, k.M.copy(); p.z = p.M[0, 0]; p.X = lambda x: p.M[0, 0] * x + p.M[0, 2]; p.Y = lambda y: p.M[1, 1] * y + p.M[1, 2]
    def box(p, x0, y0, x1, y1, c, alpha=1.0):                                    # in picture points
        k = p.k; x0, x1 = max(x0, -9), min(x1, k.w + 9); y0, y1 = max(y0, -9), min(y1, k.h + 9)
        if x1 <= x0 or y1 <= y0: return
        a, b, c0, d = max(0, int(x0)), min(k.w, math.ceil(x1)), max(0, int(y0)), min(k.h, math.ceil(y1))
        if b <= a or d <= c0: return
        if alpha >= 1 and c0 + 2 < d and a + 2 < b:                              # a full colour: the inside is simply filled, only its edge is mixed
            i0, i1, j0, j1 = max(a, math.ceil(x0)), min(b, int(x1)), max(c0, math.ceil(y0)), min(d, int(y1))
            if i1 - i0 > 8 and j1 - j0 > 8:
                k.a[j0:j1, i0:i1] = k.colour(c)
                if j0 > c0: p.box(x0, y0, x1, j0, c, .99999)
                if j1 < d: p.box(x0, j1, x1, y1, c, .99999)
                if i0 > a: p.box(x0, j0, i0, j1, c, .99999)
                if i1 < b: p.box(i1, j0, x1, j1, c, .99999)
                return
        cov = lambda n0, n1, lo, hi: np.clip(np.minimum(np.arange(n0, n1) + 1, hi) - np.maximum(np.arange(n0, n1), lo), 0, 1).astype(np.float32)
        k._lay(a, c0, cov(c0, d, y0, y1)[:, None] * cov(a, b, x0, x1)[None, :], c, alpha)
    def lines(p, x0, x1, base, top, c):                                          # the layers: every scale has its own, fine ones fade out
        k = p.k; q = k.k; a, b = max(0, int(x0)), min(k.w, math.ceil(x1)); r = np.arange(k.h) + .5; cov = np.zeros(k.h, np.float32)
        if b <= a: return
        for j in range(43):
            sp = T0 * 2 ** j * p.z / q
            if sp < 9: continue
            if sp > 2600: break
            al = clamp((sp - 9) / 12) * (.55 + .25 * clamp((sp - 60) / 200)); w = (1.4 + 1.2 * clamp((sp - 60) / 300)) * q; sp *= q; d = np.abs((base - r) / sp - np.round((base - r) / sp)) * sp
            cov = np.maximum(cov, np.clip(w / 2 + .5 - d, 0, 1) * al * ((r < base - sp * .5) & (r > top + sp * .5)))
        a0 = np.where((r > top) & (r < base), cov, 0).astype(np.float32); k._lay(a, 0, np.repeat(a0[:, None], b - a, 1), c, 1)
    def stack(p, x, n, w, h=None, base=0.0, lines=True, numbers=True, colour="paper", now=99, na=1.0):
        k = p.k; h = H(n) if h is None else h; x0, x1, y0, y1 = p.X(x - w / 2), p.X(x + w / 2), p.Y(base - h), p.Y(base)
        if x1 < 0 or x0 > k.w or y1 < 0 or y0 > k.h: return
        p.box(x0, y0, x1, y1, colour)
        if lines: p.lines(x0, x1, y1, y0, "line")
        if numbers:
            for i in range(4, int(n + .02) + 1):
                px = min(.115 * H(i), .62 * w) * p.z / k.k
                if 9 < px < 2500 and i <= now: k.text(str(i), x, base - H(i) * (h / H(n)) + min(.09 * H(i), .5 * w), px / p.z * k.k, "ink", alpha=na * clamp((px - 9) / 14))

def sheet_words(k, s, place, words, f, W, Hh):
    """words printed on the sheet: they tilt with it"""
    K = tool(k); P = s.pal
    for t, u, v, px, born in words:
        if f < born: continue
        e = 1 if born <= 0 else .75 + .25 * back((f - born) / 6); l, tp, r, b = K.ink(t, k.look["font"], -.01); im, ox, oy = K.sprite(t, k.look["font"], -.01, 420); z = px * e / 420
        x0 = u - ((l + r) / 2 * 420 + ox) * z; y0 = v - ((tp + b) / 2 * 420 + oy) * z; c = [(x0, y0), (x0 + im.width * z, y0), (x0 + im.width * z, y0 + im.height * z), (x0, y0 + im.height * z)]
        P.quad(k, im, [place(a, b) for a, b in c], "ink")

def flat(k, draw):
    """round shapes are drawn in picture points: at 1e-11 the tool's own vanish"""
    M = k.M; k.M = np.eye(3); draw(); k.M = M
_P = None
def paints():
    global _P
    if _P is None: q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tool", "paints.py"); sp = importlib.util.spec_from_file_location("jp", q); _P = importlib.util.module_from_spec(sp); sp.loader.exec_module(_P)
    return _P

def world(k, f, s):
    N = s.q["note"]; s.pal = paints(); p = Pen(k); q = k.k; at = s.at
    # air, night, ground
    air, floor = p.Y(-AIR), p.Y(0.0); p.box(-5, -5, k.w + 5, min(k.h + 5, air + 2), "night"); p.box(-5, air, k.w + 5, k.h + 5, "red")
    # a few stars, at two depths of the world only
    for scale, cx, cy, seed in ((1 / N["k30"], 0, -H(30), 3), (1 / N["k42"], 0, -H42 * .8, 5)):
        rnd = np.random.RandomState(seed); a = clamp(1 - abs(math.log2(max(1e-300, p.z / q * scale))) / 3)
        if a > 0:
            for _ in range(46):
                x, y, r = cx + rnd.uniform(-1300, 1900) * scale, cy + rnd.uniform(-1900, 900) * scale, rnd.uniform(2, 4.5)
                if y < -AIR * 1.02 and -20 < p.X(x) < k.w + 20 and -20 < p.Y(y) < k.h + 20: flat(k, lambda: k.circle(p.X(x), p.Y(y), r * scale * p.z, "paper", .55 * a))
    p.box(-5, floor, k.w + 5, k.h + 5, "ground")
    n = folds(f, N["grow"], s)
    # the sheet that stands, then falls flat
    a0 = at(N["fall"]); fall = clamp((f - a0) / 9) ** 1.8; W, Hh = SHEET
    if fall < 1:
        g = fall * math.pi / 2; c, d = math.cos(g), math.sin(g); D = 5200.0
        def place(u, v):                                                         # u from the middle, v = height over the ground
            m = D / (D + v * d); return u * m, -v * c * m - v * d * .06 * (1 - fall)
        s.pal.poly(k, [place(-W / 2, Hh), place(W / 2, Hh), place(W / 2, 0), place(-W / 2, 0)], s.pal.mix(k, "paper", "#000000", .22 * d))
        sheet_words(k, s, lambda x, y: place(x, -y), [(t, u, v, px, at(b) - 2 if b != "start" else 0) for t, u, v, px, b in N["printed"]], f, W, Hh)
    elif n < 2 or f < at(N["hinge"][1]) + 9:
        # flat, and the two folds seen from the side: the right half swings over to the left
        for i, b in enumerate(N["hinge"]):
            a = at(b)
            if f < a + 9 or i == 1: break
        L = 2 ** i; w = W / L; h = T0 * L; e = clamp((f - a) / 9)
        if e <= 0: p.stack(0, i, w, h, numbers=False)
        else:
            g = math.pi * (soft(e) * .5 + e ** 2.2 * .5); sl = w / 4 * soft((e - .5) * 2); p.stack(-w / 4 + sl, i, w / 2, h, numbers=False)
            ux, uy = math.cos(g), -math.sin(g); vx, vy = -math.sin(g), -math.cos(g); o = -h if e > .02 else 0; r = w / 2       # the flap: from the hinge outwards, its thickness turns with it
            hx, hy = sl, -h * (e if e < 1 else 1); q0 = [(hx, hy), (hx + ux * r, hy + uy * r), (hx + ux * r - vx * h * -1, hy + uy * r + vy * h * -1 * -1), (hx - vx * h * -1, hy + vy * h)]
            s.pal.poly(k, [(hx, hy), (hx + ux * r, hy + uy * r), (hx + ux * r + math.sin(g) * h * -1, hy + uy * r - abs(math.cos(g)) * h), (hx - math.sin(g) * h, hy - abs(math.cos(g)) * h)], s.pal.mix(k, "paper", "#000000", .18 * math.sin(g)))
    # the row of all folds
    row = at(N["row"])
    if f >= row:
        lab = clamp((f - row - 6) / 8)
        for i in range(1, 42):
            x = -(42 - i) * U
            if not -U < p.X(x) / max(p.z, 1e-300) * 0 + 0 < U: continue
            X = p.X(x)
            if X < -90 * q or X > k.w + 90 * q or p.z * U > 4e3 * q: continue
            e = back((f - row - 2 - (42 - i) * .8) / 9) if f > row + 2 + (42 - i) * .8 else 0; h = max(H(i) * p.z, 3 * q) * e; hot = i == 7 and f >= at(N["speck"]); bw = .8 * U * p.z
            if i == 7: bw = min(bw, 60 * q) * clamp(1 - math.log2(max(1, p.z / q / N["k42g"])) / 2); h = max(h, 9 * q) if hot else h
            p.box(X - bw / 2, floor - h, X + bw / 2, floor, "paper")
            if U * p.z < 160 * q: k.text(str(i), x, 46 / p.z * q, 40 / p.z * q, "paper", alpha=(1 if hot else .6) * lab)
        if U * p.z < 160 * q: k.text("42", 0, 46 / p.z * q, 40 / p.z * q, "paper", alpha=lab)
        r0 = at(N["speck"])
        if f >= r0:
            zz = clamp(1 - math.log2(max(1, p.z / q / N["k42g"])) / 3)
            if zz > 0: flat(k, lambda: k.ring(p.X(X7), p.Y(0), 62 * q, 62 * q, 9 * q, "red", out((f - r0) / 9), alpha=zz))
    # the stack itself
    if n >= 2 or f >= at(N["hinge"][1]) + 9:
        w = width(n); sq = 1.0
        for m, how in N["spring"]:
            a = at(m); t = f - a
            if t >= 0: sq = 1 - .03 * out(t / 4) if how == "press" else 1 + (sq - 1) * 0 + .16 * math.exp(-t / 6) * math.sin(t * .8 + .3) if how == "jump" else sq
        if f >= row: w += (.8 * U - w) * soft((f - row) / 12)
        big = f >= at(N["flood"])
        p.stack(0, n, w * (1.0), H(n) * sq, lines=not big, numbers=not big and f < row + 4, na=1 - clamp((f - at("and") - 2) / 6) * (1 - clamp((f - at("tired") - 14) / 6)))
    if f >= at(N["speck"]) and p.z / q > 1e-4:                                    # the small thing, seen from near: the stack of seven
        p.stack(X7, 7, width(7), H(7))
        x0 = LAST - W / 2; p.box(p.X(LAST - W / 2), p.Y(-Hh), p.X(LAST + W / 2), p.Y(0), "paper")
        c = out((f - at("folding#2") - 8) / 14)                                  # the line where the next fold will be
        for i in range(17):
            if i / 17 < c: p.box(p.X(LAST - W / 2 + W * (i + .2) / 17), p.Y(-Hh / 2) - 3 * q, p.X(LAST - W / 2 + W * (i + .8) / 17), p.Y(-Hh / 2) + 3 * q, "line")
    # on the way down into the small thing the heights of all the folds rush past
    d = at("maybe#2")
    if d - 10 < f < d + 5:
        for i in range(8, 42):
            y = p.Y(-H(i)); 
            if -40 * q < y < floor - 24 * q: p.box(0, y - 2 * q, k.w, y + 2 * q, "paper", .55); k.text(str(i), (800 * q - p.M[0, 2]) / p.z, -H(i) - 60 / p.z * q, 90 / p.z * q, "paper", alpha=.8)
    # Moon
    if p.z / q > 1e-13 and p.z / q < 1e-9:
        r = 190 / N["k42"]; mx = 475 / N["k42"]; fade = 1 - soft((f - row) / 8) if f >= row else 1
        disc = lambda dx, dy, rr, c, a: flat(k, lambda: k.circle(p.X(mx + dx * r), p.Y(-MOON + dy * r), rr * r * p.z, c, a))
        disc(0, 0, 1, "paper", fade); [disc(*v, "line", .55 * fade) for v in ((-.45, .5, .16), (.5, .55, .11), (.62, -.45, .15), (-.62, -.42, .09))]
        g = 1 - clamp((f - at(N["struck_gone"])) / 5)
        for key, text, x, y, px, wd in N["struck"]:
            b = at(key) - 2
            if f < b or g <= 0: continue
            z = p.z / N["k42"]; k.text(text, x, y, px * (.72 + .28 * back((f - b) / 7)) / N["k42"], "paper", alpha=clamp((f - b) / 2) * g)
            c = out((f - b - 8) / 7); X, Y = p.X(x), p.Y(y); h = wd / 2 + 18 * q; h = (wd / 2 + 18) * z
            if c > 0: p.box(X - h, Y - 12 * z, X - h + 2 * h * c, Y + 12 * z, "red", .9999 * g)
    # HANDS: they come down on the stack, and let go letter by letter
    D = N["hands"]; a = at("hands") - 3
    if a <= f < at("the") + 40:
        K = tool(k); xs, _ = K.places("HANDS", k.look["font"], -.01); l, _, r, _ = K.ink("HANDS", k.look["font"], -.01); px = D["px"]; e = out((f - a) / 4); y = D["y"] - (1 - e) * 190; g0 = at("up") - 2
        for i, c in enumerate("HANDS"):
            A, B, C, E = K.ink(c, k.look["font"], 0); cx = (xs[i] / 200 + (A + C) / 2 - (l + r) / 2) * px; t = max(0, f - g0 - [0, 5, 9, 6, 1][i]); side = -1 if i < 2 else 1 if i > 2 else .7
            k.text(c, cx + (side * t * 26 if i != 2 else 0), y + (4.6 * t * t if i != 2 else px * .02 * min(t, 8)), px, "ink", turn=side * min(t * 6, 75) if i != 2 else 9 * math.sin(t * .5))
    # everything: copies above and below
    b = at("everything#2") + 7; e = N["burst"]
    if b <= f < at("so#2") + 8:
        for i in range(1, 8):
            t = out((f - b - (i - 1) * 1.6) / 5)
            if t > 0: [k.text("EVERYTHING.", 0, e["y"] + g * e["step"] * (i - 1 + t), e["px"], "red" if i % 2 else "line", alpha=min(1, t * 2)) for g in (-1, 1)]
