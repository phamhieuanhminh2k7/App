# ---------- helpers ----------
def water_cube(s, name, at, k=1, h=1.0):
    x, y, z = at
    s.block(f"{name}/0", "light_blue_concrete", (x, y + 0.06 * k * h, z), size=(0.86 * k, 0.86 * k * h, 0.86 * k))
    s.block(f"{name}/1", "blue_stained_glass", (x, y, z), size=(0.99 * k, 0.99 * k * h, 0.99 * k))

def cell(s, i, x, z, t=1.0):
    if t > 0.02:
        s.block(f"water/{i}", "light_blue_concrete", (x, -1, z), size=(1, 0.84 * t, 1))
        s.block(f"water/{i + 10}", "blue_stained_glass", (x, -1 + 0.84 * t, z), size=(1, 0.06, 1))

def full_hole(s):
    cell(s, 0, -1, 1)
    cell(s, 1, 0, 0)
    cell(s, 2, -1, 0)
    cell(s, 3, 0, 1)

def tower(s, f=9999):
    for i in range(10):
        start = 688 + 2 * i
        if f >= start:
            k = 0.4 + 0.6 * pop(f, start, start + 6)
            x, y = 2 + i % 2, i // 2
            s.block(f"tower/{i}", "light_blue_concrete", (x, y + 0.06 * k, 4), size=0.86 * k)
            s.block(f"tower/{i + 10}", "blue_stained_glass", (x, y, 4), size=0.99 * k)

def car(s, name, at, k=1):
    x, y, z = at
    def part(i, mat, dx, dy, dz, size):
        s.block(f"{name}/{i}", mat, (x + dx * k, y + dy * k, z + dz * k), size=(size[0] * k, size[1] * k, size[2] * k))
    part(0, "red_concrete", 0, 0.25, 0, (3.0, 0.6, 1.4))
    part(1, "light_blue_stained_glass", -0.2, 0.85, 0, (1.6, 0.45, 1.3))
    part(2, "red_concrete", -0.2, 1.3, 0, (1.7, 0.1, 1.38))
    part(3, "red_concrete", -0.2, 0.85, 0, (0.14, 0.45, 1.36))
    part(4, "black_concrete", -0.95, 0, -0.68, (0.6, 0.6, 0.18))
    part(5, "black_concrete", 0.95, 0, -0.68, (0.6, 0.6, 0.18))
    part(6, "black_concrete", -0.95, 0, 0.68, (0.6, 0.6, 0.18))
    part(7, "black_concrete", 0.95, 0, 0.68, (0.6, 0.6, 0.18))
    part(8, "iron_block", -0.95, 0.18, -0.79, (0.24, 0.24, 0.06))
    part(9, "iron_block", 0.95, 0.18, -0.79, (0.24, 0.24, 0.06))
    part(10, "glowstone", 1.51, 0.5, -0.4, (0.06, 0.2, 0.3))

def elephant(s, at, mat="light_gray_concrete", flap=0.0, name="elephant", second=None):
    x, y, z = at
    other = mat if second is None else second
    def part(i, m, dx, dy, dz, size, turn=0):
        s.block(f"{name}/{i}", m, (x + dx, y + dy, z + dz), size=size, turn=turn)
    part(0, mat, -0.3, 0.95, 0, (2.0, 1.55, 1.2))
    part(1, mat, 1.05, 1.35, 0, (0.75, 1.0, 0.9))
    part(2, other, -1.0, 0, -0.34, (0.4, 0.95, 0.4))
    part(3, mat, -1.0, 0, 0.34, (0.4, 0.95, 0.4))
    part(4, mat, 0.4, 0, -0.34, (0.4, 0.95, 0.4))
    part(5, other, 0.4, 0, 0.34, (0.4, 0.95, 0.4))
    part(6, other, 1.5, 1.15, 0, (0.32, 0.65, 0.34))
    part(7, mat, 1.6, 0.6, 0, (0.26, 0.6, 0.28))
    part(8, mat, 1.75, 0.5, 0, (0.3, 0.18, 0.24))
    ear = "light_gray_wool" if second is None else second
    part(9, ear, 0.72, 1.35, -0.66 - 0.18 * flap, (0.6, 0.95, 0.1), 30 * flap)
    part(10, ear, 0.72, 1.35, 0.66 + 0.18 * flap, (0.6, 0.95, 0.1), -30 * flap)
    part(11, "smooth_quartz", 1.62, 1.3, -0.3, (0.55, 0.11, 0.11))
    part(12, "smooth_quartz", 1.62, 1.3, 0.3, (0.55, 0.11, 0.11))
    part(13, "black_concrete", 1.3, 1.95, -0.46, (0.12, 0.12, 0.04))
    part(14, mat, -1.36, 1.4, 0, (0.1, 0.8, 0.1))

def green_dust(s, f, cx, cz, n=12):
    for i in range(n):
        a = f * 0.09 + i * 2.4
        r = 0.55 + 0.15 * (i % 3)
        y = 0.3 + ((f * 0.02 + i * 0.37) % 1.6)
        s.block(f"poison/{i}", "lime_concrete", (cx + r * math.cos(a), y, cz + r * math.sin(a)), size=0.07, turn=f * 4 + i * 30)

def stream(s, name, a, b, n=9):
    for i in range(n):
        t = i / (n - 1)
        p = mix(a, b, t)
        s.block(f"{name}/{i}", "blue_stained_glass", (p[0], p[1] - 0.06, p[2]), size=0.13)

def dug(s, name, cx, cz, wall, mid, deep, flank, sx):
    # an emptied cell, painted just on the old surface (sunk under the ground)
    def strip(i, mat, x0, x1, z0, z1):
        s.block(f"{name}/{i}", mat, (cx + (x0 + x1) / 2, -0.112, cz + (z0 + z1) / 2), size=(x1 - x0, 0.014, z1 - z0))
    a, b = (-0.5, -0.3) if sx < 0 else (0.3, 0.5)
    c, d = (-0.3, 0.5) if sx < 0 else (-0.5, 0.3)
    strip(0, wall, -0.5, 0.5, 0.22, 0.5)
    strip(1, mid, c, d, -0.14, 0.22)
    strip(2, deep, c, d, -0.5, -0.14)
    strip(3, flank, a, b, -0.5, 0.22)

def view(eye, pitch):
    a = math.radians(pitch)
    def P(sx, sy, d):
        return (eye[0] + sx, eye[1] + d * math.sin(a) + sy * math.cos(a), eye[2] + d * math.cos(a) - sy * math.sin(a))
    return P

def dot(s, name, mat, p, size, tip=0):
    s.block(name, mat, (p[0], p[1] - size / 2, p[2]), size=size, tip=tip)

