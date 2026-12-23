"""The shots. shots.py all | <name> ... [try 12,40,60] [big]"""
from things import *
SHOTS = {}
def shot(name, a, b, origin, light=(15, 0), tod=6000):
    def deco(fn):
        fn.scene = lambda: Scene(origin, light); SHOTS[name] = (a, b, fn, tod); return fn
    return deco
FX, KX, KZ, SX, SZ, LX = X - 30, X + 18, Z - 44, X - 28, Z - 28, X + 33
HOME, FARM, SMITH, LAKE = (X, G+2, Z-2), (FX, G+2, Z-2), (SX, G+2, SZ-6), (LX, G+2, Z-6)

def table(sc, name, x, z, sq=1.0, R=I3): sc.box(name, "crafting_table", (x, G + sq/2, z), (1 + (1-sq)*.35, sq, 1 + (1-sq)*.35), R)

# =============================================================== the claim
@shot("01 carry", 1, 50, HOME)
def s01(f, sc):
    t = lin(f, 1, 34); x = X + 1.5 - 1.05 * t; w = walk(f, .95, 26 * (f < 35)); wob = math.sin(f * .55) * 4 * (f < 40)
    push = ss(f, 36, 46)
    table(sc, "tb", X - .55, Z - 2)
    sc.man("m", (x, G, Z - 1.9), 122 - 8 * push, ll=w["ll"], rl=w["rl"], la=168 - 60 * push, ra=168 - 60 * push, lean=-5 + 16 * push, side=wob, hp=-14 + 20 * push)
    b0 = np.array([x, G + 2.35, Z - 1.9]) + [wob * -.012, 0, 0]
    b = np.array(glide(b0, (X - .55, G + 1.98, Z - 2), push)) + [0, .35 * math.sin(math.pi * push), 0]
    sc.box("b", "oak_planks", b, (1, 1, 1), ry(12 * (1 - push)) @ rz(wob))
    e = glide((X + 1.5, G + 1.1, Z - 8.9), (X + .5, G + 1.3, Z - 7.6), lin(f, 1, 50))
    return cam(e, glide((X + .5, G + 1.7, Z - 2), (X + .1, G + 1.7, Z - 2), ss(f, 1, 44)), 540, 42), 42

@shot("02 break", 51, 80, HOME)
def s02(f, sc):
    k = shake(f, 53, .16) if f < 63 else shake(f, 63, .12) if f < 70 else shake(f, 70, .14)
    sq = keys(f, (51, 1), (52, 1), (54, .1)); table(sc, "tb", X - .55, Z - 2, max(sq, .1))
    y = G + sq + .5 if f < 54 else G + .6
    sc.box("b0", "oak_planks", (X - .55, y, Z - 2), (1, 1, 1), ry(7 * ss(f, 53, 56)) @ rz(-5 * ss(f, 53, 56)))
    for i, (n, bl, dx, dz, h, r) in enumerate(((61, "oak_planks", .55, -2.35, 0, -14), (64, "oak_planks", -1.55, -1.7, 0, 20), (67, "cobblestone", -.35, -2.1, 1.05, 9), (71, "iron_block", -.75, -2.0, 2.05, -18))):
        sc.box(f"b{i+1}", bl, (X + dx, G + h + .5 + fall(f, n, 9, 8), Z + dz), (1, 1, 1), ry(r))
        ring(sc, f"r{i}", f, n, (X + dx, G + h, Z + dz), "coarse_dirt" if h == 0 else "cobblestone", n=9, r1=1.5)
    burst(sc, "s", f, 52, (X - .55, G + .5, Z - 2.2), ["crafting_table", "oak_planks", "stripped_oak_log"], 26, .17, .17, 24)
    j = out3(f, 52, 60); fl = ss(f, 60, 68)
    sc.man("m", (X + .95 + .45 * j, G + .5 * math.sin(math.pi * j), Z - 1.2 + .5 * j), 110, la=40 + 100 * j, ra=40 + 110 * j, lo=30 * j, ro=30 * j, tilt=-14 * j - 72 * fl, ll=30 * j + 20 * fl, rl=-10 * j + 45 * fl, hp=20 * fl, sink=-.12 * fl)
    e = glide((X - 1.9, G + .7, Z - 6.6), (X - 1.3, G + 1.0, Z - 7.6), out3(f, 51, 80))
    return cam(e, (X + .1, G + 1.45, Z - 2), 560, 52, k), 52

# =============================================================== the button
BX, BY, BZ = X - 1.0, G + 1.42, Z + 8
@shot("03 button", 81, 112, HOME)
def s03(f, sc):
    p = keys(f, (90, 0), (97, 1), (104, 1), (110, 0)); d = .125 - .07 * p
    sc.box("bt", "oak_button", (BX, BY, BZ - d / 2), (6/16, d, 4/16), WALL, FLOOR)
    a = 40 + 47 * ss(f, 82, 92)
    sc.man("m", (BX + .78, G, BZ - .62), 66, ra=a + 3 * p, ro=-6, la=6, hp=6, hy=8, lean=4 * p)
    lab = pop(f, 99, 105) if f >= 99 else 0
    sc.label("l", "0.38 m", (BX, BY + .24, BZ - .2), .5, lab)
    e = glide((X - 2.3, G + 1.75, Z + 3.4), (X - 2.0, G + 1.65, Z + 4.5), lin(f, 81, 112))
    return cam(e, (BX + .3, BY, BZ), 560, 42), 42

@shot("04 whole block", 113, 170, HOME)
def s04(f, sc):
    tx, tz = X - .5, Z - 2; hit = 123; k = shake(f, hit, .07, 9)
    sq = 1 - .12 * math.sin(math.pi * lin(f, hit, hit + 7)); table(sc, "tb", tx, tz, sq)
    c = ss(f, 157, 165); s = 1 - .97 * c
    sc.box("b", "oak_planks", (tx, G + sq + s / 2 + fall(f, hit, 5, 9) + .25 * math.sin(math.pi * c), tz), (s, s, s) if f < 165 else (0, 0, 0), ry(540 * c * c))
    pb = pop(f, 163, 170, 2.6) if f >= 163 else 0
    button(sc, "bt", (tx, G + 1.18 + .1 * math.sin(math.pi * lin(f, 163, 170)), tz - .1), pb, ry(-20) @ rx(62))
    ring(sc, "r", f, hit, (tx, G + 1, tz), "oak_planks", n=12, r1=1.3, size=.14)
    burst(sc, "s", f, 162, (tx, G + 1.4, tz), ["oak_planks", "stripped_oak_log"], 20, .1, .1, 16, floor=G + 1)
    jump = .22 * math.sin(math.pi * lin(f, hit, hit + 9)); st = ss(f, 163, 170)
    sc.man("m", (X + .85, G + jump, Z - 1.7), 112, la=8 + 60 * ss(f, 136, 146) - 40 * st, ra=14 + 100 * math.sin(math.pi * lin(f, hit - 3, hit + 12)) + 50 * ss(f, 136, 146), hp=-28 * ss(f, 113, 118) + 30 * ss(f, 124, 133) + 14 * st, lean=22 * st, ro=10)
    e = glide((X - .9, G + 1.55, Z - 8.3), (X - .75, G + 1.65, Z - 6.6), ss(f, 113, 172))
    return cam(e, (X + .05, G + 1.55, tz), 520, 42, k), 42

