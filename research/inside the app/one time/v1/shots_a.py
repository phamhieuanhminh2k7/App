"""Shots 1-9 of video 1."""
import sys
from props import *
SHOTS = {}
def shot(name, a, b, origin, light=(15, 0), tod=6000):
    def deco(fn): fn.scene = lambda: Scene(origin, light); SHOTS[name] = (a, b, fn, tod); return fn
    return deco
YARD, FIELD, POND = X, X + 160, X + 320
MX = YARD + .5                                   # the middle of the yard
HOME, MEADOW = (MX, G + 2, Z), (FIELD + .5, G + 2, Z)
def blink(f, *at, face="normal"): return "blink" if any(a <= f < a + 3 for a in at) else face
def v(x, y, z): return np.array([x, y, z], float)

# 1 ------------------------------------------------ he walks up, proud
@shot("01", 1, 44, HOME)
def s01(f, sc):
    t = lin(f, 1, 38); z = Z + 1.4 - 1.9 * t
    w = walk(f, .72, 34 * (1 - ss(f, 33, 39))); pr = ss(f, 22, 28)
    bob = .05 * abs(math.sin(f * .36)) * (1 - ss(f, 33, 39))
    sc.man("m", (MX, G + bob, z), 180, ll=w["ll"], rl=w["rl"], la=w["la"] * 1.4, ra=w["ra"] * 1.4, lo=9 + 16 * pr, ro=9 + 16 * pr,
           lean=-3 - 5 * pr, hp=-4 - 7 * pr, face=blink(f, 14, face="happy" if f >= 24 else "normal"))
    eye = glide((MX + .35, G + .95, Z - 2.7), (MX + .15, G + .95, Z - 2.95), lin(f, 1, 44))
    return cam(eye, (MX, G + 1.4, z), 500, 45), 45

# 2, 3 --------------------------------------------- four towers come, then go into his pockets
MZ = Z - .5
TOWERS = [(MX + 3.7, Z + 17.5, 46), (MX - 3.7, Z + 17.5, 52), (MX + 1.3, Z + 21, 58), (MX - 1.3, Z + 21, 64)]

@shot("02", 45, 80, HOME)
def s02(f, sc):
    k = (0, 0)
    for i, (x, z, hit) in enumerate(TOWERS):
        tower(sc, f"t{i}", (x, G + fall(f, hit, 17, 6), z), 13.0, yaw=20 - 13 * i)
        ring(sc, f"r{i}", f, hit, (x, G + .1, z - 1.5), "coarse_dirt", n=14, r1=4.2, size=.85, life=14)
        q = shake(f, hit, .035, 6); k = (k[0] + q[0], k[1] + q[1])
    jolt = sum(math.sin(math.pi * lin(f, h, h + 5)) for _, _, h in TOWERS)
    proud = ss(f, 68, 74)
    sc.man("m", (MX, G + .1 * jolt, MZ), 180, la=8 + 14 * jolt, ra=8 + 14 * jolt, lo=8 + 16 * jolt + 14 * proud, ro=8 + 16 * jolt + 14 * proud,
           hp=-6 * proud, face=blink(f, 55, face="happy" if f >= 68 else "normal"))
    eye = glide((MX, G + 1.0, MZ - 3.9), (MX, G + 1.0, MZ - 3.78), lin(f, 45, 80))
    return cam(eye, (MX, G + 1.0, Z + 18), 860, 45, k), 45

@shot("03", 81, 132, HOME)
def s03(f, sc):
    pat = 0
    for i, (x, z, _) in enumerate(TOWERS):
        a = 82 + 5 * i; t = lin(f, a, a + 11); u = smooth(t)
        side = .24 if i % 2 == 0 else -.24
        p = v(x, G, z) + (v(MX + side, G + .72, MZ - .22) - v(x, G, z)) * u ** 1.35 + [0, 2.2 * math.sin(math.pi * u), 0]
        h = 13 * (1 - u) ** 1.7 if t < 1 else 0
        tower(sc, f"t{i}", p, h, rz(40 * u * (1 if i % 2 else -1)), yaw=20 - 13 * i)
        burst(sc, f"s{i}", f, a + 11, (MX + side, G + .75, MZ - .28), ["yellow_concrete", "white_concrete"], 8, .05, .05, 7)
        pat += math.sin(math.pi * lin(f, a + 9, a + 14))
    tap = max(0, math.sin((f - 108) * math.pi / 5)) * (108 <= f < 119)
    sway = math.sin(math.pi * lin(f, 82, 110))
    sc.man("m", (MX, G - .02 * pat, MZ), 180, la=6 + 20 * sway - 6 * tap, ra=6 + 20 * sway + 24 * tap, lo=14 + 22 * sway, ro=14 + 22 * sway - 26 * tap,
           hp=keys(f, (81, -4), (90, 16), (108, 16), (114, -6)), face=blink(f, 100, 122, face="happy" if f >= 108 else "wide" if f < 98 else "normal"))
    d = keys(f, (81, 3.45), (117, 3.2), (132, 2.6))
    return cam((MX, G + 1.0, MZ - d), (MX, G + 1.2, MZ), keys(f, (81, 730), (117, 730), (132, 640)), 45), 45

