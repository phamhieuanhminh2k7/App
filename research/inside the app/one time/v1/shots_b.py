"""Shots 10 to 16 of video 1.  python shots_b.py 10 11 [full]"""
import sys, math
from props import *
SHOTS = {}
def shot(name, a, b, origin, light=(15, 0), tod=6000):
    def deco(fn): fn.scene = lambda: Scene(origin, light); SHOTS[name] = (a, b, fn, tod); return fn
    return deco
YARD, FIELD = X, X + 160
UP = np.array([0, 1.0, 0])

def inv(sc, name, mid, k, full=1.0, count="", spin=0):
    """A slot with its count at the lower right (as the inventory writes it)."""
    slot(sc, name, mid, k, full=full, spin=spin)
    mid = np.array(mid, float)
    sc.label(f"{name}_c", str(count) or "64", mid + np.array([-.27, -.46, -.8]) * k, k * .9, 1 if count != "" else 0)

@shot("10", 434, 488, (YARD, G + 2, Z))
def s10(f, sc):
    S = np.array([YARD, G + 1.3, Z - 5.0]); t = ss(f, 434, 452)
    c0 = np.array([YARD + .2, G + 2.0, Z - .5]); c = c0 + (S + [0, 0, -.1] - c0) * t + UP * 1.2 * math.sin(math.pi * t)
    size = 4 + (.7 - 4) * t; R = ry(30 * (1 - t) + 360 * t * t)
    u = size / 4
    for i in range(64):
        a, b, d = i % 4, i // 16, (i // 4) % 4
        q = c + R @ (np.array([a - 1.5, b - 1.5, d - 1.5]) * u)
        on = f < 452
        sc.box(f"c{i}", "gold_block", q, (u * .95,) * 3 if on else (0, 0, 0), R)
    bump = 1 + .18 * math.sin(math.pi * lin(f, 451, 459))
    inv(sc, "sl", S, 1.75 * pop(f, 434, 443) * bump if f < 459 else 1.75 * bump, full=pop(f, 451, 458, 2.4) if f >= 452 else 0,
        count="64" if f >= 459 else "", spin=(f - 452) * 1.5 if f > 452 else 0)
    p = out3(f, 463, 473)
    face = "wide" if 466 <= f < 479 else "blink" if 479 <= f < 482 else "normal"
    sc.man("m", (YARD - .3 - .82 * p, G, Z - 4.6), 180, side=0, hy=-6 * p, hp=4, la=20 + 40 * p, ra=8, face=face, shadow=f >= 463)
    e = glide((YARD - .35, G + .8, Z - 10.9), (YARD - .25, G + .85, Z - 10.4), lin(f, 434, 488))
    return cam(e, (YARD - .15, G + 1.3, Z - 5.0), 650, 45), 45

@shot("11", 489, 528, (YARD, G + 2, Z))
def s11(f, sc):
    d = keys(f, (489, 0), (494, .12), (497, .1), (506, 1))
    sink = .46 * d; st = ss(f, 490, 500)
    k = shake(f, 505, .07, 10)
    j = .012 * math.sin(f * 2.4) * (f > 506)
    x, z = YARD, Z - 4.0
    hy = G + 1.05 - .6 * d + j                                   # middle of the slot
    arm = 78 - 40 * d
    sc.man("m", (x, G, z), 180, ll=-68 * d, rl=-68 * d, la=arm, ra=arm, lo=4, ro=4, lean=4 + 12 * d, hp=-4 + 14 * d, sink=sink,
           face="wide" if f < 501 else "angry")
    inv(sc, "sl", (x + j, hy, z - .66), .9, count="64")
    ring(sc, "r", f, 505, (x, G, z - .2), n=14, r1=1.6, size=.16)
    crack(sc, "k", f, 505, (x, G, z - .2), r=1.2, n=9)
    sc.label("l", "1,235 t", (x, G + 2.08 - .5 * d, z - .3), 1.35, pop(f, 489, 495), "#ffe14d")
    e = glide((x - .45, G + .75, z - 4.3), (x - .2, G + .6, z - 3.8), lin(f, 489, 528))
    return cam(e, (x, G + 1.2 - .2 * d, z), 630, 45, k), 45