@shot("05 too much", 171, 212, HOME)
def s05(f, sc):
    up = keys(f, (171, 0), (184, 1), (190, 1), (197, 0)); sh = keys(f, (190, 0), (197, 1), (206, 1), (212, .8))
    def hand(h, R, B):
        t = lin(f, 194, 206); q = h + np.array([0, .12, -.1]) + np.array([.3 * t, 2.6 * t - 3.6 * t * t, 2.2 * t]) * (t > 0)
        button(sc, "bt", q, 1.0, ry(-12 + 600 * t) @ rx(55 + 500 * t))
    sc.man("m", (X + .55, G, Z - 2), 168, la=30 + 52 * up + 25 * sh, ra=8 + 50 * sh, lo=4 - 14 * up + 42 * sh, ro=8 + 44 * sh, hp=22 * up - 12 * sh, hy=16 * up + 26 * math.sin(f * .55) * sh, holdl=hand)
    sc.box("b", "oak_planks", (X - .72, G + .5 + fall(f, 175, 4, 8), Z - 1.9), (1, 1, 1), ry(-14)); ring(sc, "r", f, 175, (X - .72, G, Z - 1.9), n=12, r1=1.3)
    e = glide((X - .5, G + 1.6, Z - 6.9), (X - .3, G + 1.6, Z - 6.0), ss(f, 168, 214))
    return cam(e, (X - .02, G + 1.3, Z - 2), 560, 42, shake(f, 175, .05, 8)), 42

HX = X + 6
PIECES = pieces()
def order(i): return (i * 37) % 84
def field(i):                                        # 6 in a row, 14 rows
    c, r = i % 6, i // 6; return np.array([HX + (c - 2.5) * .56, G + .0625, Z - 6.6 + r * .5])
@shot("06 cut", 213, 271, (HX, G+2, Z-2))
def s06(f, sc):
    hit = 241; c = np.array([HX, G + .5, Z - 2.6])
    swing = keys(f, (213, 60), (224, 60), (234, 168), (237, 172), (241, 34), (252, 30), (262, 12)); tw = 0
    def hold(h, R, B): axe(sc, "ax", h - R @ np.array([0, 0, .28]), .85, R @ rx(90) @ ry(-90), "iron_axe")
    sc.man("m", (HX + .75, G, Z - 1.5), 158, ra=swing, la=swing - 6, ro=-12, lo=-12, lean=keys(f, (224, 0), (235, -10), (241, 26), (254, 6)), hp=keys(f, (213, 16), (234, 0), (242, 24), (256, -6)), hold=hold)
    sc.box("b", "oak_planks", c, (1, 1, 1) if f < hit else (0, 0, 0))
    o = out3(f, hit, hit + 14); lift = 1.0 * ss(f, hit, 266); spin = 26 * ss(f, hit, 276)
    for i, (m, R) in enumerate(PIECES):
        S = ry(spin); q = c + [0, lift, -.35 * o] + S @ ((m - .5) * (1 + .75 * o)); button(sc, f"p{i}", q, 1 if f >= hit else 0, S @ R)
    burst(sc, "s", f, hit, c + [0, .5, 0], ["oak_planks", "stripped_oak_log"], 18, .16, .1, 18)
    e = glide((HX - 1.5, G + 2.0, Z - 8.4), (HX - .9, G + 1.8, Z - 7.6), lin(f, 213, 271))
    return cam(e, (HX, G + 1.35, Z - 2.4), 560, 45, shake(f, hit, .12, 10)), 45

@shot("07 eighty five", 272, 336, (HX, G+2, Z-2))
def s07(f, sc):
    c = np.array([HX, G + 1.5, Z - 2.95]); S = ry(26); n = 0
    for i, (m, R) in enumerate(PIECES):
        j = order(i); t0 = 272 + 32 * j / 84; t = ss(f, t0, t0 + 13); n += t >= 1
        a = c + S @ ((m - .5) * 1.75); b = field(j)
        q = a + (b - a) * t + [0, 1.3 * math.sin(math.pi * t), 0]
        button(sc, f"p{i}", q, 1, (S @ R) if t < .5 else I3)
        if 0 < t < 1: sc.sent.pop(f"p{i}", None)
    last = f >= 314; num = 85 if last else min(84, n)
    sc.label("l", f"{num} BUTTONS", (HX, G + 2.8, Z + .6), 1.75, pop(f, 290, 297) if f >= 290 else 0, "#ffe14d" if last else "white")
    def hold(h, R, B): button(sc, "last", h + np.array([0, .16, -.05]), pop(f, 312, 318, 2.5) if f >= 312 else 0, rx(80))
    sc.man("m", (HX, G, Z + .9), 180, ra=20 + 135 * ss(f, 306, 314), la=20, lo=12, hp=22 - 26 * ss(f, 310, 318), hy=18 * math.sin((f - 272) * .22) * (f < 306), hold=hold)
    t = ss(f, 270, 334) * .93 + .07 * lin(f, 300, 337); e = glide((HX - .9, G + 1.9, Z - 7.8), (HX - .2, G + 4.6, Z - 9.6), t)
    return cam(e, glide((HX, G + 1.4, Z - 2.4), (HX, G + 1.3, Z - .2), t), glide((560,), (500,), t)[0], 47), 47

@shot("08 this big", 337, 377, HOME)
def s08(f, sc):
    g = pop(f, 357, 365, 2.2) if f >= 357 else 0; k = 1 + (BUTTON_K - 1) * g; sz = BUTTON * k
    sc.box("bt", "oak_button", (BX, BY + .05 * g, BZ - sz[1] / 2), sz, WALL, FLOOR)
    j = out3(f, 358, 366)
    sc.man("m", (X + .25 + .38 * j, G + .3 * math.sin(math.pi * j), BZ - .95 - .5 * j), 57 - 10 * j, ra=86 - 0 * j + 60 * math.sin(math.pi * lin(f, 358, 372)), la=8 + 100 * math.sin(math.pi * lin(f, 358, 374)), lo=8 + 30 * j, hp=6 - 6 * j, tilt=-9 * math.sin(math.pi * lin(f, 358, 372)))
    sc.label("l", "1.65 m", (BX, BY + .95, BZ - .6), 1.15, pop(f, 366, 371) if f >= 366 else 0)
    ring(sc, "d", f, 359, (BX, BY - .5, BZ - .5), "stone_bricks", 10, 1.4, .16)
    e = glide((X - 1.9, G + 1.5, Z + 2.8), (X - 1.2, G + 1.35, Z + 1.2), ss(f, 337, 377))
    return cam(e, (X - .4, BY - .1, BZ), 540, 46, shake(f, 359, .08, 9)), 46

