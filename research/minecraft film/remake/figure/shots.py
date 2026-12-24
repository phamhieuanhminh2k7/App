"""All shots of the remake.   python shots.py look [numbers]   : a few pictures of each, in one job
                              python shots.py film [numbers]   : all pictures, one job a shot"""
from kit import *
g = G
SHOTS = {}
def shot(no, f0, f1, anchor, cam, **kw):
    def deco(fn): SHOTS[no] = (f0, f1, anchor, fn, cam, kw); return fn
    return deco
def go(c0, c1, a0, a1=None, e=None, shake=None, fov=None):
    """Camera from c0 to c1 looking from a0 to a1. shake = (picture, strength): a knock that dies away."""
    def f(k, n):
        t = k / (n - 1); t = e(t) if e else t
        c, a = mix(c0, c1, t), mix(a0, a1 or a0, t)
        for q, s in (shake or ()):
            if k >= q:
                w = s * math.exp(-(k - q) / 4.5); d = [w * math.sin((k - q) * 2.3 + .8), w * math.sin((k - q) * 2.9 + 1.9), 0]
                a = [a[0] + d[0], a[1] + d[1], a[2] + d[0]]; c = [c[0] + d[0] * .4, c[1] + d[1] * .4, c[2]]
        return (c, a) if not fov else (c, a, fov)
    return f
def walk(k, sp=.45, amp=32): s = math.sin(k * sp) * amp; return {"lL": (s, 0), "lR": (-s, 0)}
def bump(k, a, d=8): return math.sin(math.pi * seg(k, a, a + d))
def out(t): return 1 - (1 - clamp(t)) ** 3
HEADS = ["smooth_stone_slab", "oak_slab", "sandstone_slab", "brick_slab", "prismarine_slab", "cherry_slab", "purpur_slab", "cut_copper_slab"]

# The game lights faces to the north and south best: these shots are turned so that the camera looks north or south.
FARM = dict(move=Move((1018.5, 481.8), (1018.5, 479.6), 90))       # before the wheat, camera looks north
SHORE = dict(move=Move((990.2, 492.0), (970.0, 470.5), 90))        # on the north shore, camera looks south over the lake
WATER = dict(move=Move((971.0, 498.0), (966.0, 490.0), 90))
# ================= 1-2 the claim
TX, TZ = 1000.3, 504.5
PILE = [("oak_planks", 1), ("hay_block", .85), ("milk", .95), ("cobblestone", .9), ("oak_planks", .8), ("iron_block", .55), ("cake", .8)]
def piece(S, t, b, p, s, R=I):
    if b == "milk": S.box(t + "m", "snow_block", p, s * .93, R); S.box(t + "g", "glass", p, s, R)
    elif b == "cake": S.box(t, b, p, s, R)
    else: S.box(t, b, p, s, R)
def tower(k):
    y, o = g + 1.0, []
    for i, (b, s) in enumerate(PILE):
        sw = .055 * i ** 1.45 * math.sin(k * .17 + .4)
        o.append((b, s, np.array([TX + sw, y + s / 2, TZ + .03 * i * math.sin(k * .2)]), Rz(-math.degrees(.07 * i * math.sin(k * .17 + .4)) * .8) @ Ry(i * 17)))
        y += s
    return o
@shot(1, 1, 50, (1000, g + 2, 504), go((998.6, g + .9, 498.0), (998.9, g + 1.1, 498.9), (1000.75, g + 2.6, 504.5), (1000.75, g + 2.5, 504.5)), fov=54)
def s1(S, k, n):
    S.box("t", "crafting_table", (TX, g + .5, TZ), 1)
    for i, (b, s, p, R) in enumerate(tower(k)): piece(S, f"p{i}", b, p, s, R)
    sw = math.sin(k * .17 + .4)
    S.man("m", (TX + 1.25 + .12 * sw, g, TZ - .1), 95, lean=-6 + 5 * sw, head=(0, -32 + 6 * sw), aL=(118 + 14 * sw, 6), aR=(128 - 14 * sw, 6), lL=(12 * sw, 3), lR=(-12 * sw, 3))
@shot(2, 51, 80, (1000, g + 2, 504), go((998.7, g + 1.1, 498.9), (998.9, g + 1.0, 499.6), (1000.75, g + 2.3, 504.5), (1001.35, g + .95, 504.3), out, shake=[(2, .16), (12, .22)]), fov=60)
def s2(S, k, n):
    if k < 2: S.box("t", "crafting_table", (TX, g + .5, TZ), 1 + .06 * k)
    S.burst("b", "crafting_table", (TX, g + .6, TZ), k, 2, n=22, power=.15, size=.24)
    S.burst("d", "white_concrete", (TX + .7, g + .7, TZ - .3), k, 13, n=16, power=.12, size=.17, seed=5)
    land = [(.55, .5), (-.75, -.35), (1.5, .9), (-.1, .75), (2.3, .7), (.25, -.45), (1.45, .75)]
    base = [0, 0, 0, .0, 0, 0, .95]
    for i, (b, s, p, R) in enumerate(tower(50)):
        t = max(0, k - 2 - i * .5); T = 7 + i * 1.1
        if t < T:
            y = p[1] + .12 * t - (p[1] + .12 * T - (g + base[i] + s / 2)) * (t / T) ** 2; q = t / T
        else:
            y = g + base[i] + s / 2 + .12 * abs(math.sin((t - T) * .9)) * math.exp(-(t - T) / 3); q = 1
        x = p[0] + (TX + land[i][0] - p[0]) * q; z = p[2] + (TZ + land[i][1] - p[2]) * q
        piece(S, f"p{i}", b, (x, y, z), s, R @ Rx(150 * q * (1 - q)) @ Rz(80 * q * (1 - q)))
    f = ease(seg(k, 6, 13))
    S.man("m", (TX + 1.3 - .1 * f, g + .3 * bump(k, 6, 9) + .12 * f, TZ - .1 - .65 * f), 95, tip=-84 * f, lean=-10, head=(0, -20), aL=(118 + 40 * f, 20), aR=(128 + 30 * f, 25), lL=(35 * bump(k, 6, 14) + 8, 6), lR=(20 * bump(k, 9, 14), 6))