# ---------- shots ----------
def shot_01(f, s):
    s.light("noon")
    thrust = ease_out(f, 11, 18)
    tip = ease_out(f, 26, 32)
    s.man("he", (0, 0, 0), face=0, arm_r=mix(58, 90, thrust) + 2 * math.sin(f * 0.3) + 8 * tip, arm_l=8 + 4 * math.sin(f * 0.25), out_l=8, lean=mix(-3, 7, thrust), nod=mix(10, -4, thrust), mood="happy")
    h = s.hand("he", "right")
    size = 0.46 + 0.14 * pop(f, 11, 18) + 0.06 * tip
    s.item("bucket", "water_bucket", (h[0], h[1] + 0.04 + 0.06 * tip, h[2] - 0.14), size=size, turn=mix(-48, 0, tip))
    s.shoot([(-0.78, 1.0, -0.75), (0.32, 1.0, -0.6), (-0.3, 1.85, 0), (0.3, 1.85, 0)], side=mix(-10, 4, lin(f, 1, 34)), up=-5, zoom=mix(0.9, 1.02, lin(f, 1, 34)), bottom=730)

def shot_02(f, s):
    s.light("noon")
    dip = 0.08 * (ss(f, 54, 57) - ss(f, 58, 66))
    shrug = ss(f, 64, 70)
    s.man("he", (0, -dip, 0), face=0, arm_r=170, arm_l=mix(5, 40, shrug), out_l=mix(8, 45, shrug), nod=keys(f, (35, 5), (54, 0), (59, -28), (66, -25), (72, 0)), side=6 * shrug, mood="plain" if f < 66 else "happy")
    h = s.hand("he", "right")
    s.item("bucket", "water_bucket", (h[0], h[1] + 0.08, h[2] - 0.12), size=0.42)
    base = h[1] + 0.3
    if f >= 54:
        k = 0.4 + 0.6 * pop(f, 54, 61)
        water_cube(s, "cube", (h[0], base, h[2]), k=k)
        s.label("ton", "1 TONNE", (h[0] + 0.18, base + 0.5, h[2] - 0.56), px=56, on=pop(f, 54, 61))
    s.shoot([(-1.3, 0, 0), (0.8, 0, 0), (-1.2, 3.55, 0), (0.45, 3.55, 0)], side=mix(22, 32, lin(f, 35, 77)), up=-10, zoom=mix(0.97, 1.03, lin(f, 35, 77)), bottom=1100, shake=shake(f, 54))

def shot_03(f, s):
    s.light("noon")
    jump = ss(f, 119, 127)
    hop = 0.35 * math.sin(math.pi * lin(f, 119, 128))
    dip = ss(f, 79, 82) - ss(f, 86, 92)
    pos = (-2.25 + 0.5 * jump, -0.3 * dip + hop, 0.45 - 0.25 * jump)
    arm = keys(f, (78, 55), (82, 35), (86, 35), (90, 60), (96, 155), (110, 140), (119, 140), (124, 95))
    s.man("he", pos, face=-127, arm_r=arm, arm_l=keys(f, (78, 10), (90, 30), (119, 20), (124, 110)), out_l=40 * jump, lean=keys(f, (78, 20), (82, 48), (87, 45), (94, -5), (119, 0), (124, -16), (137, -6)), nod=keys(f, (78, 20), (92, -8), (119, 0), (124, -10)), mood="happy" if f < 120 else "shock")
    h = s.hand("he", "right")
    kind = "bucket" if f < 82 or f >= 119 else "water_bucket"
    s.item("bucket", kind, (h[0], h[1], h[2] - 0.08), size=0.45, turn=20)
    if f >= 82:
        dug(s, "dig3", -3, 1, "dirt", "coarse_dirt", "brown_concrete", "brown_terracotta", -1)
    if f < 82:
        water_cube(s, "cube", (-3, -0.12, 1), h=0.13)
    elif f < 119:
        water_cube(s, "cube", (h[0], h[1] + 0.14, h[2] - 0.08), k=0.42)
    else:
        water_cube(s, "cube", (-4, 1, 2), k=0.42 + 0.58 * pop(f, 119, 126))
    s.block("stand", "stone", (-4, -0.005, 2), size=1.01)
    t = ss(f, 96, 109)
    top = keys(f, (78, 1.9), (85, 1.9), (92, 2.95))
    fit = [mix((-3.5, 0, 1.4), (-4.6, 0, 1.45), t), mix((-3.5, 0, 1.4), (-4.6, 0, 2.55), t),
           mix((-3.5, 1.0, 1.4), (-4.6, 2.1, 1.45), t), mix((-3.5, 1.0, 1.4), (-4.6, 2.1, 2.55), t),
           mix((-1.9, 0, 0.3), (-1.15, 0, 0.1), t), mix((-1.9, 1.9, 0.4), (-1.15, 2.15, 0.2), t),
           (mix(-2.2, -2.7, t), top, mix(0.5, 0.7, t))]
    s.shoot(fit, side=mix(42, 18, t) - 4 * lin(f, 109, 137), up=mix(32, 10, t), zoom=mix(0.93, 0.98, lin(f, 78, 137)), bottom=1100, shake=shake(f, 119, 0.07))

def shot_04(f, s):
    s.light("noon")
    water_cube(s, "cube", (-4, 1, 2))
    tap = keys(f, (138, 70), (144, 70), (148, 92), (152, 74), (156, 92), (162, 80), (181, 84))
    s.man("he", (-2.82, 0, 2.05), face=-78, arm_r=tap, arm_l=6 + 4 * math.sin(f * 0.2), nod=keys(f, (138, 0), (156, 0), (161, 20), (166, -4), (171, 18), (177, 2)), mood="happy")
    if f >= 142:
        s.measure("tall", (-4.62, 1, 1.42), (-4.62, 2, 1.42), "1 m", on=lin(f, 142, 149), words_at=(-4.74, 1.04, 1.4))
        s.measure("wide", (-4.5, 2.12, 1.42), (-3.5, 2.12, 1.42), "1 m", on=lin(f, 142, 149), words_at=(-4.0, 2.3, 1.4))
        s.label("litres", "1000 LITRES", (-4.0, 1.5, 1.38), px=60, on=pop(f, 142, 149))
    s.shoot([(-4.95, 0.95, 1.5), (-2.75, 1.2, 1.8), (-4.5, 2.4, 1.5), (-2.75, 1.85, 1.9)], side=mix(-18, -3, lin(f, 138, 181)), up=4, fov=40, bottom=730)

