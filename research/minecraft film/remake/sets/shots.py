"""The 33 shots. python shots.py trial [from] [to] | film [first frames...]"""
from actors import *
UP = np.eye(4)
def fr(s): return s.a + s.i
def land(f, f0, h=9, n=6): return h * (1 - clamp((f - f0 + n) / n) ** 2)                 # falls, lands on frame f0
def squash(f, f0): k = f - f0; return 1 - .16 * math.exp(-k / 2.2) * math.cos(k * 1.3) if k >= 0 else 1.05
def hit(f, *at): return sum(math.exp(-(f - a) / 2.5) for a in at if 0 <= f - a < 12)
def dropblock(s, n, b, x, y, z, f0, h=9, size=1.0, spin=0):
    """A block that falls and lands on frame f0 with its middle bottom at x, y, z."""
    f = fr(s)
    if f < f0 - 6: return
    q = squash(f, f0); w = 1 / math.sqrt(q); yy = y + land(f, f0, h)
    s.cube(n, b, (x, yy + size * q / 2, z), (size * w, size * q, size * w), R("y", spin))
    if f == f0: s.cmd(f'particle block{{block_state:"minecraft:{b.split("[")[0]}"}} {x} {y + .1} {z} {size * .5} 0.1 {size * .5} 0.1 14 force')
def shot(a, b, anchor, **k):
    def deco(fn): Shot(a, b, anchor, fn, **k); return fn
    return deco
PL = (5000.5, G + 2.2, 498.5)
TABLE = f"setblock 5000 {G} 498 crafting_table"; NOTABLE = f"setblock 5000 {G} 498 air"
DOOR = [f"setblock 4995 {G + h} 506 iron_door[half={p},facing=south,open=false]" for h, p in ((0, "lower"), (1, "upper"))]
OPEN = [q.replace("open=false", "open=true") for q in DOOR]

@shot(1, 40, PL, pre=[TABLE] + DOOR)
def claim(s, i, t):
    f = fr(s); lands = (4, 13, 22, 31); n = sum(f >= q for q in lands)
    for k, q in enumerate(lands): dropblock(s, f"p{k}", "oak_planks", 5000.5 + (.06, -.09, .1, -.05)[k], G + 1 + k, 498.5 + (.05, -.06, .04, .1)[k], q, spin=(4, -9, 12, -15)[k])
    look = -8 * n - 6 * hit(f, *lands)
    s.cam(lerp((5003.5, G + 1.0, 494.0), (5003.0, G + 1.0, 495.0), ease(t)), lerp((5001.0, G + 1.5, 499), (5001.0, G + 2.7, 499), ease(t)), .42, 68, .05 * hit(f, *lands))
    figure(s, "a", (5002.25, G, 499.1 + .25 * ease(ramp(f, 20, 34))), 150 + 6 * t, head=(12, look), arms=(18 + 25 * hit(f, *lands), 14 + 30 * hit(f, *lands)), lean=-4 * n * ramp(f, 4, 31))

@shot(41, 80, PL, pre=[TABLE])
def breaks(s, i, t):
    f = fr(s); b = 51; k = f - b
    if f < b:
        j = .05 * (i / 9)
        for q in range(4):
            r = (rnd(q * 50 + f, 2) - .5) * 2 * j * (1 + q * .5)
            s.cube(f"p{q}", "oak_planks", (5000.5 + (.06, -.09, .1, -.05)[q] + r[0], G + 1.5 + q, 498.5 + r[1]), 1, R("y", (4, -9, 12, -15)[q] + r[0] * 60))
    else:
        for q, (vx, vz, vy) in enumerate(((-.13, .06, .26), (.02, .17, .30), (-.08, -.05, .36), (.17, -.01, .47))):
            y0 = G + 1.5 + q; tt = min(k, next((m for m in range(1, 80) if y0 + vy * m - .022 * m * m < G + .5), 80)); y = max(G + .5, y0 + vy * tt - .022 * tt * tt)
            s.cube(f"p{q}", "oak_planks", (5000.5 + vx * tt, y, 498.5 + vz * tt), 1, R("y", 5 * tt) @ R("x", (90 / 18) * tt if y > G + .5 else 90 * round(tt / 18)))
        debris(s, "d", "crafting_table", (5000.5, G + .6, 498.5), b, 22, .34, .3, 3); debris(s, "e", "oak_planks", (5000.5, G + 1.4, 498.5), b, 22, .26, .26, 4)
    if k == 0: s.cmd(NOTABLE, f"particle explosion {5000.5} {G + 1.2} 498.5 0.5 0.5 0.5 0 2 force", f"particle poof 5000.5 {G + 1} 498.5 0.4 0.4 0.4 0.25 13 force", f"particle flash{{color:[1.0,1.0,0.9,1.0]}} 5000.5 {G + 1.5} 498.5 0 0 0 0 1 force")
    fly = clamp(k / 15) if k > 0 else 0
    s.cam(lerp((5003.2, G + .8, 494.4), (5004.5, G + 1.25, 496.7), ease(max(0, k - 3) / 24)), lerp((5001.0, G + 1.9, 499), (5003.2, G + .75, 500.2), ease(max(0, k) / 20)), .42, int(72 - 16 * ease(ramp(f, 56, 78))), .015 + .22 * hit(f, b, b + 2))
    figure(s, "a", (5002.3 + 1.7 * out(fly), G + (3.4 * fly * (1 - fly)) + .14 * (fly >= 1), 499.3 + 1.3 * out(fly)), 150, head=(0, -30 if k < 0 else 20), arms=(40 + 120 * min(1, fly * 3), 40 + 120 * min(1, fly * 3)), out_=(10 + 45 * fly, 10 + 45 * fly),
           legs=(45 * math.sin(fly * 3.1) + 14 * fly, 60 * math.sin(fly * 3.1) + 4 * fly), lean=-8 - 80 * out(fly) if k > 0 else -10, hurt=0 <= k < 12, shadow=fly in (0, 1))

@shot(81, 106, (4997, G + 2, 504), pre=[TABLE] + DOOR)
def press(s, i, t):
    f = fr(s); p = ease(ramp(f, 84, 89)) - ease(ramp(f, 93, 98))
    if f == 90: s.cmd(*OPEN)
    s.cam(lerp((4994.6, G + 1.8, 501.9), (4995.3, G + 1.7, 502.6), ease(t)), (4996.95, G + 1.35, 505.6), .42, 54)
    button(s, "b", (4997, G + 1.5, 506), 1, press=p)
    figure(s, "a", (4997.75, G, 504.95), 8, head=(-14 - 22 * ease(ramp(f, 92, 99)), 6), arms=(25 + 68 * p, -6), out_=(0, 6), lean=5 * p)
    s.measure("m", (4996.8125, G + 1.75, 505.8), (4997.1875, G + 1.75, 505.8), "37.5 cm", off=(0, .22, -.05), show=pop(ramp(f, 97, 101)) if f >= 97 else 0, size=.8)