# ================= 3-8 the button
@shot(3, 81, 107, (998, g + 1.5, 510), go((996.55, g + 1.8, 509.6), (996.8, g + 1.7, 509.9), (998.5, g + 1.2, 511.5)), fov=48)
def s3(S, k, n):
    pr = k >= 12 and k < 22
    S.box("b", "oak_button[face=wall,facing=north,powered=%s]" % ("true" if pr else "false"), (998.56, g + 1.27, 511.5), 1)
    r = ease(seg(k, 2, 12)) - .16 * ease(seg(k, 21, 26))
    S.man("m", (998.9, g, 511.02 + .2 * r), 0, head=(10, 14), aR=(20 + 70 * r, 0), aL=(-4, 5), lean=3 * r)
BX = (1000.0, 504.6)
def little(S, tag, p, s=1.0, R=I, st="face=floor,facing=north"): S.box(tag, f"oak_button[{st}]", (p[0], p[1] + s / 2, p[2]), s, R)
@shot(4, 108, 170, (1000, g + 1, 504), go((999.8, g + 1.7, 498.9), (1000.0, g + 1.3, 501.2), (1000.6, g + .85, 504.6), (1000.4, g + .4, 504.6), ease, shake=[(14, .10)]), fov=48)
def s4(S, k, n):
    c = seg(k, 48, 54)
    if c < 1:
        s = lerp(1, .3, ease(c)); S.box("p", "oak_planks", (BX[0], g + s / 2 + fall(k, 14, 7), BX[1]), s, Ry(12 + 200 * c * c))
    else: little(S, "b", (BX[0], g + .25 * bump(k, 54, 7), BX[1]), 1, Ry(12))
    S.burst("d", "grass_block", (BX[0], g + .05, BX[1]), k, 14, n=12, power=.11, size=.1)
    S.burst("c", "oak_planks", (BX[0], g + .3, BX[1]), k, 53, n=22, power=.11, size=.13, seed=3)
    if 20 <= k < 47: S.measure("l", (BX[0] - .5, g + 1.14, BX[1] - .5), (BX[0] + .5, g + 1.14, BX[1] - .5), "1 m", seg(k, 20, 26), 1.3)
    j = bump(k, 14, 9)
    S.man("m", (1001.65 + .15 * seg(k, 14, 18), g + .22 * j, 504.9), 95, lean=-12 * j + 16 * ease(seg(k, 54, 61)), head=(0, 8 + 14 * seg(k, 52, 58) - 25 * bump(k, 2, 12)), aL=(15 + 70 * j, 10 + 30 * j), aR=(10 + 70 * j, 10 + 30 * j), lL=(18 * j, 0), lR=(-18 * j, 0))
@shot(5, 171, 212, (1000, g + 1, 504), go((999.75, g + .5, 502.2), (999.85, g + .46, 502.5), (1000.15, g + .13, 504.45)), fov=54)
def s5(S, k, n):
    little(S, "b", (BX[0], g, BX[1] - .15), 1, Ry(12))
    sh = math.sin((k - 14) * .62) * 34 * seg(k, 13, 17) * (1 - seg(k, 34, 39))
    S.measure("l", (BX[0] - .19, g + .2, BX[1] - .3), (BX[0] + .19, g + .2, BX[1] - .3), "38 cm", seg(k, 2, 8), .5, off=(0, .06, 0), bar=.012)
    S.man("m", (1000.35, g, 505.75), 180, crouch=.55, lean=10, head=(sh, 20), aL=(8, 26), aR=(8, 26))

BB = np.array([1018.6, g + .5, 506.5])
def pieces():
    """The block really cut into buttons of 6 x 4 x 2 pixels: 84 fit whole, the 85th comes from what is left."""
    o, u = [], 1 / 16
    for x in range(2):
        for y in range(4):
            for z in range(8): o.append(((6 * x + 3, 4 * y + 2, 2 * z + 1), (6, 4, 2)))
    for y in range(2):
        for z in range(8): o.append(((14, 6 * y + 3, 2 * z + 1), (4, 6, 2)))
    for y in range(2):
        for z in range(2): o.append(((14, 13 + 2 * y, 6 * z + 3), (4, 2, 6)))
    o.append(((14, 14, 14), (4, 3.4, 3.4)))
    return [((np.array(c) * u - .5), np.array(s) * u) for c, s in o]
PC = pieces()
def cloud(i, e, k):
    c, s = PC[i]; r = random.Random(i)
    w = .05 * e * np.array([math.sin(k * .2 + i), math.sin(k * .23 + 2 * i), math.sin(k * .17 + 3 * i)])
    return BB + c * (1 + .95 * e) + np.array([0, .5 * e, 0]) + w, Ry(r.uniform(-30, 30) * e) @ Rx(r.uniform(-25, 25) * e)
def chop(k, hit, up=14):
    """Arm angle of a chop: lifts, strikes on `hit`, stays."""
    return lerp(40, 165, ease(seg(k, hit - up, hit - 5))) if k < hit - 5 else lerp(165, 42, seg(k, hit - 5, hit) ** 2)
@shot(6, 213, 263, (1019, g + 1, 506), go((1018.2, g + 1.6, 501.4), (1018.6, g + 1.4, 502.0), (1019.25, g + 1.05, 506.5), (1019.05, g + 1.0, 506.5), shake=[(26, .09)]), fov=52)
def s6(S, k, n):
    if k < 26: S.box("p", "oak_planks", BB, 1)
    else:
        e = out(seg(k, 26, 40))
        for i, (c, s) in enumerate(PC):
            p, R = cloud(i, e, k + 213); S.box(f"q{i}", "oak_planks", p, s * .985, R)
    S.burst("d", "oak_planks", BB + [0, .5, 0], k, 26, n=12, power=.12, size=.07)
    a = chop(k, 26, 20)
    h = S.man("m", (1020.2 + .35 * ease(seg(k, 29, 40)), g, 506.6), 92, lean=lerp(-8, 24, seg(k, 21, 26)) - 20 * ease(seg(k, 29, 38)), aR=(a, -4), aL=(a, -8), head=(0, 10), lL=(-14, 4), lR=(18, 4))
    q, R = h["R"]; S.axe("x", "iron_axe", q, R @ [0, -.45, .9], R @ [0, -.9, -.45], 1.0, g=(.22, -.24))
