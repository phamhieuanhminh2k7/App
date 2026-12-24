# THE LIBRARY OF SMALL PICTURES, drawn once (Sonnet), with settings. A picture lives in a box code keeps free in the word stack, so it can never lie on a word.
# A screen says "paint": "picture", "note": {"piece", "labels", "on": [words], "accent", ...}. Every moment is a spoken word.
import math, os, sys, importlib.util
_s = importlib.util.spec_from_file_location("ready_p", "research/kinds by skill/words on screen/tool/paints.py"); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
clamp, soft, out, back, mix = P.clamp, P.soft, P.out, P.back, P.mix

class C:                                                                        # what a piece gets: the box, the colours, the moments
    def __init__(c, k, f, s, n):
        t = next(t for t in s.things if t.kind == "space" and t.id == "pic")
        c.k, c.f, c.s, c.n = k, f, s, n; c.x, c.y, c.w, c.h = t.x, t.y, min(t.w, 860), t.h; c.u = c.h / 500
        c.g, c.ink, c.ac = s.ground, s.text, n.get("accent") or s.text; c.soft = mix(k, c.g, c.ink, .28); c.labels = [str(v).upper() for v in n.get("labels", [])]
        c.t0 = s.t0; c.on = []
        for w in n.get("on", []):
            try: c.on.append(s.at(w))
            except Exception: pass
    def m(c, i, d=None):                                                        # the i-th moment (a spoken word), else spread over the screen
        if i < len(c.on): return c.on[i]
        return c.t0 + d if d is not None else c.t0 + (c.s.t1 - c.t0) * (i + 1) // 4
    def p(c, at, over=9): return clamp((c.f - at) / over)
    def text(c, t, x, y, size, colour, maxw=None, turn=0, alpha=1.0):
        if not t or alpha <= .01: return
        K = P.tool(c.k); l, _, r, _ = K.ink(t, c.k.look["font"], -.01)
        if maxw: size = min(size, maxw / max(.1, r - l))
        c.k.text(t, x, y, size, colour, turn=turn, alpha=alpha)
    def poly(c, pts, colour, alpha=1.0): P.poly(c.k, pts, colour, alpha)
    def label(c, i, x, y, size=54, colour=None, maxw=360):
        if i < len(c.labels): c.text(c.labels[i], x, y, size * c.u, colour or c.ink, maxw)

def night_sky(c):
    """a crescent moon among stars; on 1st word the moon swells, on 2nd it is struck out"""
    k, u = c.k, c.u; R = 150 * u * back(c.p(c.t0, 12)); R *= 1 + .12 * math.sin(math.pi * c.p(c.m(0, 8), 12))
    for i in range(22):
        sx, sy = c.x - c.w / 2 + (i * 397 + 71) % int(c.w), c.y - c.h / 2 + (i * 233 + 31) % max(1, int(c.h)); r = (3 + i % 4) * u
        if abs(sx - c.x) > 190 * u or abs(sy - c.y) > 190 * u: k.circle(sx, sy, r * (.6 + .4 * math.sin(c.f / 5 + i)) , c.ink, clamp((c.f - c.t0 - i) / 6))
    k.circle(c.x, c.y, R, c.ac); k.circle(c.x + R * .48, c.y - R * .28, R * .9, c.g)
    if len(c.on) > 1: k.line(c.x - 210 * u, c.y + 170 * u, c.x + 210 * u, c.y - 170 * u, 30 * u, c.ink, out(c.p(c.on[1] + 3, 8)))

def pages(c):
    """a heap of pages that grows up to a ceiling (1st word = grows, 2nd = the ceiling line flashes); n_piles 2 or 3 = the heap splits apart on the 2nd word; labels name the piles"""
    k, u = c.k, c.u; a = c.m(0, 3); piles = int(c.n.get("piles", 1)); n = 14; base = c.y + c.h / 2 - 50 * u; q = soft(c.p(c.m(1, 20), 12)) if piles > 1 else 0
    for j in range(piles if q > 0 else 1):
        px = c.x + (j - (piles - 1) / 2) * 290 * u * q; per = n // piles if q > 0 else n
        for i in range(per):
            p = out((c.f - a - i * 1.6) / 6)
            if p <= 0: continue
            y = base - i * 27 * u - (1 - p) * 90 * u; dx = 16 * u * math.sin(i * 2.7 + j)
            k.rect(px + dx, y, 250 * u * (1 if piles == 1 or q < 1 else .9), 20 * u, c.ac if i == per - 1 else c.ink, alpha=clamp(p * 2), round=3)
        if q > .9: c.label(j, px, base + 36 * u, 48, c.ink, 270 * u)
    if piles == 1:
        y = c.y - c.h / 2 + 22 * u; k.line(c.x - 300 * u, y, c.x + 300 * u, y, 14 * u, c.ac, out(c.p(c.m(1, 20), 7)))
        c.label(0, c.x + 260 * u, base - 140 * u, 60, c.ac, 260 * u)