@shot("12", 529, 574, (FIELD, G + 2, Z))
def s12(f, sc):
    hits = (536, 547, 558); k = (0, 0)
    for h in hits:
        q = shake(f, h, .16, 9); k = (k[0] + q[0], k[1] + q[1])
    for i, (h, yaw, dx) in enumerate(zip(hits, (163, 197, 170), (0, .5, -.4))):
        y = G + 2.75 * i + fall(f, h, 11, 9)
        squash = .22 * sum(math.sin(math.pi * lin(f, n, n + 8)) for n in hits[i + 1:])
        jet(sc, f"j{i}", (FIELD + dx, y - squash, Z + 9), yaw, 1.0 if f >= h - 8 else 0)
        ring(sc, f"r{i}", f, h, (FIELD + dx, G + 2.75 * i, Z + 5), n=16, r1=5 - i, size=.6 - .1 * i)
    j = .1 * math.sin(math.pi * lin(f, 536, 543)) + .12 * math.sin(math.pi * lin(f, 547, 554)) + .15 * math.sin(math.pi * lin(f, 558, 566))
    x, z = FIELD + .62, Z - 7.4
    if f in (529, 530): sc.cmds.append(f"fill {FIELD-8} {G} {Z-13} {FIELD+8} {G} {Z+4} air replace short_grass")
    face = "wide" if 536 <= f < 562 else "happy" if f >= 562 else "normal"
    sc.man("m", (x, G + j, z), 180, la=76, ra=76, lo=2, ro=2, hp=-6, hy=10 * ss(f, 562, 569), face=face, shadow=True)
    inv(sc, "sl", (x, G + .95 + j, z - .68), .74, count="64")
    e = glide((FIELD + .1, G + .7, Z - 11.4), (FIELD - .2, G + .7, Z - 10.8), lin(f, 529, 574))
    return cam(e, (FIELD - .3, G + 4.3, Z + 3), 520, 56, k), 56

@shot("13", 575, 630, (YARD, G + 2, Z))
def s13(f, sc):
    x, z = YARD, Z - 2.0
    cr = keys(f, (583, 0), (595, 1), (603, 1.1), (606, 0))
    t = lin(f, 606, 620); air = 4 * t * (1 - t) if 606 <= f <= 620 else 0
    land = keys(f, (619, 0), (621, 1), (630, .25)) if f >= 620 else 0
    bend = max(cr, land)
    y = G + 1.25 * air
    k = shake(f, 620, .2, 10)
    legs = 46 * bend
    face = "angry" if 590 <= f < 608 else "happy" if f >= 608 else "normal"
    arm = 80 - 25 * bend + 75 * air
    sc.man("m", (x, y, z), 180, ll=legs + 25 * air, rl=-legs + 18 * air, la=arm, ra=arm, lo=4, ro=4, lean=14 * bend, hp=10 * bend - 8 * air, sink=.23 * bend, face=face)
    hold_y = .98 - .28 * bend + .85 * air
    inv(sc, "sl", (x, y + hold_y, z - .68 + .05 * air), .56, count="64")
    ring(sc, "r", f, 620, (x, G, z), n=22, r1=2.8, size=.3)
    ring(sc, "r2", f, 621, (x, G, z), "cobblestone", n=13, r1=1.8, size=.18)
    crack(sc, "k", f, 620, (x, G, z), r=2.1, n=11)
    ring(sc, "r0", f, 606, (x, G, z), n=10, r1=1.0, size=.14, life=10)
    e = glide((x - .6, G + .3, z - 4.2), (x - .4, G + .3, z - 3.85), lin(f, 575, 630))
    return cam(e, (x, G + 1.45, z), 720, 48, k), 48

WK = .62
def wall_at(i, base):
    """Slot i of the wall (0 = top left as seen): its middle."""
    col, row = i % 9, i // 9
    return np.array([base[0] + (4 - col) * WK, base[1] + (3 - row) * WK + WK / 2, base[2]])
WALLB = (YARD, G + .95, Z + .5)

