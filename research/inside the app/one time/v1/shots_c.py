"""Shots 17 to 21 (helper C)."""
from props import *
SHOTS = {}
def shot(name, a, b, origin, light=(15, 0), tod=6000):
    def deco(fn): fn.scene = lambda: Scene(origin, light); SHOTS[name] = (a, b, fn, tod); return fn
    return deco
FIELD, POND = X + 160, X + 320
WY = G - .11                                                   # the water

# ------------------------------------------------------------- 17: all the gold, a fifth of it
CW, LH, GAP = 22.4, 4.48, .22
CX, CZ = FIELD + .5, Z + 14
def layer(sc, i, lift, turn):
    y = G + i * (LH + GAP) + lift; c = np.array([CX, y + LH / 2, CZ]); R = ry(turn)
    sc.box(f"c{i}", "gold_block", c, (CW - .3, LH - .06, CW - .3), R)
    n, t = 8, CW / 8
    for r in range(2):
        for k in range(n):
            u = -CW / 2 + t * (k + .5); v = -LH / 2 + LH / 2 * (r + .5)
            for s, m, sz in (("f", (u, v, -CW / 2 + .2), (t - .04, LH / 2 - .04, .4)),
                             ("w", (-CW / 2 + .2, v, u), (.4, LH / 2 - .04, t - .04)),
                             ("e", (CW / 2 - .2, v, u), (.4, LH / 2 - .04, t - .04))):
                sc.box(f"c{i}{s}{r}{k}", "gold_block", c + R @ np.array(m), sz, R)

@shot("17", 788, 864, (FIELD + .5, G + 2, Z))
def s17(f, sc):
    up = keys(f, (795, 0), (812, 3.4)); turn = keys(f, (796, 0), (818, 11), (864, 16))
    if f == 788: sc.cmds.append(f"fill {FIELD-8} {G} {Z-30} {FIELD+8} {G} {Z-12} air replace short_grass")
    for i in range(5): layer(sc, i, up if i == 4 else 0, turn if i == 4 else 0)
    ty = G + 4 * (LH + GAP) + up + LH / 2
    lab = pop(f, 800, 808) if f >= 800 else 0
    sc.label("l", "1/5", (CX, ty - 1.2, CZ - CW / 2 - 3.2), 8.5, lab)
    for i, (dx, dy) in enumerate(((-9.5, 1.6), (7.8, 2.2), (-4, -1.4), (10, -1.0), (2.5, 2.4), (-8, -.6))):
        s = max(0, math.sin((f - 806) * .28 + i * 1.9)) ** 3 * 1.5 if f >= 808 else 0
        p = (CX + dx, ty + dy, CZ - CW / 2 - 2.2)
        sc.box(f"sa{i}", "sea_lantern", p, (s, s * .14, .05)); sc.box(f"sb{i}", "sea_lantern", p, (s * .14, s, .05))
    mz = Z - 17; d = ss(f, 834, 858)
    turnm = 180 * ss(f, 845, 853)
    face = "blink" if 857 <= f <= 859 else "wide" if f < 850 else "normal"
    sc.man("m", (FIELD + .5, G, mz), turnm, hp=keys(f, (834, -20), (840, -38), (845, -38), (853, -4)), la=6, ra=6, face=face)
    drift = lin(f, 788, 834)
    e = glide((FIELD + .1, G + 3.0, Z - 34 + 1.2 * drift), (FIELD + .9, G + 1.1, mz - 5.2), d)
    at = glide((CX, G + 13.2, CZ - CW / 2), (FIELD + .5, G + 1.6, mz), d)
    fov = 55 - 7 * d
    return cam(e, at, 500 + 140 * d, fov), fov

# ------------------------------------------------------------- 18, 19: the pig
BACK = .88
def pig(sc, x, z):
    sc.mob("pig", "pig", ",Rotation:[-90f,0f]") if "pig" not in sc.made else None
    sc.at("pig", (x, G, z), -90)
def mow(sc, f, first):
    if f == first: sc.cmds.append(f"fill {POND-24} {G} {Z-9} {POND-3} {G} {Z-2} air replace short_grass")