def shot_05(f, s):
    s.light("noon")
    z = 1.0 - 0.07 * (min(f, 191) - 182)
    lift = ss(f, 201, 208)
    w = dict(walk(f)) if f < 191 else {}
    w["arm_r"] = 12 * math.sin(f * 0.45) if f < 191 else mix(8 * math.sin(f * 0.3), 165, lift)
    wave = ss(f, 191, 196)
    w["arm_l"] = mix(w.get("arm_l", 0), 150, wave)
    w["out_l"] = wave * (30 + 22 * math.sin((f - 191) * 0.8))
    s.man("he", (0, 0, z), face=0, nod=-3, side=4 * math.sin(f * 0.15), mood="happy", **w)
    h = s.hand("he", "right")
    s.item("bucket", "water_bucket", (h[0], h[1] - 0.05, h[2] - 0.12), size=0.45)
    s.shoot([(-0.95, 0, z), (0.95, 0, z), (0, 2.5, z)], side=mix(-9, 7, lin(f, 182, 219)), up=3, zoom=mix(1.04, 0.95, lin(f, 182, 219)), bottom=1150)

def shot_06(f, s):
    s.light("noon")
    s.man("he", (0, 0, 0), face=0, arm_r=170, arm_l=10 + 6 * math.sin(f * 0.25), out_l=30, nod=keys(f, (220, -20), (234, -20), (240, 0), (257, 4)), side=3 * math.sin(f * 0.2), mood="happy")
    h = s.hand("he", "right")
    bounce = 0.35 * math.sin(math.pi * lin(f, 234, 243))
    k = 0.3 + 0.7 * pop(f, 220, 227)
    y = h[1] - 0.14 + bounce
    car(s, "car", (h[0], y, h[2]), k=k)
    if f >= 234:
        s.label("ton", "1 TONNE", (h[0] + 0.42, y + 0.56, h[2] - 0.82), px=54, on=pop(f, 234, 241))
    s.shoot([(-1.95, 0, 0), (1.2, 0, 0), (-1.95, 3.95, 0), (1.2, 3.95, 0)], side=mix(14, 30, lin(f, 220, 257)), up=-11, fov=55, bottom=1180)

def shot_07(f, s):
    s.light("noon")
    def zf(n):
        return 3.0 - 0.1 * (min(n, 268) - 258) - 0.2 * max(0, n - 268)
    z = zf(f)
    w = dict(walk(f * (1.3 if f < 268 else 2.3)))
    w["arm_r"] = 170
    bob = 0.08 * abs(math.sin(f * 0.8))
    s.man("he", (0, bob, z), face=0, lean=mix(5, 20, ss(f, 268, 273)), nod=-10, mood="happy", **w)
    h = s.hand("he", "right")
    car(s, "car", (h[0], h[1] - 0.14, h[2]))
    for i, at in enumerate(range(268, 298, 5)):
        s.ring(f"dust{i}", f, at, (0, 0, zf(at)), "coarse_dirt", wide=1.0)
    s.cam((3.8, 0.7, mix(-4.2, -5.0, lin(f, 258, 298))), (-0.2, 1.7, mix(1.4, -3.4, lin(f, 258, 298))), fov=68)

def shot_08(f, s):
    s.light("noon")
    dip = ss(f, 309, 315) - ss(f, 319, 326)
    aside = ss(f, 319, 325)
    s.man("he", (0.37, -0.35 - 0.25 * dip, 4.05), face=0, arm_r=keys(f, (299, 65), (309, 60), (315, 38), (319, 38), (325, 62), (340, 70)), out_r=38 * aside, arm_l=25 + 4 * math.sin(f * 0.25), out_l=14, lean=keys(f, (299, 28), (309, 32), (315, 55), (319, 55), (326, 12), (340, 8)), nod=12, mood="happy")
    h = s.hand("he", "right")
    p = (h[0] - 0.22 * aside, h[1] - 0.08, h[2] - 0.14)
    if f < 323:
        s.item("lavapail/0", "bucket", p, size=0.78)
    else:
        s.item("lavapail/1", "lava_bucket", p, size=0.78)
        s.block("lavapail/2", "orange_concrete", (p[0], p[1] + 0.07, p[2] - 0.045), size=(0.36, 0.13, 0.05))
        dug(s, "dig8", 0, 3, "orange_concrete", "magma_block", "nether_bricks", "orange_terracotta", 1)
        s.burst("spark", f, 323, (0, 0.1, 3), ["orange_concrete", "shroomlight"], n=16, speed=.12, size=.09)
    s.shoot([(-0.85, 0.05, 3.2), (0.6, -0.1, 2.6), (0.0, 1.45, 3.9), (0.65, 1.45, 3.9)], side=mix(-20, -6, lin(f, 299, 340)), up=25, zoom=mix(0.97, 1.04, lin(f, 299, 340)), bottom=850)

def shot_09(f, s):
    s.light("noon")
    s.man("he", (0, 0, -1.4), face=0, arm_r=170, arm_l=8 + 4 * math.sin(f * 0.2), out_l=18, leg_l=-8, leg_r=8, nod=-28, mood="plain")
    h = s.hand("he", "right")
    s.item("bucket", "lava_bucket", (h[0], h[1] - 0.08, h[2] - 0.2), size=0.55)
    wob = 0.16 * math.sin((f - 362) * 0.7) * (1 - lin(f, 362, 380)) if f >= 362 else 0
    base = h[1] - 0.14
    for i, hit in enumerate([344, 350, 357]):
        if f >= hit - 5:
            car(s, f"car{i}", (h[0] + wob * (i + 0.3), base + 1.4 * i + fall(f, hit, 2.5, 5), h[2]))
    if f >= 357:
        s.label("tons", "3 TONNES", (h[0] + wob, base + 1.95, h[2] - 1.0), px=78, on=pop(f, 357, 364))
    jolt = shake(f, 357, 0.12)
    s.shoot([(-1.95, 0, -1.4), (1.2, 0, -1.4), (-1.95, 6.35, -1.4), (1.2, 6.35, -1.4)], side=mix(-10, 6, lin(f, 341, 386)), up=-12, fov=60, bottom=1190, shake=jolt)

def shot_10(f, s):
    s.light("noon")
    dip = 0.1 * (ss(f, 404, 406) - ss(f, 408, 414))
    s.man("he", (0, -dip, -1.4), face=0, arm_r=170, arm_l=keys(f, (387, 8), (399, 8), (406, 35)), out_l=22, nod=keys(f, (387, -28), (399, -28), (408, 0)), mood="plain" if f < 405 else "happy")
    h = s.hand("he", "right")
    s.item("bucket", "lava_bucket", (h[0], h[1] - 0.22, h[2] - 0.25), size=0.5)
    if f < 399:
        for i in range(3):
            car(s, f"car{i}", (h[0], h[1] - 0.14 + 1.4 * i, h[2]))
    else:
        flap = math.sin((f - 399) * 0.7)
        elephant(s, (h[0] - 0.1, h[1] + 0.05 + fall(f, 405, 1.0, 6), h[2]), flap=flap)
        s.burst("puff", f, 399, (h[0], h[1] + 0.6, h[2]), ["white_wool"], n=20, speed=.16, size=.18)
    top = keys(f, (387, 6.35), (399, 6.35), (407, 4.9))
    s.shoot([(-1.9, 0, -1.4), (1.5, 0, -1.4), (-1.9, top, -1.4), (1.5, top, -1.4)], side=mix(18, 34, lin(f, 387, 415)), up=-10, fov=55, bottom=1180, shake=shake(f, 405, 0.1))