def book(c):
    """an open book; its lines blur on the 1st word; it closes on the 2nd word; opens again on the 3rd"""
    k, u = c.k, c.u; blur = out(c.p(c.m(0, 14), 12)) if c.n.get("blur") else 0; shut = 0.0
    if c.n.get("close") and len(c.on) > 0:
        i = len(c.on) - 1 if not c.n.get("reopen") else max(0, len(c.on) - 2); shut = soft(c.p(c.on[i], 9))
        if c.n.get("reopen") and len(c.on) > 1: shut *= 1 - soft(c.p(c.on[-1], 9))
    W, H = 320 * u, 360 * u; y = c.y; pop = back(c.p(c.t0, 10))
    W *= pop; H *= pop
    k.rect(c.x + (W / 2 if shut > .99 else 0) * 0, y + 8 * u, 2 * W * (1 - shut) + W * shut + 30 * u, H + 34 * u, c.ac, round=18 * u)
    if shut < .99:
        for side in (-1, 1):
            w = W * (1 - shut) + W / 2 * shut; cx = c.x + side * w / 2
            k.rect(cx, y, w - 8 * u, H, c.ink, round=10 * u)
            for i in range(8):
                ly = y - H / 2 + 45 * u + i * 38 * u * pop; lw = (w - 60 * u) * (.95 - .25 * ((i * 3 + side) % 3 == 0))
                if blur < .5: k.rect(cx, ly, lw, 11 * u, c.g, alpha=1 - blur)
                if blur > 0:
                    for d in (-2, -1, 1, 2): k.rect(cx + d * 14 * u * blur, ly + d * 7 * u * blur, lw, 16 * u, c.g, alpha=.22 * blur)
        k.line(c.x, y - H / 2, c.x, y + H / 2, 6 * u, c.g)
    else: k.rect(c.x, y, W, H, c.ac, round=14 * u); k.rect(c.x - W / 2 + 34 * u, y, 14 * u, H, c.g); c.label(0, c.x + 20 * u, y, 66, c.g, W * .7)
    if c.labels and shut <= .99: c.label(0, c.x, y - H / 2 - 40 * u, 52, c.ink, 500 * u)

def leak(c):
    """a jar that is full and leaks: drops fall and the level sinks from the 1st word on; labels[0] written on it"""
    k, u = c.k, c.u; a = c.m(0, 10); W, H = 300 * u, 330 * u; top = c.y - c.h / 2 + 40 * u; bot = top + H; lvl = 1 - .85 * soft(c.p(a, 40))
    k.rect(c.x, bot - (H - 30 * u) * lvl / 2 - 14 * u, W - 34 * u, (H - 30 * u) * lvl, c.ac, round=14 * u)
    for x0, y0, x1, y1 in ((c.x - W / 2, top, c.x - W / 2, bot), (c.x - W / 2, bot, c.x + W / 2, bot), (c.x + W / 2, bot, c.x + W / 2, top)): k.line(x0, y0, x1, y1, 16 * u, c.ink, out(c.p(c.t0, 9)))
    if c.f >= a:
        k.circle(c.x + W / 2, bot - 46 * u, 17 * u, c.g)
        for i in range(5):
            q = ((c.f - a) / 16 + i / 5) % 1
            if c.f - a > i * 3: k.circle(c.x + W / 2 + 25 * u + 80 * u * q, bot - 46 * u + 130 * u * q * q, 15 * u * (1 - q * .4), c.ac)
    c.label(0, c.x, top + 70 * u, 62, c.ink, W * .8)

def cards(c):
    """2 or 3 cards in a row, each with its own short label, each arrives on the next word given"""
    k, u = c.k, c.u; n = max(1, min(3, len(c.labels) or 3)); W = min(250 * u, (c.w - 40) / n - 20)
    for i in range(n):
        p = back(c.p(c.m(i, 5 + 7 * i), 9))
        if p <= 0: continue
        x = c.x + (i - (n - 1) / 2) * (W + 30 * u); t = (i - (n - 1) / 2) * 6; y = c.y + abs(i - (n - 1) / 2) * 18 * u
        k.rect(x + 10 * u, y + 14 * u, W * p, 320 * u * p, "#000000", turn=t, alpha=.25, round=18 * u); k.rect(x, y, W * p, 320 * u * p, c.ink, turn=t, round=18 * u)
        k.rect(x, y - 110 * u * p, W * .6 * p, 14 * u, c.ac, turn=t)
        if i < len(c.labels): c.text(c.labels[i], x, y + 20 * u, 110 * u * p, c.g, W * .82, turn=t)