def wall(i):
    c, r = i % 10, i // 10
    return np.array([1020 + (4.5 - c) * .56 + (0 if r < 8 else -1.4), g + 5.15 - r * .44, 511.93])
@shot(7, 264, 336, (1020, g + 3, 509), go((1019.4, g + 2.0, 500.6), (1020.3, g + 2.4, 499.6), (1019.6, g + 2.0, 510.5), (1020, g + 2.75, 511), ease), fov=49)
def s7(S, k, n):
    done = 0
    for i in range(85):
        a = 1 + i * 44 / 84; t = seg(k, a, a + 8.5); p, R = cloud(i, 1, k + 264); s = PC[i][1]
        if t >= 1: done += 1
        if t <= 0: S.box(f"q{i}", "oak_planks", p, s * .985, R)
        else:
            e = ease(t); q = mix(p, wall(i), e); q[1] += 1.0 * math.sin(math.pi * e); q[2] -= .7 * math.sin(math.pi * e)
            if t < 1: S.box(f"q{i}", "oak_planks", q, mix(s * .985, np.array([.375, .25, .125]), e), R if e < .5 else Ry(200 * (1 - e)) @ Rx(200 * (1 - e)))
            else: S.box(f"w{i}", "oak_button[face=wall,facing=north]", wall(i) + [0, 0, -.43], 1)
    if done:
        S.text("n", f"{done}", (1020, g + 5.75, 511.2), 5.2 + (.9 * (1 - seg(k, 54, 62)) if done == 85 else 0), "#ffe14d" if done == 85 else "white")
    S.man("m", (1021.0, g, 507.6), 8, head=(12 * math.sin(k * .13), -24 - 6 * math.sin(k * .1)), aR=(6 + 110 * ease(seg(k, 56, 64)), -14 * seg(k, 56, 64) + 4), aL=(4, 6))
@shot(8, 337, 377, (1019, g + 1, 510), go((1019.9, g + 1.15, 506.2), (1019.4, g + 1.2, 506.7), (1018.78, g + 1.0, 511.6)), fov=48)
def s8(S, k, n):
    s = 1 + 3.4 * pop(seg(k, 20, 28)) + (.03 * math.sin(k * 1.9) if 12 < k < 20 else 0)
    pr = "true" if 33 <= k < 39 else "false"
    S.box("b", f"oak_button[face=wall,facing=north,powered={pr}]", (1019.3, g + 1.32, 512.0 - s / 2), s)
    j = bump(k, 21, 9); x = 1018.15 - .2 * seg(k, 21, 26)
    S.measure("l", (1019.3 - .825, g + 2.06, 511.4), (1019.3 + .825, g + 2.06, 511.4), "1.65 m", seg(k, 28, 33), 1.35)
    S.man("m", (x, g + .25 * j, 510.75), -50 - 10 * j, lean=-14 * j + 7 * seg(k, 29, 33), head=(0, 4 - 10 * j), aL=(20 + 66 * ease(seg(k, 27, 33)) + 60 * j, 12 * j - 8), aR=(5 + 60 * j, 6 + 30 * j), lL=(20 * j, 0), lR=(-20 * j, 0))

# ================= 9-15 the cake
FX, FZ = 1018.0, 482.0
def table(S):
    S.tiles("tt", "spruce_planks", (FX, g + .80, FZ), (1.3, .12, 1.7), parts=[1, 1, 2])
    for i, (a, b) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))): S.box(f"tl{i}", "spruce_log", (FX + a * .52, g + .37, FZ + b * .72), (.14, .74, .14))
@shot(9, 378, 426, (1018, g + 1, 482), go((1013.4, g + 1.9, 482.4), (1014.2, g + 1.8, 482.2), (1018.0, g + .95, 481.72)), fov=46, **FARM)
def s9(S, k, n):
    table(S); S.box("c", "cake", (FX, g + 1.36, FZ), 1)
    t = ease(seg(k, 10, 22)); u = ease(seg(k, 24, 32))
    S.man("m", (1018.0, g, 480.72), 4, lean=4 + 20 * t, head=(10 * math.sin(k * .16), 14), aL=(10 + 62 * u, 4), aR=(10 + 62 * u, 4))
    S.measure("l", (FX - .5, g + 1.5, FZ - .4375), (FX - .5, g + 1.5, FZ + .4375), "88 cm", seg(k, 24, 31), 1.0, off=(0, .1, 0), bar=.028)
@shot(10, 427, 467, (1018, g + 1, 482), go((1013.7, g + 1.8, 481.8), (1014.1, g + 1.65, 481.7), (1018.0, g + 1.0, 481.55)), fov=46, **FARM)
def s10(S, k, n):
    table(S); S.box("c", "cake", (FX, g + 1.36, FZ), 1)
    t = ease(seg(k, 6, 14)); u = ease(seg(k, 14, 22)) * (1 - .25 * seg(k, 34, 40))
    S.man("m", (1018.0, g + .06 * bump(k, 15, 8), 480.72), lerp(4, 84, t), lean=lerp(24, -4, t), head=(lerp(0, 14, t), lerp(22, -4, t)), aL=(lerp(40, 45, t), 8 + 48 * u), aR=(lerp(40, 45, t), 8 + 48 * u))