def shot_11(f, s):
    s.light("noon")
    s.man("he", (0, 0, -1.4), face=0, arm_r=170, arm_l=12 + 8 * math.sin(f * 0.15), out_l=14, nod=keys(f, (416, 6), (443, 0), (450, -30), (463, -26)), look=keys(f, (416, -12), (430, 8), (443, 0)), mood="plain")
    h = s.hand("he", "right")
    s.item("bucket", "lava_bucket", (h[0], h[1] - 0.22, h[2] - 0.25), size=0.5)
    base = h[1] + 0.05
    ex = h[0] - 0.1
    hot = f >= 434
    flap = 0.5 * math.sin(f * 0.35)
    if not hot:
        elephant(s, (ex, base, h[2]), flap=flap)
    else:
        elephant(s, (ex, base, h[2]), mat="magma_block", flap=flap, name="hot", second="orange_concrete")
        grow = pop(f, 434, 441)
        for i, (dx, dy, dz) in enumerate([(-1.0, 1.0, -0.62), (-0.65, 2.1, -0.62), (0.2, 1.05, -0.62), (0.25, 2.15, -0.62), (1.15, 1.45, -0.47), (-1.0, 0.25, -0.56), (0.4, 0.3, -0.56)]):
            s.block(f"glow/{i}", "shroomlight" if i % 2 else "orange_concrete", (ex + dx, base + dy, h[2] + dz), size=(0.28, 0.24, 0.04))
        spots = [(-1.15, 2.5, -0.4), (-0.8, 2.5, 0.2), (-0.45, 2.5, -0.5), (-0.1, 2.5, 0.1), (0.25, 2.5, -0.45), (0.55, 2.5, 0.3), (0.9, 2.35, -0.3), (1.3, 2.35, 0.1), (1.65, 1.75, -0.2), (-1.35, 2.0, -0.5), (-0.7, 0.8, -0.65), (-0.2, 0.75, -0.65), (-1.1, 0.45, -0.6), (0.45, 0.5, -0.6), (1.0, 1.2, -0.5)]
        for i, (dx, dy, dz) in enumerate(spots):
            flick = 0.6 + 0.4 * math.sin(f * 0.9 + i * 2)
            s.block(f"flame/{i}", "shroomlight" if i % 2 else "orange_concrete", (ex + dx, base + dy, h[2] + dz), size=(0.15 * grow, 0.42 * flick * grow, 0.1 * grow), turn=f * 6 + i * 40)
        for i in range(7):
            t = ((f - 434) * 0.035 + i * 0.29) % 1
            s.block(f"smoke/{i}", "light_gray_wool" if i % 2 else "gray_wool", (ex - 1.1 + 0.37 * i + 0.15 * math.sin(f * 0.1 + i), base + 2.7 + 1.0 * t, h[2] + 0.2), size=(0.1 + 0.16 * t) * grow, turn=f * 3 + i * 20)
        s.label("heat", "1000°C+", (ex - 0.3, base + 1.6, h[2] - 0.95), px=62, on=pop(f, 434, 441))
    t = ss(f, 416, 463)
    low = mix(1.25, 1.6, t)
    s.shoot([(-2.2, low, -1.4), (1.75, low, -1.4), (-2.2, 5.3, -1.4), (1.75, 5.3, -1.4)], side=mix(36, 26, t), up=mix(-15, -22, t), fov=58, zoom=0.9, bottom=1100, shake=shake(f, 434, 0.08))

def shot_12(f, s):
    s.light("noon")
    t = lin(f, 464, 512)
    eye = (mix(-0.55, -0.45, t), 1.6, -0.45)
    pitch = mix(-30, -36, t)
    P = view(eye, pitch)
    def cube(name, mat, sx, sy, d, size, roll=0):
        s.block(name, mat, P(sx, sy - size / 2, d), size=size, tip=-pitch, roll=roll)
    breathe = 0.005 * math.sin(f * 0.25)
    gy = 0.2 + breathe
    ang = math.radians(20) * math.sin((f - 483) * 0.5) if f >= 483 else 0
    def hang(lx, ly):
        return (lx * math.cos(ang) - ly * math.sin(ang), gy + lx * math.sin(ang) + ly * math.cos(ang))
    bx, by = hang(0, -0.23)
    s.item("lavapail/1", "lava_bucket", P(bx, by, 1.05), size=0.41)
    tx, ty = hang(0, -0.15)
    s.block("lavapail/2", "orange_concrete", P(tx, ty - 0.025, 1.025), size=(0.2, 0.05, 0.02), tip=-pitch, roll=-math.degrees(ang))
    s.block("lavapail/3", "shroomlight", P(tx - 0.02, ty - 0.009, 1.012), size=(0.08, 0.018, 0.01), tip=-pitch, roll=-math.degrees(ang))
    n = 0
    for side in (-1, 1):
        for i in range(8):
            x, y = hang(side * mix(0.135, 0.085, i / 7), mix(-0.15, 0.0, i / 7))
            cube(f"handle/{n}", "gray_concrete", x, y, 1.01, 0.022)
            n += 1
    for i in range(9):
        x, y = hang(-0.085 + 0.17 * i / 8, 0)
        cube(f"handle/{n}", "gray_concrete", x, y, 1.01, 0.022)
        n += 1
    th = math.pi * ss(f, 476, 484)
    ux, uy = 0.88, -0.47
    def hand(name, mat, a, b, w, size):
        b2 = b * math.cos(th) - w * math.sin(th)
        w2 = b * math.sin(th) + w * math.cos(th)
        cube(name, mat, a * ux - b2 * uy, gy + a * uy + b2 * ux, 0.97 + w2, size, roll=28)
    n = 0
    for a in (-0.048, 0.0, 0.048):
        for b in (-0.048, 0.0, 0.048):
            for w in (-0.025, 0.025):
                hand(f"fist/{n}", "light_gray_concrete", a, b, w, 0.053)
                n += 1
    for a, b, w in [(-0.065, 0.075, -0.01), (-0.038, 0.085, -0.045), (-0.005, 0.07, -0.065), (0.02, 0.04, -0.07)]:
        hand(f"thumb/{a}", "smooth_stone", a, b, w, 0.042)
    n = 0
    for a in (-0.046, 0.0, 0.046):
        for b in (-0.046, 0.0, 0.046):
            hand(f"palm/{n}", "smooth_quartz", a, b, 0.056, 0.042)
            n += 1
    for i, a in enumerate((-0.023, 0.023)):
        for j, b in enumerate((-0.05, -0.02, 0.01)):
            hand(f"crease/{i * 3 + j}", "gray_concrete", a, b, 0.077, 0.014)
    for i in range(7):
        hand(f"arm/{i}", "light_gray_concrete", 0.11 + 0.065 * i, 0, 0, 0.092)
        hand(f"wrist/{i}", "smooth_quartz", 0.11 + 0.065 * i, 0, 0.04, 0.05)
    s.cam(eye, P(0, 0, 2), fov=60)