# =============================================================== the cake
def ktable(sc, x, z, h=.8, br=0):
    sc.box("kt", "spruce_planks", (x, G + (h - .05) * (1 - br) + .06 * br, z), (1.5, .1, 1.2), rz(4 * br))
    for i, (a, b) in enumerate(((-.62, -.48), (.62, -.48), (-.62, .48), (.62, .48))):
        sc.box(f"kl{i}", "stripped_spruce_log", (x + a * (1 + .9 * br), G + (h - .1) / 2 * (1 - br) + .06 * br, z + b * (1 + .5 * br)), (.12, h - .1, .12), rz(-88 * br * (1 if a > 0 else -1)))
KT = (KX - .35, KZ + .2)
@shot("09 cake small", 378, 426, (KX, G+2, KZ), (15, 15))
def s09(f, sc):
    ktable(sc, *KT); hop = pop(f, 380, 389) if f >= 380 else 0; cake(sc, "ck", (KT[0], G + .8, KT[1]), max(hop, .001))
    n = ss(f, 392, 404)
    sc.man("m", (KX + .95 - .1 * n, G, KZ + .35), 108, la=12 + 58 * n, ra=12 + 30 * n, lean=20 * n, hp=20, hy=6 * math.sin(f * .2))
    sc.label("l", "0.88 m", (KT[0] - .1, G + 1.42, KT[1] - .45), .6, pop(f, 404, 410) if f >= 404 else 0)
    e = glide((KX - 1.1, G + 1.75, KZ - 5.0), (KX - .75, G + 1.6, KZ - 3.9), ss(f, 374, 430))
    return cam(e, (KX - .02, G + 1.1, KZ + .2), 600, 42), 42

@shot("10 milking", 427, 459, FARM)
def s10(f, sc):
    if "cow" not in sc.made:
        for n, k in (("cow", ""), ("cow2", ""), ("cow3", "")): sc.mob(n, "cow", k)
    sc.at("cow", (FX - .75, G, Z - 1.7), 75 + 5 * math.sin(f * .2), 25 - 20 * ss(f, 443, 450)); sc.at("cow2", (FX + 2.6, G, Z + 1.0), 160, 0); sc.at("cow3", (FX - 3.4, G, Z + .8), 215, 0)
    m = math.sin(f * .75) * 16
    sc.item("bu", "milk_bucket", (FX - .22, G + .3, Z - 2.45), .6)
    sc.man("m", (FX + .72, G, Z - 2.3), 80, la=66 + m, ra=66 - m, ll=82, rl=74, sink=.5, lean=14, hp=14, hy=-10)
    e = glide((FX + 1.7, G + 1.3, Z - 6.8), (FX + 1.0, G + 1.15, Z - 6.0), lin(f, 427, 459))
    return cam(e, (FX - .05, G + .95, Z - 1.9), 560, 42), 42

def tank(sc, x, z, h):
    for i in range(3): sc.box(f"gl{i}", "glass", (x, G + i + .5, z), (1.02, 1.0, 1.02))
    sc.box("mk", "snow_block", (x, G + max(h, .002) / 2 + .01, z), (.94, max(h, .002), .94))
@shot("11 milk", 460, 496, FARM)
def s11(f, sc):
    if "cow" not in sc.made: sc.mob("cow", "cow"); sc.mob("cow2", "cow")
    sc.at("cow", (FX + 2.3, G, Z + .4), 150, 0); sc.at("cow2", (FX - 2.6, G, Z + 1.2), 200, 10)
    t = ss(f, 463, 484); tank(sc, FX - .5, Z - 2, 2.96 * t); lt = int(round(3000 * t, -1))
    sc.label("l", f"{lt:,} L", (FX - .5, G + 3.42, Z - 2), 1.15, pop(f, 463, 469) if f >= 463 else 0, "#ffe14d" if t >= 1 else "white")
    sc.box("st", "snow_block", (FX - .5, G + 1.5 + 1.48 * t, Z - 2), (.16, max(3 - 2.96 * t, .001), .16) if 463 < f < 484 else (0, 0, 0))
    sc.man("m", (FX + .75, G, Z - 2.2), 120, hp=20 - 62 * t, la=8 + 35 * t, ra=8 + 60 * ss(f, 484, 492), lo=10 + 25 * t, ro=10, lean=-10 * t)
    e = glide((FX + .9, G + 1.3, Z - 8.8), (FX + .5, G + .9, Z - 8.0), ss(f, 460, 498))
    return cam(e, (FX + .02, glide((G + 1.5,), (G + 2.0,), t)[0], Z - 2), 590, 45), 45

@shot("12 wheat", 497, 535, FARM)
def s12(f, sc):
    hit = 509; d = ss(f, hit, hit + 5); w = math.sin(f * .9) * 5 * (f > hit)
    sink = .1 * d + .04 * d * math.sin(f * .9)
    sc.man("m", (FX, G, Z - 2), 178, la=172, ra=172, lo=2 + 6 * d, ro=2 + 6 * d, ll=26 * d, rl=-24 * d, sink=sink, side=w, hp=-30 * (1 - d) + 12 * d)
    y = G + 2.27 - sink + fall(f, hit, 6, 10)
    sc.box("hay", "hay_block", (FX - w * .03, y, Z - 2), (1.0, 1/3, 1.0), ry(10) @ rz(w))
    burst(sc, "s", f, hit, (FX, G + 2.2, Z - 2.3), ["hay_block", "yellow_terracotta"], 20, .12, .08, 20)
    sc.label("l", "50 kg", (FX, G + 2.95, Z - 2), 1.0, pop(f, 511, 517) if f >= 511 else 0)
    e = glide((FX - .9, G + 1.0, Z - 7.2), (FX - .4, G + .85, Z - 6.4), ss(f, 495, 538))
    return cam(e, (FX, G + 1.75, Z - 2), 530, 45, shake(f, hit, .07, 8)), 45