def rider(sc, x, y, yaw, face, f, arms=(20, 20), out=(30, 30), hp=0, hy=0):
    sc.man("m", (x, y, Z - .2), yaw, ll=82, rl=76, la=arms[0], ra=arms[1], lo=out[0], ro=out[1], hp=hp, hy=hy, face=face, shadow=False)
SIT = G + BACK - .62

@shot("18", 865, 893, (POND - 13.5, G + 2, Z))
def s18(f, sc):
    px_ = POND - 14; pig(sc, px_, Z); mow(sc, f, 865)
    h = keys(f, (865, 1.55), (871, 1.3)) if f <= 871 else 1.3 * (1 - in2(f, 871, 876))
    sq = -.12 * math.sin(math.pi * lin(f, 876, 882))
    air = f < 876
    rider(sc, px_ - .05, SIT + h + sq, 180, "wide", f, arms=(30, 30) if air else (25, 25), out=(110, 110) if air else (keys(f, (876, 100), (886, 35)),) * 2)
    ring(sc, "r", f, 876, (px_, G, Z - .2), n=16, r1=1.7, size=.24)
    e = glide((px_ - .5, G + 1.25, Z - 5.9), (px_ - .3, G + 1.25, Z - 5.2), lin(f, 865, 893))
    return cam(e, (px_, G + 1.35, Z), 590, 45, shake(f, 876, .08, 10)), 45

@shot("19", 894, 948, (POND - 10.5, G + 2, Z))
def s19(f, sc):
    t = lin(f, 894, 948); x = POND - 14 + 7.5 * t; pig(sc, x, Z); mow(sc, f, 894)
    bob = .07 * abs(math.sin((f - 894) * .42))
    rider(sc, x - .05, SIT + bob, 205, "blink" if 930 <= f <= 932 else "happy", f, arms=(40 + 10 * math.sin(f * .42), 25), out=(30, 55 + 12 * math.sin(f * .42)), hp=4 * math.sin(f * .84))
    for i in range(16):
        cx = POND - 14.6 + .55 * i; on = 1 if x - .7 > cx else 0
        for j, (dx, dz, a, l) in enumerate(((0, 0, 25, .6), (.16, .24, -50, .42), (-.1, -.25, 65, .4))):
            sc.box(f"k{i}_{j}", "black_concrete", (cx + dx, G + .006, Z + dz + .12 * (i % 3 - 1)), (l * on, .012 * on, .07 * on), ry(a + 37 * (i % 4)))
    e = (x + 2.3 - .5 * t, G + 1.55, Z - 5.0)
    return cam(e, (x - .25, G + 1.15, Z), 570, 45), 45

# ------------------------------------------------------------- 20, 21: the lily pad
PX = POND + .6
def pad(sc, x, y, z, k=1.25, yaw=0, tip=0):
    W = ry(yaw) @ rz(tip); o = np.array([x, y, z], float)
    for i, (b, m, s) in enumerate((("green_concrete", (0, 0, .22), (.96, .05, .5)), ("green_concrete", (-.23, 0, -.22), (.5, .05, .4)),
                                   ("green_concrete", (.33, 0, -.17), (.3, .048, .3)), ("green_concrete", (0, -.002, .02), (1.14, .046, .6)),
                                   ("lime_concrete", (-.12, .028, .16), (.5, .012, .05)), ("lime_concrete", (.12, .029, .28), (.05, .012, .34)))):
        if i == 3: s = (.0, .0, .0); sc.box(f"pad{i}", b, o, s); sc.box("padl", b, o + W @ (np.array((-.53, 0, .1)) * k), np.array((.14, .046, .5)) * k, W); sc.box("padr", b, o + W @ (np.array((.53, 0, .15)) * k), np.array((.14, .046, .42)) * k, W); continue
        sc.box(f"pad{i}", b, o + W @ (np.array(m) * k), np.array(s) * k, W)