def shot_13(f, s):
    s.light("noon")
    hop = 0.28 * math.sin(math.pi * lin(f, 517, 525))
    lift = ss(f, 538, 547)
    tremble = 0.012 * math.sin(f * 2.3) * lift
    arm = keys(f, (513, 45), (516, 68), (519, 15), (523, 45), (529, 45), (537, 65), (547, 96), (570, 92))
    s.man("he", (4.3 - 0.2 * (ss(f, 516, 520) - ss(f, 528, 536)), hop, 3.9), face=90, arm_r=arm, arm_l=keys(f, (513, 10), (517, 70), (525, 25), (538, 50), (547, 80)), lean=keys(f, (513, 12), (517, -14), (524, 0), (536, 14), (548, -5)), nod=keys(f, (513, 15), (517, -8), (524, 18), (570, 12)), mood="shock" if 516 <= f < 527 else "sad" if f >= 527 else "plain")
    h = s.hand("he", "right")
    rest = (5.1, 1.0, 3.72)
    p = mix(rest, (h[0] + 0.3, h[1] - 0.09 + tremble, h[2]), lift)
    def layer(i, mat, dy, w, ht):
        s.block(f"soup/{i}", mat, (p[0], p[1] + dy, p[2]), size=(w, ht, w * 0.62))
        s.block(f"soup/{i + 1}", mat, (p[0], p[1] + dy + 0.002, p[2]), size=(w * 0.62, ht, w))
        s.block(f"soup/{i + 2}", mat, (p[0], p[1] + dy + 0.004, p[2]), size=(w * 0.82, ht, w * 0.82))
    layer(0, "spruce_planks", 0, 0.38, 0.07)
    layer(3, "spruce_planks", 0.07, 0.5, 0.08)
    layer(6, "brown_terracotta", 0.15, 0.53, 0.02)
    for i in range(16):
        a = i * math.pi / 8
        s.block(f"soup/{i + 9}", "stripped_spruce_log", (p[0] + 0.29 * math.cos(a), p[1] + 0.12, p[2] + 0.29 * math.sin(a)), size=(0.11, 0.09, 0.11), turn=-math.degrees(a))
    for i, (mat, dx, dz) in enumerate([("red_mushroom_block", -0.11, -0.07), ("red_mushroom_block", 0.12, 0.06), ("red_mushroom_block", 0.04, -0.14), ("mushroom_stem", -0.04, 0.09), ("mushroom_stem", 0.12, -0.07), ("mushroom_stem", -0.15, 0.06)]):
        s.block(f"soup/{i + 25}", mat, (p[0] + dx, p[1] + 0.165, p[2] + dz), size=(0.09, 0.055, 0.09), turn=i * 25)
    for i in range(9):
        t = (f * 0.03 + i * 0.113) % 1
        s.block(f"steam/{i}", "white_stained_glass", (p[0] + 0.14 * math.sin(f * 0.12 + i * 2), p[1] + 0.26 + 0.55 * t, p[2] + 0.08 * math.cos(i * 2.1)), size=0.05 + 0.08 * t, turn=f * 4 + i * 50)
    if f >= 523:
        c = pop(f, 523, 529)
        dot(s, "cloth", "white_wool", (h[0], h[1], h[2] - 0.08), 0.27 * c)
    s.shoot([(3.9, 0.85, 3.8), (5.6, 0.9, 3.5), (4.3, 2.05, 3.9), (5.45, 1.75, 3.7)], side=mix(12, 27, lin(f, 513, 570)), up=25, zoom=mix(0.97, 1.04, lin(f, 513, 570)), bottom=800, shake=shake(f, 516, 0.07))

def pail_tip(s, name, mid, ang, full):
    a = math.radians(ang)
    def part(i, mat, dy, w, ht):
        s.block(f"{name}/{i}", mat, (mid[0] + dy * math.sin(a), mid[1] + dy * math.cos(a) - ht / 2, mid[2]), size=(w, ht, w), roll=ang)
    part(0, "iron_block", -0.1, 0.24, 0.1)
    part(1, "iron_block", 0.0, 0.3, 0.1)
    part(2, "iron_block", 0.1, 0.36, 0.1)
    part(3, "blue_concrete" if full else "gray_concrete", 0.16, 0.3, 0.025)

def shot_14(f, s):
    s.light("afternoon")
    p1 = ss(f, 573, 578) - ss(f, 588, 594)
    p2 = ss(f, 594, 599)
    s.man("he", (-0.5, 0, 1.95), face=0, arm_r=30 + 40 * p1 + 3 * math.sin(f * 0.3), arm_l=30 + 40 * p2 + 3 * math.sin(f * 0.27), out_r=14, out_l=14, lean=6 + 18 * max(p1, p2), nod=18, mood="happy")
    hr = s.hand("he", "right")
    hl = s.hand("he", "left")
    m1 = (hr[0], hr[1] - 0.04, hr[2] - 0.14)
    m2 = (hl[0], hl[1] - 0.04, hl[2] - 0.14)
    pail_tip(s, "bucket1", m1, 115 * p1, f < 580)
    pail_tip(s, "bucket2", m2, -115 * p2, f < 601)
    for i, start, x, z in [(0, 576, -1, 1), (1, 597, 0, 0)]:
        if f >= start:
            y = mix(0.15, -0.76, ease_out(f, start, start + 9))
            s.block(f"water/{i}", "light_blue_concrete", (x, y + 0.04, z), size=(0.9, 0.9, 0.9))
            s.block(f"water/{i + 10}", "blue_stained_glass", (x, y, z), size=(0.99, 0.99, 0.99))
    if 576 <= f < 584:
        stream(s, "pour1", (m1[0] + 0.18, m1[1], m1[2]), (-1, 0.1, 1))
    if 597 <= f < 605:
        stream(s, "pour2", (m2[0] - 0.18, m2[1], m2[2]), (0, 0.1, 0))
    t = lin(f, 571, 605)
    a = math.radians(mix(30, 18, t))
    d = mix(4.0, 3.65, t)
    s.cam((-0.5 + 0.848 * d * math.sin(a), 0.35 + 0.53 * d, 0.8 - 0.848 * d * math.cos(a)), (-0.5, 0.35, 0.8), fov=60)