@shot("13 sugar egg", 536, 573, FARM)
def s13(f, sc):
    x, z = FX + .3, Z - 2.8; sc.box("ba", "barrel", (x, G + .5, z), (1, 1, 1), props='facing:"up"')
    for i, (n, it, at, dx, s) in enumerate((("s1", "sugar", 537, .3, .34), ("s2", "sugar", 544, .02, .34), ("eg", "egg", 562, -.25, .3))):
        k = pop(f, at, at + 7, 2.6) if f >= at else 0
        sc.item(n, it, (x + dx, G + 1 + s * .48 + fall(f, at + 4, .5, 5) * (f >= at), z - .2), s * k, rz(8 * math.sin(f * .8) * (1 - lin(f, at, at + 16))))
    tank(sc, FX - 1.6, Z - 1, 2.96)
    sc.man("m", (x + .1, G, z + 1.05), 176, lean=30 + 4 * math.sin(f * .2), hp=8, hy=keys(f, (536, -14), (546, 4), (560, 0), (568, 16)), la=26, ra=26)
    e = glide((x + .35, G + 1.42, z - 2.35), (x + .05, G + 1.36, z - 1.95), lin(f, 536, 573))
    return cam(e, (x, G + 1.2, z - .1), 600, 42), 42

@shot("14 craft it", 574, 595, FARM)
def s14(f, sc):
    x, z = FX, Z - 2; table(sc, "tb", x, z, 1 - .15 * math.sin(math.pi * lin(f, 590, 596)))
    things = [("snow_block", 1), ("snow_block", 1), ("snow_block", 1), ("hay_block", .69), ("sugar", .4), ("sugar", .4), ("egg", .35)]
    for i, (b, s) in enumerate(things):
        t = in2(f, 572, 592 + i * .3); a = i * 6.283 / 7 + 5.2 * t; r = 2.0 * (1 - t); k = s * (1 - .85 * t) * (f < 592)
        q = (x + math.cos(a) * r, G + 1.7 + .55 * math.sin(i * 1.9) * (1 - t) - .3 * t, z + math.sin(a) * r * .7)
        if b in ("sugar", "egg"): sc.item(f"i{i}", b, q, k)
        else: sc.box(f"i{i}", b, q, (k, k, k), ry(a * 90) @ rx(a * 40))
    burst(sc, "s", f, 591, (x, G + 1.2, z), ["white_concrete", "yellow_concrete"], 24, .2, .12, 12, floor=G)
    sc.man("m", (x + 1.35, G, z + 1.0), 140, la=70 + 80 * lin(f, 574, 590), ra=70 + 80 * lin(f, 574, 590), lo=20, ro=20, lean=-12 * lin(f, 574, 592))
    e = glide((x - .9, G + 1.7, z - 6.2), (x - .3, G + 1.7, z - 5.0), in2(f, 570, 595))
    return cam(e, (x + .1, G + 1.45, z), 560, 48), 48

@shot("15 cake shakes", 596, 628, (KX, G+2, KZ), (15, 15))
def s15(f, sc):
    p = lin(f, 598, 628) ** 1.5; j = 7 * p * math.sin(f * 2.1); s = 1 + .1 * p * abs(math.sin(f * 1.1))
    ktable(sc, *KT); cake(sc, "ck", (KT[0] + .02 * p * math.sin(f * 2.7), G + .8, KT[1]), s, rz(j), 1 + .12 * p * math.sin(f * 1.7))
    n = ss(f, 600, 614)
    sc.man("m", (KX + .75, G, KZ + .9), 128, lean=26 * n, hp=14, hy=-10 + 10 * n, la=10, ra=30 * n)
    e = glide((KX - .9, G + 1.6, KZ - 2.9), (KX - .6, G + 1.4, KZ - 2.1), ss(f, 594, 632))
    return cam(e, (KT[0] + .22, G + 1.1, KT[1]), 600, 42), 42

@shot("16 cake big", 629, 660, (KX, G+2, KZ), (15, 15))
def s16(f, sc):
    g = pop(f, 638, 646, 1.4) if f >= 638 else 0; k = 1 + (CAKE_K - 1) * g; br = ss(f, 640, 644)
    y = G + .8 * (1 - ss(f, 640, 645)) + .0; ktable(sc, *KT, br=br)
    wob = .16 * math.sin((f - 645) * .9) * math.exp(-(f - 645) / 6) if f >= 645 else 0
    cake(sc, "ck", (KT[0], max(y, G + .07 * br), KT[1]), k, rz(5 * math.sin(f * 2) * (f < 638)), 1 - wob)
    ring(sc, "r", f, 645, (KT[0], G, KT[1]), "terracotta", n=18, r1=2.3); burst(sc, "s", f, 641, (KT[0], G + .5, KT[1] - .6), ["spruce_planks", "stripped_spruce_log"], 16, .16, .12, 16)
    j = out3(f, 640, 650)
    sc.man("m", (KX + .75 + .75 * j, G + .3 * math.sin(math.pi * j), KZ + .5 - .2 * j), 112, la=10 + 120 * math.sin(math.pi * lin(f, 640, 660) * .8), ra=30 + 110 * math.sin(math.pi * lin(f, 640, 658) * .8), lo=8 + 25 * j, tilt=-10 * math.sin(math.pi * lin(f, 640, 654)), lean=20 * (1 - j), hp=8 - 4 * j)
    sc.label("l", "1.80 m", (KT[0], G + 1.4, KT[1] - .6), 1.25, pop(f, 649, 654) if f >= 649 else 0)
    e = glide((KX - 1.0, G + 1.35, KZ - 5.0), (KX - .6, G + 1.25, KZ - 5.9), out3(f, 629, 662))
    return cam(e, (KX + .15, G + .95, KZ), 610, 49, shake(f, 645, .1, 10)), 49

# =============================================================== the boat
def bob(f, a=1.0): return .035 * a * math.sin(f * .17), 1.6 * a * math.sin(f * .13), 2.0 * a * math.sin(f * .11 + 1)
def rower(sc, at, yaw, f, name="m", row=True, **kw):
    """The figure sitting in a boat on the place `at` (world)."""
    r = math.sin(f * .32) if row else 0
    a = dict(ll=86, rl=86, sink=.62, la=58 + 16 * r, ra=58 + 16 * r, lean=6 + 10 * r, shadow=False); a.update(kw)
    sc.man(name, at, yaw, **a)
@shot("17 row", 661, 690, LAKE)
def s17(f, sc):
    h, ti, ro = bob(f); t = lin(f, 661, 690); p = (LX - 1.2 + .9 * t, WY - .08 + h, Z - 3 - 1.9 * t); yaw = 205
    q = boat(sc, "b", p, yaw, 1, f * .32, ti, ro); rower(sc, q(0, 3.6, -5), yaw, f)
    e = glide((LX - 1.6, G + 1.3, Z - 9.4), (LX - 1.1, G + 1.1, Z - 9.0), t)
    return cam(e, (p[0], G + .75, p[2]), 560, 42), 42