@shot(107, 158, PL, pre=[TABLE] + DOOR)
def whole(s, i, t):
    f = fr(s); g = ease(ramp(f, 150, 157))
    a = math.radians(-62 - 26 * t); s.cam((5001.0 + 4.6 * math.cos(a), G + 1.9 - .3 * t, 499 + 4.6 * math.sin(a)), (5001.1, G + 1.45, 498.8), .42, 60, .06 * hit(f, 113))
    if g < 1: q = 1 - g; dropblock(s, "p", "oak_planks", 5000.5, G + 1, 498.5, 113) if g == 0 else s.cube("p", "oak_planks", (5000.5, G + 1.5, 498.5), q, R("y", 300 * g))
    if g > 0: button(s, "b", (5000.5, G + 1.3 + .3 * g * (1 - g), 498.5), pop(ramp(f, 151, 158)), rot=R("y", 24))
    if f == 155: s.cmd(f"particle poof 5000.5 {G + 1.4} 498.5 0.2 0.2 0.2 0.05 3 force")
    figure(s, "a", (5002.15, G, 499.0), 118, head=(8, 2 + 16 * g), arms=(12 + 45 * ease(ramp(f, 128, 136)) * (1 - g), 8), lean=3 + 7 * g)
    s.measure("m", (5001.0, G + 2.14, 498.1), (5000.0, G + 2.14, 498.1), "1 m", off=(0, .24, 0), show=pop(ramp(f, 121, 126)) * (1 - ease(ramp(f, 146, 150))) if f >= 121 else 0)

@shot(159, 211, PL, pre=[NOTABLE] + DOOR)
def row(s, i, t):
    f = fr(s); g0 = max(0, f - 163); x = 5006.2 - .3385 * (g0 - 6 * (1 - math.exp(-g0 / 6))) ; x = max(x, 4994.9 + 0) if x > 4995.6 else 4994.9 + .7 * math.exp((x - 4995.6) / .7)
    s.cam((x + .8, G + 1.8, 494.0), (x - .35, G + .95, 499), .43, 62)
    for k in range(10):
        bx = 5007.2 - 1.32 * k; f0 = 165 + 3.9 * k; g = ease((f - f0) / 5)
        if g < 1: s.cube(f"p{k}", "oak_planks", (bx, G + .5 + .5 * math.sin(3.14 * g), 499), 1 - g, R("y", 260 * g))
        if g > 0: button(s, f"b{k}", (bx, G + .13 + .5 * math.sin(3.14 * min(1, g)), 499.05), pop((f - f0 - 2) / 6))
        if round(f0 + 3) == f: s.cmd(f"particle poof {bx} {G + .4} 499 0.25 0.2 0.25 0.05 3 force")
    sh = math.sin((f - 188) * .55) * 30 * ease(ramp(f, 186, 192))
    figure(s, "a", (4993.6, G, 499.6), 205, head=(sh, 14), arms=(-6, -6), out_=(30, 30), lean=3)

# ---- the block really cut: 64 + 16 + 4 buttons of 6 x 4 x 2 pixels
PX = 1 / 16
CUT = [((3 + 6 * a, 2 + 4 * b, 1 + 2 * c), np.eye(4)) for a in range(2) for b in range(4) for c in range(8)]
CUT += [((14, 3 + 6 * b, 1 + 2 * c), R("z", 90)) for b in range(2) for c in range(8)]
_p = np.eye(4); _p[:3, :3] = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]; CUT += [((14, 13 + 2 * b, 3 + 6 * c), _p) for b in range(2) for c in range(2)]
def turnback(r, t):
    """The turn r, taken back to none as t goes 0 to 1."""
    q = quat(r[:3, :3]); an = 2 * math.acos(max(-1, min(1, q[3]))); n = math.sin(an / 2)
    if n < 1e-6: return np.eye(4)
    x, y, z = (c / n for c in q[:3]); a = an * (1 - t); c, w = math.cos(a), math.sin(a); m = np.eye(4)
    m[:3, :3] = [[c + x * x * (1 - c), x * y * (1 - c) - z * w, x * z * (1 - c) + y * w], [y * x * (1 - c) + z * w, c + y * y * (1 - c), y * z * (1 - c) - x * w], [z * x * (1 - c) - y * w, z * y * (1 - c) + x * w, c + z * z * (1 - c)]]
    return m