def shot_15(f, s):
    s.light("afternoon")
    cell(s, 0, -1, 1)
    cell(s, 1, 0, 0)
    t = ease_out(f, 629, 636)
    cell(s, 2, -1, 0, t)
    cell(s, 3, 0, 1, t)
    shuffle = 0.03 * math.sin(f * 0.25)
    for i, x in enumerate([-0.72, -0.28]):
        fz = -0.82 + (shuffle if i == 0 else -shuffle)
        s.block(f"foot{i}", "light_gray_concrete", (x, 0, fz), size=(0.24, 0.14, 0.36))
    if f >= 615:
        s.measure("side1", (-1.5, 0.15, 1.62), (0.5, 0.15, 1.62), "2 m", on=lin(f, 615, 621), words_at=(-0.5, 0.2, 1.78))
    if f >= 622:
        s.measure("side2", (0.6, 0.15, -0.5), (0.6, 0.15, 1.5), "2 m", on=lin(f, 622, 628), words_at=(0.45, 0.25, 0.5))
    lean = ss(f, 606, 644)
    s.cam((-0.5 + 0.03 * math.sin(f * 0.1), mix(4.75, 4.25, lean), -0.05), (-0.5, 0, 0.12), fov=53)

def shot_16(f, s):
    s.light("afternoon")
    cell(s, 1, 0, 0)
    cell(s, 2, -1, 0)
    cell(s, 3, 0, 1)
    if f < 653:
        cell(s, 0, -1, 1)
    elif f >= 660:
        cell(s, 0, -1, 1, ease_out(f, 660, 666))
    dip = ss(f, 648, 653) - ss(f, 655, 660)
    s.man("he", (-0.65, -0.4 - 0.15 * dip, 1.98), face=0, arm_r=keys(f, (645, 70), (648, 70), (653, 35), (660, 80), (683, 75)), arm_l=20 + 5 * math.sin(f * 0.3), out_l=18, lean=keys(f, (645, 28), (653, 52), (660, 22), (664, 40), (667, 8), (671, 36), (683, 32)), nod=keys(f, (645, 15), (660, 12), (664, 30), (667, -8), (671, 28), (683, 24)), look=keys(f, (660, 0), (663, 25), (667, -6), (671, 0)), mood="happy" if f < 662 else "shock")
    h = s.hand("he", "right")
    s.item("bucket", "bucket" if f < 653 else "water_bucket", (h[0], h[1] - 0.08, h[2] - 0.1), size=0.45)
    s.shoot([(-1.5, -0.15, 0.1), (0.2, -0.15, 0.1), (-1.25, 1.4, 1.9), (-0.25, 1.4, 1.9)], side=mix(-34, -20, lin(f, 645, 683)), up=16, fov=55, bottom=800)

def shot_17(f, s):
    s.light("afternoon")
    full_hole(s)
    tower(s, f)
    stop = ss(f, 714, 721)
    swing = math.sin(f * 1.1)
    s.man("he", (0.95, 0, 0.5), face=mix(-90, 150, ss(f, 714, 722)), arm_r=mix(55 + 45 * swing, 15, stop), arm_l=mix(30 - 20 * swing, 45, stop), out_l=30 * stop, lean=mix(32 + 12 * swing, -10, stop), nod=mix(20, -30, stop), mood="happy" if f < 714 else "shock")
    h = s.hand("he", "right")
    kind = "water_bucket" if int(f / 3) % 2 == 0 and f < 707 else "bucket"
    s.item("bucket", kind, (h[0], h[1] - 0.06, h[2] - 0.1), size=0.45)
    if f >= 714:
        s.label("tons", "10 TONNES", (1.85, 2.6, 3.3), px=56, on=pop(f, 714, 721))
    top = keys(f, (684, 2.4), (688, 2.4), (708, 5.15))
    s.shoot([(-0.3, 0, 0.5), (1.4, 0, 0.5), (1.5, 0, 3.5), (3.5, 0, 3.5), (1.5, top, 3.5), (3.5, top, 3.5)], side=mix(-28, -15, lin(f, 684, 736)), up=3, bottom=1160, shake=shake(f, 706, 0.09))

def shot_18(f, s):
    s.light("afternoon")
    full_hole(s)
    tower(s)
    s.man("he", (0.8, 0, 1.0), face=-75, arm_r=keys(f, (737, 10), (747, 15), (755, 55)), arm_l=6 * math.sin(f * 0.3), lean=keys(f, (737, 5), (744, 12), (752, 36)), nod=keys(f, (737, 0), (752, 30)), side=keys(f, (750, 0), (758, 10)), mood="sad")
    t = ss(f, 737, 745)
    drift = lin(f, 743, 761)
    eye = mix((0.6, 6.0, -4.6), (-0.6 + 0.3 * drift, 3.1 - 0.15 * drift, -2.8 + 0.2 * drift), t)
    look = mix((2.5, 4.3, 4.0), (-0.3, 0.1, 0.6), ease_out(f, 737, 744))
    s.cam(eye, look, fov=60)

def shot_19(f, s):
    s.light("afternoon")
    full_hole(s)
    tower(s)
    point = ss(f, 762, 768)
    shrug = 0.5 + 0.5 * math.sin((f - 766) * 0.25)
    s.man("he", (-0.5, 0, 1.95), face=0, arm_r=mix(5, 52, point), arm_l=mix(5, 35, point) + 8 * shrug * point, out_l=mix(5, 42, point) + 12 * shrug * point, lean=10 * point, nod=12, side=9 * point * math.sin(f * 0.12), mood="shock" if f < 780 else "sad")
    s.shoot([(-1.4, -0.1, -0.1), (0.4, -0.1, -0.1), (-1.0, 1.95, 1.95), (0.0, 1.95, 1.95)], side=mix(-32, -18, lin(f, 762, 800)), up=13, zoom=mix(0.97, 1.03, lin(f, 762, 800)), bottom=1150)