def days(c):
    """calendar squares; each word given fills the next square; labels under the filled squares; n = how many squares"""
    k, u = c.k, c.u; n = max(2, min(7, int(c.n.get("n", 3)))); W = min(230 * u, (c.w - 16 * n) / n); fill = max(1, min(n, int(c.n.get("fill", n))))
    for i in range(n):
        p = back(c.p(c.t0 + 2 * i, 8)); x = c.x + (i - (n - 1) / 2) * (W + 18); y = c.y
        if p <= 0: continue
        k.rect(x, y, W * p, 250 * u * p, c.soft, round=18 * u); k.rect(x, y - 98 * u * p, W * p, 54 * u * p, c.ink, round=12 * u)
        if i < fill:
            at = c.m(i, 8 + 8 * i); q = back(c.p(at, 9))
            if q > 0: k.circle(x, y + 30 * u, min(W * .36, 74 * u) * q, c.ac); k.line(x - 34 * u, y + 30 * u, x - 8 * u, y + 56 * u, 15 * u, c.g, out(c.p(at + 3, 5))); k.line(x - 8 * u, y + 56 * u, x + 40 * u, y + 4 * u, 15 * u, c.g, out(c.p(at + 8, 5)))
        c.label(i, x, y + 160 * u, 50, c.ink, W)

def blocks(c):
    """named blocks side by side, TRUE heights from values (percent); each rises on its word. values [37, 47], labels their names"""
    k, u = c.k, c.u; V = [float(v) for v in c.n.get("values", [1])][:3] or [1]; n = len(V); W = min(270 * u, (c.w - 60) / n); top = max(max(V), 50.0); base = c.y + c.h / 2 - 78 * u
    for i, v in enumerate(V):
        x = c.x + (i - (n - 1) / 2) * (W + 70 * u); late = n - len(c.on); p = out(c.p(c.on[i - late] if i >= late and c.on else c.t0 + 3, 14))       # fewer words than blocks: the earlier ones already stand, the newest waits for its word
        H = 330 * u * v / top * p
        k.line(x - W / 2 - 14, base + 6, x + W / 2 + 14, base + 6, 10 * u, c.ink)
        if H > 2:
            k.rect(x, base - H / 2, W, H, c.ac if i == n - 1 else c.ink); c.poly([(x - W / 2, base - H), (x - W / 2 + 34 * u, base - H - 30 * u), (x + W / 2 + 34 * u, base - H - 30 * u), (x + W / 2, base - H)], mix(k, c.ac if i == n - 1 else c.ink, c.g, .35))
            if c.n.get("percent"): c.text(f"{v * p:.0f}%", x, base - H / 2, 100 * u, c.g, W * .8)
        c.label(i, x, base + 48 * u, 52, c.ink, W + 50 * u)

def split_up(c):
    """one big block breaks on the 1st word into several small ones spread along a line (learning spread out); labels[0] under it before, labels[1] after"""
    k, u = c.k, c.u; q = soft(c.p(c.m(0, 14), 14)); n = 4; p = back(c.p(c.t0, 10))
    for i in range(n):
        x = c.x + (i - 1.5) * (66 * u + 150 * u * q); s = 1 - .25 * q; w = 66 * u * s
        k.rect(x, c.y - 20 * u, (w + 2) * p, 230 * u * s * p, c.ac if q > .5 else c.ink, round=10 * u * q)
    if q > .5: k.line(c.x - 360 * u, c.y + 122 * u, c.x + 360 * u, c.y + 122 * u, 8 * u, c.ink, out(c.p(c.m(0, 14) + 7, 10)))
    if c.labels: c.text(c.labels[min(len(c.labels) - 1, 1 if q > .5 else 0)], c.x, c.y + 185 * u, 70 * u, c.ink, 700 * u)

def sunrise(c):
    """a sun comes up over the horizon on the 1st word (a new day, tomorrow); labels[0] under the horizon"""
    k, u = c.k, c.u; base = c.y + 110 * u; q = out(c.p(c.m(0, 6), 22)); y = base + 120 * u - 190 * u * q; R = 125 * u
    for i in range(9):
        a = math.pi * (1 + i / 8); l = out(c.p(c.m(0, 6) + 8 + i, 7))
        if l > 0: k.line(c.x + math.cos(a) * 160 * u, y + math.sin(a) * 160 * u, c.x + math.cos(a) * (160 + 70 * l) * u, y + math.sin(a) * (160 + 70 * l) * u, 18 * u, c.ac)
    k.circle(c.x, y, R, c.ac); k.rect(c.x, base + 75 * u, c.w, 150 * u, c.g); k.line(c.x - 380 * u, base, c.x + 380 * u, base, 14 * u, c.ink, out(c.p(c.t0, 9)))
    c.label(0, c.x, base + 75 * u, 72, c.ink, 600 * u)