@shot("14", 631, 693, (YARD, G + 2, Z))
def s14(f, sc):
    for i in range(36):
        col, row = i % 9, i // 9
        t0 = 633 + (3 - row) * 3.5 + abs(col - 4) * 2
        q = wall_at(i, WALLB) - UP * 4.4 * (1 - out3(f, t0, t0 + 12))
        slot(sc, f"s{i}", q, WK, full=1 if i == 0 else 0, spin=0)
    for i in range(7):
        ring(sc, f"r{i}", f, 635 + 2 * i, (YARD - 2.4 + .8 * i, G, WALLB[2] - .3), n=7, r1=.9, size=.2, life=18)
    sc.label("l", "36 SLOTS", (YARD, G + 3.75, WALLB[2] - .2), 2.5, pop(f, 648, 655), "#ffe14d")
    look_up = ss(f, 640, 652) * (1 - ss(f, 668, 677))
    face = "wide" if 645 <= f < 672 else "blink" if 680 <= f < 683 else "normal"
    sc.man("m", (YARD - 1.0, G, Z - 4.3), 180 - 25 * look_up, hy=28 * look_up, hp=-18 * look_up, la=8 + 40 * ss(f, 663, 672), ra=8, face=face)
    k = shake(f, 645, .05, 16)
    e = glide((YARD - .5, G + .9, Z - 11.6), (YARD - .25, G + 1.0, Z - 10.8), lin(f, 631, 693))
    return cam(e, (YARD, G + 2.2, WALLB[2]), 620, 46, k), 46

@shot("15", 694, 749, (YARD, G + 2, Z))
def s15(f, sc):
    for i in range(36):
        col, row = i % 9, i // 9
        t0 = 694 + (i - 1) * 29 / 35 if i else 600
        q = wall_at(i, WALLB)
        full = pop(f, t0, t0 + 6, 2.6) if f >= t0 else 0
        slot(sc, f"s{i}", q, WK, full=full * 1.25, spin=0)
        b = WK * .86 * min(1, full)
        sc.box(f"y{i}", "yellow_concrete", q + np.array([0, 0, -.045 * WK]), (b, b, .03) if full > 0 else (0, 0, 0))
    sc.label("l", "44,467 t", (YARD + keys(f, (694, .5), (728, -.1), (749, -.35)), G + 3.75, WALLB[2] - .3), 2.6, pop(f, 728, 735), "#ffe14d")
    face = "wide" if f < 724 else "happy"
    sc.man("m", (YARD + .45 - 1.2 * ss(f, 694, 744), G, Z - 2.6), 165, hp=-12 + 14 * ss(f, 726, 734), hy=12 - 12 * ss(f, 726, 734), la=10 + 120 * ss(f, 730, 740), ra=10 + 120 * ss(f, 730, 740), lo=10, ro=10, face=face)
    t = ss(f, 694, 744)
    e = glide((YARD + 1.1, G + 1.3, Z - 7.6), (YARD - .7, G + 1.3, Z - 7.4), t)
    k = shake(f, 728, .06, 9)
    return cam(e, (YARD + .9 - 1.5 * t, G + 2.25, WALLB[2]), 620, 46, k), 46

@shot("16", 750, 787, (YARD, G + 2, Z))
def s16(f, sc):
    steps = (752, 763, 774, 785)
    x = YARD; z = Z - .6 - 2.2 * lin(f, 747, 788)
    a = 34 * math.cos(math.pi * (f - 752) / 11)
    bob = .07 * abs(math.sin(math.pi * (f - 752) / 11))
    k = (0, 0)
    for i, s in enumerate(steps):
        q = shake(f, s, .075 + .012 * i, 8); k = (k[0] + q[0], k[1] + q[1])
        zs = Z - .6 - 2.2 * lin(s, 747, 788) - .25
        xs = x + (.2 if i % 2 else -.2)
        crack(sc, f"k{i}", f, s, (xs, G, zs), r=1.15, n=9, seed=3 + i)
        ring(sc, f"r{i}", f, s, (xs, G, zs), n=14, r1=1.5, size=.2, life=13)
    face = "blink" if 768 <= f < 772 else "normal"
    sc.man("m", (x, G + bob, z), 180, ll=a, rl=-a, la=-a * .7, ra=a * .7, hp=4, face=face)
    e = glide((x - .35, G + .4, Z - 6.0), (x - .2, G + .4, Z - 6.3), lin(f, 750, 787))
    return cam(e, (x, G + 1.25, z), 570, 48, k), 48

if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q != "full"]
    for n in a or SHOTS:
        p, q, fn, tod = SHOTS[n]
        if "full" in sys.argv: film("ot1 " + n, p, q, fn, tod)
        else:
            k = [int(v) for v in np.linspace(p, q, 6)]; film("ot1 " + n, p, q, fn, tod, only=k); sheet(OUT + " try", k, OUT + f" sheet {n}.png")