def cow(x, z, yaw):
    a, y, b = FARM["move"].p((x, g, z))
    return f"summon cow {a:.2f} {g} {b:.2f} {{Tags:[\"rm_figure\"],NoAI:1b,Silent:1b,DeathLootTable:\"minecraft:empty\",Rotation:[{yaw}f,0f]}}"
def milk(S, t, p, s=1.0, R=I): S.box(t + "m", "snow_block", p, s * .94, R); S.box(t + "g", "glass", p, s, R)
@shot(11, 468, 504, (1019, g + 1, 481), go((1013.3, g + .9, 481.4), (1013.9, g + 1.0, 481.7), (1019, g + 1.35, 481.85), (1019, g + 1.75, 481.85), ease, shake=[(6, .06), (13, .06), (20, .09)]), fov=54,
      before=[cow(1022.6, 480.0, 20), cow(1023.4, 483.3, -30)], **FARM)
def s11(S, k, n):
    for i, (l, o) in enumerate(((6, 0), (13, .07), (20, -.04))):
        milk(S, f"q{i}", (1019, g + .5 + i + fall(k, l, 6), 481.25 + o), 1.0, Ry(4 * math.sin(i * 4)))
        S.burst(f"d{i}", "snow_block", (1018.5, g + i + .1, 481.3), k, l, n=9, power=.1, size=.09, seed=i)
    if k >= 19: S.text("n", "3000 L", (1018.4, g + 3.3, 481.75), 1.75 * pop(seg(k, 19, 25)), "white")
    j = max(bump(k, l, 6) for l in (6, 13, 20)); t = seg(k, 10, 22)
    S.man("m", (1018.9, g + .16 * j, 482.55 + .1 * seg(k, 13, 16)), 160, head=(0, -34 * t), lean=-8 * j - 5 * t, aL=(12 + 60 * j, 8 + 25 * j), aR=(12 + 60 * j, 8 + 25 * j))
def track12(k, n):
    z = 477.6 + 2.6 * k / (n - 1); return (1019.7, g + 1.25, z + .2), (1024.6, g + 1.45, z + .15)
@shot(12, 505, 535, (1024, g + 1, 479), track12, fov=48, **FARM)
def s12(S, k, n):
    z = 477.6 + 2.6 * k / (n - 1); w = math.sin(k * .5)
    h = S.man("m", (1024.6, g + .03 * abs(w), z), 0, lean=6, roll=4 * w, head=(-30, 6), aL=(172, 10), aR=(172, 10), **walk(k, .5, 26))
    top = (h["L"][0] + h["R"][0]) / 2
    S.box("b", "hay_block", top + [0, .45, 0], .8, Rz(5 * w) @ Rx(4 * w))
    if k >= 4: S.text("n", "50 kg", top + [-.5, 1.0, 0], 2.2 * pop(seg(k, 4, 10)))
@shot(13, 536, 573, (1018, g + 1, 482), go((1014.9, g + 1.5, 481.75), (1015.25, g + 1.45, 481.9), (1018, g + .93, 482.02)), fov=43, **FARM)
def s13(S, k, n):
    table(S)
    for i, (id, l, z) in enumerate((("sugar", 3, 481.62), ("sugar", 9, 482.0), ("egg", 26, 482.38))):
        S.item(f"i{i}", id, (FX - .25, g + .86 + .15 + fall(k, l, 2.5, .03), z), .36, Ry(90 + 14 * math.sin(i * 2)))
    S.man("m", (1019.3, g, 482.05), 90, crouch=.75, lean=8, head=(lerp(12, -14, ease(seg(k, 20, 28))), 12 - 14 * bump(k, 24, 8)), aL=(55, 4), aR=(55, 4))
@shot(14, 574, 595, (1018, g + 1, 482), go((1012.4, g + 1.3, 481.5), (1012.8, g + 1.2, 481.8), (1018.5, g + .95, 482.25)), fov=46, **FARM)
def s14(S, k, n):
    c = np.array([1018.5, g + 1.2, 481.5]); th = [("milk", .55)] * 3 + [("wheat", .7)] * 3 + [("sugar", .45)] * 2 + [("egg", .45)]
    e = seg(k, 0, 19)
    if k < 20:
        for i, (b, s) in enumerate(th):
            a = i * 2 * math.pi / 9 + 9 * e * e + .6; r = 1.35 * (1 - e ** 2.2); q = s * (1 - .75 * e ** 3)
            p = c + [r * math.cos(a), .35 * math.sin(a * 2 + i) * (1 - e) - .5 * e ** 3, r * math.sin(a)]
            if b == "milk": milk(S, f"m{i}", p, q, Ry(math.degrees(a)))
            else: S.item(f"i{i}", b, p, q, Ry(90))
    S.burst("d", "white_concrete", c + [0, -.4, 0], k, 18, n=24, power=.14, size=.2)
    if k >= 19: S.box("c", "cake", (c[0], g + .5, c[2]), 1)
    S.man("m", (1018.6, g, 483.45), 180, lean=-10 * e, head=(0, -4), aL=(30 + 80 * e, 10), aR=(30 + 80 * e, 10))
@shot(15, 596, 660, (1018, g + 1, 482), go((1013.0, g + 1.35, 481.6), (1013.5, g + 1.25, 481.7), (1018.5, g + .85, 481.95), (1018.5, g + .88, 481.72), shake=[(46, .08)]), fov=48, **FARM)
def s15(S, k, n):
    w = seg(k, 14, 40); q = 1 + (.05 * w * math.sin(k * 1.7) if k < 41 else 0) + 1.0 * pop(seg(k, 41, 49))
    wob = 1 + .06 * math.sin((k - 47) * 1.1) * math.exp(-(k - 47) / 5) if k > 47 else 1
    S.box("c", "cake", (1018.5, g + q * wob / 2, 481.5), (q / math.sqrt(wob), q * wob, q / math.sqrt(wob)))
    S.burst("d", "white_concrete", (1018.0, g + .4, 481.5), k, 43, n=18, power=.13, size=.11)
    S.measure("l", (1017.5, g + 1.16, 480.625), (1017.5, g + 1.16, 482.375), "1.75 m", seg(k, 50, 55), 1.35)
    j = bump(k, 42, 10)
    S.man("m", (1018.9 + 1.0 * ease(seg(k, 41, 48)), g + .3 * j, 482.65), lerp(180, 135, seg(k, 41, 48)), lean=lerp(16, 0, seg(k, 38, 44)) - 12 * j, head=(0, lerp(22, 4, seg(k, 38, 46))), aL=(14 + 80 * j + 45 * ease(seg(k, 53, 60)), 6 + 24 * j), aR=(14 + 80 * j, 6 + 24 * j), lL=(18 * j, 0), lR=(-18 * j, 0))