def paper(c):
    """one sheet (a list, an exam, a study) with ruled lines; labels[0] as its title; a big mark on the 1st word: mark "?" , "check", "cross" or a number"""
    k, u = c.k, c.u; p = back(c.p(c.t0, 10)); W, H = 320 * u * p, 420 * u * p; t = -4
    k.rect(c.x + 14 * u, c.y + 18 * u, W, H, "#000000", turn=t, alpha=.25); k.rect(c.x, c.y, W, H, c.ink, turn=t)
    c.text(c.labels[0] if c.labels else "", c.x, c.y - 150 * u, 74 * u * p, c.g, W * .85, turn=t)
    for i in range(6): k.rect(c.x - 20 * u * (i % 2), c.y - 70 * u + i * 45 * u, W * (.75 - .1 * (i % 2)), 12 * u, c.g, turn=t, alpha=.45)
    a = c.m(0, 12); q = back(c.p(a, 9)); mark = str(c.n.get("mark", ""))
    if q > 0 and mark:
        x, y = c.x + 110 * u, c.y + 90 * u; k.circle(x, y, 105 * u * q, c.ac)
        if mark == "check": k.line(x - 55 * u, y, x - 12 * u, y + 45 * u, 24 * u, c.g); k.line(x - 12 * u, y + 45 * u, x + 60 * u, y - 40 * u, 24 * u, c.g, out(c.p(a + 4, 6)))
        elif mark == "cross": k.line(x - 45 * u, y - 45 * u, x + 45 * u, y + 45 * u, 24 * u, c.g); k.line(x + 45 * u, y - 45 * u, x - 45 * u, y + 45 * u, 24 * u, c.g, out(c.p(a + 4, 6)))
        else: c.text(mark, x, y, 150 * u * q, c.g, 160 * u)

def again(c):
    """a ring arrow that goes round on the 1st word (once more, come back, repeat); labels[0] in the middle"""
    k, u = c.k, c.u; q = soft(c.p(c.m(0, 6), 24)); R = 175 * u; end = -90 + 320 * q
    k.ring(c.x, c.y, R, R, 34 * u, c.soft); k.ring(c.x, c.y, R, R, 34 * u, c.ac, part=max(.001, 320 * q / 360), start=-90)
    a = math.radians(end); x, y = c.x + R * math.cos(a), c.y + R * math.sin(a); d = a + math.pi / 2
    if q > .02: c.poly([(x + 55 * u * math.cos(d), y + 55 * u * math.sin(d)), (x + 46 * u * math.cos(a), y + 46 * u * math.sin(a)), (x - 46 * u * math.cos(a), y - 46 * u * math.sin(a))], c.ac)
    c.label(0, c.x, c.y, 100, c.ink, 260 * u)

def many(c):
    """hundreds of small sheets fly in from all sides and gather into one neat field on the 1st word; labels[0] on a plate in front"""
    k, u = c.k, c.u; a = c.m(0, 5)
    for i in range(96):
        p = out((c.f - a - (i % 24) * .5) / 14)
        if p <= 0: continue
        tx, ty = c.x + (i % 16 - 7.5) * 52 * u, c.y + (i // 16 - 2.5) * 72 * u; ang = i * 2.4
        k.rect(tx + math.cos(ang) * 900 * (1 - p), ty + math.sin(ang) * 900 * (1 - p), 36 * u, 52 * u, c.ac if i % 7 == 0 else c.ink, turn=(1 - p) * 180, alpha=clamp(p * 3))
    if c.labels and c.f > a + 16: k.rect(c.x, c.y, 520 * u * back(c.p(a + 16)), 120 * u, c.ac, round=14); c.label(0, c.x, c.y, 80, c.g, 470 * u)

PIECES = {"night_sky": night_sky, "pages": pages, "book": book, "leak": leak, "cards": cards, "days": days, "blocks": blocks, "split_up": split_up, "sunrise": sunrise, "paper": paper, "again": again, "many": many}
def picture(k, f, s):
    n = s.q.get("note") or {}; piece = PIECES.get(n.get("piece"))
    if piece and f >= s.t0: piece(C(k, f, s, n))