def zig(sc, f, at, pos):
    """Short broken cracks: each runs out in three pieces that turn."""
    t = out3(f, at, at + 8)
    for i in range(9):
        a = i * 40 + (13, -9, 5)[i % 3]; p = np.array(pos, float) + ry(a) @ v(0, .013, .55)
        for j, turn in enumerate((0, 32 if i % 2 else -32, -14 if i % 2 else 14)):
            l = (.34, .28, .22)[j]; R = ry(a + turn); on = clamp(t * 3 - j) * l
            sc.box(f"z{i}_{j}", "black_concrete", p + R @ v(0, .001 * j, on / 2), (.07 - .018 * j, .016, on) if on > 0 else (0, 0, 0), R)
            p = p + R @ v(0, 0, l)

# 4, 5, 6 ------------------------------------------ one block of gold
BX, BZ = MX + .42, Z - 1.0                        # the block
@shot("04", 133, 177, HOME)
def s04(f, sc):
    hit = 149; y = G + fall(f, hit, 7, 9)
    gold(sc, "g", (BX, y, BZ))
    ring(sc, "r", f, hit, (BX, G + .05, BZ), "coarse_dirt", n=18, r1=1.7, size=.3)
    burst(sc, "s", f, hit, (BX, G + .1, BZ - .5), ["dirt_path", "coarse_dirt"], 16, .1, .1, 16)
    jump = .25 * math.sin(math.pi * lin(f, hit, hit + 9)); st = out3(f, hit, hit + 6)
    sc.man("m", (BX - .95 - .12 * st, G + jump, BZ + .35), 180,
           hp=keys(f, (133, -2), (139, -30), (145, -26), (150, -8), (158, 28), (177, 30)), hy=keys(f, (133, 0), (139, 12), (150, 14), (158, 34)),
           la=8 + 45 * st - 25 * ss(f, 160, 170), ra=8 + 45 * st - 25 * ss(f, 160, 170), lo=8 + 24 * st, ro=8 + 16 * st,
           face=blink(f, 135, 170, face="wide" if f >= 147 else "normal"))
    eye = glide((MX + .15, G + .55, Z - 4.9), (MX + .1, G + .6, Z - 4.45), lin(f, 133, 177))
    return cam(eye, (keys(f, (133, BX - 1.0), (140, BX - 1.0), (149, MX)), G + .55, BZ), 900, 45, shake(f, hit, .1, 10)), 45

def lines(sc, on):
    """Two white measures: along the front of the block and up its side."""
    z = BZ - .53; a = ss(on, 0, .5); b = ss(on, .5, 1); t = .035
    x0, x1 = BX - .5, BX + .5
    sc.box("m1", "white_concrete", (x0 + a / 2, G + 1.04, z), (a, t, t) if a > 0 else (0, 0, 0))
    sc.box("m2", "white_concrete", (x1 + .05, G + b / 2, z), (t, b, t) if b > 0 else (0, 0, 0))
    for n, x, y, s, k in (("e1", x0, G + 1.04, (t, .14, t), a), ("e2", x1, G + 1.04, (t, .14, t), lin(a, .9, 1)),
                          ("e3", x1 + .05, G + 1.0, (.14, t, t), lin(b, .9, 1)), ("e4", x1 + .05, G + .02, (.14, t, t), b)):
        sc.box(n, "white_concrete", (x, y, z), s if k > 0 else (0, 0, 0))

@shot("05", 178, 225, HOME)
def s05(f, sc):
    gold(sc, "g", (BX, G, BZ))
    on = lin(f, 186, 196)
    lines(sc, on)
    sc.label("l", "1 m x 1 m x 1 m", (BX, G + .16, BZ - .64), .38, pop(f, 194, 201) if f >= 194 else 0)
    ln = ss(f, 178, 192)
    sc.man("m", (BX - .12, G, BZ + .78), 180, lean=8 + 22 * ln, hp=2 + 6 * ln - 14 * ss(f, 210, 215), hy=6 * math.sin((f - 178) * .09),
           la=34 + 40 * ln, ra=34 + 40 * ln, lo=22, ro=22, shadow=False, face=blink(f, 188, 219, face="happy" if f >= 210 else "normal"))
    burst(sc, "s", f, 210, (BX, G + 1.05, BZ - .4), ["yellow_concrete", "white_concrete"], 14, .07, .06, 14, floor=G + 1)
    ang = math.radians(keys(f, (178, -22), (225, 18)) * .5 + (lin(f, 178, 225) * 40 - 20) * .5)
    R = 3.45 - .25 * lin(f, 178, 225)
    eye = (BX + R * math.sin(ang), G + 1.75, BZ - R * math.cos(ang))
    return cam(eye, (BX, G + .95, BZ), 580, 45), 45