JX = X + 23
FIVE = [(0, 0, 0), (-1.02, 0, 0), (1.02, 0, 0), (-.5, 1, 0), (.52, 1, 0)]
@shot("18 five blocks", 691, 736, (JX, G+2, Z))
def s18(f, sc):
    c = ss(f, 724, 732); mid = np.array([JX - .4, G + .9, Z]); k = (0, 0)
    for i, (dx, dy, dz) in enumerate(FIVE):
        hit = 695 + i * 6; y = fall(f, hit, 8, 9); q = np.array([JX - .4 + dx, G + .5 + dy + y, Z + dz])
        q = q + (mid - q) * c; s = 1 - .95 * c; s = s if f < 732 else 0
        sc.box(f"w{i}", "oak_planks", q, (s, s, s), ry([4, -7, 6, 9, -5][i] + 300 * c)); ring(sc, f"r{i}", f, hit, (JX - .4 + dx, G + dy, Z), block="spruce_planks", n=7, r1=1.1, size=.13)
        if hit <= f <= hit + 6: k = shake(f, hit, .06, 7)
    n = sum(f >= 695 + i * 6 for i in range(5))
    sc.label("l", f"{n} m³", (JX + .95, G + 2.3, Z - .6), 1.3, (pop(f, 696, 701) if f >= 696 else 0) * (1 - ss(f, 724, 729)), "#ffe14d" if n == 5 else "white")
    q = boat(sc, "b", (JX - .4, G + .02 + .25 * math.sin(math.pi * lin(f, 730, 738)), Z - .1), 115, max(.001, pop(f, 730, 736, 2.4) if f >= 730 else 0), 0, oars=True)
    burst(sc, "s", f, 731, mid, ["oak_planks", "stripped_oak_log"], 20, .18, .12, 12)
    sc.man("m", (JX + 1.75, G, Z - .55), 128, hp=-20 + 26 * ss(f, 716, 724), la=10, ra=12 + 40 * ss(f, 724, 732), hy=8 * math.sin(f * .3), lo=8)
    e = glide((JX - .7, G + 1.5, Z - 8.6), (JX - .2, G + 1.6, Z - 7.6), ss(f, 688, 738))
    return cam(e, (JX + .2, G + 1.45, Z), 560, 50, k), 50

@shot("19 small boat", 737, 777, LAKE)
def s19(f, sc):
    h, ti, ro = bob(f); p = (LX, WY - .08 + h, Z - 5); yaw = 128
    q = boat(sc, "b", p, yaw, 1, 1.2, ti, ro); rower(sc, q(0, 3.6, -5), yaw, f, row=False, la=30, ra=30, hy=-40 + 30 * ss(f, 752, 762), hp=8)
    sc.label("l", "2.0 m", (LX, G + 2.05, Z - 5), .8, pop(f, 745, 751) if f >= 745 else 0)
    e = glide((LX - .6, G + 1.7, Z - 10.4), (LX - .2, G + 1.55, Z - 9.6), ss(f, 734, 780))
    return cam(e, (LX, G + .85, Z - 5), 580, 42), 42

@shot("20 bigger", 778, 815, LAKE)
def s20(f, sc):
    g = pop(f, 797, 806, 1.6) if f >= 797 else 0; k = 1 + (BOAT_K - 1) * g; h, ti, ro = bob(f); sh = 3.5 * lin(f, 778, 797) * (f < 797) * math.sin(f * 2.2)
    dip = -.16 * math.exp(-(f - 804) / 7) * math.cos((f - 804) * .5) if f >= 804 else 0; p = (LX, WY - .08 * k + h + dip, Z - 4); yaw = 128
    q = boat(sc, "b", p, yaw, k, 1.2, ti, ro + sh); r = lin(f, 797, 809)
    rower(sc, q(0, 3.2, -5) + [0, .9 * math.sin(math.pi * r), 0], yaw, f, row=False, la=30 + 120 * math.sin(math.pi * r), ra=30 + 120 * math.sin(math.pi * r), hy=-20)
    for i in range(16):                                     # spray round the hull
        t = lin(f, 801, 815); a = i * 6.283 / 16; d = 1.8 + 1.3 * t; s = .2 * (1 - t) * (f >= 801)
        sc.box(f"sp{i}", "light_blue_concrete_powder" if i % 2 else "white_concrete_powder", (LX + math.cos(a) * d * 1.1, G - .1 + 2.0 * t * (1 - t) * (1 + i % 3 * .3), Z - 4 + math.sin(a) * d), (s, s, s), ry(i * 30))
    sc.label("l", "4.0 m" if f >= 799 else "2.0 m", (LX, G + 2.2 + .55 * g, Z - 4), 1.2 + .7 * g, 1, "#ffe14d" if f >= 799 else "white")
    e = glide((LX - .6, G + 2.2, Z - 12.0), (LX - .1, G + 2.7, Z - 13.0), ss(f, 778, 818))
    return cam(e, (LX, G + 1.0, Z - 4), 580, 42, shake(f, 802, .06, 10)), 42

@shot("21 original", 816, 849, LAKE)
def s21(f, sc):
    hit = 832; h, ti, ro = bob(f); dip = -.2 * math.exp(-(f - hit) / 7) * math.cos((f - hit) * .5) if f >= hit else 0; p = (LX, WY - .08 * BOAT_K + h + dip, Z - 4); yaw = 150
    q = boat(sc, "b", p, yaw, BOAT_K, 1.2, ti, ro); y = fall(f, hit, 4.2, 15)
    boat(sc, "c", q(0, 3.1, 1.5) + [0, y, 0], yaw + 25 * (1 - ss(f, 822, hit)), 1, 1.2, ti, ro, oars=False)
    j = math.sin(math.pi * lin(f, hit, hit + 10))
    rower(sc, q(0, 3.2, -10.5) + [0, .35 * j, 0], yaw, f, row=False, la=30 + 80 * j, ra=30 + 80 * j, hp=-26 * (1 - ss(f, 822, 834)) + 20 * ss(f, 834, 842))
    sc.label("l", "2.0 m", q(0, 13, 2) + [0, .3, .6], 1.15, pop(f, 837, 843) if f >= 837 else 0)
    e = glide((LX + 1.6, G + 4.6, Z - 10.4), (LX + 1.0, G + 5.2, Z - 10.2), ss(f, 812, 852))
    return cam(e, (LX, G + .5, Z - 4), 590, 45, shake(f, hit, .06, 9)), 45

@shot("22 alone", 850, 884, LAKE)
def s22(f, sc):
    h, ti, ro = bob(f); p = (LX, WY - .08 * BOAT_K + h, Z - 4); yaw = 180; q = boat(sc, "b", p, yaw, BOAT_K, 1.2, ti, ro)
    rower(sc, q(0, 3.2, -5), yaw, f, row=False, la=24, ra=24, lean=0, hy=keys(f, (850, 0), (856, 48), (864, 48), (870, -48), (878, -48), (884, -20)), hp=6)
    e = glide((LX - .5, G + 2.3, Z - 11.2), (LX - .25, G + 2.1, Z - 10.2), ss(f, 846, 888))
    return cam(e, (LX, G + .8, Z - 4), 560, 42), 42