def block_spider(s, f, at, spread=1.0):
    x, y, z = at
    def part(i, mat, dx, dy, dz, w, h, d):
        s.block(f"spider/{i}", mat, (x + dx, y + dy - h / 2, z + dz), size=(w, h, d))
    part(0, "dark_prismarine", 0, 0, -0.2, 0.42, 0.36, 0.34)
    part(1, "warped_hyphae", 0, -0.01, 0.08, 0.3, 0.26, 0.28)
    part(2, "warped_hyphae", 0, 0.04, 0.42, 0.52, 0.44, 0.48)
    part(3, "redstone_block", -0.1, 0.04, -0.375, 0.11, 0.11, 0.03)
    part(4, "redstone_block", 0.1, 0.04, -0.375, 0.11, 0.11, 0.03)
    part(5, "red_concrete", -0.16, 0.13, -0.375, 0.05, 0.05, 0.03)
    part(6, "red_concrete", 0.16, 0.13, -0.375, 0.05, 0.05, 0.03)
    part(7, "smooth_quartz", -0.07, -0.19, -0.35, 0.05, 0.1, 0.05)
    part(8, "smooth_quartz", 0.07, -0.19, -0.35, 0.05, 0.1, 0.05)
    n = 9
    for side in (-1, 1):
        for j, lz in enumerate([-0.2, -0.07, 0.06, 0.19]):
            step = 0.06 * math.sin(f * 1.6 + j * 1.9 + side)
            hip = (side * 0.17, -0.02, lz * 0.8)
            knee = (side * 0.42 * spread, 0.24 + step, lz * 1.4)
            foot = (side * 0.6 * spread, -0.28 + step, lz * 2.0)
            for a, b, first in [(hip, knee, 0), (knee, foot, 1)]:
                for i in range(first, 6):
                    p = mix(a, b, i / 5)
                    part(n, "cyan_terracotta", p[0], p[1], p[2], 0.085, 0.085, 0.085)
                    n += 1

def shot_20(f, s):
    s.light("afternoon")
    full_hole(s)
    i = 0
    for x in (-2, 2):
        for y in range(3):
            s.block(f"post/{i}", "oak_log", (x, y - 0.005, 6), size=1.01)
            i += 1
    for x in range(-2, 3):
        s.block(f"post/{i}", "oak_log", (x, 2.995, 6), size=1.01)
        i += 1
    s.block("dark", "black_concrete", (0, 0, 8.6), size=(3, 3, 0.1))
    for j, at in enumerate([(-1, 2, 7), (1, 2, 8), (3, 2, 6)]):
        s.block(f"web/{j}", "cobweb", (at[0], at[1] - 0.005, at[2]), size=1.01)
    eye = (-0.6, 1.6, mix(1.3, 1.45, lin(f, 801, 826)))
    if f >= 809:
        out = ease_out(f, 809, 817)
        leap = lin(f, 827, 833)
        p = mix((-0.7, 1.1, 6.0), (-1.45, 1.42, 4.8), out)
        p = mix(p, (-0.62, 1.52, 2.5 - 0.12 * lin(f, 833, 850)), leap)
        hop = 0.25 * math.sin(math.pi * leap)
        wig = 0.02 * math.sin(f * 1.7)
        block_spider(s, f, (p[0] + wig, p[1] + hop, p[2]), spread=1 + 0.2 * leap)
    if f >= 827:
        s.burst("venom", f, 827, (-0.55, 1.45, 3.3), ["lime_concrete", "lime_wool"], n=26, speed=.11, size=.07)
    look = mix((-1.2, 1.45, 6.0), (-0.66, 1.42, 6.0), ss(f, 827, 832))
    if f >= 833:
        calm = 1 - lin(f, 833, 850)
        look = (look[0] + 0.25 * math.sin(f * 1.3) * calm, look[1] + 0.18 * math.sin(f * 1.9) * calm, 6.0)
    s.cam(eye, look, fov=60, shake=shake(f, 827, .25))

def shot_21(f, s):
    s.light("afternoon")
    full_hole(s)
    up = ss(f, 882, 889)
    sway = 0.1 * math.sin(f * 0.22) * (1 - up)
    pos = (-2.15 + sway, 0, 3.6)
    s.man("he", pos, face=-65, arm_l=keys(f, (851, 20), (855, 25), (860, 72), (870, 60), (882, 75), (889, 168)), arm_r=20 + 15 * math.sin(f * 0.3), out_r=25, lean=keys(f, (851, 14), (860, 30), (870, 8), (889, -8)), side=10 * math.sin(f * 0.22) * (1 - up), leg_l=8 * math.sin(f * 0.22), leg_r=-8 * math.sin(f * 0.22), nod=keys(f, (851, 25), (875, 10), (889, -20)), mood="sad")
    h = s.hand("he", "left")
    rest = (-3.0, 1.4, 3.75)
    p = mix(rest, (h[0], h[1] + 0.08, h[2] - 0.14), ease_out(f, 860, 866))
    s.item("milk", "milk_bucket", p, size=0.78)
    if f >= 882:
        s.label("name", "MILK", (p[0], p[1] + 0.52, p[2] - 0.1), px=62, on=pop(f, 882, 889))
    green_dust(s, f, pos[0], pos[2])
    top = keys(f, (851, 2.2), (878, 2.2), (889, 2.85))
    s.shoot([(-3.3, 1.05, 3.75), (-1.95, 1.05, 3.6), (-2.9, top, 3.6), (-2.1, top, 3.6)], side=mix(8, 24, lin(f, 851, 901)), up=2, bottom=730)

def shot_22(f, s):
    s.light("afternoon")
    full_hole(s)
    x, z = -2.8, 1.0
    dip = 0.16 * (ss(f, 928, 931) - ss(f, 935, 944))
    wob = 0.04 * math.sin(f * 0.3)
    s.man("he", (x, -dip, z), face=0, arm_r=170, arm_l=15 + 10 * math.sin(f * 0.2), out_l=25, side=3 * math.sin(f * 0.18), leg_l=-10 * ss(f, 928, 931), leg_r=10 * ss(f, 928, 931), nod=keys(f, (902, 0), (913, -5), (919, -25), (932, 10), (955, 4)), mood="sad")
    h = s.hand("he", "right")
    s.item("milk", "milk_bucket", (h[0], h[1] + 0.08, h[2] - 0.12), size=0.46)
    base = h[1] + 0.3
    bx = h[0] + wob * 0.5
    if f >= 913:
        k = 0.4 + 0.6 * pop(f, 913, 920)
        s.block("milkblock", "white_concrete", (bx, base, h[2]), size=k)
    if f >= 922:
        car(s, "car", (h[0] + wob, base + 0.75 + fall(f, 928, 2.0, 6), h[2]))
    if f >= 928:
        s.label("ton", "1 TONNE", (bx + 1.12, base + 0.48, h[2] - 0.6), px=60, on=pop(f, 928, 935))
    green_dust(s, f, x, z)
    s.shoot([(x - 1.95, 0, z), (x + 1.55, 0, z), (x - 1.95, 4.85, z), (x + 1.55, 4.85, z)], side=mix(-12, 8, lin(f, 902, 955)), up=-11, fov=58, bottom=1180, shake=shake(f, 928, 0.16))