def ripple(sc, name, f, at, pos, r1=1.8, life=18):
    t = (f - at) / life
    for i in range(20):
        a = i * math.pi / 10; on = 0 <= t <= 1; d = .65 + r1 * clamp(t); k = (1 - clamp(t)) if on else 0
        sc.box(f"{name}{i}", "white_concrete", (pos[0] + math.cos(a) * d, pos[1], pos[2] + math.sin(a) * d), (.07 * k, .02 * k, .24 * k), ry(-math.degrees(a)))

@shot("20", 949, 986, (POND + .5, G + 2, Z))
def s20(f, sc):
    dip = -.16 * math.sin(math.pi * lin(f, 976, 983)) + .04 * math.sin(math.pi * lin(f, 983, 986))
    py = WY + .035 + dip
    pad(sc, PX, py, Z, tip=7 * math.sin(math.pi * lin(f, 976, 986)))
    sx = POND - 2.9; bank = POND - 1.55
    if f <= 962: x = sx + (bank - sx) * lin(f, 949, 962); y = G; w = walk(f, .75, 30)
    elif f < 968: x = bank; y = G; w = {}
    else:
        t = lin(f, 968, 976); x = bank + (PX - bank) * t; y = G + (py + .03 - G) * t + 1.0 * math.sin(math.pi * t) if f <= 976 else py + .03; w = {}
    cr = math.sin(math.pi * lin(f, 962, 969)); fly = math.sin(math.pi * lin(f, 968, 976)); land = lin(f, 976, 978)
    arms = keys(f, (962, 0), (966, -35), (971, 120), (976, 30), (986, 20))
    if f > 962: w = dict(ll=45 * fly, rl=-20 * fly, la=arms, ra=arms)
    sc.man("m", (x, y, Z), -90 - 55 * ss(f, 976, 985), lean=22 * cr + 14 * math.sin(math.pi * lin(f, 976, 984)), sink=.1 * cr, lo=6 + 65 * land, ro=6 + 65 * land,
           hp=keys(f, (949, 4), (965, 24), (976, 20), (984, 0)), face="wide" if f >= 969 else "normal", shadow=False, **w)
    ripple(sc, "rp", f, 976, (PX, WY + .02, Z))
    e = glide((POND - 1.3, G + 1.15, Z - 7.2), (POND + .1, G + 1.0, Z - 5.6), ss(f, 955, 986))
    return cam(e, glide((POND - 1.55, G + .95, Z), (POND + .1, G + .8, Z), ss(f, 955, 978)), 600, 45), 45

@shot("21", 987, 1035, (POND + 2.5, G + 2, Z))
def s21(f, sc):
    t = lin(f, 987, 1035); x = PX + 1.5 * t; bob = .02 * math.sin((f - 987) * .25); py = WY + .035 + bob
    pad(sc, x, py, Z, yaw=14 * t)
    wob = 4.5 * math.sin((f - 987) * .33) * (1 - .6 * ss(f, 1012, 1020))
    face = "blink" if 1020 <= f <= 1023 else "happy" if f >= 1016 else "wide" if f < 1000 else "normal"
    sc.man("m", (x, py + .03, Z), 180, lo=84 + wob * 2, ro=84 - wob * 2, rl=keys(f, (987, -30), (995, -62)), side=wob * .6, hp=keys(f, (987, 24), (1008, 20), (1016, -3)), face=face, shadow=False)
    for i, at in enumerate((988, 1006, 1024)): ripple(sc, f"rp{i}", f, at, (x, WY + .02, Z), 1.4, 20)
    d = ss(f, 1004, 1018)
    e = glide((PX - .2, G + 1.2, Z - 5.2), (x - .15, G + .5, Z - 4.7), d)
    return cam(e, (x - .25 * (1 - d), py + .95, Z), 560, 45), 45

if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q != "full"]
    for n in a or SHOTS:
        p, q, fn, tod = SHOTS[n]
        if "full" in sys.argv: film("ot1 " + n, p, q, fn, tod)
        else: k = [int(v) for v in np.linspace(p, q, 6)]; film("ot1 " + n, p, q, fn, tod, only=k); sheet(OUT + " try", k, OUT + f" sheet {n}.png")