# ================= 16-21 the boat
WY = -60.27                                              # the underside of a floating boat
def seat(S, tag, base, W, q, xz, yaw, drop=0.0, **kw):
    """A sitting figure: hips on the boat's floor at (x, z) of the boat."""
    p = np.array(base) + W @ np.array([xz[0], .19 * q + .10, xz[1]]) + [0, drop, 0]
    a = dict(lL=(88, 7), lR=(88, 7), shadow=0); a.update(kw)
    return S.man(tag, p - np.array([0, 12 * PX, 0]), yaw, **a)
def cam16(k, n):
    t = k / (n - 1); return (979.3, g + 1.35, 498.6), (lerp(970.6, 973.4, t), g + .3, lerp(496.6, 497, t))
@shot(16, 661, 682, (973, g + 1, 497), cam16, fov=31, **WATER)
def s16(S, k, n):
    x = lerp(970.6, 973.6, k / (n - 1)); w = math.sin(k * .42); b = (x, WY + .02 * w, 497); W = S.boat("b", b, -80, 1, 2 * w, 1.5 * w, oars=w)
    seat(S, "m", b, W, 1, (0, -.25), -80, lean=9 * w, aL=(58 + 18 * w, 14), aR=(58 + 18 * w, 14), head=(0, 4))
@shot(17, 683, 736, (990, g + 1, 492), go((996.6, g + 1.1, 492.5), (997.0, g + 1.2, 492.3), (990.5, g + 1.1, 492.2), (990.5, g + 2.35, 492.15), ease, shake=[(5, .06), (12, .06), (20, .06), (28, .06), (38, .08)]), fov=56, **SHORE)
def s17(S, k, n):
    for i, l in enumerate((5, 12, 20, 28, 38)):
        z = 491.55 + .09 * math.sin(i * 2.4)
        S.box(f"p{i}", "oak_planks", (990.5, g + i + .5 + fall(k, l, 7), z), 1, Ry(5 * math.sin(i * 5)))
        S.burst(f"d{i}", "grass_block" if i == 0 else "oak_planks", (991.0, g + i + .05, z), k, l, n=8, power=.1, size=.09, seed=i)
    j = max(bump(k, l, 6) for l in (5, 12, 20, 28, 38)); t = seg(k, 6, 36)
    S.man("m", (990.8, g + .18 * j, 492.95 + .15 * seg(k, 5, 9)), 168, lean=-9 * j - 8 * t, head=(0, 4 - 42 * t), aL=(10 + 75 * j, 6 + 28 * j), aR=(10 + 75 * j, 6 + 28 * j), lL=(16 * j, 0), lR=(-16 * j, 0))
def size18(k):
    return 1 + .09 * pop(seg(k, 33, 37)) + .09 * pop(seg(k, 45, 49)) + .09 * pop(seg(k, 54, 58)) + .71 * pop(seg(k, 61, 69))
@shot(18, 737, 815, (990, g + 1, 492), go((996.4, g + 2.1, 491.8), (998.8, g + 2.7, 492.0), (990.2, g + .55, 492.2), (990.2, g + .6, 492.1), ease, shake=[(63, .09)]), fov=46, **SHORE)
def s18(S, k, n):
    q = size18(k); S.boat("b", (989.8, g, 491.4), -64, q)
    S.burst("d", "grass_block", (991.0, g + .05, 492.0), k, 63, n=16, power=.13, size=.12)
    j = bump(k, 62, 10); p = seg(k, 61, 70)
    S.man("m", (991.3 + .1 * p, g + .3 * j, 492.95 + .85 * ease(p)), 150, lean=lerp(12, 0, p) - 16 * j, head=(6, 14 - 10 * p), aL=(12 + 80 * j, 8 + 30 * j), aR=(12 + 80 * j, 8 + 30 * j), lL=(24 * j, 0), lR=(-24 * j, 0))
@shot(19, 816, 849, (990, g + 1, 492), go((999.4, g + 4.6, 491.2), (999.0, g + 5.0, 491.5), (990.6, g + .2, 491.6)), fov=45, **SHORE)
def s19(S, k, n):
    S.boat("a", (990.4, g, 490.6), -90, 1.98); S.boat("b", (990.4, g, 493.25), -90, 1)
    S.measure("l", (988.4, g + 1.25, 490.6), (992.4, g + 1.25, 490.6), "4 m", seg(k, 3, 9), 2.0, off=(0, .2, 0), bar=.05)
    S.measure("m", (989.4, g + .75, 493.25), (991.4, g + .75, 493.25), "2 m", seg(k, 9, 15), 2.0, off=(0, .2, 0), bar=.05)
    S.man("f", (993.6, g, 492.35), -90 + 180 * 1, head=(14 * math.sin(k * .25), 14), aL=(5, 18), aR=(5, 18))
BP = np.array([971.0, WY + .03, 498.0])
def cam20(k, n):
    a = math.radians(-14 + 22 * k / 89); return (BP[0] + 7.3 * math.cos(a), g + 2.9, BP[2] + 7.3 * math.sin(a)), (BP[0], g + .1, BP[2])