SEATS = [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1), (-1, -2), (1, -2)]
CREW = [None, ("villager", ',VillagerData:{profession:"minecraft:farmer",level:1,type:"minecraft:plains"}'), ("wandering_trader", ""), ("mannequin", 'steve'), ("mannequin", 'alex'),
        ("villager", ',VillagerData:{profession:"minecraft:librarian",level:1,type:"minecraft:plains"}'), ("mannequin", 'zuri'), ("villager", ',VillagerData:{profession:"minecraft:armorer",level:1,type:"minecraft:plains"}')]
@shot("23 more people", 885, 939, LAKE)
def s23(f, sc):
    land = [0, 893, 898, 902, 906, 911, 916, 921]
    h, ti, ro = bob(f); n = sum(f >= a for a in land); dip = -.022 * n - .06 * sum(math.exp(-(f - a) / 4) for a in land[1:] if f >= a); p = (LX, WY - .08 * BOAT_K + h + dip, Z - 4); yaw = 180
    q = boat(sc, "b", p, yaw, BOAT_K, 1.2, ti * .4, ro * .4)
    for i, ((sx, row), who) in enumerate(zip(SEATS, CREW)):
        at = q(sx * 3.9, 3.05, row * 6.6 + 3.2)
        if i == 0: rower(sc, at, yaw, f, row=False, la=24, ra=24, lean=0, hy=keys(f, (885, -20), (892, -50), (905, 40), (918, -30), (930, 0)), hp=-6); continue
        kind, more = who
        if f"p{i}" not in sc.made:
            if kind == "mannequin":
                sc.mob(f"p{i}", kind, f',hide_description:1b,immovable:1b,profile:{{texture:"entity/player/{"slim" if more == "alex" else "wide"}/{more}",model:"{"slim" if more == "alex" else "wide"}"}}'); sc.made[f"p{i}"] = sc.made[f"p{i}"].replace("NoAI:1b,", "").replace("PersistenceRequired:1b,", "")
            else: sc.mob(f"p{i}", kind, more)
        y = fall(f, land[i], 7, 10); sc.at(f"p{i}", at + [0, y - .42, 0], yaw + (12 if i % 2 else -14) * math.sin(f * .12 + i), 6 * math.sin(f * .3 + i))
    if f < 925: c = (0, 0)
    e = glide((LX - 1.5, G + 2.6, Z - 11.6), (LX + 1.0, G + 4.4, Z - 11.4), ss(f, 885, 942))
    return cam(e, (LX, G + 1.15, Z - 4), 560, 45), 45

# =============================================================== the tools
def with_tools(sc, name, k_shield=1.0, k_axe=.85, twist=0):
    def left(h, R, B): S = B @ ry(180 + 14); shield(sc, name + "sh", h + S @ np.array([.02, .04, -.2]), k_shield, S)
    def right(h, R, B): axe(sc, name + "ax", h - R @ rx(90) @ np.array([0, .16, 0]), k_axe, R @ rx(90) @ ry(-90 + twist))
    return dict(holdl=left, hold=right)
@shot("24 now tools", 940, 990, SMITH)
def s24(f, sc):
    t = lin(f, 938, 966); w = walk(f, .8, 28 * (1 - lin(f, 962, 967))); up = keys(f, (966, 0), (974, 1), (984, 1), (992, .8))
    sc.man("m", (SX + 1.45 - 1.45 * t, G, SZ - 5.2 - .5 * t), 125 + 55 * ss(f, 960, 970), ll=w["ll"], rl=w["rl"], la=46 + w["la"] * .2 + 14 * up, lo=6 + 8 * up, ra=40 + w["ra"] * .5 + 62 * up, ro=6 + 9 * up, hp=-8 * up, lean=4 * (1 - t), **with_tools(sc, "t", twist=80 * up))
    e = glide((SX - .7, G + 1.35, SZ - 11.2), (SX - .25, G + 1.2, SZ - 9.7), ss(f, 938, 992))
    return cam(e, (SX - .12, G + 1.15, SZ - 5.5), 560, 43), 43

PILE = [(x, y) for y in range(3) for x in (.52, -.52)]
def pile6(sc, f, x, z, hits, lift=lambda i: np.zeros(3), sp=lambda i: I3):
    for i, (dx, y) in enumerate(PILE):
        sc.box(f"w{i}", "oak_planks", np.array([x + dx, G + y + .5 + fall(f, hits[i], 8, 9), z]) + lift(i), (1, 1, 1), ry([4, -5, -6, 3, 5, -4][i]) @ sp(i))
def ingot(sc, pos, k=1.0, R=I3): sc.item("ing", "iron_ingot", pos, .55 * k, R)
@shot("25 six blocks", 991, 1037, SMITH)
def s25(f, sc):
    hits = [1003, 1007, 1011, 1015, 1019, 1023]; x, z = SX - .75, SZ - 5; pile6(sc, f, x, z, hits)
    for i, a in enumerate(hits): ring(sc, f"r{i}", f, a, (x + PILE[i][0], G + PILE[i][1], z), block="andesite", n=6, r1=1.0, size=.12)
    k = next((shake(f, a, .06, 6) for a in reversed(hits) if f >= a), (0, 0))
    j = .12 * math.sin(math.pi * lin(f, 1003, 1009))
    sc.man("m", (SX + 1.35, G + j, SZ - 5.5), 118, la=44, ra=14, hp=keys(f, (991, -8), (1000, -30), (1012, -8), (1026, -34)), hy=6, lean=-8 * ss(f, 1010, 1026), holdl=with_tools(sc, "t")["holdl"])
    n = sum(f >= a for a in hits)
    e = glide((SX - .6, G + 1.5, SZ - 14.0), (SX - .3, G + 1.7, SZ - 13.0), ss(f, 988, 1040))
    return cam(e, (SX - .12, G + 1.75, SZ - 5), 570, 42, k), 42

@shot("26 for a shield", 1038, 1084, SMITH)
def s26(f, sc):
    x, z = SX - .75, SZ - 5; pile6(sc, f, x, z, [0] * 6); hit = 1048
    ingot(sc, (x, G + 3.2 + fall(f, hit, 2.5, 8), z - .3), 1, rz(20 * math.sin(f * .9) * (1 - lin(f, hit, hit + 14)) * (f >= hit)))
    burst(sc, "s", f, hit, (x, G + 3.05, z - .3), ["iron_block", "white_concrete"], 10, .07, .06, 12, floor=G + 3)
    up = keys(f, (1058, 0), (1072, 1))
    sc.man("m", (SX + 1.2, G, SZ - 5.9), 168, la=44 + 50 * up, lo=4, ra=12 + 26 * up, ro=10, hp=-26 + 30 * up, hy=-20 * up, holdl=with_tools(sc, "t")["holdl"])
    sc.label("l", "1.4 m", (SX + .62, G + 2.28, SZ - 6.6), 1.0, pop(f, 1073, 1079) if f >= 1073 else 0)
    t = ss(f, 1054, 1072); e = glide(glide((SX - 1.0, G + 3.5, SZ - 9.2), (SX - .9, G + 3.45, SZ - 8.6), lin(f, 1038, 1060)), (SX - .1, G + 1.5, SZ - 12.6), t); e[2] += .04 * max(0, f - 1064); e[0] += .012 * max(0, f - 1064)
    return cam(e, glide((x, G + 3.2, z), (SX + .28, G + 1.6, SZ - 5.3), t), glide((600,), (570,), t)[0], 42), 42