@shot("06", 226, 270, HOME)
def s06(f, sc):
    hit = 245; sink = .13 * out3(f, hit, hit + 3)
    push = ss(f, 226, 233)
    jit = .012 * math.sin(f * 2.1) * (f < hit)
    gold(sc, "g", (BX + jit, G - sink, BZ))
    zig(sc, f, hit, (BX, G, BZ - .2))
    ring(sc, "r", f, hit, (BX, G + .05, BZ), "coarse_dirt", n=16, r1=1.5, size=.25)
    mx = BX - 1.08 - .05 * push
    slide = math.sin(f * .85); give = ss(f, hit, hit + 6)
    sc.man("m", (mx - .08 * max(0, slide) * (1 - give), G, BZ - .1), -90 + 24 * give * ss(f, 252, 260),
           lean=push * 32 - 20 * ss(f, 254, 262), la=88 * push - 70 * ss(f, 254, 264), ra=88 * push - 70 * ss(f, 254, 264), lo=2, ro=2,
           ll=(-18 + 26 * slide) * push * (1 - give), rl=(-18 - 26 * slide) * push * (1 - give),
           hy=-42 * push, hp=-6 + 10 * push, face="angry" if f < hit else "wide" if f < 262 else blink(f, 264, face="sad"))
    for i, t0 in enumerate((230, 236, 241)):
        ring(sc, f"d{i}", f, t0, (mx - .35, G + .05, BZ - .1), "coarse_dirt", n=8, r1=.6, size=.13, life=9)
    sc.label("l", "19.3 t", (BX + .05, G + 1.55, BZ - .5), .95, pop(f, hit, hit + 6, 2.4) if f >= hit else 0, "#ffe14d")
    eye = glide((MX + 1.25, G + 1.15, BZ - 4.3), (MX + 1.0, G + 1.15, BZ - 4.0), lin(f, 226, 270))
    return cam(eye, (BX - .5, G + .9, BZ), 640, 45, shake(f, hit, .11, 11)), 45

# 7 ------------------------------------------------ the seesaw
@shot("07", 271, 325, MEADOW)
def s07(f, sc):
    cx = FIELD + .5; hits = (288, 294, 300)
    a = 12 - sum(4 * out3(f, h, h + 3) for h in hits) + 1.6 * math.sin(math.pi * 2 * lin(f, 301, 313)) * (1 - lin(f, 301, 313))
    place = seesaw(sc, "w", (cx, G, Z), a, L=7.0)
    p, R = place(-2.75); gold(sc, "g", p, 1.0, R)
    base, R = place(1.95)
    k = (0, 0)
    for i, h in enumerate(hits):
        q = base + R @ v(0, 2.85 * i, 0) + [0, fall(f, h, 14, 8), 0]
        land = math.sin(math.pi * lin(f, h, h + 6))
        elephant(sc, f"e{i}", q, 180 + (8, -10, 6)[i], .98 if i < 2 else .94, R, trunk=70 * land + 20 * max(0, math.sin(f * .3 + i)), ears=18 * land)
        burst(sc, f"s{i}", f, h, q + [0, .1, -1.5], ["white_wool", "light_gray_wool"], 14, .2, .22, 12)
        s = shake(f, h, .14, 6); k = (k[0] + s[0], k[1] + s[1])
    m, R = place(0)
    wob = math.sin(f * .7) * (5 + 9 * sum(1 - lin(f, h, h + 6) for h in hits if f >= h)) * (1 - .7 * ss(f, 308, 322))
    sc.man("m", m + [0, .0, -1.0], 180, side=wob, lo=78 + wob, ro=78 - wob, ll=10 * math.sin(f * .5) * (f < 305), shadow=False,
           hy=34 * ss(f, 282, 287) - 34 * ss(f, 306, 312), hp=-20 * ss(f, 282, 287) + 20 * ss(f, 306, 312), k=1.0,
           face=blink(f, 278, 318, face="wide" if f >= 286 else "normal"))
    eye = glide((cx - .5, G + 1.0, Z - 12.6), (cx, G + 1.1, Z - 11.8), lin(f, 271, 325))
    return cam(eye, (cx, G + 1.7, Z), 1010, 54, k), 54