SEATS = [(.48, 1.05), (-.48, 1.05), (.48, .3), (-.48, .3), (.48, -.45), (-.48, -.45), (.48, -1.2), (-.48, -1.2)]
YB = -58
@shot(20, 850, 884, tuple(BP + [0, 1, 0]), cam20, fov=48, **WATER)
def s20(S, k, n):
    w = math.sin(k * .17); b = BP + [0, .02 * w, 0]; W = S.boat("b", b, YB, 1.98, 1.2 * w, 1.5 * w)
    seat(S, "m0", b, W, 1.98, SEATS[2], YB, head=(45 * math.sin(seg(k, 4, 30) * 2 * math.pi), 0), aL=(30, 6), aR=(30, 6), lean=-4)
LANDS = [2, 7, 12, 17, 23, 29, 35]
@shot(21, 885, 939, tuple(BP + [0, 1, 0]), lambda k, n: cam20(k + 35, n), fov=48, **WATER)
def s21(S, k, n):
    w = math.sin((k + 35) * .17); dip = sum(.07 * bump(k, l, 8) for l in LANDS) + .40 * ease(seg(k, 40, 54))
    b = BP + [0, .02 * w - dip, 0]; W = S.boat("b", b, YB, 1.98, 1.2 * w - 5 * ease(seg(k, 42, 54)), 1.5 * w + 3 * sum((-1) ** i * bump(k, l, 9) for i, l in enumerate(LANDS)))
    al = 60 * seg(k, 43, 47)
    seat(S, "m0", b, W, 1.98, SEATS[2], YB, head=(20 * math.sin(k * .3), -6), aL=(30 + al * 1.6, 6), aR=(30 + al * 1.6, 6))
    for i, l in enumerate(LANDS):
        si = SEATS[[0, 1, 3, 4, 5, 6, 7][i]]; h = fall(k, l, 7, .07)
        if h < 6.9: seat(S, f"m{i + 1}", b, W, 1.98, si, YB, drop=h, slab=HEADS[i + 1], head=(12 * math.sin(k * .25 + i * 2), 0), aL=(25 + 120 * min(1, h) + al * (1 + .4 * math.sin(k * .8 + i)), 8), aR=(25 + 120 * min(1, h) + al * (1 + .4 * math.cos(k * .8 + i)), 8))
    for i in range(3): S.burst(f"s{i}", "light_blue_stained_glass", BP + [[1.3, .3, .4], [-.4, .3, 1.5], [.9, .3, -1.2]][i], k, 42 + 3 * i, n=9, power=.08, size=.12, seed=i, floor=-60.2)

# ================= 22-28 the tools
def held(S, h, yaw, sh=True, ax="stone_axe"):
    F = yawR(yaw) @ np.array([0, 0, 1])
    if sh: S.shield("sh", h["L"][0] + F * .16 + [0, .12, 0], F, .85)
    q, R = h["R"]; S.axe("ax", ax, q, R @ [0, -.45, .9], R @ [0, -.9, -.45], .85, g=(.24, -.26))
@shot(22, 940, 990, (1007, g + 1, 461), go((1006.2, g + 1.5, 466.6), (1006.7, g + 1.3, 465.1), (1007.15, g + 1.0, 461.5), None, ease), fov=48)
def s22(S, k, n):
    t = ease(seg(k, 2, 13)); u = ease(seg(k, 26, 34)); y = lerp(120, 38, t); w = math.sin(k * .25)
    h = S.man("m", (lerp(1007.9, 1007.0, t), g, 461.5), y, head=(0, 2), aL=(lerp(10, 34, ease(seg(k, 14, 20))), lerp(6, 46, ease(seg(k, 14, 20)))), aR=(lerp(20, 140, u) + 10 * w * u, 6), lean=3 * w, **(walk(k, .5, 26) if k < 13 else {}))
    held(S, h, y)
SX, SZ_ = 1005.4, 461.2
def six(S, k, L, sc=1.0, shk=0):
    for i in range(6):
        x = SX + (-.53 if i % 2 else .53); y = i // 2
        S.box(f"p{i}", "oak_planks", (SX + (x - SX) * sc + shk * math.sin(k * 2.1 + i), g + (y + .5) * sc + (fall(k, L[i], 8) if L else 0), SZ_), sc, Ry(2 * math.sin(i * 3)))