@shot("27 three stone", 1085, 1127, SMITH)
def s27(f, sc):
    x, z = SX - .4, SZ - 5; hits = [1093, 1102, 1111]
    for i, a in enumerate(hits):
        sc.box(f"c{i}", "cobblestone", (x, G + i + .5 + fall(f, a, 8, 9), z), (1, 1, 1), ry([5, -7, 9][i])); ring(sc, f"r{i}", f, a, (x, G + i, z), "stone", n=9, r1=1.2, size=.14)
    k = next((shake(f, a, .09, 8) for a in reversed(hits) if f >= a), (0, 0))
    sc.man("m", (SX + .95, G, SZ - 5.7), 122, ra=44, la=12, hp=keys(f, (1085, -4), (1092, -26), (1114, -34)), lean=-10 * ss(f, 1098, 1114), hold=with_tools(sc, "t")["hold"], lo=14)
    e = glide((SX + 1.0, G + .8, SZ - 11.4), (SX + .6, G + .9, SZ - 10.8), ss(f, 1082, 1130))
    return cam(e, (SX + .35, G + 1.75, SZ - 5), 570, 45, k), 45

def two_sticks(sc, f, x, z, a, b, lift=lambda i: np.zeros(3)):
    for i, (at, dx, r) in enumerate(((a, .72, -14), (b, -.72, 76))):
        sc.item(f"st{i}", "stick", np.array([x + dx, G + .52 + fall(f, at, 6, 8), z - .62]) + lift(i), 1.0, rz(r * .5 * (1 if i else -1)) @ rx(-10))
@shot("28 stone axe", 1128, 1178, SMITH)
def s28(f, sc):
    x, z = SX - .4, SZ - 5
    for i in range(3): sc.box(f"c{i}", "cobblestone", (x, G + i + .5, z), (1, 1, 1), ry([5, -7, 9][i]))
    two_sticks(sc, f, x, z, 1133, 1140); up = keys(f, (1150, 0), (1160, 1), (1170, 1), (1178, .85))
    sc.man("m", (SX + 1.25, G, SZ - 5.9), 122 + 46 * up, ra=44 + 58 * up, ro=6 + 9 * up, la=12 + 20 * up, lo=8 + 16 * up, hp=20 * (1 - up) - 10 * up, hold=with_tools(sc, "t", twist=70 * up)["hold"])
    sc.label("l", "0.9 m", (SX + 1.3, G + 2.5, SZ - 6.4), .95, pop(f, 1164, 1170) if f >= 1164 else 0)
    t = ss(f, 1144, 1160); e = glide(glide((SX - .9, G + .9, SZ - 9.6), (SX - .8, G + 1.0, SZ - 9.2), lin(f, 1128, 1150)), (SX + .5, G + 1.5, SZ - 11.8), t); e[2] += .035 * max(0, f - 1152); e[0] += .008 * max(0, f - 1152)
    return cam(e, glide((x + .1, G + .8, z), (SX + .7, G + 1.65, SZ - 5.3), t), 570, 45), 45

@shot("29 shaking", 1179, 1215, SMITH, tod=9500)
def s29(f, sc):
    p = lin(f, 1181, 1212); j = lambda i, s=1: np.array([.04 * p * s * math.sin(f * 2.3 + i * 2), .10 * p * abs(math.sin(f * 1.3 + i)) + 1.3 * in2(f, 1200, 1217) * (1 + .2 * (i % 3)), 0])
    pile6(sc, f, SX - 1.75, SZ - 4, [0] * 6, j, lambda i: rz(5 * p * math.sin(f * 1.9 + i)))
    for i in range(3): sc.box(f"c{i}", "cobblestone", np.array([SX + 1.9, G + i + .5, SZ - 4]) + j(i + 7), (1, 1, 1), ry([5, -7, 9][i]) @ rz(5 * p * math.sin(f * 2.1 + i)))
    ingot(sc, np.array([SX - 1.75, G + 3.2, SZ - 4.3]) + j(3)); two_sticks(sc, f, SX + 1.9, SZ - 4, 0, 0, lambda i: j(i + 4))
    sc.man("m", (SX + .15, G, SZ - 5.6), 180, la=46, ra=34, hy=keys(f, (1179, 0), (1186, 42), (1194, 42), (1202, -42), (1210, -42), (1215, 0)), hp=-6 - 8 * p, **with_tools(sc, "t", twist=65))
    e = glide((SX + .1, G + 1.2, SZ - 12.6), (SX + .1, G + 1.1, SZ - 10.8), ss(f, 1176, 1218)); s = .035 * p
    return cam(e, (SX + .1, G + 1.65, SZ - 5), 560, 52, (s * math.sin(f * 2.3), s * math.cos(f * 2.9))), 52

@shot("30 going up", 1216, 1250, SMITH, tod=9500)
def s30(f, sc):
    p = lin(f, 1214, 1250)
    stuff = [("oak_planks", 1)] * 6 + [("cobblestone", 1)] * 3
    for i, (b, s) in enumerate(stuff):
        a = i * 6.283 / 9 + 5.5 * p * p; r = 2.4 * (1 - .75 * p * p); y = 2.6 + 6.5 * p + .8 * math.sin(i * 2.4); sc.box(f"u{i}", b, (SX + .1 + math.cos(a) * r, G + y, SZ - 4.6 + math.sin(a) * r), (s, s, s), ry(a * 80) @ rx(60 * p + i * 30))
    for i, it in enumerate(("stick", "stick", "iron_ingot")):
        a = i * 2.1 + 7 * p; sc.item(f"v{i}", it, (SX + .1 + math.cos(a) * 1.5, G + 3.0 + 6 * p, SZ - 4.6 + math.sin(a) * 1.5), .8, rz(a * 60))
    g = ss(f, 1234, 1250)
    sc.shadow("big", (SX + .1, G + .02, SZ - 5.4), .1 + 5.5 * g, .9)
    sc.man("m", (SX + .1, G, SZ - 5.6), 180, la=20 + 12 * p, ra=20 + 12 * p, lo=12, ro=12, hp=-20 - 40 * ss(f, 1216, 1226), lean=-12 * p, **with_tools(sc, "t", twist=65))
    e = glide((SX + 1.0, G + .45, SZ - 9.6), (SX + .5, G + .35, SZ - 9.2), p)
    return cam(e, glide((SX + .1, G + 2.4, SZ - 5), (SX + .1, G + 3.4, SZ - 5), smooth(p)), 560, 58), 58