def piece(s, k, mid, r, size=1.0): s.block(f"b{k}", "oak_button[face=wall,facing=north,powered=false]", T(*mid) @ r @ S(size) @ T(-.5, -.5, -15 / 16))
C0 = (5000.5, G + 1.5, 498.5)                               # the block on the table
def inside(k, spread): p, r = CUT[k]; return tuple(C0[q] + ((p[q] * PX) - .5) * (1 + spread) for q in range(3)), r
WALL = [(5006.0 - .56 * (k % 12), G + 1.25 + .42 * (k // 12), 505.93) for k in range(84)]

@shot(212, 262, PL, pre=[TABLE] + DOOR)
def cut(s, i, t):
    f = fr(s); h = 239
    a = math.radians(-118 + 34 * ease(t)); s.cam((5000.9 + 3.7 * math.cos(a), G + 2.5, 498.8 + 3.7 * math.sin(a)), (5001.05, G + 1.6, 498.6), .42, 60, .09 * hit(f, h))
    sp = 0 if f < h else .10 * out((f - h) / 5) + .42 * ease(ramp(f, 246, 262))
    if f < h: s.cube("p", "oak_planks", C0, 1)
    else:
        for k in range(84): m, r = inside(k, sp); piece(s, k, m, r)
    up = ease(ramp(f, 222, 232)) * 165 - 118 * inn(ramp(f, 233, 239)) - 30 * ease(ramp(f, 244, 256))
    if f == h: s.cmd(f'particle block{{block_state:"minecraft:oak_planks"}} 5000.5 {G + 1.9} 498.5 0.3 0.3 0.3 0.2 50 force', f"particle crit 5000.5 {G + 2} 498.5 0.3 0.2 0.3 0.4 18 force")
    figure(s, "a", (5002.0, G, 498.95), 262, head=(0, 12), arms=(18 + up, 14 + .8 * up), out_=(-6, -6), lean=-6 * ramp(f, 222, 232) + 16 * ramp(f, 234, 239) - 6 * ramp(f, 246, 256), hold=lambda m: axe(s, "x", m @ R("x", 78)))

@shot(263, 326, (5002, G + 2, 502), pre=[TABLE] + DOOR)
def field(s, i, t):
    f = fr(s); g = ease(ramp(f, 263, 292))
    s.cam(lerp((5001.6, G + 2.4, 494.3), lerp((5002.9, G + 2.0, 495.2), (5002.9, G + 2.1, 496.6), ease(ramp(f, 292, 326))), g), lerp((5000.8, G + 1.7, 498.6), (5002.6, G + 2.15, 506), g), .43, 68)
    done = 0
    for k in range(84):
        m, r = inside(k, .52); w = WALL[(k * 37) % 84]; d = rnd(500 + k) * 16; u = ease((f - 264 - d) / 17); done += u >= .97
        q = lerp(m, w, u); piece(s, k, (q[0], q[1] + 1.4 * math.sin(3.14 * u), q[2]), turnback(r, u) @ R("y", 360 * (1 - u) * (rnd(k) > .5) * (u > 0)))
    figure(s, "a", (5000.7, G, 503.6), -35, head=(30 * math.sin(f * .12), -16), arms=(5, 5), lean=-4)
    if f >= 299: s.text("n", f"{int(round(84 * out(ramp(f, 299, 309))))} buttons", (5002.9, G + 4.35, 505.2), 2.7 * pop(ramp(f, 299, 304)))

@shot(327, 356, (5002, G + 2, 502), pre=[TABLE] + DOOR)
def rush(s, i, t):
    f = fr(s); s.cam(lerp((5002.9, G + 2.1, 496.6), (5002.7, G + 1.8, 499.4), ease(t)), lerp((5002.6, G + 2.15, 506), (5002.2, G + 1.6, 506), ease(t)), .43, 66, .02 * t)
    for k in range(84):
        x, y, z = WALL[(k * 37) % 84]; d = rnd(700 + k) * 9; u = inn((f - 329 - d) / 14); a = 5 * u; dx, dy = x - 5002, y - (G + 1.5)
        if u < 1: piece(s, k, (5002 + (dx * math.cos(a) - dy * math.sin(a)) * (1 - u), G + 1.5 + (dx * math.sin(a) + dy * math.cos(a)) * (1 - u), z - 1.2 * math.sin(3.14 * u)), R("z", 200 * u))
    g = ramp(f, 338, 354); button(s, "big", (5002 + .02 * g * math.sin(f * 2.3), G + 1.5, 506), .3 + 1.2 * g + .06 * math.sin(f * 1.9) if g > 0 else 1e-4)
    figure(s, "a", (5000.7 - .5 * ease(t), G, 503.6), -35, head=(40, -6), arms=(8 + 30 * g, 8 + 30 * g), lean=-6 * g)

@shot(357, 377, (5002, G + 2, 503), pre=[TABLE] + DOOR)
def thisbig(s, i, t):
    f = fr(s); k = lerp(1.5, BIG_BUTTON, pop(ramp(f, 357, 362))); p = ease(ramp(f, 368, 374))
    s.cam(lerp((5003.6, G + 1.5, 501.0), (5003.2, G + 1.45, 501.6), ease(t)), (5001.5, G + 1.3, 505.4), .42, 62, .08 * hit(f, 359))
    button(s, "big", (5002, G + 1.2, 506), k, press=p)
    if f == 358: s.cmd(f"particle crit 5002 {G + 1.2} 505 0.9 0.6 0.2 0.3 14 force")
    if f == 374: s.cmd(*OPEN)
    e = ease(ramp(f, 361, 367)); figure(s, "a", (5000.55 - .3 * (1 - e) + .2 * p, G, 504.75 + .1 * p), lerp(-35, 28, e), arms=(20, 30 + 62 * e), out_=(10, 8), lean=-12 * (1 - e) + 10 * p, legs=(-10 * p, 20 * p), head=(lerp(60, 12, e), -4))

# ---- the kitchen; the table's top is at G + 1
KT = (5028.5, G + 1, 457.0); KA = (5028.5, G + 2, 456)
def kview(s, t): s.cam(lerp((5029.9, G + 2.0, 451.9), (5029.4, G + 1.9, 452.8), t), (5027.65, G + 1.35, 457), .43, 56)
@shot(378, 426, KA)
def cakegame(s, i, t):
    f = fr(s); kview(s, ease(t)); cake(s, "c", KT, pop(ramp(f, 381, 387)) if f >= 381 else 1e-4)
    n = ease(ramp(f, 392, 404)); figure(s, "a", (5026.35, G, 457.1), 90, head=(-10, 10 + 14 * n), arms=(8, 8 + 52 * ease(ramp(f, 401, 409)) * (1 - .5 * ease(ramp(f, 416, 424)))), lean=12 * n)

@shot(427, 458, (4984, G + 2, 469))
def cows(s, i, t):
    f = fr(s); l, a = walk(i, 34, .42); x = 4991.9 - 2.0 * t * 1.25 if t < .8 else 4989.9
    if t >= .8: l, a = (0, 0), (0, 0)
    s.cam(lerp((4991.0, G + 1.4, 463.2), (4989.9, G + 1.3, 463.7), ease(t)), lerp((4990.4, G + 1.2, 467.5), (4989.1, G + 1.15, 467.5), ease(t)), .43, 56)
    figure(s, "a", (x, G, 467.6), -90 if t < .8 else lerp(-90, -100, ease((t - .8) * 5)), legs=l, arms=(a[0], 10), head=(0, 8), hold=lambda m: s.item("bk", "bucket", m @ T(0, -.2, .05) @ S(.6)))

@shot(459, 495, (4984, G + 2, 467))
def milk(s, i, t):
    f = fr(s); lands = (467, 472, 477)
    s.cam(lerp((4985.8, G + 1.0, 461.9), (4986.1, G + 1.2, 461.2), ease(t)), lerp((4984.75, G + 1.25, 467), (4984.75, G + 1.1, 467), ease(t)), .41, 67, .07 * hit(f, *lands))
    for k, q in enumerate(lands):
        x = 4985.3 - 1.12 * k; dropblock(s, f"g{k}", "glass", x, G, 467, q)
        if f >= q - 6: y = G + land(f, q); sq = squash(f, q); s.cube(f"m{k}", "white_concrete", (x, y + .47 * sq, 467), (.95, .92 * sq, .95)); s.cube(f"r{k}", "iron_block", (x, y + 1.0 * sq, 467), (1.04, .06, 1.04))
    e = hit(f, *lands); figure(s, "a", (4986.5 + .12 * ease(t), G, 466.9), -115, head=(10, -4), arms=(12 + 50 * e, 12 + 50 * e), out_=(8 + 25 * e, 8 + 25 * e), lean=-7 * e, hold=lambda m: s.item("bk", "bucket", m @ T(0, -.2, .05) @ S(.6)))
    if f >= 481: s.measure("m", (4985.8, G + 1.22, 466.6), (4982.56, G + 1.22, 466.6), "3,000 L", off=(0, .42, 0), show=pop(ramp(f, 481, 486)))

@shot(496, 534, (4959.5, G + 2, 474))
def wheat(s, i, t):
    f = fr(s); q = 505; k = f - q; sag = out(k / 5) if k >= 0 else 0; sag = sag * .8 + .2 * ease(k / 26) if k >= 0 else 0
    s.cam(lerp((4961.0, G + 1.45, 469.0), (4960.7, G + 1.35, 469.9), ease(t)), (4959.5, G + 1.45, 474), .42, 54, .1 * hit(f, q))
    drop = .42 * sag
    figure(s, "a", (4959.5, G - drop * .55, 474), 180 + 8 * math.sin(f * .5) * (k > 0), arms=(172 - 6 * sag, 172 - 6 * sag), out_=(12, 12), legs=(34 * sag, -26 * sag), lean=3 * math.sin(f * .7) * (k > 0), head=(0, -20 + 30 * sag))
    y = G + 2.06 - drop * .7 + (land(f, q) if k < 0 else 0)
    if f >= q - 6:
        s.cube("h", "hay_block[axis=y]", (4959.5, y + 1 / 6, 474), (1, 1 / 3, 1), R("y", 12) @ R("z", 3 * math.sin(f * .7) * (k > 0)))
    if k == 0: s.cmd(f'particle block{{block_state:"minecraft:hay_block"}} 4959.5 {G + 2.2} 474 0.5 0.1 0.5 0.1 50 force')
    if f >= 508: s.text("m", "50 kg", (4959.5, y + .72, 473.4), 1.6 * pop(ramp(f, 508, 513)))

FLAT = R("x", 90)
def small(s, n, it, x, z, f0, size=.42, turn=0):
    f = fr(s)
    if f < f0 - 5: return
    k = f - f0; y = G + 1.02 + (land(f, f0, 1.6, 5) if k < 0 else .13 * abs(math.sin(k * .55)) * math.exp(-k / 5)); s.item(n, it, T(x, y + .02, z) @ R("y", turn) @ R("x", 90) @ S(size))
@shot(535, 572, KA)
def sugar(s, i, t):
    f = fr(s); s.cam(lerp((5029.1, G + 1.75, 454.9), (5028.4, G + 1.62, 455.25), ease(t)), (5028.45, G + 1.12, 456.9), .40, 60)
    small(s, "s1", "sugar", 5028.85, 456.6, 539, turn=20); small(s, "s2", "sugar", 5028.45, 456.75, 545, turn=-15); small(s, "e", "egg", 5028.05, 456.55, 562, .36, 8)
    figure(s, "a", (5028.45, G, 458.75), 180, head=(12 * math.sin(f * .11), 24), arms=(20, 20), lean=16)

@shot(573, 595, KA)
def whirl(s, i, t):
    f = fr(s); a = math.radians(-70 - 60 * t); s.cam((5028.5 + 3.9 * math.cos(a), G + 2.3, 456.8 + 3.9 * math.sin(a)), (5028.3, G + 1.75, 457), .43, 64)
    u = inn(t); C = (5028.5, G + 1.9, 457)
    def go(k, r0): b = k * 1.05 + 9 * t * t + 2 * t; r = r0 * (1 - u); return (C[0] + r * math.cos(b), C[1] + .35 * math.sin(b * 1.3) * (1 - u), C[2] + r * math.sin(b)), (1 - .85 * u) * pop(t * 5), b * 57
    for k in range(3):
        p, z, b = go(k, 1.25); s.cube(f"g{k}", "glass", p, .62 * z, R("y", b)); s.cube(f"m{k}", "white_concrete", p, .57 * z, R("y", b))
    p, z, b = go(3, 1.25); s.cube("h", "hay_block", p, (.7 * z, .24 * z, .7 * z), R("y", b))
    for k, it in ((4, "sugar"), (4.5, "sugar"), (5.2, "egg")): p, z, b = go(k, 1.1); s.item(f"i{k}", it, T(*p) @ R("y", b) @ S(.45 * z))
    if f % 3 == 0: s.cmd(f"particle end_rod {C[0]} {C[1]} {C[2]} 0.4 0.3 0.4 0.03 4 force")
    if f == 593: s.cmd(f"particle flash{{color:[1.0,1.0,1.0,1.0]}} {C[0]} {C[1]} {C[2]} 0 0 0 0 1 force")
    figure(s, "a", (5026.2, G, 457.6), 80, head=(0, -5), arms=(110 * u, 110 * u), out_=(-10, -10), lean=-10 * u)

@shot(596, 660, KA)
def cakereal(s, i, t):
    f = fr(s); kview(s, ease(clamp(i / 40))); b = 638; j = ease(ramp(f, 614, 637))
    if f < b: k = pop(ramp(f, 596, 602)) * (1 + .07 * j * math.sin(f * 1.9))
    else: k = lerp(1, BIG_CAKE, pop((f - b) / 7))
    s.c = (cam(s.eye, (5027.65 - .1 * out((f - b) / 10), G + 1.35, 457), .43, 56 + round(12 * out((f - b) / 7)), .09 * hit(f, b + 1), f), 56 + round(12 * out((f - b) / 7)))
    cake(s, "c", (KT[0] - .0, KT[1], KT[2]), k, R("z", 2.2 * j * math.sin(f * 2.4)) if f < b else None)
    if f == b: s.cmd(f"particle poof 5028.5 {G + 1.4} 456.6 0.8 0.4 0.6 0.08 9 force", f'particle block{{block_state:"minecraft:white_wool"}} 5028.5 {G + 1.9} 456.8 0.7 0.3 0.6 0.2 40 force')
    e = out((f - b) / 8) if f >= b else 0
    figure(s, "a", (5026.35 - .3 * e, G, 457.1), 90, head=(-10, 20 - 26 * e), arms=(8 + 75 * e * (1 - .5 * ease((f - b - 9) / 9)), 8 + 85 * e * (1 - .5 * ease((f - b - 9) / 9))), out_=(6 + 28 * e, 6 + 28 * e), lean=12 * (1 - e) - 13 * e, legs=(20 * e, -16 * e))

# ---- the lake; the water's top is at y = -60.11
W = G - .11; LA = (5026, G + 2, 520)
def bob(f, k=0): return .035 * math.sin(f * .16 + k), 1.6 * math.sin(f * .13 + k)
def sit(s, n, at, k, yaw, dx=0, dz=0, tint=None, arms=(35, 35), head=(0, 0), hop=0.0, size=1.0):
    """Someone sitting in a boat of size k whose nose looks along yaw."""
    p = T(*at) @ R("y", yaw) @ T(dx, 0, dz); figure(s, n, (p[0, 3], at[1] + 3 * k / 16 + hop, p[2, 3]), yaw + 90, sit=True, arms=arms, head=head, tint=tint, shadow=False, scale=size)
@shot(661, 681, LA)
def row1(s, i, t):
    f = fr(s); y, r = bob(f); x = 5029.6 - 2.0 * t; at = (x, W - .11 + y, 520.5)
    s.cam((x - 3.0, G + 1.05, 516.5 + .4 * t), (x + .1, G + .55, 520.5), .43, 50); boat(s, "bo", at, 1, 180, r, f * .33); sw = 24 * math.sin(f * .33); sit(s, "a", at, 1, 180, -.15, 0, arms=(48 + sw, 48 + sw), head=(-20 * ease(t), 0))

@shot(682, 736, (5017, G + 2, 519))
def five(s, i, t):
    f = fr(s); lands = (686, 693, 701, 709, 716)
    s.cam(lerp((5013.2, G + 1.0, 514.6), (5012.4, G + 1.5, 514.2), ease(t)), lerp((5016.6, G + .95, 519.6), (5016.4, G + 1.35, 519.6), ease(t)), .42, 58, .06 * hit(f, *lands))
    for k, q in enumerate(lands): dropblock(s, f"p{k}", "oak_planks", (5018.9, 5017.85, 5016.8, 5018.4, 5017.3)[k], G + (k > 2), 519.6 + (.04, -.05, .03, 0, .05)[k], q, spin=(3, -4, 5, -8, 7)[k])
    e = hit(f, *lands); figure(s, "a", (5015.2, G, 519.4), 95, head=(0, -14 * ramp(f, 700, 716)), arms=(10 + 40 * e, 10 + 40 * e), out_=(6 + 20 * e, 6 + 20 * e), lean=-5 * e)
    if f >= 721: s.text("m", "5 m³", (5017.8, G + 2.75, 519), 2.0 * pop(ramp(f, 721, 726)))

BX = (5025.5, 520.5)
@shot(737, 806, LA)
def bigger(s, i, t):
    f = fr(s); b = 782; y, r = bob(f); g = pop((f - b) / 12) if f >= b else 0; k = lerp(1, BIG_BOAT, g); w = math.exp(-(f - b) / 9) * math.sin((f - b) * .6) if f > b else 0
    at = (BX[0], W - .12 * k + y + .22 * w, BX[1])
    s.cam(lerp((5021.6, G + 1.5, 515.6), (5020.9, G + 1.75, 514.5), ease(t)), (5025.3, G + .75, 520.4), .43, 54, .05 * hit(f, b))
    boat(s, "bo", at, k, 180, r + 5 * w, 0)
    for q in range(5):
        f0 = 740 + 5 * q; u = clamp((f - f0) / 14); 
        if u < 1: p = lerp((5019.2 + .4 * q, G + .5 + .9 * (q % 2), 519.0 + .5 * q), (BX[0], G + .3, BX[1]), ease(u)); s.cube(f"p{q}", "oak_planks", (p[0], p[1] + 2.0 * math.sin(3.14 * u), p[2]), 1 - .75 * inn(u), R("y", 200 * u) @ R("x", 160 * u))
        if f == f0 + 14: s.cmd(f"particle splash {BX[0]} {G} {BX[1]} 0.6 0.1 0.5 0.2 30 force")
    if f == b: s.cmd(f"particle splash {BX[0]} {G} {BX[1]} 1.6 0.1 1.2 0.3 160 force")
    e = max(0, w); sit(s, "a", at, k, 180, -.2 * k, 0, arms=(40 + 110 * e + 20 * g, 40 + 110 * e + 20 * g), head=(35 * math.sin((f - b) * .17) * g, 5), hop=.35 * e)

@shot(807, 849, LA)
def original(s, i, t):
    f = fr(s); y, r = bob(f); y2, r2 = bob(f, 2); A, B = (5025.5, W - .12 * BIG_BOAT + y, 521.6), (5025.5, W - .11 + y2, 518.9)
    s.cam(lerp((5024.6, G + 6.2, 513.6), (5025.0, G + 4.6, 514.2), ease(t)), (5025.5, G + .2, 520.3), .28, 59)
    boat(s, "bo", A, BIG_BOAT, 180, r, 0); boat(s, "sm", B, 1, 180, r2, 0); sit(s, "a", A, BIG_BOAT, 180, -.4, 0, head=(-60, 20)); sit(s, "b", B, 1, 180, -.15, 0, tint="light_blue_terracotta", head=(60, -15))
    if f >= 816: s.measure("m", (5024.5, G + .75, 518.0), (5026.5, G + .75, 518.0), "2.0 m", off=(0, 0, -.62), show=pop(ramp(f, 816, 821)), size=.9)
    if f >= 824: s.measure("n", (5023.52, G + .9, 523.0), (5027.48, G + .9, 523.0), "3.95 m", off=(0, .42, 0), show=pop(ramp(f, 824, 829)), size=.9)

TINTS = (None, "light_blue_terracotta", "orange_terracotta", "lime_terracotta", "yellow_terracotta", "magenta_terracotta", "cyan_terracotta", "red_terracotta")
SEATS = [(x, z) for x in (1.05, .25, -.55, -1.35) for z in (.42, -.42)]
ORDER = [(3, None, -99), (2, 1, 876), (5, 2, 884), (4, 3, 890), (1, 4, 902), (0, 5, 908), (7, 6, 914), (6, 7, 920)]
def crew(s, at, f, roll=0):
    for n, (seat, tint, f0) in enumerate(ORDER):
        if f < f0 - 6: continue
        x, z = SEATS[seat]; k = f - f0; hop = land(f, f0, 4) if k < 0 else .14 * math.exp(-k / 4) * abs(math.sin(k * .7)); sq = 24 * math.sin(f * .33 + n)
        sit(s, f"c{n}", at, BIG_BOAT, 180, x, z, tint=TINTS[tint] if tint else None, arms=(40 + sq * .6, 40 + sq * .6), head=(25 * math.sin(f * .1 + n * 2), 0), hop=hop)
def sink(f): return .05 * sum(1 for _, _, q in ORDER if f >= q > 0) + .1 * sum(math.exp(-(f - q) / 5) * math.sin((f - q) * .5) for _, _, q in ORDER if f >= q > 0)
@shot(850, 896, LA)
def more(s, i, t):
    f = fr(s); y, r = bob(f); at = (5027.0, W - .24 + y - .6 * sink(f), 520.5)
    s.cam(lerp((5021.4, G + 1.9, 517.6), (5021.9, G + 2.0, 518.0), ease(t)), (5026.6, G + 1.0, 520.5), .43, 54, .03 * hit(f, 876, 884, 890)); boat(s, "bo", at, BIG_BOAT, 180, r, 0); crew(s, at, f)
@shot(897, 939, LA)
def people(s, i, t):
    f = fr(s); y, r = bob(f); at = (5027.0 - 1.6 * ease(ramp(f, 918, 945)), W - .24 + y - .6 * sink(f), 520.5)
    s.cam(lerp((5022.6, G + 1.6, 515.2), (5018.6, G + 4.2, 512.4), ease(t)), lerp((5026.6, G + 1.0, 520.5), (5025.6, G + .7, 520.5), ease(t)), .43, 54, .03 * hit(f, 902, 908, 914, 920)); boat(s, "bo", at, BIG_BOAT, 180, r, f * .3); crew(s, at, f)

# ---- the smithy, late light
SM = (4965, G + 2, 514); SUN = 11200
@shot(940, 990, SM, time=SUN)
def tools(s, i, t):
    f = fr(s); u = ramp(f, 940, 968); x = 4971.6 - 5.0 * u; l, a = walk(i, 40, .42) if u < 1 else ((0, 0), (0, 0)); q = ease(ramp(f, 966, 974)); up = pop(ramp(f, 976, 983)) if f >= 976 else 0
    s.cam((x - .9 + 1.0 * t, G + 1.3, lerp(508.8, 509.9, ease(t))), (x - .45 * (1 - t), G + 1.45, 514.4), .43, 52)
    figure(s, "a", (x, G, 514.4), lerp(-90, -180, q), legs=l, arms=(a[0] * (1 - q) + 150 * up, a[1] * (1 - q)), out_=(6 + 12 * up, 6), head=(0, -6 * up), hold=(lambda m: axe(s, "x", m @ R("x", 80 + 85 * up))) if f >= 976 else None)

SIX = [(4964.9 - 1.03 * (k % 3), G + k // 3, 514.0) for k in range(6)]
STONE = [(4968.6, G, 515.2), (4969.65, G, 515.2), (4969.1, G + 1, 515.2)]
PEG = [((4967.3, G + 1.7, 516.2), -45 + 8), ((4961.0, G + 1.7, 515.4), -45 - 9)]
FSIX = (1000, 1004, 1008, 1012, 1016, 1020)
def heap(s, six=0, ingot=0, stone=0, sticks=0, lift=None):
    """The raw stuff that has already landed; lift(k, middle) -> matrix instead, when it flies."""
    n = 0
    def put(kind, name, what, mid, size, rot):
        nonlocal n; m = lift(n, mid) if lift else T(*mid); n += 1
        if kind == "b": s.block(name, what, m @ rot @ S(size) @ T(-.5, -.5, -.5))
        else: s.item(name, what, m @ rot @ S(size))
    for k in range(six): x, y, z = SIX[k]; put("b", f"w{k}", "oak_planks", (x, y + .5, z), 1, R("y", (3, -2, 4, -5, 2, -3)[k]))
    for k in range(ingot): put("i", "ing", "iron_ingot", (4963.85, G + 2.08, 514.0), INGOT, R("x", 90))
    for k in range(stone): x, y, z = STONE[k]; put("b", f"t{k}", "cobblestone", (x, y + .5, z), 1, R("y", (4, -3, 7)[k]))
    for k in range(sticks): put("i", f"k{k}", "stick", PEG[k][0], STICK, R("y", (12, -10)[k]) @ R("z", PEG[k][1]))
@shot(991, 1036, SM, time=SUN)
def six(s, i, t):
    f = fr(s); s.cam(lerp((4966.9, G + .9, 508.3), (4966.4, G + 1.3, 508.7), ease(t)), lerp((4965.0, G + 1.1, 514), (4965.0, G + 1.3, 514), ease(t)), .42, 60, .055 * hit(f, *FSIX))
    for k, q in enumerate(FSIX): x, y, z = SIX[k]; dropblock(s, f"w{k}", "oak_planks", x, y, z, q, spin=(3, -2, 4, -5, 2, -3)[k])
    e = hit(f, *FSIX); figure(s, "a", (4966.45 + .15 * ease(ramp(f, 1000, 1020)), G, 513.7), -130, head=(-15, -12 * ramp(f, 1000, 1016)), arms=(10 + 35 * e, 10 + 35 * e), out_=(6 + 20 * e, 6 + 20 * e), lean=-6 * e)
@shot(1037, 1059, SM, time=SUN)
def ingot(s, i, t):
    f = fr(s); heap(s, 6); k = f - 1044; s.cam(lerp((4965.6, G + 2.6, 509.6), (4965.2, G + 2.8, 510.1), ease(t)), (4964.4, G + 2.75, 514), .42, 60, .05 * hit(f, 1044))
    if k >= -6: s.item("ing", "iron_ingot", T(4963.85, G + 2.08 + (land(f, 1044, 6) if k < 0 else .2 * abs(math.sin(k * .5)) * math.exp(-k / 4)), 514.0) @ R("y", -60 * (1 - out(ramp(f, 1038, 1050)))) @ R("x", 90) @ S(INGOT))
    if k == 0: s.cmd(f"particle electric_spark 4963.85 {G + 2.2} 514 0.6 0.1 0.5 0.3 26 force")
    figure(s, "a", (4965.15, G + 2 + (.5 * max(0, math.sin(k * .35)) if 0 <= k < 9 else 0), 514.1), -125, head=(-10, 22), arms=(12 + 60 * hit(f, 1044), 12 + 60 * hit(f, 1044)), out_=(8 + 30 * hit(f, 1044), 8 + 30 * hit(f, 1044)), shadow=False)
@shot(1060, 1084, SM, time=SUN)
def shieldgame(s, i, t):
    f = fr(s); u = pop(ramp(f, 1066, 1073)) if f >= 1066 else 0; heap(s, 6, 1)
    s.cam(lerp((4967.6, G + 1.6, 509.4), (4967.3, G + 1.55, 510.0), ease(t)), (4966.55, G + 1.3, 513.5), .42, 56)
    figure(s, "a", (4966.8, G, 513.4), 168, head=(10, 0), arms=(12, 20 + 38 * u), out_=(5, 6 - 22 * u), lean=-3 * u, off=lambda m: shield(s, "sh", m @ R("x", 20 + 38 * u) @ T(0, .15, .2)))
@shot(1085, 1126, SM, time=SUN)
def three(s, i, t):
    f = fr(s); lands = (1100, 1105, 1110); heap(s, 6, 1)
    s.cam(lerp((4968.6, G + .9, 509.4), (4968.9, G + 1.25, 509.7), ease(t)), lerp((4968.3, G + 1.1, 515), (4968.2, G + 1.2, 515), ease(t)), .42, 56, .07 * hit(f, *lands))
    for k, q in enumerate(lands): dropblock(s, f"t{k}", "cobblestone", *STONE[k], q, spin=(4, -3, 7)[k])
    e = hit(f, *lands); figure(s, "a", (4967.1, G, 514.2), 118, head=(0, -8), arms=(12 + 45 * e, 12 + 45 * e), out_=(6 + 20 * e, 6 + 20 * e), lean=-7 * e)
@shot(1127, 1150, SM, time=SUN)
def sticks(s, i, t):
    f = fr(s); lands = (1133, 1139); heap(s, 6, 1, 3)
    s.cam(lerp((4966.5, G + .8, 507.6), (4966.3, G + 1.0, 507.2), ease(t)), (4965.4, G + 1.75, 514.5), .42, 62, .10 * hit(f, *lands))
    for k, q in enumerate(lands):
        (x, y, z), a = PEG[k]
        if f >= q - 6: w = 7 * math.exp(-(f - q) / 4) * math.sin((f - q) * 1.4) if f >= q else 0; s.item(f"k{k}", "stick", T(x, y + land(f, q, 11), z) @ T(0, -1.9, 0) @ R("z", w) @ T(0, 1.9, 0) @ R("y", (12, -10)[k]) @ R("z", a) @ S(STICK))
        if f == q: s.cmd(f'particle block{{block_state:"minecraft:gravel"}} {x} {G + .1} {z} 0.4 0.1 0.4 0.2 50 force')
    e = hit(f, *lands); figure(s, "a", (4966.0, G + .25 * e, 513.2), 180, head=(35 * (hit(f, 1133) - hit(f, 1139)), -10), arms=(20 + 70 * e, 20 + 70 * e), out_=(8 + 40 * e, 8 + 40 * e), lean=-5 * e)
@shot(1151, 1178, SM, time=SUN)
def axegame(s, i, t):
    f = fr(s); heap(s, 6, 1, 3, 2); w = ease(ramp(f, 1155, 1161)) * 165 - 125 * inn(ramp(f, 1161, 1166)) - 12 * ease(ramp(f, 1168, 1176))
    s.cam(lerp((4964.6, G + 1.6, 509.9), (4965.0, G + 1.55, 510.4), ease(t)), (4965.9, G + 1.4, 513.2), .42, 58, .05 * hit(f, 1166))
    figure(s, "a", (4966.0, G, 513.2), 200, arms=(20 + w, 8), out_=(4, 8), head=(0, 4), lean=-4 + 14 * inn(ramp(f, 1161, 1166)) - 6 * ramp(f, 1168, 1176), hold=lambda m: axe(s, "x", m @ R("x", 80)))
@shot(1179, 1210, SM, time=SUN)
def see(s, i, t):
    f = fr(s); heap(s, 6, 1, 3, 2); q = ease(ramp(f, 1196, 1202))
    s.cam(lerp((4966.6, G + 2.0, 508.2), (4966.2, G + 1.7, 510.6), ease(t)), lerp((4965.6, G + 1.5, 514), (4966.0, G + 1.6, 513.2), ease(t)), .42, 56)
    figure(s, "a", (4966.0, G, 513.0), lerp(20, 180, q), head=(lerp(-35, 0, q) * math.cos(f * .15), -8 * (1 - q)), arms=(6, 6))
def flying(f, f0, f1, spin=8.0):
    """The heap rises, turns, and closes in on one point."""
    C = np.array((4966.0, G + 6.3, 514.0))
    def lift(k, mid):
        u = ease((f - f0 - .7 * k) / 26); c = inn((f - f1) / 26); a = k * .524 + (f - f0) * .06 + max(0, f - f1) ** 2 * .009; r = (3.4 - .35 * (k % 3)) * (1 - c)
        p = lerp(tuple(mid), (C[0] + r * math.cos(a), C[1] + (.9 * math.sin(k * 2.1 + f * .07)) * (1 - c), C[2] + r * math.sin(a)), u); return T(*p) @ R("y", spin * (f - f0) * u) @ R("x", spin * .6 * (f - f0) * u) @ S(1 - .8 * c)
    return lift
@shot(1211, 1250, SM, time=SUN)
def going(s, i, t):
    f = fr(s); heap(s, 6, 1, 3, 2, flying(f, 1214, 9999)); s.cam(lerp((4967.6, G + .7, 508.8), (4967.9, G + .55, 508.3), ease(t)), lerp((4965.9, G + 1.6, 513.6), (4965.9, G + 3.6, 513.8), ease(t)), .44, 76, .012)
    figure(s, "a", (4966.0, G, 513.0), 180, head=(0, -52 * ease(ramp(f, 1218, 1232))), arms=(10, 10), lean=-9 * ease(ramp(f, 1220, 1236))); s.shadow("big", (4966.0, G + .02, 513.6), 3.2 * ease(ramp(f, 1218, 1240)))
@shot(1251, 1284, SM, time=SUN)
def combine(s, i, t):
    f = fr(s); heap(s, 6, 1, 3, 2, flying(f, 1214, 1254)); a = math.radians(-70 - 50 * ease(t)); s.cam((4966 + 6.6 * math.cos(a), G + 1.1, 513.8 + 6.6 * math.sin(a)), (4966, G + 4.3, 513.9), .42, 78, .05 * inn(t))
    g = inn(ramp(f, 1262, 1282)); s.cube("ball", "sea_lantern", (4966, G + 6.3, 514), .05 + 1.5 * g, R("y", f * 11) @ R("x", f * 7), 15)
    if f % 2 == 0: s.cmd(f"particle end_rod 4966 {G + 6.3} 514 {1.4 - g} {1 - .6 * g} {1.4 - g} 0.05 8 force")
    if f == 1283: s.cmd(f"particle flash{{color:[1.0,1.0,0.95,1.0]}} 4966 {G + 6.3} 514 0 0 0 0 1 force", f"particle flash{{color:[1.0,1.0,0.95,1.0]}} 4966 {G + 5} 511.5 0 0 0 0 1 force")
    figure(s, "a", (4966.0, G, 513.0), 180, head=(0, -52), arms=(10 + 120 * g, 10 + 120 * g), out_=(-8, -8), lean=-9)
SHX, AXX = 4968.1, 4963.9
@shot(1285, 1323, SM, time=SUN)
def largest(s, i, t):
    f = fr(s); q1, q2 = 1293, 1305; e = hit(f, q1, q2)
    s.cam(lerp((4966.4, G + .75, 505.6), (4966.3, G + .8, 504.4), out(t)), lerp((4966.1, G + 2.9, 513.4), (4966.15, G + 3.45, 513.4), out(t)), .37, 68, .17 * e)
    H = 1.375 * BIG_SHIELD
    if f >= q1 - 6: shield(s, "sh", T(SHX, G + H / 2 - .12 + land(f, q1, 14), 514.3) @ R("y", 180 + 8) @ R("x", -4) , BIG_SHIELD)
    if f >= q2 - 6: axe(s, "x", T(AXX, G + .95 + land(f, q2, 14), 514.2) @ R("y", 90) @ R("x", 4), AXE)
    for q, x in ((q1, SHX), (q2, AXX)):
        if f == q: s.cmd(f'particle block{{block_state:"minecraft:gravel"}} {x} {G + .1} 514 1.4 0.1 0.5 0.3 140 force', f"particle poof {x} {G + .2} 513.6 1.6 0.1 0.5 0.1 9 force")
        debris(s, f"d{q}", "coarse_dirt", (x, G + .2, 513.6), q, 12, .3, .2, q)
    figure(s, "a", (4966.05, G + .35 * e, 512.6), 180, head=(32 * hit(f, q1) - 32 * hit(f, q2) + 38 * math.sin((f - 1310) * .2) * ramp(f, 1310, 1316), -14), arms=(12 + 80 * e, 12 + 80 * e), out_=(8 + 40 * e, 8 + 40 * e), lean=-6 * e)
    if f >= 1309: s.measure("m", (4969.95, G, 513.4), (4969.95, G + 5.79, 513.4), "5.8 m", off=(-1.4, 3.35, 0), side=(1, 0, 0), show=pop(ramp(f, 1309, 1315)), size=1.15)
    if f >= 1312: s.measure("n", (4962.35, G, 513.4), (4962.35, G + 7.48, 513.4), "7.5 m", off=(1.1, 4.15, 0), side=(1, 0, 0), show=pop(ramp(f, 1312, 1318)), size=1.15)
from world import ready_house
@shot(1324, 1353, (4970, G + 3, 514), time=SUN, pre=ready_house("small_house_4", 4978, 520, "west"))
def ever(s, i, t):
    f = fr(s); q = 1340; u = clamp((f - 1326) / (q - 1326)); an = 84 * u ** 2.6 + (3.0 * math.exp(-(f - q) / 3) * math.cos((f - q)) if f > q else 0); H = 1.375 * BIG_SHIELD
    s.cam(lerp((4975.2, G + 3.0, 503.2), (4975.9, G + 3.8, 501.8), out(t)), (4976.6, G + 2.4, 517.5), .45, 58, .2 * hit(f, q, q + 2))
    shield(s, "sh", T(4969.4, G + H / 2 - .12, 515.0) @ R("y", 172) @ R("x", -5), BIG_SHIELD)
    axe(s, "x", T(4973.2, G + .5, 518.6) @ R("z", -an) @ R("y", 90), AXE)
    if f == q:
        s.cmd(f"fill 4977 {G + 2} 515 4986 {G + 8} 523 air", f"particle explosion 4980.4 {G + 1.8} 518 1.6 0.9 1.4 0 4 force", f"particle poof 4980.4 {G + 1.5} 517 2 0.8 2 0.15 26 force", f'particle block{{block_state:"minecraft:oak_planks"}} 4980.4 {G + 2} 517.5 2 1 2 0.4 250 force')
    debris(s, "d", "oak_planks", (4980.4, G + 2.4, 516.6), q, 26, .5, .3, 8); debris(s, "e", "cobblestone", (4980.4, G + 1.6, 516.4), q, 16, .45, .24, 9)
    e = hit(f, q); figure(s, "a", (4972.6, G + .5 * e, 516.4), lerp(180, 60, ease(ramp(f, 1330, 1337))), arms=(150 - 100 * u, 150 - 100 * u) if f < q else (30 + 60 * e, 30 + 60 * e), out_=(8 + 30 * e, 8 + 30 * e), head=(0, -30 + 30 * u), lean=-6 * e)

def pick(a, b): return [s for s in sorted(Shot.all, key=lambda s: s.a) if a <= s.a <= b]
if __name__ == "__main__":
    fs = sorted(Shot.all, key=lambda s: s.a); assert fs[0].a == 1 and fs[-1].b == 1353 and all(p.b + 1 == q.a for p, q in zip(fs, fs[1:])), "a hole in the frames"
    w = sys.argv[1] if len(sys.argv) > 1 else "check"
    if w == "check": print(len(fs), "shots", sum(len(json.dumps(s.compile())) for s in fs) // 1000, "KB")
    if w == "trial": a, b = (int(q) for q in (sys.argv[2:4] or (1, 1353))); trial(pick(a, b), OUT + f" trial\\t{a}.png")
    if w == "film": film([s for s in fs if len(sys.argv) < 3 or str(s.a) in sys.argv[2:]])