@shot(23, 991, 1043, (1006, g + 1, 461), go((1005.6, g + 1.3, 468.1), (1006.0, g + 1.1, 467.5), (1006.15, g + 1.35, 461.5), None, shake=[(6 + 6 * i, .05) for i in range(6)]), fov=54)
def s23(S, k, n):
    L = [6 + 6 * i for i in range(6)]; six(S, k, L)
    for i, l in enumerate(L): S.burst(f"d{i}", "oak_planks", (SX + (-.5 if i % 2 else .5), g + i // 2 + .05, SZ_ + .5), k, l, n=7, power=.09, size=.09, seed=i)
    j = max(bump(k, l, 5) for l in L); t = seg(k, 6, 36)
    S.man("m", (1007.65, g + .12 * j, 461.7), 92, head=(0, 6 - 34 * t), lean=-6 * j - 4 * t, aL=(8 + 40 * j, 6 + 16 * j), aR=(8 + 40 * j, 6 + 16 * j))
@shot(24, 1044, 1084, (1006, g + 2, 461), go((1006.0, g + 1.1, 467.5), (1006.4, g + .6, 470.0), (1006.15, g + 1.5, 461.5), (1006.3, g + 2.35, 461.2), ease, shake=[(28, .28)]), fov=58)
def s24(S, k, n):
    if k < 21:
        c = ease(seg(k, 14, 21)); six(S, k, None, 1 - .9 * c, .03 * seg(k, 9, 14))
        S.item("i", "iron_ingot", (SX, (g + 3 * (1 - .9 * c)) + .2 + fall(k, 7, 5, .06), SZ_ + .1), .75, Ry(20 + 160 * (1 - seg(k, 0, 7))))
    S.burst("c", "oak_planks", (SX, g + .6, SZ_), k, 19, n=16, power=.12, size=.15, seed=2)
    if k >= 19:
        S.shield("s", (SX, g + 2.89 + fall(k, 28, 9, .11), SZ_), (0, 0, 1), 4.2)
        S.burst("d", "stone_bricks", (SX, g + .1, SZ_ + .4), k, 28, n=26, power=.17, size=.2, seed=4)
        S.shadow("ss", SX, g + .05, SZ_, 1.7 * seg(k, 20, 28))
    S.measure("l", (1007.35, g + .04, 461.6), (1007.35, g + 5.78, 461.6), "5.8 m", seg(k, 32, 37), 2.6, off=(.75, .9, .2), bar=.06)
    j = bump(k, 28, 10); f = ease(seg(k, 28, 34))
    S.man("m", (1007.9 + .45 * f, g + .4 * j, 462.3), lerp(92, 110, f), head=(0, -28 - 12 * f), lean=-6 - 14 * j, aL=(8 + 90 * j, 6 + 34 * j), aR=(8 + 90 * j, 6 + 34 * j), lL=(26 * j, 0), lR=(-26 * j, 0))
@shot(25, 1085, 1145, (997, g + 1, 461), go((996.6, g + 1.2, 467.6), (997.0, g + 1.0, 467.9), (997.15, g + 1.2, 461.5), (997.1, g + 1.75, 461.5), ease, shake=[(7, .06), (16, .06), (25, .06), (44, .08), (51, .08)]), fov=54)
def s25(S, k, n):
    for i, l in enumerate((7, 16, 25)):
        x = 996.95 + .07 * math.sin(i * 3)
        S.box(f"p{i}", "cobblestone", (x, g + i + .5 + fall(k, l, 8), 461.3), 1, Ry(4 * math.sin(i * 4))); S.burst(f"d{i}", "cobblestone", (x, g + i + .05, 461.9), k, l, n=9, power=.1, size=.1, seed=i)
    for i, (l, x, a) in enumerate(((44, 998.0, 3), (51, 998.65, -3))):
        S.tiles(f"q{i}", "stripped_oak_log", (x, g + 1.95 + fall(k, l, 9, .07), 461.2), (.35, 4, .35), Rz(a), parts=[1, 4, 1]); S.burst(f"e{i}", "stone_bricks", (x, g + .05, 461.6), k, l, n=10, power=.12, size=.12, seed=9 + i)
    j = max(bump(k, l, 6) for l in (7, 16, 25, 44, 51))
    S.man("m", (995.65, g + .15 * j, 461.9), -100, head=(0, 6 - 30 * seg(k, 12, 26) - 8 * seg(k, 38, 44)), lean=-8 * j, aL=(8 + 60 * j, 6 + 24 * j), aR=(8 + 60 * j, 6 + 24 * j))
@shot(26, 1146, 1178, (997, g + 2, 461), go((996.9, g + .8, 468.6), (997.0, g + .7, 469.9), (996.6, g + 1.9, 461.5), (996.6, g + 2.3, 461.5), out, shake=[(17, .32)]), fov=60)
def s26(S, k, n):
    d = np.array([-.34, -.94, 0]); L = 17
    h = fall(k, L, 11, .12) if k < L else 0
    a = 9 * math.sin(max(0, k - L) * .9) * math.exp(-max(0, k - L) / 4) if k >= L else 0
    tip = np.array([996.9, g - .55 + h, 461.2]); u = Rz(a) @ d
    S.axe("a", "stone_axe", tip - u / np.linalg.norm(u) * 6.35, u, (1, 0, 0), 6.5, g=(.40, -.42))
    S.burst("d", "stone_bricks", (996.9, g + .1, 461.6), k, L, n=30, power=.18, size=.22, seed=4); S.shadow("s", 996.9, g + .05, 461.3, 1.6 * seg(k, 4, L))
    j = bump(k, L, 10); f = ease(seg(k, L, L + 7))
    S.man("m", (994.5 - .3 * f, g + .4 * j, 462.4), -95, lean=-6 - 14 * j, head=(0, -24), aL=(8 + 90 * j, 6 + 34 * j), aR=(8 + 90 * j, 6 + 34 * j), lL=(26 * j, 0), lR=(-26 * j, 0))
    S.measure("l", (999.75, g + .05, 461.6), (999.75, g + 6.1, 461.6), "7 m", seg(k, 21, 26), 0, off=(0, 0, 0)) if False else None
def both(S):
    S.shield("s", (998.3, g + 2.85, 459.6), (.12, .06, 1), 4.2); S.shadow("ss", 998.3, g + .05, 459.8, 1.6)
    u = np.array([.10, 1, -.06]); S.axe("a", "stone_axe", (1002.9, g + .02, 459.8), u, (1, 0, 0), 6.5, g=(.40, -.42)); S.shadow("as", 1003.0, g + .05, 459.9, 1.0)
@shot(27, 1179, 1221, (1001, g + 2, 461), go((1000.9, g + .75, 466.3), (1000.8, g + .7, 465.7), (1000.8, g + 1.75, 462.0)), fov=66)
def s27(S, k, n):
    both(S); a = ease(seg(k, 3, 10)); b = ease(seg(k, 17, 25)); c = ease(seg(k, 34, 39))
    y = 62 * a - 124 * b + 62 * c
    S.man("m", (1000.7, g, 462.2), y * .35, head=(y * .65 * -1, -14 * a + 14 * c), aL=(6 + 24 * c, 8 + 30 * c), aR=(6 + 24 * c, 8 + 30 * c), lean=-3 * a)
@shot(28, 1222, 1250, (1001, g + 2, 461), go((1000.9, g + 1.7, 468.6), (1000.9, g + 3.2, 471.6), (1000.7, g + 2.0, 460.5), (1000.7, g + 2.3, 460.0), ease), fov=60)
def s28(S, k, n):
    both(S); u = ease(seg(k, 10, 20))
    S.man("m", (1000.7, g, lerp(463.8, 462.5, seg(k, 0, 16))), 180, head=(0, -22), aL=(8 + 20 * u, 8 + 68 * u), aR=(8 + 20 * u, 8 + 68 * u), **(walk(k, .55, 26) if k < 16 else {}))

# ================= 29-31 the end, at sunset by the lake
EX, EZ = 989.0, 485.0
SUN = dict(time=12500, sky=15, block=14)
def pose(S, k, sh=1.0, ax=1.0, sw=0.0, axe=None, **kw):
    """The figure with the great shield at its left and the great axe in its right hand. sh, ax: 0 = still far off, 1 = in the hand."""
    m = dict(aL=(12 + 60 * sh, 14 + 24 * sh), aR=(8 + 150 * ax, 6), head=(0, -6), roll=2.5 * sw); m.update(kw)
    h = S.man("m", (EX, g, EZ), -90, **m)
    if sh > 0:
        q = 1 - sh; S.shield("s", (EX + .35, g + 2.87 + 3 * q * sh, EZ - 1.95 - 11 * q), (1, .04, -.05 + q * 2), 4.2); S.shadow("ss", EX + .2, g + .05, EZ - 1.95 - 11 * q, 1.6)
    if axe is None and ax > 0:
        q = 1 - ax; u = np.array([.05, 1, .10 + .05 * sw + 1.2 * q])
        S.axe("a", "stone_axe", h["R"][0] + [0, 3 * q * ax, .5 + 11 * q], u, (0, 0, -1), 6.5, g=(.27, -.29))
    return h
@shot(29, 1251, 1278, (989, g + 2, 485), go((993.0, g + 1.0, 484.9), (995.9, g + .8, 484.7), (989, g + 1.0, 485.0), (989, g + 2.0, 484.8), ease, shake=[(12, .16), (21, .18)]), fov=62, **SUN)
def s29(S, k, n):
    a, b = seg(k, 1, 12) ** 2, seg(k, 10, 21) ** 2; j = max(bump(k, 12, 6), bump(k, 21, 6))
    pose(S, k, a, b, 0, lean=-4 + 8 * j, crouch=.35 * j, head=(-25 * a + 50 * b, -14))
    S.burst("d", "grass_block", (EX + .8, g + .05, EZ - 1.9), k, 12, n=16, power=.14, size=.16)
@shot(30, 1279, 1324, (989, g + 2, 485), go((995.9, g + .8, 484.7), (999.0, g + .6, 484.7), (989, g + 2.0, 484.8), (989, g + 2.5, 484.75), ease), fov=62, **SUN)
def s30(S, k, n):
    w = math.sin(k * .2); pose(S, k, 1, 1, w, lean=3 * w, head=(-20 + 40 * ease(seg(k, 14, 28)), -22), lL=(6 + 4 * w, 6), lR=(-6 - 4 * w, 6))
@shot(31, 1325, 1353, (991, g + 2, 485), go((992.0, g + 1.3, 496.2), (991.8, g + 1.2, 495.6), (991.6, g + 2.9, 485), (991.75, g + 1.8, 485), ease, shake=[(15, .5)]), fov=58, **SUN)
def s31(S, k, n):
    """From the side: the axe goes over and into the ground; its weight lifts the little man off his feet."""
    t = seg(k, 4, 15) ** 2.4; back = 12 * math.sin(math.pi * seg(k, 0, 8)); lift = pop(seg(k, 15, 23)); a = math.radians(-4 - back + 97 * t - 0 * lift)
    S.shield("s", (EX - .1, g + 2.87, EZ - 2.6), (.55, .03, .83), 4.2); S.shadow("ss", EX - .1, g + .05, EZ - 2.6, 1.6)
    q = np.array([EX + .1 + .5 * t, g + lerp(2.0, 1.15, t) + .95 * lift * (k >= 15), EZ - .62])
    u = np.array([math.sin(a), math.cos(a) - .20 * lift * (k >= 15), 0]); b = np.array([math.cos(a), -math.sin(a), 0])
    S.axe("a", "stone_axe", q, u, b, 6.5, g=(.27, -.29))
    L = lift if k >= 15 else 0; w = math.sin(k * 1.1)
    S.man("m", (EX - .15 * t - .1 * L, g + 1.05 * L, EZ - .1), -90, lean=lerp(-8, 30, t) * (1 - .6 * L), aR=(lerp(165, 78, t) + 14 * L, 0), aL=(lerp(150, 78, t) + 14 * L, -14), head=(0, -10 + 20 * t - 12 * L), lL=((-26 + 22 * w) * L + 8, 4), lR=((-26 - 22 * w) * L - 8, 4), roll=0)
    S.burst("d", "grass_block", (EX + 5.9, g + .1, EZ - .3), k, 15, n=34, power=.2, size=.26, seed=6); S.burst("e", "dirt", (EX + 5.7, g + .1, EZ - .2), k, 15, n=26, power=.16, size=.3, seed=8)


def build(no, only=None):
    f0, f1, an, fn, cam, kw = SHOTS[no]
    return job(no, f0, f1, an, fn, cam, only=only, **kw)


if __name__ == "__main__":
    nos = [int(a) for a in sys.argv[2:]] or sorted(SHOTS)
    if sys.argv[1] == "look":
        fr, files = [], []
        for no in nos:
            n = SHOTS[no][1] - SHOTS[no][0] + 1
            ks = sorted({round(n * q) for q in (.12, .5)} | {n - 2})
            fr += build(no, ks); files += [os.path.join(LOOK, f"f{SHOTS[no][0] + k:05d}.png") for k in ks]
        send("look", fr, LOOK)
        for i in range(0, len(files), 24): grid(files[i:i + 24], f"look{nos[0]}_{i // 24}.png", 8, 320)
    else:
        from concurrent.futures import ThreadPoolExecutor
        import time
        with ThreadPoolExecutor(40) as ex:
            for no in nos: ex.submit(lambda no=no: send(f"shot {no}", build(no))); time.sleep(.6)