# =============================================================== the largest set of tools ever
EX, EZ = X, Z + 1.5; EVE = 11900
SHP, AXP = (EX + 2.2, G + 5.786 / 2, EZ + .35), (EX - 1.3, G + .1, EZ + .35)
@shot("31 combine", 1251, 1285, (EX, G+3, EZ), tod=EVE)
def s31(f, sc):
    a, b = 1261, 1271; k = shake(f, b, .28, 14) if f >= b else shake(f, a, .28, 12)
    shield(sc, "S", np.array(SHP) + [0, fall(f, a, 16, 8), 0], SHIELD_K, rz(2 * math.sin(f * 1.6) * math.exp(-max(0, f - a) / 5)))
    axe(sc, "A", np.array(AXP) + [0, fall(f, b, 18, 8), 0], AXE_K, rz(3 * math.sin(f * 1.6) * math.exp(-max(0, f - b) / 5)))
    sc.shadow("d1", (SHP[0], G + .02, EZ), .1 + 1.9 * ss(f, 1251, a), .8); sc.shadow("d2", (AXP[0], G + .02, EZ), .1 + 1.6 * ss(f, 1258, b), .8)
    ring(sc, "r", f, a, (SHP[0], G, EZ), n=16, r1=3.4, size=.4); ring(sc, "q", f, b, (AXP[0], G, EZ), n=16, r1=3.0, size=.4)
    burst(sc, "s", f, a, (SHP[0], G + .1, EZ - .3), ["dirt", "grass_block"], 14, .2, .22, 20, 1.6); burst(sc, "t", f, b, (AXP[0], G + .1, EZ - .3), ["dirt", "grass_block"], 14, .2, .22, 20, 1.6, 2)
    j = math.sin(math.pi * lin(f, a, a + 9)) + math.sin(math.pi * lin(f, b, b + 9))
    sc.man("m", (EX + .1, G + .5 * j, EZ - .3), 180, la=30 + 110 * j, ra=30 + 110 * j, lo=10 + 30 * j, ro=10 + 30 * j, hy=keys(f, (1251, 0), (1262, 0), (1266, 60), (1271, 60), (1276, -60), (1285, -50)), hp=-34)
    e = glide((EX + .5, G + 1.3, EZ - 13.4), (EX + .2, G + 1.1, EZ - 12.6), ss(f, 1248, 1288))
    return cam(e, (EX + .65, G + 3.3, EZ), 725, 44, k), 44

@shot("32 the set", 1286, 1318, (EX, G+3, EZ), tod=EVE)
def s32(f, sc):
    up = keys(f, (1286, 0), (1298, 1)); w = math.sin(f * .45) * 1.6
    shield(sc, "S", (EX + 1.85, G + 2.95 + .35 * up, EZ + .35), SHIELD_K, ry(6) @ rz(w * .8))
    axe(sc, "A", (EX - .52, G + 1.05 + .55 * up, EZ - .45), AXE_K, rz(5 + 3 * up + w))
    sc.man("m", (EX, G, EZ), 180, la=78 + 30 * up, ra=86 + 50 * up, lo=14, ro=10, ll=10 * up, rl=-14 * up, hp=-14 * up, lean=-6 * up, side=w)
    sc.label("l", "5.8 m", (EX + 2.0, G + 6.45, EZ - .6), 2.1, pop(f, 1300, 1306) if f >= 1300 else 0, "#ffe14d")
    sc.label("k", "7.0 m", (EX - 1.35, G + 8.75, EZ - .6), 2.1, pop(f, 1306, 1312) if f >= 1306 else 0, "#ffe14d")
    e = glide((EX - .9, G + .5, EZ - 9.8), (EX - .4, G + .8, EZ - 14.2), out3(f, 1284, 1322))
    return cam(e, glide((EX + .3, G + 2.6, EZ), (EX + .45, G + 4.0, EZ), out3(f, 1284, 1322)), glide((760,), (640,), out3(f, 1284, 1322))[0], 41), 41

@shot("33 too heavy", 1319, 1353, (EX, G+3, EZ), tod=EVE)
def s33(f, sc):
    a, b = 1332, 1343; back = in2(f, 1319, a); tip = in2(f, 1331, b)
    R = rz(8 * (1 - back)) @ rx(-58 * back); bounce = 2.5 * math.sin((f - a) * .8) * math.exp(-(f - a) / 5) if f >= a else 0
    axe(sc, "A", (EX - .55, G + 1.6 - .5 * back, EZ - .2), AXE_K, R @ rx(bounce))
    base = np.array([EX + .75 * (1 - tip) + .75, G + .1, EZ + .35 - 1.1 * tip]); S = ry(8 * (1 - tip)) @ rx(-88 * tip)       # it falls towards us, onto him
    shield(sc, "S", base + S @ np.array([0, 2.9, 0]) + [.35 * (1 - tip) + .95 * tip, .3 * (1 - tip), 0], SHIELD_K, S)
    ring(sc, "r", f, b, (EX + 1.7, G, EZ - 3.4), n=20, r1=4.2, size=.45)
    burst(sc, "s", f, a, (EX - .6, G + 4.4, EZ + 5.4), ["dark_oak_planks", "oak_planks", "dark_oak_log"], 26, .22, .3, 21, 1.5)
    flat = ss(f, 1337, b)
    sc.man("m", (EX, G, EZ - .3 - .5 * flat), 180, la=108 + 40 * back + 20 * flat, ra=136 + 30 * back + 14 * math.sin((f - b) * .9) * (f > b + 3), lo=14 + 30 * flat, ro=10 + 30 * flat, hy=-50 * ss(f, a, a + 4) * (1 - flat) + 40 * flat, tilt=86 * flat, hp=-14 + 10 * back, sink=-.13 * flat, lean=-12 * back * (1 - flat))
    k = shake(f, b, .3, 12) if f >= b else shake(f, a, .22, 10)
    e = glide((EX - 1.7, G + 2.4, EZ - 14.6), (EX - 1.3, G + 3.2, EZ - 13.6), ss(f, 1316, 1356))
    return cam(e, (EX + .55, G + 2.9, EZ), 700, 44, k), 44

if __name__ == "__main__":
    a = sys.argv[1:]; big = "big" in a; a = [q for q in a if q != "big"]; only = None
    if "try" in a: i = a.index("try"); only = [int(q) for q in a[i+1].split(",")]; a = a[:i]
    for name, (p, q, fn, tod) in SHOTS.items():
        if a != ["all"] and not any(name.startswith(w) for w in a): continue
        nums = None
        if only is not None or "3" in a: pass
        film(name, p, q, fn, tod, only=[n for n in only if p <= n <= q] if only else None, big=big)