def shot_23(f, s):
    s.light("afternoon")
    full_hole(s)
    eye = (-2.8, 1.6, 1.0)
    pitch = keys(f, (956, -8), (960, 6), (965, 19), (983, 25))
    a = math.radians(pitch)
    def P(sx, sy, d):
        # he looks toward the open side, away from the hill, so the sky is above
        return (eye[0] - sx, eye[1] + d * math.sin(a) + sy * math.cos(a), eye[2] - d * math.cos(a) + sy * math.sin(a))
    def slab(name, mat, sx, low, d, w, ht, th=0.02):
        s.block(name, mat, P(sx, low, d), size=(w, ht, th), tip=pitch)
    raise_ = ease_out(f, 956, 963)
    gulp = 0.008 * math.sin((f - 960) * 0.9) if f >= 960 else 0
    cy = mix(-0.1, 0.07, raise_) + gulp
    drink = lin(f, 960, 983)
    rx, ry = 0.19, 0.12
    w = 2 * rx / 13
    for i in range(13):
        x = -rx + w * (i + 0.5)
        e = ry * math.sqrt(max(0, 1 - (x / rx) ** 2))
        slab(f"inner/{i}", "gray_concrete", x, cy - e, 1.05, w, 2 * e)
        top = min(cy + e - 0.008, cy - mix(0.01, 0.11, drink) + e * (1 - 0.3 * drink))
        if top > cy - e + 0.004:
            slab(f"surface/{i}", "snow_block", x, cy - e, 1.025, w, top - (cy - e))
        slab(f"cup/{i}", "stone", x, cy - 0.142, 1.0, w, 0.142 - e)
    for j in range(4):
        slab(f"cup/{j + 13}", "stone", 0, cy - 0.18 - 0.04 * j, 1.0, 0.38 - 0.022 * j, 0.04)
    for i in range(40):
        t = i * 2 * math.pi / 40
        slab(f"cup/{i + 20}", "iron_block", rx * math.cos(t), cy + ry * math.sin(t) - 0.015, 0.985, 0.03, 0.03)
    for i in range(23):
        t = i * math.pi / 22
        slab(f"cup/{i + 60}", "netherite_block", rx * 1.02 * math.cos(t), cy - 0.2 * math.sin(t) - 0.011, 0.965, 0.022, 0.022)
    for n, side in enumerate([-1, 1]):
        slab(f"grip{n}/0", "light_gray_concrete", side * 0.212, cy - 0.21, 0.95, 0.08, 0.12, 0.06)
        for j in range(3):
            slab(f"grip{n}/{j + 1}", "light_gray_concrete", side * 0.163, cy - 0.205 + 0.038 * j, 0.935, 0.05, 0.03, 0.03)
        slab(f"grip{n}/4", "smooth_stone", side * 0.185, cy - 0.095, 0.93, 0.032, 0.06, 0.03)
        for i in range(1, 7):
            slab(f"grip{n}/{i + 4}", "light_gray_concrete", side * (0.215 + 0.014 * i), cy - 0.2 - 0.06 * i, 0.95 - 0.02 * i, 0.085, 0.085, 0.07)
    s.cam(eye, P(0, 0, 3), fov=60)

def shot_24(f, s):
    s.light("afternoon")
    full_hole(s)
    x, z = -2.8, 1.0
    gulp = math.sin(f * 1.0)
    s.man("he", (x, 0, z), face=90, arm_r=118 + 4 * gulp, arm_l=108 + 4 * gulp, lean=mix(-6, -15, lin(f, 984, 1003)), nod=-32 + 4 * gulp, mood="happy" if f > 995 else "plain")
    h = s.hand("he", "right")
    b = (h[0] - 0.02, h[1] + 0.08, z - 0.3)
    s.item("milk", "milk_bucket", b, size=0.45)
    height = keys(f, (984, 0.55), (990, 0.38), (1003, 0.05))
    s.block("milkblock", "white_concrete", (b[0], b[1] + 0.24, z - 0.05), size=(1, height, 1))
    green_dust(s, f, x, z, n=9)
    s.shoot([(x - 1.0, 0.4, z), (x + 1.2, 0.4, z), (x, 3.05, z)], side=mix(-9, 9, lin(f, 984, 1003)), up=1, zoom=mix(0.97, 1.05, lin(f, 984, 1003)), bottom=1060)

def shot_25(f, s):
    s.light("afternoon")
    full_hole(s)
    x, z = -2.8, 1.0
    jump = 0.45 * math.sin(math.pi * lin(f, 1007, 1019))
    sink = 0.1 * (ss(f, 1018, 1020) - ss(f, 1021, 1025))
    crouch = 0.1 * (ss(f, 1004, 1006) - ss(f, 1007, 1009))
    s.man("he", (x, jump - sink - crouch, z), face=0, arm_r=keys(f, (1004, 120), (1010, 168)), arm_l=keys(f, (1004, 40), (1012, 130), (1025, 110)), out_l=35, leg_l=18 * math.sin(math.pi * lin(f, 1007, 1019)), leg_r=-18 * math.sin(math.pi * lin(f, 1007, 1019)), nod=-8, mood="happy")
    h = s.hand("he", "right")
    a = math.pi * ss(f, 1003, 1009) + (0.12 * math.sin((f - 1009) * 0.8) if f >= 1009 else 0)
    mid = (h[0], h[1] + 0.45, h[2] - 0.16)
    k = 1.5
    co, si = math.cos(a), math.sin(a)
    def part(i, mat, lx, ly, w, ht, d):
        px, py = lx * co + ly * si, -lx * si + ly * co
        s.block(f"pail/{i}", mat, (mid[0] + k * (px - si * ht / 2), mid[1] + k * (py - co * ht / 2), mid[2]), size=(k * w, k * ht, k * d), roll=math.degrees(a))
    for i in range(10):
        width = 0.23 + 0.015 * i
        part(i, "light_gray_concrete", 0, -0.135 + 0.029 * i, width, 0.03, width)
    part(10, "gray_concrete", 0, 0.16, 0.41, 0.04, 0.41)
    part(11, "black_concrete", 0, 0.183, 0.33, 0.012, 0.33)
    part(12, "gray_concrete", 0, -0.158, 0.25, 0.022, 0.25)
    for i in range(17):
        t = i * math.pi / 16
        part(i + 13, "black_concrete", 0.205 * math.cos(t), 0.16 + 0.13 * math.sin(t), 0.035, 0.035, 0.035)
    s.shoot([(x - 1.0, 1.15, z), (x + 0.3, 1.15, z), (x - 0.45, 3.45, z)], side=mix(-28, -14, lin(f, 1004, 1025)), up=-6, zoom=mix(0.97, 1.04, lin(f, 1004, 1025)), bottom=1120, shake=shake(f, 1019, 0.07))