# 8 ------------------------------------------------ on one hand
@shot("08", 326, 375, MEADOW)
def s08(f, sc):
    cx = FIELD + .5
    for i, (dx, dz, yaw) in enumerate(((2.35, 7.0, 164), (-2.35, 7.0, 196), (.5, 11.5, 180))):
        elephant(sc, f"e{i}", (cx + dx, G, Z + dz), yaw, 1.0, trunk=16 + 14 * math.sin(f * .16 + i * 2) + 40 * math.sin(math.pi * lin(f, 346 + 3 * i, 360 + 3 * i)), ears=12 * math.sin(f * .22 + i))
    b = math.sin(math.pi * lin(f, 345, 355)); dip = math.sin(math.pi * lin(f, 342, 346))
    def hold(h, R, B):
        gold(sc, "g", h + [0, .05 + .34 * b, 0], 1.0, rz(2 * math.sin(f * .1)) @ ry(14))
    sc.man("m", (cx, G - .05 * dip, Z), 180, ra=180 - 9 * dip, ro=2, la=6, lo=20, hy=-6 * ss(f, 328, 340), hp=-3,
           hold=hold, face=blink(f, 345, 366, face="happy" if f >= 355 else "normal"))
    burst(sc, "s", f, 354, (cx - .37, G + 2.2, Z - .45), ["yellow_concrete", "white_concrete"], 12, .07, .06, 14)
    eye = glide((cx - .35, G + .45, Z - 3.95), (cx - .15, G + .45, Z - 3.6), lin(f, 326, 375))
    return cam(eye, (cx - .15, G + 1.55, Z), 650, 47), 47

# 9 ------------------------------------------------ sixty-four
CX, CZ = MX - .6, Z - .6                          # near right corner of the cube
@shot("09", 376, 433, HOME)
def s09(f, sc):
    n = 0
    for i in range(64):
        y, z, x = i // 16, 3 - (i // 4) % 4, i % 4
        hit = 384 + 27 * i / 63; n += f >= hit
        here = f > hit - 6
        h = 9 * (1 - (1 - clamp((hit - f) / 6)) ** 2) if f < hit else 0
        sc.box(f"g{i}", "gold_block", (CX + x + .5, G + y + .5 + h, CZ + z + .5), (.99, .99, .99) if here else (0, 0, 0))
    for j, t in enumerate((390, 397, 404, 411)):
        ring(sc, f"r{j}", f, t, (CX + 2, G + .05, CZ + .2), "coarse_dirt", n=14, r1=3.2, size=.32, life=10)
    sc.label("l", f"x{n}", (CX + 2.0, G + 4.55, CZ + .5), 3.6, (1 + .3 * math.sin(math.pi * lin(f, 411, 418))) if n else 0, "#ffe14d")
    burst(sc, "s", f, 411, (CX + 2, G + 4.1, CZ - .2), ["yellow_concrete", "white_concrete"], 22, .2, .16, 18)
    back = ss(f, 413, 424); w = walk(f, 1.1, 24 * math.sin(math.pi * lin(f, 413, 424)))
    sc.man("m", (CX - .5 - .25 * back, G, CZ - 1.3 - .4 * back), 215 + 25 * ss(f, 380, 388) - 30 * ss(f, 424, 431), ll=-w["ll"], rl=-w["rl"],
           la=8 + 20 * back, ra=8 + 20 * back, lo=10 + 16 * back, ro=10 + 16 * back, lean=-8 * back, hp=-10 * ss(f, 382, 390) - 18 * back,
           face=blink(f, 379, 428, face="wide" if f >= 390 else "normal"))
    sh = (0, 0)
    for t in (390, 397, 404, 411):
        s = shake(f, t, .05 if t < 411 else .12, 6); sh = (sh[0] + s[0], sh[1] + s[1])
    eye = glide((CX - .8, G + .65, CZ - 12.4), (CX - .3, G + .75, CZ - 11.9), lin(f, 376, 433))
    return cam(eye, (CX + .9, G + .75, CZ), 1060, 45, sh), 45

if __name__ == "__main__":                                   # python shots_a.py 01 02 [full]
    a = [q for q in sys.argv[1:] if q != "full"]
    for n in a or SHOTS:
        p, q, fn, tod = SHOTS[n]
        if "full" in sys.argv: film("ot1 " + n, p, q, fn, tod)
        else: k = [int(x) for x in np.linspace(p, q, 6)]; film("ot1 " + n, p, q, fn, tod, only=k); sheet(OUT + " try", k, OUT + f" sheet {n}.png")
