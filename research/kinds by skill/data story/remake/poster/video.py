"""Wealth inequality as posters. python video.py stills | check | verify | film        Every second comes from the words (at), every number from numbers.json."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, ".."); sys.path[:0] = [os.path.join(R, "..", "kit")]
from look import *
from units import person, block, People, slice_, hollow, say
from check import check, still_time
clock, T = Clock(os.path.join(R, "words.json")), Table(os.path.join(R, "numbers.json")); at = clock.at
ID, GU, RE = ({i: T.value(s, i) for i in (1, 2, 3)} for s in ("ideal", "guess", "real")); NAME = T.d["groups"]
HALF, ONE = T.fact("half_now"), T.fact("top1_now"); END = clock.end + 2.6
G, K = 1240, 10.6                                                          # the ground; how high one coin is
BX = {1: (0, 330), 2: (345, 660), 3: (675, 1080)}; MID = {1: 180, 2: 502, 3: 830}
HOT, CREAM, SLATE, BLACK, ICE = (250, 92, 28), (244, 233, 212), (48, 61, 100), (10, 10, 13), (222, 232, 240)
GROUND, DARK, INKL, DIM, SOFTL = (27, 29, 39), (24, 22, 24), (248, 243, 232), (84, 90, 110), (176, 183, 204)
LK = LOOKS["night"]
def pal(bg):
    """(letters, softer letters, middle bar, poorest bar) on this paper"""
    return {CREAM: (DARK, (98, 86, 72), (164, 150, 128), (44, 48, 66)), ICE: (DARK, (74, 86, 100), (140, 154, 170), (44, 48, 66)), SLATE: (INKL, SOFTL, (112, 127, 168), CREAM), BLACK: (INKL, SOFTL, (92, 97, 118), CREAM)}[bg]
def paper(p, bg): p.bg = bg; p.box(-2, -2, W + 2, H + 2, bg)

# ---------- parts ----------
def slab(p, x0, x1, y1, h, c, i=0, a=1):
    """one coin from the side; the stack is not quite straight"""
    j = 3.2 * math.sin(i * 2.4 + 1); p.box(x0 + j, y1 - h, x1 + j, y1, mix(c, (0, 0, 0), .07 * (i % 2)), a, r=min(4, h / 2))
def stack(p, x0, x1, n, c, k=K, base=G, group=None, id=None, moving=False, a=1):
    if group and n > 0: p.log.append({"kind": "box", "what": "bar", "group": group, "id": id, "value": n, "box": (x0, base - n * k, x1, base), "a": a, "moving": moving})
    if a > .5 and n > 0: p.rows.append((base - n * k, base))
    if n > 1: p.box(x0 + 1, base - n * k + 2, x1 - 1, base, mix(c, (0, 0, 0), .3), a)              # between two coins their own shadow, not the paper
    for i in range(math.ceil(n - 1e-6)):
        part = min(1, n - i); slab(p, x0, x1, base - i * k, max(2.5, part * k - (1.6 if k < 14 else 2.4) * min(1, part)), c, i, a)
def ghost(p, i, v, c, a=1, label=True, sides=True, k=K):
    x0, x1 = BX[i]; y = G - v * k; x0, x1 = max(x0, 3), min(x1, W - 3)
    p.dashed((x0, y), (x1, y), c, 6, a, 20, 14)
    if sides: [p.dashed((x, y), (x, G), c, 5, a * .8, 20, 14) for x in (x0 + 3, x1 - 3)]
def big(p, v, size, x, y, c, an="l", a=1, moving=False, unit="", d=None):
    if a < .01: return
    s = say(v) if d is None else f"{v:.{d}f}"; Count(LK, x, y, size, [(0, v)], digits=len(s.split(".")[1]) if "." in s else 0, anchor=an, c=c).draw(p, 0, a); p.log[-1]["moving"] = moving
def go(q, a, b): return tuple(math.exp(mix(math.log(u), math.log(v), q)) if i == 2 else mix(u, v, q) for i, (u, v) in enumerate(zip(a, b)))
def mid_x(v, size, x, an):                                                 # the middle of a number that hangs at x
    w = Count(LK, 0, 0, size, [(0, 0)]).width(say(v)); return x + w / 2 if an == "l" else x - w / 2
def travel(p, v, t, s, place, an, home, c, chome, over=.45, a=1, moving=False, via=None):
    """a huge number; from second s it goes into its bar and stays there. place = (x, y, size), home = (middle x, y, size)"""
    q = ease(t, s, s + over); x, y, z = go(q, (mid_x(v, place[2], place[0], an), place[1], place[2]), home); big(p, v, z, x, y, mix(mix(c, via or c, lin(q, 0, .15)), chome, lin(q, .55, .85)), "m", a, moving or 0 < q < 1)
def title(p, s, c, a=1, size=108, x=62, y=278, room=900):
    while wide(s, size, "din") > room: size -= 1
    p.text(x, y, s, size, c, a, weight="din", role="head")
def small(p, x, y, s, c, a=1, size=48, an="ls", **k): p.text(x, y, s, size, c, a, an, "dinsemi", **k)
def fly(p, t, s, e, n, a, b, ca, cb, over=.42):
    """n coins go from stack a to stack b between s and e. a, b = ((x0, x1), how many lie there before). -> how many have left, how many have landed"""
    left = land = 0; air = []
    for i in range(n):
        u = s + (e - s - over) * i / max(1, n - 1); q = lin(t + 1e-6, u, u + over)
        if q > 0: left += 1
        if q >= 1: land += 1
        elif q > 0: air.append((i, q))
    def draw():
        for i, q in air:
            f = ease(q, 0, 1); (x0, x1), na = a; (z0, z1), nb = b; ya, yb = G - (na - i - 1) * K, G - (nb + i) * K
            slab(p, mix(x0, z0, f), mix(x1, z1, f), mix(ya, yb, f) - 110 * math.sin(math.pi * f), K - 1.6, mix(ca, cb, f), i)
    return left, land, draw
def blind(p, t, s, A, B, over=.5):
    """the new poster comes down like a blind; what stands in both at the same place does not move"""
    if t < s: return A(p, t)
    if t >= s + over: return B(p, t)
    A(p, t); q = Pic(t, dry=p.dry); B(q, t); y = mix(0, G, ease(t, s, s + over)); my = lambda k: (k["box"][1] + k["box"][3]) / 2
    if not p.dry: p.im.paste(q.im.crop((0, 0, W * S, round(y * S))), (0, 0))
    p.log[:] = [k for k in p.log if my(k) >= y] + [{**k, "moving": True} for k in q.log if my(k) < y]; p.rows += q.rows; p.bg = q.bg

# ---------- people of a poster: they come up from behind the ground and go down behind it, never over the words ----------
def group(p, L, up=1.0, a=1, lift=0, swing=None):
    """up 0..1: how far they have come up"""
    if up <= 0 or a < .02: return
    low = max(0, G + 20 - min(q["y"] - q["h"] for q in L)) * (1 - up); p.rows.append((min(q["y"] - q["h"] for q in L) + low - lift, min(G, max(q["y"] for q in L) + low - lift)))
    for i, q in enumerate(L):
        y = q["y"] + low - lift
        if y - q["h"] < G + 4: person(p, q["x"], y, q["h"], q["c"], a, swing(i) if swing else 0, q["g"], i)
def crowd100():
    """a hundred who stand before us: 24 far away, 6 near"""
    L = []; near, far = (30, 33, 50), (212, 198, 172)
    for k, (n, h, y) in enumerate(((24, 95, 450), (20, 114, 535), (17, 135, 635), (14, 165, 750), (11, 210, 890), (8, 285, 1062), (6, 330, 1238))): L += [{"x": 20 + 1040 / n * (i + .5), "y": y, "h": h, "c": mix(far, near, k / 6), "g": "all"} for i in range(n)]
    return L
CROWD, ROW = crowd100(), block(20, 20, 86, 1226, 45, 0, "a", HOT, 86); FORTY = block(40, 20, 92, 1144, 44, 82, "c", CREAM, 74)

# ---------- 1: the cover ----------
close_, ask, wealth = at("not even close"), at("guess", line=1), at("wealth.", line=1)
def cover(p, t):
    paper(p, SLATE); k = ease(t, close_, close_ + .22); q = ease(t, ask, ask + .5)
    if t < close_ + .1: title(p, "Americans guessed: the", INKL, 1 - lin(t, close_, close_ + .1), 100); title(p, f"richest {NAME['1'].split()[-1]} of 100 own", INKL, 1 - lin(t, close_, close_ + .1), 100, y=388)
    else: a = out(t, close_ + .1, close_ + .3); title(p, "Not even close.", INKL, a, 136, y=350 + 24 * (1 - a))
    big(p, GU[1], mix(800, 500, q), mix(510, 285, q), mix(1000, 850, q), mix(HOT, (112, 127, 168), k), "m"); small(p, 510, 1102, "of 100 coins", INKL, 1, 72, "ms")
    a = show(t, ask + .3)                                                     # beside the guess an empty place opens: the truth. On "wealth" the question falls into it
    if a > .01:
        for u, v in (((590, 465), (950, 465)), ((950, 465), (950, 880)), ((950, 880), (590, 880)), ((590, 880), (590, 465))): p.dashed(u, v, SOFTL, 7, a, 22, 15)
        small(p, 285, 965, "their guess", INKL, a, 64, "ms"); small(p, 770, 965, "the truth", INKL, a, 64, "ms")
    b = show(t, wealth - .12, into=.2); p.text(770, 838 - 90 * (1 - b), "?", 460, INKL, b, "ms", "din")
    x = ease(t, close_, close_ + .2)
    if x > 0: p.line([(48, 770), (mix(48, 535, x), mix(770, 570, x))], INKL, 38)
    group(p, ROW)

# ---------- 2, 3: a hundred people, a hundred coins, the ideal ----------
S1, deal = at("Take") - .1, at("deal out"); coin100 = at("one hundred coins", end=False) + .24
ideal, r1, n32, p1, n25 = at("In their ideal"), at("the richest", line=3), at("thirty-two"), at("The poorest", line=3), at("twenty-five")
def cream(p, t):
    paper(p, CREAM); ink, soft, mc, pc = pal(CREAM); H1 = n32 + 1.05
    if t < deal + .45:
        for u, k0, k1 in zip(range(7), (0, 24, 44, 61, 75, 86, 94), (24, 44, 61, 75, 86, 94, 100)): z = S1 + .1 + u * .07; group(p, CROWD[k0:k1], out(t, z, z + .45) * (1 - ease(t, deal - .15, deal + .3)))
    if t < deal + .15: title(p, "Take 100 people", ink, 1 - lin(t, deal, deal + .15)); return
    n = 100 * lin(t, deal + .35, coin100); n = int(n + 1e-6) if n < 100 else 100
    a1, l1, d1 = fly(p, t, r1 + .05, n32, 32, (BX[3], 100), (BX[1], 0), pc, HOT); a2, l2, d2 = fly(p, t, p1 - .25, n25, 43, (BX[3], 68), (BX[2], 0), pc, mc)
    if t < coin100:                                                       # the coins fall on the heap
        for j in range(6): u = (t * 14 + j) % 6; y = mix(-60, G - n * K, u / 6); slab(p, *BX[3], y, K - 1.6, pc, j, .9)
    m = t < n25; stack(p, *BX[3], n - a1 - a2, pc, group="ideal", id=3, moving=m); stack(p, *BX[1], l1, HOT, group="ideal", id=1, moving=t < n32); stack(p, *BX[2], l2, mc, group="ideal", id=2, moving=m)
    d1(); d2(); g = 1 - lin(t, ideal, ideal + .12); s = out(t, deal + .15, deal + .45)
    if g > 0: title(p, "All the wealth", ink, s * g, 100, room=590); title(p, "as coins", ink, s * g, 100, y=388); big(p, max(1, n), 400, 55, 860, pc, "l", s * g, n < 100)
    a = out(t, ideal + .12, ideal + .4); title(p, "Their ideal", ink, a)
    if t < r1 + .3: small(p, 62, 640, "How should the", soft, show(t, ideal + .5, r1 + .2), 72); small(p, 62, 725, "coins be shared?", soft, show(t, ideal + .5, r1 + .2), 72)
    if l1: travel(p, l1, t, H1, (55, 760, 560), "l", (MID[1], G - 32 * K + 128, 140), HOT, DARK, moving=t < n32)
    if t >= n25 - .55: v = 100 - a1 - a2; big(p, v, 560, 965, 740, pc, "r", show(t, n25 - .55, into=.2), t < n25)
    big(p, ID[2], 140, MID[2], G - 43 * K + 128, DARK, "m", show(t, n25, into=.3))

# ---------- 4: the guess ----------
gs, n59, n9 = at("Their guess") + .3, at("fifty-nine"), at("nine", line=4)
def guess(p, t):
    paper(p, SLATE); ink, soft, mc, pc = pal(SLATE); title(p, "Their guess", ink); s = gs + .4
    a1, l1, d1 = fly(p, t, s, n59 - .1, 11, (BX[2], 43), (BX[1], 32), mc, HOT); a2, l2, d2 = fly(p, t, s + .08, n59, 16, (BX[3], 25), (BX[1], 43), pc, HOT); m = t < n59
    for i, v, c in ((1, ID[1] + l1 + l2, HOT), (2, ID[2] - a1, mc), (3, ID[3] - a2, pc)): stack(p, *BX[i], v, c, group="guess", id=i, moving=m)
    d1(); d2()
    if t > s: travel(p, ID[1] + l1 + l2, t, n9 - .75, (365, 805, 560), "l", (MID[1], G - 59 * K + 128, 140), HOT, DARK, via=INKL, a=show(t, n59 - .32, into=.15), moving=m)      # not earlier: a huge 32 under this title would be the ideal's
    big(p, GU[2], 140, MID[2], G - 32 * K + 128, INKL, "m", show(t, n59, into=.3))
    a = show(t, n9 - .28, into=.28); big(p, GU[3], 560, 965, 805 + 40 * (1 - a), pc, "r", a, t < n9)

# ---------- 5: the real count, and the year ----------
now, r2, n84, m2, n15, p2, tog, third = at("Now,"), at("richest", line=6), at("eighty-four"), at("The middle"), at("fifteen."), at("And the poorest"), at("Together,"), at("a third")
those, y01, newest = at("Those numbers"), at("two thousand one"), at("The newest")
def real(p, t):
    paper(p, BLACK); ink, soft, mc, pc = pal(BLACK); q = ease(t, r2 - .45, r2 + .05)
    side = ease(t, tog - .1, tog + .55) * (1 - ease(t, those, those + .6)); X = -1150 * side                            # the camera goes to the last place, and back
    if side < 1:
        a = seen = 1 - lin(side, 0, .3); w = wide("The real ", 108, "din")
        p.text(62, mix(400, 278, q), "The real", mix(230, 108, q), ink, a, weight="din", role="head"); p.text(mix(62, 62 + w, lin(q, 0, .4)), mix(590, 278, lin(q, .4, 1)), "count", mix(230, 108, q), ink, a, weight="din", role="head")
        v1 = GU[1] * ease(t, r2, n84 - .5) + (RE[1] - GU[1]) * ease(t, n84 - .42, n84); v2 = RE[2] * ease(t, n15 - .5, n15); q0 = {**BX}
        for i in (1, 2, 3): BX[i] = (q0[i][0] + X, q0[i][1] + X)
        try:
            for i, v, c in ((1, v1, HOT), (2, v2, mc)): stack(p, *BX[i], v, c, group="real", id=i, moving=t < n15)
            if t >= p2 - .1 and side == 0: stack(p, *BX[3], RE[3], pc, group="real", id=3, moving=t < n15)
            gone = 1 - ease(t, those, those + .3)                                   # with the year the guess leaves the picture
            for i, v in ((1, v1), (2, v2), (3, 0)):
                over_ = v > GU[i]; c = DARK if over_ else soft; y = G - GU[i] * K; ghost(p, i, GU[i], c, gone * (1 - lin(side, .3, .8)), sides=not over_)
                hide = 1 - ease(t, n84 + 1.6, n84 + 1.8) if i == 1 else 1
                if abs(v - GU[i]) * K > 60 or t < r2: small(p, MID[i] + X, y + 58 if i == 1 else y - 18, f"guess {GU[i]:.0f}", c, gone * seen * (1 - show(t, p2 + .1, p2 + .75, .1, .2) if i == 2 else 1), 46, "ms")
        finally: BX.update(q0)
        if v1 > GU[1] * .5: travel(p, round(v1), t, max(m2 + .15, n84 + 1.55), (365, 805, 560), "l", (MID[1] + X, G - 84 * K + 128, 140), HOT, DARK, via=INKL, a=show(t, n84 - .75, into=.15) * seen, moving=t < n84)
        if v2 > .5: travel(p, round(v2), t, p2 + .1, (365, 815, 480), "l", (MID[2] + X, G - 28, 130), INKL, INKL, a=seen, moving=t < n15)
        a = show(t, p2 + .3, tog + .1, .3, .2)
        if a > .01: p.text(830, 830 + 60 * (1 - out(t, p2 + .3, p2 + .6)), "?", 560, pc, a, "ms", "din")
        a = show(t, those + .5)
        if a > .01: small(p, MID[3], G - 26, "0.3", pc, a, 130, "ms")
        a = show(t, y01 - .25, into=.25)
        if a > .01: p.text(370, 800 + 40 * (1 - a), "2001", 296, INKL, a, "ls", "din", role="year")
    if side > 0:                                                              # the thin coin lifts, turns its face, comes close
        x, y, rx = mix(877, 510, side), mix(G - 2, 690, side), mix(200, 330, side); f = ease(side, .25, 1); ry = max(1.6, rx * math.sin(f * math.pi / 2)); fill = RE[3] * ease(t, third - .75, third + .1)
        if not p.dry:
            b = [(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S]; p.d.ellipse(b, fill=mix_i(BLACK, (58, 61, 76), min(1, side * 2))); 
            if fill > .001: p.d.pieslice(b, -90, -90 + 360 * fill, fill=mix_i(pc, pc, 1))
            p.d.ellipse(b, outline=mix_i(pc, pc, 1), width=round(7 * S));
        p.rows.append((y - ry, y + ry)); a = lin(side, .7, 1)
        title(p, "The poorest 40 share", INKL, a, 100, y=270)
        s = show(t, third - .1, into=.2) * lin(side, .93, 1); big(p, RE[3], 230, 352, 735, INKL, "m", s)
        if s > .01: small(p, 358, 815, "of 1 coin", INKL, s, 60, "ms")
        group(p, FORTY, ease(t, tog + .1, tog + .75) * (1 - ease(t, those - .05, those + .35)))
def mix_i(a, b, q): return tuple(round(v) for v in mix(a, b, q))

# ---------- 6: this year ----------
year, split, half, n25_, one, n29, last = at("this year,"), at("people another"), at("The poorer half"), at("two and a half"), at("The single"), at("twenty-nine."), at("The guess", line=9)
K2, SX, HX = 22, (0, 440), (505, 1080); T_YEARS = (2001, 2026)
def v_half(t): return HALF * ease(t, n25_ - .45, n25_)
def v_one(t): return ONE * ease(t, n29 - .95, n29)
n_ = pal(ICE); SPLIT = {"p": block(1, 1, 110, 1222, 56, 64, "p", HOT, 58), "r": block(9, 1, 225, 1222 - 8 * 64, 56, 64, "q", n_[2], 58) + block(40, 4, 370, 1222 - 9 * 64, 56, 64, "r", n_[2], 58), "s": block(50, 5, 686, 1222 - 9 * 64, 56, 64, "s", n_[3], 58)}
WALK = People(SPLIT["p"] + SPLIT["s"], [(half - .1, .75, block(1, 1, 220, G, 0, 0, "p", HOT, 230) + block(50, 10, 530, G - 4 * 66, 48, 66, "s", n_[3], 62))])
def groups26(p, t):
    if t < split - .1: return
    if t < half - .1:
        for i, k in enumerate("prs"): group(p, SPLIT[k], out(t, split - .1 + i * .1, split + .5 + i * .1))
        return
    group(p, SPLIT["r"], 1 - ease(t, half - .1, half + .3)); L = WALK.at(t); m = 1 if t < half + .65 else 0
    for g, v in (("p", v_one(t)), ("s", v_half(t))): group(p, [q for q in L if q["g"] == g], 1, 1, v * K2, lambda i: m * math.sin(t * 17 + i * 2.4) * math.sin(math.pi * lin(t, half - .1, half + .65)))
def ice(p, t):
    paper(p, ICE); ink, soft, mc, pc = pal(ICE); q = ease(t, half - .15, half + .4)
    up = ease(t, split - .15, split + .4); zt = mix(108, 88, ease(t, half - .15, half + .1)); title(p, "The newest count", ink, 1, zt); r = lin(t, year - 1.0, year); y0, y1 = T_YEARS
    z = math.exp(mix(math.log(mix(490, 250, up)), math.log(88), q)); x = mix(56, 62 + wide("The newest count  ", 88, "din"), lin(q, 0, .5)); y = mix(mix(800, 510, up), 278, lin(q, .5, 1))      # first aside, then up: not through the title
    p.text(x, y, f"{mix(y0, y1, r):.0f}", z, ink, 1, weight="din", role="year", moving=0 < r < 1)                       # the years go by, they do not jump
    a = show(t, newest + .1) * (1 - lin(t, split - .15, split + .1))
    if a > .01:
        p.line([(70, 960), (940, 960)], mix(ICE, soft, .4), 10, a); p.line([(70, 960), (mix(70, 940, r), 960)], ink, 10, a)
        for i in range(y1 - y0 + 1): p.dot(mix(70, 940, i / (y1 - y0)), 960, 11, ink if i <= r * (y1 - y0) + .01 else mix(ICE, soft, .55), a)
        p.dot(mix(70, 940, r), 960, 24, ink, a); small(p, 62, 1080, f"{y1 - y0} years later", ink, a * show(t, year - .1), 84)
    groups26(p, t)
    if t < half: return
    a, b = v_half(t), v_one(t); stack(p, *HX, a, pc, K2, group="2026", id="half", moving=t < n25_); stack(p, *SX, b, HOT, K2, group="2026", id="one", moving=t < n29)
    s = show(t, n25_ - .4, into=.2); big(p, a, 380, 965, 810, pc, "r", s, t < n25_, d=1)
    if b > 9: big(p, round(b), 330, 225, G - 24 - max(0, b * K2 / 2 - 118), DARK, "m", lin(b, 11, 14), t < n29)

# ---------- 7: off the chart ----------
tru, off, chart = at("The truth"), at("off the"), at("chart."); K3, F0, BE = 13, 440, (102, 918)      # the chart is as high as the guess needs: 61.5 coins
def frame(p, c, broken=0):
    for a, b in (((60, F0), (60, G)), ((960, F0), (960, G))): p.line([a, b], c, 10)
    if broken <= 0: p.line([(60, F0), (960, F0)], c, 10); return
    for d in (-1, 1): X = lambda x: 510 + d * x; p.line([(X(450), F0), (X(424), F0 - 60 * broken)], c, 10); p.line([(X(446), F0 - 96), (X(462), F0 - 134)], c, 10, broken * .98); p.line([(X(478), F0 - 40), (X(508), F0 - 62)], c, 10, broken * .98)
def end1(p, t):
    paper(p, SLATE); ink, soft, mc, pc = pal(SLATE); title(p, "Their guess", ink); small(p, 62, 372, "of what the richest 20 own", soft, 1, 64); g = ease(t, last + .3, last + 1.0); frame(p, soft)
    stack(p, *BE, GU[1] * g, HOT, K3, group="end", id=1, moving=g < 1); big(p, round(GU[1] * g), 560, 510, 1010, DARK, "m", lin(g, .75, .9), g < 1); small(p, 510, 1150, "of 100 coins", DARK, show(t, last + .8), 84, "ms")
def end2(p, t):
    paper(p, BLACK); ink, soft, mc, pc = pal(BLACK); v = GU[1] + (RE[1] - GU[1]) * ease(t, off - .1, chart); done_ = t >= chart; y = G - GU[1] * K3
    frame(p, soft, lin(v, 61, 66)); stack(p, *BE, v, HOT, K3, group="end", id=1, moving=not done_)
    a = show(t, off - .1); p.dashed((BE[0] + 8, y), (BE[1] - 8, y), DARK, 9, a, 24, 16); small(p, 880, y + 68, f"guess {GU[1]:.0f}", DARK, a, 64, "rs")
    q = show(t, tru + .3, off - .02, .3, .12); p.text(510, 1010, "?", 560, DARK, q, "ms", "din")
    big(p, round(v), mix(560, 665, ease(t, off - .1, chart)), 510, 1052, DARK, "m", show(t, off - .02, into=.12), not done_); small(p, 510, 1165, "of 100 coins", DARK, 1, 84, "ms")
    a = show(t, chart + .1); small(p, 510, 285, "The richest 20", DARK, a, 112, "ms"); small(p, 510, 390, "of 100 people owned", DARK, a, 80, "ms")

# ---------- the strip: the same hundred, small, whenever they are not on the poster ----------
def strip3(): return [q for g, n, cols, x in (("a", 20, 4, 180), ("b", 40, 8, 502), ("c", 40, 8, 830)) for q in block(n, cols, x - (cols - 1) * 18, 1600, 36, 62, g, DIM, 54)]
STRIP, REST = strip3(), block(9, 2, 400, 1600, 36, 62, "r", DIM, 54) + block(40, 8, 520, 1600, 36, 62, "r", DIM, 54)
LIT = [(0, ""), (at("who owns"), "bc"), (deal, ""), (r1, "a"), (p1 - .3, "c"), (gs, ""), (at("richest", line=4) - .3, "a"), (at("the poorest", line=4) - .3, "c"), (now, ""), (r2, "a"), (m2, "b"), (p2, "c"), (those, "abc"), (last, "a")]
def there(t, *spans): return max([min(ease(t, a, a + .4), 1 - ease(t, b, b + .3)) for a, b in spans] or [0])
def small_cast(p, t):
    k = max(i for i, (s, _) in enumerate(LIT) if s <= t); q = lin(t, LIT[k][0], LIT[k][0] + .3); col = lambda g, w: (HOT if g == "a" else CREAM) if g in w else DIM
    on = {"a": there(t, (deal + .2, split - .1), (last + .3, 1e3)), "b": there(t, (-1, S1), (deal + .2, split - .1), (last + .3, 1e3)), "c": there(t, (-1, S1), (deal + .2, tog), (those + .2, split - .1), (last + .3, 1e3)), "r": there(t, (half + .3, last - .1))}
    for i, k_ in enumerate(STRIP + REST):
        g = k_["g"]
        if on[g] > .03: person(p, k_["x"], k_["y"], k_["h"] * on[g], DIM if g == "r" else mix(col(g, LIT[max(0, k - 1)][1]), col(g, LIT[k][1]), q), 1, 0, "strip " + g, i)
SUBS = None

# ---------- the whole ----------
S2, S3 = gs, now - .02; S4, S5, S6 = newest - .02, last - .1, tru - .02
def names(p, t):
    if ideal + .1 < t < S4 and not tog < t < those + .3:
        lit = [s for s in ((r1, 1), (p1 - .3, 3), (gs, 0), (at("richest", line=4) - .3, 1), (at("the poorest", line=4) - .3, 3), (now, 0), (r2, 1), (m2, 2), (p2, 3), (those, 0)) if s[0] <= t]; k = lit[-1][1] if lit else 0
        for i in (1, 2, 3): small(p, MID[i], G + 60, NAME[str(i)], INKL if k in (0, i) else SOFTL, show(t, ideal + .1) if t < tog else show(t, those + .3), 48, "ms")
    if split + .5 < t < half:
        a = show(t, split + .5)
        for x, s in ((110, "1"), (225, "9"), (454, "40"), (798, "50")): small(p, x, G + 62, s, INKL, a, 64, "ms")
    if half + .3 < t < S5: small(p, 745, G + 60, "the poorer 50", INKL, show(t, half + .3), 48, "ms"); small(p, 220, G + 60, "the richest 1", INKL, show(t, half + .3), 48, "ms")
    if t < S1 and t > at("asked"): small(p, 62, G + 62, f"More than {T.fact('asked'):,} people were asked", INKL, show(t, at("asked"), S1), 48)
def src(t): return None if S1 <= t < ideal else "Survey · Norton & Ariely, 2011" if t < S3 else "US wealth, 2026 · Federal Reserve" if S4 + .4 <= t < S5 else "US wealth in 2001 · Norton & Ariely, 2011"
def draw(p, t):
    global SUBS; SUBS = SUBS or Subs(clock, replace_(LK))
    if t < S2 - .2: blind(p, t, S1, cover, cream)
    elif t < S3 - .2: blind(p, t, S2, cream, guess)
    elif t < S4 - .2: blind(p, t, S3, guess, real)
    elif t < S5 - .2: blind(p, t, S4, real, ice)
    elif t < S6 - .2: blind(p, t, S5, ice, end1)
    else: blind(p, t, S6, end1, end2, .3)
    p.box(-2, G, W + 2, H + 2, GROUND); names(p, t); small_cast(p, t); s = src(t)
    if s: small(p, 62, 1508, s, SOFTL, 1, 36, role="source")
    SUBS.draw(p, t)
def replace_(L): from dataclasses import replace; return replace(L, ground=GROUND, g_ink=INKL, g_soft=SOFTL)

if __name__ == "__main__":
    big_ = "C:/Users/Quan/kinds-work/data story/poster/"; w = sys.argv[1]
    if w == "stills": ts = [float(x) for x in sys.argv[3:]]; stills(draw, ts, big_ + sys.argv[2] + ".png", min(6, len(ts)), 300)
    if w == "one": picture(draw, float(sys.argv[2])).save(big_ + "one.png")
    if w == "check": print("\n".join(check(draw, END, T, allow=("9",))) or "no fault")
    if w == "verify":                                                         # when does each large number really stand still, and when is it said
        for v, word, line in (("32", "thirty-two", 3), ("25", "twenty-five.", 3), ("59", "fifty-nine", 4), ("9", "nine", 4), ("84", "eighty-four", 6), ("15", "fifteen.", 6), ("0.3", "a third", 6), ("2001", "two thousand one", 7), ("2026", "this year,", 7), ("2.5", "two and a half", 8), ("29", "twenty-nine.", 8), ("84", "chart.", 9)):
            z = at(word, line=line); T_ = [i / FPS for i in range(round((z - .7) * FPS), round((z + 2.5) * FPS))]; on = []
            for t in T_: p = Pic(t, dry=True); draw(p, t); on.append(any(k["kind"] == "text" and k["s"] == v and k["size"] > 200 and k["a"] > .8 and not k.get("moving") for k in p.log))
            print(v, "said", round(z, 2), "| stands from", round(T_[on.index(True)], 2) if True in on else "NEVER", "| large for", round(sum(on) / FPS, 2), "s of the next 2.5")
        n = 0
        for i in range(0, round(END * FPS), 3): p = Pic(i / FPS, dry=True); draw(p, p.t); n += any(k["kind"] == "unit" and k["box"][3] > SUB[0] and str(k["group"]).startswith("strip") and k["box"][1] < 1465 for k in p.log)
        print("pictures with a person in the lines of the subtitles:", n)
    if w == "film": film(draw, END, "film voice.mp4", sound=os.path.join(R, "voice.wav"), procs=4); sheet_of("film voice.mp4", "sheet voice.png", 1, 8); print(still_time("film voice.mp4"))
