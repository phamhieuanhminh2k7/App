from kit import *
from places import M, L, C, K, H
SH = []; LAB = {}                                    # LAB[f] = things written on the picture
def lab(f, kind, *a): LAB.setdefault(f, []).append((kind,) + a)
def shot(first, x, time=6000, light=(15, 0), prep=()):
    def deco(cls):
        cls.a = first; cls.o = (x + .5, G + 2.0, 0.0); cls.time, cls.light, cls.prep = time, light, list(prep); cls.draw = staticmethod(cls.__dict__["draw"].__func__ if hasattr(cls.__dict__["draw"], "__func__") else cls.__dict__["draw"]); SH.append(cls); return cls
    return deco
def B(line, k, d=2): return max(1, W(line, k) - d)       # a cut lies two pictures before its word
def bucket(sc, name, hand, what="water_bucket", size=.62, yaw=0, drop=.26, tip=0): sc.item(name, what, np.array(hand) + np.array([0, -drop * size / .62, 0]), size, ry(yaw) @ rz(tip))
def car(sc, n, c, R=I3, k=1.0):
    """A small car, 3.5 m long along its own z, wheels at the bottom; c = middle of the bottom."""
    c = np.array(c, float); p = lambda x, y, z: c + R @ (np.array([x, y, z]) * k); b = lambda m, bl, a, s, r=I3: sc.box(f"{n}_{m}", bl, p(*a), np.array(s) * k, R @ r)
    b("body", "red_concrete", (0, .58, 0), (1.6, .52, 3.5)); b("low", "gray_concrete", (0, .33, 0), (1.5, .12, 3.3)); b("cab", "light_blue_stained_glass", (0, 1.08, .15), (1.36, .5, 1.75))
    b("in", "gray_concrete", (0, 1.0, .15), (1.2, .34, 1.4)); b("roof", "red_concrete", (0, 1.36, .15), (1.42, .1, 1.7))
    for i, (x, z) in enumerate(((-.68, .85), (.68, .85), (-.68, -.6), (.68, -.6))): b(f"post{i}", "red_concrete", (x, 1.08, z), (.09, .52, .1))
    for i, (x, z) in enumerate(((-.74, 1.1), (.74, 1.1), (-.74, -1.1), (.74, -1.1))):
        for j in (0, 45): b(f"w{i}{j}", "black_concrete", (x, .33, z), (.24, .54, .54), rx(j))
        b(f"h{i}", "light_gray_concrete", (x * 1.02, .33, z), (.25, .25, .25), rx(45))
    for s in (-1, 1): b(f"lamp{s}", "sea_lantern", (s * .56, .64, -1.76), (.3, .2, .05)); b(f"back{s}", "redstone_block", (s * .56, .64, 1.76), (.3, .16, .05))
    b("grill", "black_concrete", (0, .55, -1.76), (.6, .16, .04)); b("plate", "white_concrete", (0, .4, -1.77), (.44, .12, .04)); b("bump", "light_gray_concrete", (0, .36, -1.78), (1.6, .1, .06))
def elephant(sc, n, c, R=I3, f=0, hot=0.0, k=1.0):
    """2.4 m high, looks along its own -z; c = middle under its belly. hot 0..1 = how much of it glows."""
    c = np.array(c, float); g, g2 = "light_gray_concrete_powder", "gray_concrete_powder"
    def b(m, bl, a, s, r=I3):
        at = c + R @ (np.array(a) * k); sc.box(f"{n}_{m}", bl, at, np.array(s) * k, R @ r)
        if bl in (g, g2): sc.box(f"{n}_{m}_hot", "magma_block", at, np.array(s) * k * 1.012 * (hot if hot > .02 else 0), R @ r)
    b("body", g, (0, 1.45, .2), (1.35, 1.25, 2.1)); b("back", g, (0, 2.05, .25), (1.1, .2, 1.6)); b("head", g, (0, 1.85, -1.15), (.95, .95, .8))
    for i, (x, z) in enumerate(((-.42, .9), (.42, .9), (-.42, -.5), (.42, -.5))):
        a = 14 * math.sin(f * .45 + i * 1.7); r = rx(a); b(f"leg{i}", g, (x, .95 - .47 * math.cos(math.radians(a)), z - .47 * math.sin(math.radians(a))), (.42, .95, .42), r)
    for s in (-1, 1):
        a = 18 + 14 * math.sin(f * .35); b(f"ear{s}", g2, (s * .82, 1.9, -.95), (.78, .95, .09), ry(s * a)); b(f"eye{s}", "black_concrete", (s * .3, 2.0, -1.56), (.12, .16, .03)); b(f"shine{s}", "white_concrete", (s * .27, 2.04, -1.58), (.045, .05, .02))
        b(f"tusk{s}", "smooth_quartz", (s * .3, 1.42, -1.75), (.1, .1, .5), rx(-15))
    at, ang = np.array([0, 1.75, -1.6]), 0
    for i in range(5):
        ang = (12 + 20 * math.sin(f * .22)) * (i) * .8; d = np.array([0, -math.cos(math.radians(ang)), -math.sin(math.radians(ang))]); w = .34 - .04 * i
        b(f"trunk{i}", g if i % 2 == 0 else g2, tuple(at + d * .17), (w, .36, w), rx(ang)); at = at + d * .32
    b("tail", g2, (0, 1.4, 1.3), (.09, .8, .09), rx(-15))
CLEARG = lambda x, z, w=3: [f"fill {x-w} {G} {z-w} {x+w} {G+2} {z+w} air"]
def crater(x, z): return [f"fill {x-1} {G-1} {z-1} {x+1} {G-1} {z+1} grass_block", f"fill {x-1} {G-2} {z-1} {x+1} {G-3} {z+1} dirt"]

@shot(1, M, 6000, prep=crater(M + 8, -13) + CLEARG(M + 8, -14, 4))
class s01:                                              # this bucket of water
    def draw(f, sc):
        x, z = M + 8.5, -12.5; t = ss(f, 1, s01.b); p = (x, G, z)
        m = sc.man("a", p, 180, face="happy" if f % 40 > 4 else "blink", ra=84 + 3 * math.sin(f * .3), ro=-22, la=6, lo=8, ll=0, lean=0)
        bucket(sc, "b", m["R"], size=.95, tip=5 * math.sin(f * .35))
        return cam(mix((x - .5, G + 1.0, z - 4.1), (x - .1, G + .95, z - 3.1), t), (x + .1, G + 1.15, z), 610, 42)
@shot(B(1, 5), M, 6000, prep=crater(M + 8, -13) + CLEARG(M + 8, -14, 4))
class s02:                                              # weighs a tonne: it falls and breaks the ground
    def draw(f, sc):
        x, z = M + 8.5, -12.5; hit = W(1, 7) + 2; a = s02.a
        hop = .5 * max(0, math.sin(math.pi * lin(f, hit, hit + 13))); go = in2(f, hit - 9, hit)
        m = sc.man("a", (x + .75, G + hop, z + 1.0), 180, face="normal" if f < hit else "wide", ra=78 - 30 * ss(f, hit, hit + 8), ro=25 + 40 * ss(f, hit - 3, hit + 5), la=6 + 40 * ss(f, hit, hit + 5), lo=8 + 70 * hop, lean=8 * go, hp=25 * ss(f, a, hit))
        y = G + 1.35 - .9 * go - 1.0 * out3(f, hit, hit + 3); sc.item("b", "water_bucket", (x - .1, y, z - .1), 1.0, rz(-14 * go))
        sc.once("hole", f >= hit, [f"fill {M+7} {G-1} -14 {M+9} {G-1} -12 air", f"setblock {M+7} {G-1} -14 grass_block", f"setblock {M+9} {G-1} -14 coarse_dirt", f"fill {M+8} {G-2} -13 {M+8} {G-2} -13 air"])
        sc.burst("d", f, hit, (x, G + .1, z), ["dirt", "grass_block", "coarse_dirt"], n=22, speed=.15, up=.24, size=.24, life=30)
        c = cam(mix((x - 1.6, G + 1.6, z - 4.6), (x - 1.2, G + 1.9, z - 4.0), ss(f, a, s02.b)), (x + .1, G + .55, z), 640, 48, shake(f, hit, .22, 16))
        if f >= hit: lab(f, "text", (x - .1, y + .85, z), "1,000 kg", pop(f, hit, 6))
        return c
WAT = "blue_stained_glass"
def wcube(sc, n, c, s=1.0, R=I3, inner="light_blue_stained_glass"):
    sc.box(n, WAT, c, (s, s, s), R); sc.box(n + "i", inner, c, (s * .93,) * 3, R)
@shot(B(2, 1), L, 1500, prep=[f"fill {L-1} {G-1} -4 {L+1} {G-1} -4 water"])
class s03:                                              # it scoops up one whole block
    def draw(f, sc):
        x, z = L + .5, -1.9; up = ss(f, W(2, 2), W(2, 6) + 4); dip = 1 - up; m1 = W(2, 5)
        m = sc.man("a", (x + .85, G, z), 180, face="normal" if up < .9 else "happy", ra=60 + 25 * up, ro=0, lean=48 * dip, la=20 * dip, hp=10 * dip, ll=6, rl=-6)
        y = G - .75 + 1.6 * up; c = (x - .42, y, z - 1.55); wcube(sc, "w", c, 1.0, ry(0))
        bucket(sc, "b", m["R"], "bucket", .62)
        for i in range(14):
            q = (f * .11 + i * .37) % 1; sc.box(f"dr{i}", "light_blue_stained_glass", (c[0] + math.sin(i * 5) * .48, y - .5 - q * q * max(0, y - .5 - G), c[2] + math.cos(i * 7) * .48), [.07 * (up > .15)] * 3)
        sc.burst("sp", f, W(2, 2) + 3, (c[0], G + .1, c[2]), ["light_blue_stained_glass", "white_stained_glass"], n=16, speed=.08, up=.2, size=.13)
        if f >= m1: 
            k = ss(f, m1, m1 + 5); lab(f, "line", (c[0] + .5, y + .56, c[2] - .5), (c[0] + .5 - k, y + .56, c[2] - .5), "1 m"); lab(f, "line", (c[0] - .58, y - .5, c[2] - .5), (c[0] - .58, y - .5 + k, c[2] - .5), "1 m")
        return cam(mix((x - 1.0, G + .8, z - 6.0), (x - .5, G + 1.0, z - 5.5), ss(f, s03.a, s03.b)), (x - .02, G + 1.0, z - .8), 600, 45)
@shot(B(2, 7), L, 1500, prep=[f"fill {L-1} {G-1} -4 {L+1} {G-1} -4 water"])
class s04:                                              # a thousand litres, into one bucket
    def draw(f, sc):
        x, z = L + .5, -1.9; t = ss(f, W(2, 9) - 1, W(2, 9) + 9)
        m = sc.man("a", (x + .5, G, z + .2), 180, face="wide" if t < 1 else "happy", ra=88, ro=-14, la=88, lo=-20 * (1 - t), hp=5)
        hand = np.array(m["R"]) + np.array([0, -.2, 0]); c = mix((x + .45, G + 2.75, z - .55), hand, t); s = 1 - .9 * t
        wcube(sc, "w", c, s if t < .98 else 0, ry(200 * t * t)); bucket(sc, "b", m["R"], "water_bucket" if t > .6 else "bucket", .75 + .15 * math.sin(math.pi * lin(f, W(2, 9) + 8, W(2, 9) + 16)))
        sc.burst("sp", f, W(2, 9) + 8, hand, ["light_blue_stained_glass"], n=14, speed=.07, up=.16, size=.1)
        if t < .5: lab(f, "text", (c[0], c[1] + .15, c[2] - .5), "1,000 L", pop(f, W(2, 8), 6) * (1 - t * 2))
        return cam(mix((x - .6, G + .9, z - 4.9), (x - .3, G + 1.1, z - 4.2), ss(f, s04.a, s04.b)), (x + .3, G + 1.75, z), 635, 45)
@shot(B(3, 1), M, 6000, prep=CLEARG(M, -10, 6))
class s05:                                              # so this guy is carrying a small car
    def draw(f, sc):
        x, z = M + .5, -10.; w = W(3, 5) - 1; t = lin(f, w, w + 4); jolt = .10 * math.sin(math.pi * lin(f, w, w + 9)); sw = 4 * math.sin(f * .2)
        m = sc.man("a", (x + .75, G - 0, z), 172, face="normal" if f < w else ("blink" if f % 34 < 4 else "normal"), ra=6, ro=10 + 18 * t, la=5, lo=8 + 16 * t, side=-7 * t, hy=0)
        h = np.array(m["R"]); 
        h2 = np.array(m["L"])
        bucket(sc, "b", h2, size=.7 if t < 1 else 0, tip=sw)
        k = max(.001, pop(f, w, 7)); car(sc, "car", (h2[0] - .75, h2[1] - .55 * k + jolt, h2[2] - .35), ry(24) @ rz(sw * .6), k * .82 if f >= w else 0)
        if f >= w: lab(f, "text", (h2[0] - .75, h2[1] + 1.05, h2[2]), "1,000 kg", pop(f, W(3, 7), 6))
        return cam(mix((x - .6, G + 1.0, z - 5.2), (x - .7, G + .75, z - 5.9), ss(f, s05.a, s05.b)), (x - .18, G + .95, z), 640, 46)
@shot(B(3, 9), M, 6000, prep=CLEARG(M, -10, 6) + [f"fill {M-3} {G} -18 {M+3} {G+3} 8 air"])
class s06:                                              # and he's sprinting
    def draw(f, sc):
        x = M + .5; i = f - s06.a; z = 5.5 - .24 * i; bob = abs(math.sin(i * .8)) * .12
        m = sc.man("a", (x, G + bob, z), 180, face="angry", ra=172, ro=8, lean=14, **run_pose(i, .8, 55), la=-40 * math.sin(i * .8))
        car(sc, "car", (m["R"][0] - .35, m["R"][1] + .02, m["R"][2] - .1), ry(10) @ rz(5 * math.sin(i * .8)) @ rx(3 * math.sin(i * 1.6)), .85)
        for j in range(3): sc.burst(f"d{j}_", f, s06.a + 4 + j * 9, (x, G + .05, 5.5 - .24 * (4 + j * 9)), ["dirt_path", "coarse_dirt"], n=8, speed=.08, up=.12, size=.16, seed=j)
        return cam((x - 1.4, G + .7 + .04 * math.sin(i * 1.6), z - 4.7), (x - .1, G + 1.75, z), 590, 52)
@shot(B(4, 1), C, 18000, (0, 14), prep=[f"fill {C-3} {G-1} -1 {C+3} {G-1} 2 deepslate"])
class s07:                                              # then he fills it with lava
    def draw(f, sc):
        x, z = C + .5, -.6; w = W(4, 6); dip = keys(f, (s07.a, 0), (W(4, 3), 1), (W(4, 4) + 3, 1), (w + 4, 0)); full = f >= W(4, 4)
        m = sc.man("a", (x + .3, G, z), 180, face="wide" if full else "normal", ra=62 + 30 * (1 - dip), ro=-6, lean=58 * dip, la=-30 * dip, lo=14, hp=0)
        bucket(sc, "b", m["R"], "lava_bucket" if full else "bucket", .85, tip=8 * math.sin(f * .4))
        for i in range(8):
            q = (f * .07 + i * .31) % 1; b = m["R"]; sc.box(f"dr{i}", "shroomlight", (b[0] + .2 * math.sin(i * 5), b[1] - .5 - q * q * max(0, b[1] - .5 - G), b[2] + .05), [.08 * full * (1 - dip > .1)] * 3)
        sc.burst("sp", f, W(4, 3) + 2, (m["R"][0], G + .1, m["R"][2] - .2), ["shroomlight", "magma_block", "orange_concrete"], n=16, speed=.07, up=.22, size=.14)
        return cam(mix((x - 1.7, G + .55, z - 4.8), (x - 1.0, G + .7, z - 4.0), ss(f, s07.a, s07.b)), (x + .1, G + 1.05, z), 590, 46)
@shot(B(4, 7), C, 18000, (0, 14), prep=[f"fill {C-3} {G-1} -1 {C+3} {G-1} 4 deepslate", f"fill {C-2} {G-2} 0 {C+2} {G-2} 4 deepslate"])
class s08:                                              # and now it's three tonnes: he goes through the floor
    def draw(f, sc):
        x, z = C + .5, 1.5; hit = W(4, 11); s = out3(f, hit, hit + 5) * .55; r = keys(f, (s08.a, 1000), (W(4, 10) + 3, 3000)); tr_ = .02 * math.sin(f * 2.1) * (f > W(4, 9))
        sc.once("hole", f >= hit, [f"fill {C} {G-1} 1 {C} {G-1} 1 air", f"setblock {C-1} {G-1} 1 cobbled_deepslate", f"setblock {C+1} {G-1} 1 cracked_deepslate_bricks", f"setblock {C} {G-1} 0 cracked_deepslate_tiles", f"setblock {C} {G-1} 2 cobbled_deepslate"])
        m = sc.man("a", (x + tr_, G - s, z), 180, face="sad" if f < hit else "hurt", ra=62, ro=-24, la=62, lo=-24, lean=14 + 10 * ss(f, s08.a, hit), hp=0, shadow=False)
        h = (np.array(m["R"]) + np.array(m["L"])) / 2; bucket(sc, "b", h, "lava_bucket", 1.0)
        for i in range(8):                                  # slabs of the floor tip up round him
            a = i * 45 + 20; u = out3(f, hit, hit + 5); sc.box(f"sl{i}", "cobbled_deepslate" if i % 2 else "deepslate", (x + math.cos(math.radians(a)) * .85, G - .08 + .1 * u, z + math.sin(math.radians(a)) * .85), np.array([.5, .16, .6]) * u, ry(90 - a) @ rx(-32 * u))
        sc.burst("d", f, hit, (x, G + .1, z), ["deepslate", "cobbled_deepslate", "magma_block"], n=20, speed=.14, up=.17, size=.17, seed=5)
        lab(f, "text", (x, G + 2.12 - s, z), f"{round(r, -1):,.0f} kg", 1.0, "#ffb347" if r > 2990 else "white")
        return cam(mix((x - .9, G + .75, z - 4.6), (x - .4, G + .8, z - 3.7), ss(f, s08.a, s08.b)), (x, G + .85, z), 600, 44, shake(f, hit, .16))
EL = (M + 6, -13)
def under(f, sc, f0, face="wide", red=False, squash=0):
    x, z = M + 6.5, -12.5; m = sc.man("a", (x, G - squash, z), 180, face=face, ra=176, ro=4, la=6, lo=14, side=0, hp=-12); return x, z, m
@shot(B(5, 1), M, 13000, (4, 15), prep=CLEARG(M + 6, -13, 5) + crater(M + 8, -13))
class s09:                                              # that's an elephant
    def draw(f, sc):
        hit = W(5, 3) + 1; x, z, m = under(f, sc, 0, "normal" if f < hit - 3 else "wide", squash=.14 * out3(f, hit, hit + 3))
        y = m["R"][1] + 6 * (1 - in2(f, hit - 8, hit)) + .12 * math.sin(math.pi * lin(f, hit, hit + 8)); w = 3 * math.sin(f * .25)
        elephant(sc, "e", (m["R"][0], y, m["R"][2] + .1), ry(28 + 1.2 * w) @ rz(w), f, 0, .95 if f > hit - 9 else 0)
        sc.item("b", "lava_bucket", (m["R"][0], m["R"][1] + .25, m["R"][2]), .7 if f < hit - 2 else 0)
        sc.burst("d", f, hit, (x, G + .05, z), ["dirt", "grass_block"], n=16, speed=.12, up=.12, size=.2)
        if f >= hit: lab(f, "text", (m["R"][0], y + 2.95, z), "3,000 kg", pop(f, hit + 2, 6))
        return cam(mix((x - 1.8, G + .7, z - 7.6), (x - 1.2, G + .5, z - 6.8), ss(f, s09.a, s09.b)), (x, G + 2.2, z), 690, 50, shake(f, hit, .2))
@shot(B(5, 4), M, 13000, (4, 15), prep=CLEARG(M + 6, -13, 5) + crater(M + 8, -13))
class s10:                                              # at over a thousand degrees
    def draw(f, sc):
        x, z, m = under(f, sc, 0, "wide", squash=.14); h = ss(f, W(5, 5), W(5, 7) + 2); w = 4 * math.sin(f * .3); base = np.array([m["R"][0], m["R"][1], m["R"][2] + .1]); R = ry(20 + w) @ rz(w * .7)
        elephant(sc, "e", base, R, f * 1.6, h, .95)
        for i, (a, b, c, s) in enumerate(((0, 2.1, .2, 1.3), (-.4, 2.2, -.9, .8), (.45, 2.2, .8, .9), (0, 2.35, -1.1, .7), (-.75, 1.5, .3, .8), (.75, 1.4, -.1, .8))):
            k = s * h * (1 + .16 * math.sin(f * .9 + i * 2)); p = base + R @ (np.array([a, b, c]) * .95); sc.box(f"fire{i}", "fire", p + np.array([0, k / 2, 0]), (k, k * 1.25, k), ry(i * 37))
        for i in range(14):
            q = (f * .035 + i * .173) % 1; p = base + np.array([math.sin(i * 4.1) * 1.2, 1.2 + q * 2.6, math.cos(i * 2.7) * .9]); sc.box(f"em{i}", "shroomlight", p, [.07 * h * (1 - q)] * 3, ry(f * 9 + i))
        if h > 0: lab(f, "text", base + np.array([0, 1.45, -1.2]), f"{round(20 + 1080 * h, -1):,.0f} °C", 1.0, "#ffb347")
        return cam(mix((x - 1.9, G + 1.5, z - 5.9), (x - 1.0, G + 1.7, z - 5.0), ss(f, s10.a, s10.b)), (x, G + 3.0, z), 600, 48)
@shot(B(5, 9), M, 13000, (4, 15), prep=CLEARG(M + 6, -13, 5) + crater(M + 8, -13))
class s11:                                              # in his bare hand
    def draw(f, sc):
        i = f - s11.a; face = "blink" if (i % 22) in (9, 10, 11, 12) else "normal"
        x, z, m = under(f, sc, 0, face, squash=.14); w = 2 * math.sin(f * .3); hb = np.array(m["R"])
        elephant(sc, "e", (hb[0], hb[1], hb[2] + .1), ry(20 + w) @ rz(w), f * 1.6, 1, .95)
        r2 = sc.man("r", (x, G - .14, z), 180, ra=176, ro=4, la=6, lo=14, hp=-12, red=True, only=["right_arm"], shadow=False, k=1.012)
        for i in range(10):
            q = (f * .05 + i * .27) % 1; sc.box(f"sm{i}", "gray_stained_glass" if i % 2 else "shroomlight", hb + np.array([math.sin(i * 3) * (.12 + .4 * q), -.15 + q * .7, -.25 - .2 * abs(math.cos(i * 5))]), [(.12 if i % 2 else .06) * (1 - q * .6)] * 3, ry(i * 30 + f * 4))
        return cam(mix((x - .9, G + 1.35, z - 3.2), (x - .3, G + 1.55, z - 2.5), ss(f, s11.a, s11.b)), (x + .15, G + 1.75, z), 590, 46)
@shot(B(6, 1), K, 6000, (12, 13))
class s12:                                              # I need a cloth for soup: through his eyes
    def draw(f, sc):
        x, z = K + .5, 4.0; e = np.array([x, G + 1.95, z + .1]); bowl = np.array([x, G + 1.0, 5.65 + z - 4.0 + .75 - .0]); bowl = np.array([x, G + 1.0, 6.42]); grab = W(6, 5); burn = W(6, 3)
        t = keys(f, (s12.a, 0), (burn, 1), (burn + 4, .35), (grab - 3, .35), (W(6, 6), 1)); lift = .28 * ss(f, W(6, 6) + 1, W(6, 6) + 14); bowl[1] += lift; bowl[2] -= lift * .5
        for i in range(8):
            a = i * 45; q = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); sc.box(f"bo{i}", "stripped_dark_oak_wood", bowl + q * .29 + np.array([0, .17, 0]), (.26, .26, .07), ry(a) @ rx(-18))
        sc.box("bot", "stripped_dark_oak_wood", bowl + np.array([0, .04, 0]), (.36, .08, .36)); sc.box("soup", "orange_terracotta", bowl + np.array([0, .22, 0]), (.5, .03, .5), ry(22.5)); sc.box("soup2", "orange_terracotta", bowl + np.array([0, .222, 0]), (.5, .03, .5), ry(67.5))
        for i, bl in enumerate(("red_mushroom_block", "brown_mushroom_block", "red_mushroom_block", "carrots")): 
            if i < 3: sc.box(f"mu{i}", bl, bowl + np.array([.14 * math.sin(i * 2.1), .25, .14 * math.cos(i * 2.1)]), (.1, .05, .1), ry(i * 40))
        for i in range(9):
            q = (f * .025 + i * .117) % 1; sc.box(f"st{i}", "white_stained_glass", bowl + np.array([.16 * math.sin(i * 3 + q * 3), .3 + q * .75, .1 * math.cos(i * 4)]), [.09 * math.sin(math.pi * q)] * 3, ry(i * 25 + f * 3))
        P = .9375; red = burn <= f < burn + 9
        for s, n in ((1, "left_arm"), (-1, "right_arm")):
            hand = bowl + np.array([s * .36, .17, -.08]); far = np.array([x + s * .5, G + 1.12, 5.75]); h = np.array(mix(far, hand, t)); sh = np.array([x + s * .5, G + 1.22, 4.35]); d = (h - sh) / np.linalg.norm(h - sh)
            z_ = -d; x_ = np.cross([0, 1, 0], z_); x_ /= np.linalg.norm(x_); y_ = np.cross(z_, x_); R = np.stack([x_, y_, z_], 1) @ rx(-90)      # the arm's long side (y) lies along the reach, hand forward
            for q, on in (("", not red), ("_red", red)): sc.item(f"{n}{q}", None, h - d * .35, .82 if on else 0, R, model=f"film:part_{n}{q}")
            c = ss(f, W(6, 3) + 4, W(6, 5)); sc.box(f"cl{s}", "white_wool" if s > 0 else "white_wool", h + np.array([0, .0, 0]), np.array([.24, .27, .27]) * c, np.stack([x_, y_, z_], 1)); sc.box(f"cr{s}", "red_wool", h, np.array([.25, .28, .06]) * c, np.stack([x_, y_, z_], 1))
        return cam((e[0] + .03 * math.sin(f * .12), e[1] - .05 * t, e[2] + .22 * ss(f, s12.a, s12.b)), (x, G + 1.25, 6.3), 560, 52, shake(f, burn, .05))
HX, HZ = M - 9, -16                                     # the hole: two by two blocks
def hole(water): return [f"fill {HX-5} {G} {HZ-6} {HX+7} {G+3} {HZ+8} air", f"fill {HX-4} {G-1} {HZ-3} {HX+5} {G-1} {HZ+5} grass_block", f"fill {HX-1} {G-2} {HZ-1} {HX+2} {G-3} {HZ+2} dirt", f"fill {HX} {G-1} {HZ} {HX+1} {G-1} {HZ+1} {'water' if water else 'air'}"]
WC = (HX + 1.0, HZ + 1.0)
@shot(B(7, 1), M, 2500, prep=hole(0))
class s13:                                              # but two buckets of water
    def draw(f, sc):
        x, z = WC; p1, p2 = W(7, 2) + 1, W(7, 5); t1, t2 = lin(f, p1 - 6, p1), lin(f, p2 - 6, p2); hot = f
        sc.once("w1", f >= p1 + 2, [f"setblock {HX+1} {G-1} {HZ+1} water"]); sc.once("w2", f >= p2 + 2, [f"setblock {HX} {G-1} {HZ} water", f"setblock {HX+1} {G-1} {HZ} water", f"setblock {HX} {G-1} {HZ+1} water"])
        m = sc.man("a", (x, G, z + 1.5), 180, face="normal", ra=70 + 10 * t1, ro=12, la=70 + 10 * t2, lo=12, lean=12, hp=14)
        for h, t, n, p, s in ((m["R"], t1, "b1", p1, 1), (m["L"], t2, "b2", p2, -1)):
            sc.item(n, "water_bucket" if f < p + 5 else "bucket", np.array(h) + np.array([0, -.2 + .1 * t, -.1]), .8, rz(-s * 125 * smooth(t)))
            for i in range(9):
                q = lin(f, p - 1 + i * .8, p + 7 + i * .8); sc.box(f"{n}p{i}", ("light_blue_stained_glass", "blue_stained_glass")[i % 2], (h[0] - s * (.3 + .1 * q), h[1] - .15 - q * q * 1.7, h[2] - .15 + .05 * math.sin(i)), [.2 * (0 < q < 1)] * 3)
        return cam(mix((x - 1.4, G + 3.0, z - 4.0), (x - .8, G + 3.3, z - 3.5), ss(f, s13.a, s13.b)), (x, G + .55, z + .7), 600, 48)
@shot(B(7, 6), M, 2500, prep=hole(1))
class s14:                                              # in a two by two hole
    def draw(f, sc):
        x, z = WC; m = sc.man("a", (x, G, z + 1.6), 180, face="normal", ra=8, ro=8, la=8, lo=8, lean=4, hp=40); bucket(sc, "b1", m["R"], "bucket", .7); bucket(sc, "b2", m["L"], "bucket", .7)
        k1, k2 = ss(f, W(7, 8), W(7, 8) + 5), ss(f, W(7, 10), W(7, 10) + 5); y = G + .02
        if k1: lab(f, "line", (x + 1, y, z - 1.12), (x + 1 - 2 * k1, y, z - 1.12), "2")
        if k2: lab(f, "line", (x - 1.12, y, z - 1), (x - 1.12, y, z - 1 + 2 * k2), "2")
        return cam(mix((x + .3, G + 5.6, z - 2.9), (x, G + 5.1, z - 2.3), ss(f, s14.a, s14.b)), (x, G, z + .1), 590, 42)
@shot(B(7, 12), M, 2500, prep=hole(1))
class s15:                                              # never run out
    def draw(f, sc):
        x, z = WC; i = f - s15.a; d = .5 - .5 * math.cos(i * .42); left = int(i * .42 / (2 * math.pi)) % 2
        m = sc.man("a", (x + .1, G, z + 1.45), 180, face="happy", ra=62 + 25 * (1 - d), ro=0, lean=62 * d, la=-20 * d, lo=12, hp=-20 * d)
        bucket(sc, "b", m["R"], "bucket" if i * .42 % (2 * math.pi) < math.pi else "water_bucket", .8)
        for j in range(3): sc.burst(f"s{j}_", f, s15.a + 7 + j * 15, (m["R"][0], G + .05, m["R"][2]), ["light_blue_stained_glass", "white_stained_glass"], n=10, speed=.07, up=.17, size=.12, seed=j)
        return cam(mix((x - 1.6, G + .75, z - 3.7), (x - 1.0, G + .85, z - 3.1), ss(f, s15.a, s15.b)), (x, G + .65, z + .8), 600, 46)
STACK = [(c, r) for r in range(5) for c in range(2)]
def stack(sc, f, x, z, when):
    for i, (c, r) in enumerate(STACK):
        t = when(i); k = pop(f, t, 7, 1.4); wcube(sc, f"w{i}", (x + .52 - 1.04 * c, G + .5 + r * 1.02 + 1.2 * (1 - out3(f, t, t + 7)), z), k)
@shot(B(8, 1), M, 2500, prep=hole(1))
class s16:                                              # he scoops out ten tonnes
    def draw(f, sc):
        x, z = WC; a, e = s16.a + 3, W(8, 5); when = lambda i: a + (e - a) * i / 9; i = f - s16.a; d = .5 - .5 * math.cos(i * 6.283 / max(3, (e - a) / 9 * 2)) if f <= e + 6 else 0
        m = sc.man("a", (x + 1.9, G, z + 1.35), 150, face="angry" if f <= e else "happy", ra=55 + 25 * (1 - d), ro=6, lean=45 * d, la=20, lo=12)
        bucket(sc, "b", m["R"], "water_bucket", .7); stack(sc, f, x - .3, z + 2.6, when)
        n = sum(f >= when(i) for i in range(10)); lab(f, "text", (x - .3, G + 5.55, z + 2.4), f"{n * 1000:,} kg", 1.15, "#8fd3ff" if n == 10 else "white")
        return cam(mix((x - 1.2, G + 1.3, z - 7.4), (x - .8, G + 1.5, z - 6.9), ss(f, s16.a, s16.b)), (x + .2, G + 2.3, z + 1.5), 650, 49)
@shot(B(8, 6), M, 2500, prep=hole(1))
class s17:                                              # and the hole is still full
    def draw(f, sc):
        x, z = WC; i = f - s17.a; m = sc.man("a", (x + .55, G, z + 1.4), 180, face="blink" if 14 < i < 19 or 24 < i < 28 else "wide", ra=10, ro=8, la=10, lo=8, lean=22, hp=30, hy=0)
        bucket(sc, "b", m["R"], "water_bucket", .7); stack(sc, f, x - .3, z + 2.6, lambda i: -99)
        return cam(mix((x - .9, G + 2.7, z - 4.2), (x - .3, G + 1.7, z - 2.7), ss(f, s17.a, s17.b)), (x + .1, G + .35, z + .6), 590, 46)
@shot(B(9, 1), H, 18000, (0, 13))
class s18:                                              # then a cave spider poisons him
    def draw(f, sc):
        x, z = H + .5, 2.6; hit = W(9, 5) + 1; t = lin(f, hit - 9, hit); s0, s1 = (x - .9, G, z - 2.6), (x + .05, G + .75, z - .42); p = mix(s0, s1, t); y = p[1] + .75 * math.sin(math.pi * t); back = .5 * out3(f, hit, hit + 9)
        red = hit <= f < hit + 9; crawl = .5 * lin(f, s18.a, hit - 9)
        m = sc.man("a", (x + .25, G, z + back), 180, face="normal" if f < hit - 9 else "sad", red=red, ra=20 + 80 * ss(f, hit - 6, hit), ro=30 * t, la=20 + 80 * ss(f, hit - 6, hit), lo=30 * t, lean=-14 * out3(f, hit, hit + 5) + 8 * ss(f, hit + 8, hit + 18), ll=14 * back, rl=-14 * back)
        sc.mob("sp", "cave_spider", (p[0] + crawl * .3, y, p[2] + crawl + back * (t >= 1)), -20 * (1 - t), -25 * t)
        for i in range(16):
            q = (f * .045 + i * .23) % 1; on = f > hit + 3; sc.box(f"po{i}", "lime_concrete" if i % 2 else "green_concrete", (x + .25 + math.sin(i * 4.4) * .55, G + .5 + q * 1.6, z + back - .3 + .3 * math.cos(i * 3)), [.09 * on * (1 - q)] * 3, ry(f * 6))
        return cam(mix((x - 1.5, G + .5, z - 4.9), (x - .8, G + .75, z - 4.0), ss(f, s18.a, s18.b)), (x + .05, G + .95, z), 610, 46, shake(f, hit, .12))
@shot(B(9, 7), H, 18000, (0, 13))
class s19:                                              # so he grabs a bucket of milk
    def draw(f, sc):
        x, z = H + .5, 2.6; g = W(9, 9); t = ss(f, g - 3, g + 7); milk = f >= g; j = .02 * math.sin(f * 2)
        m = sc.man("a", (x + .5 + j, G, z), 180 + 22 * (1 - t), face="sad" if f < W(9, 13) else "wide", ra=48 + 26 * t, ro=-24 * t + 22 * (1 - t), la=15, lo=10, lean=26 * (1 - t), hp=0)
        bucket(sc, "b", m["R"], "milk_bucket" if milk else "bucket", .7 + .15 * t, tip=4 * math.sin(f * .3))
        sc.mob("cow", "cow", (x - 1.05, G, z + .35), -118, 10 + 6 * math.sin(f * .2)); sc.mob("sp", "cave_spider", (x + .75, G, z + 1.6), 150 + 20 * math.sin(f * .2), 0)
        for i in range(14):
            q = (f * .045 + i * .23) % 1; sc.box(f"po{i}", "lime_concrete" if i % 2 else "green_concrete", (x + .5 + math.sin(i * 4.4) * .55, G + .6 + q * 1.5, z - .3 + .3 * math.cos(i * 3)), [.08 * (1 - q)] * 3, ry(f * 6))
        return cam(mix((x - .9, G + .9, z - 5.3), (x - .1, G + 1.1, z - 4.6), ss(f, s19.a, s19.b)), (x + .05, G + 1.0, z), 610, 45)
@shot(B(10, 1), H, 18000, (0, 14))
class s20:                                              # that's also a tonne: it lands on the spider
    def draw(f, sc):
        x, z = H + .5, 2.6; hit = W(10, 4); y = G + .5 + 5 * (1 - in2(f, hit - 7, hit)); u = out3(f, hit, hit + 4)
        hop = .22 * max(0, math.sin(math.pi * lin(f, hit, hit + 9))); m = sc.man("a", (x + .85, G + hop, z + .2), 186, face="normal" if f < hit else "wide", ra=70, ro=-10, la=8 + 30 * hop, lo=10 + 60 * hop, hy=-18)
        bucket(sc, "b", m["R"], "milk_bucket", .75); sc.box("milk", "white_concrete", (x - .55, y, z - .35), (1, 1, 1), ry(8)); sc.box("milk2", "snow_block", (x - .55, y + .505, z - .35), (.94, .03, .94), ry(8))
        sc.mob("sp", "cave_spider", (x - .55, G if f < hit else G - 6, z - .35), 160 + 25 * math.sin(f * .3))
        for i in range(8): 
            a = i * 45 + 22; sc.box(f"leg{i}", "warped_wart_block" if i % 2 else "blue_terracotta", (x - .55 + .68 * math.cos(math.radians(a)), G + .04, z - .35 + .68 * math.sin(math.radians(a))), np.array([.42, .06, .06]) * (f >= hit), ry(-a + 8 * math.sin(f * 1.2 + i) * (f < hit + 14)))
        sc.burst("d", f, hit, (x - .55, G + .1, z - .5), ["white_concrete", "stone", "cobblestone", "white_concrete"], n=22, speed=.13, up=.2, size=.17)
        if f >= hit: lab(f, "text", (x - .55, G + 1.32, z - .85), "1,030 kg", pop(f, hit + 1, 6))
        return cam(mix((x - .7, G + .75, z - 5.7), (x - .4, G + .85, z - 5.2), ss(f, s20.a, s20.b)), (x + .1, G + .95, z), 630, 46, shake(f, hit, .2))
@shot(B(11, 1), H, 18000, (0, 14))
class s21:                                              # he drinks it in under two seconds, and swells
    def draw(f, sc):
        x, z = H + .5, 2.6; a, e = W(11, 2), max(W(11, 7), W(11, 2) + 30); t = lin(f, a, e); g = .05 * math.sin(f * 1.1) * (0 < t < 1); done = ss(f, e, e + 5); fat = 1.15 * smooth(t) + .12 * math.sin((f - e) * .8) * math.exp(-max(0, f - e) * .15) * (f > e)
        bob = 0; m = sc.man("a", (x + .1, G + bob, z), 180, face="blink" if t < 1 else ("wide" if f < e + 9 else "blink" if f < e + 13 else "happy"), ra=132 - 95 * done, ro=-34 + 55 * done, la=132 - 120 * done, lo=-34 + 60 * done, hp=-28 * (1 - done), fat=fat + g, lean=-6 * (1 - done))
        h = (np.array(m["R"]) + np.array(m["L"])) / 2; up = np.array(mix(h + np.array([0, .12, -.12]), np.array(m["R"]) + np.array([0, -.25, -.1]), done)); sc.item("b", "milk_bucket" if t < 1 else "bucket", up, .85, rz(0) @ rx(-55 * (1 - done)))
        s = max(0, 1 - t); sc.box("milk", "white_concrete", (x - .95, G + .5 * s, z + 1.1), (1, s, 1), ry(8))
        for i in range(12):                                 # the milk runs up into the bucket
            q = (f * .12 + i / 12) % 1; p = mix((x - .95, G + s, z + .9), tuple(up + np.array([0, .25, 0])), q); sc.box(f"mk{i}", "white_concrete", (p[0], p[1] + 1.3 * math.sin(math.pi * q), p[2] - .5 * math.sin(math.pi * q)), [.15 * (0 < t < .97)] * 3, ry(q * 200))
        sec = 1.61 * t; lab(f, "text", (x + .1, G + 2.35, z), f"{sec:.2f} s", 1.0, "#b6ff9e" if t >= 1 else "white")
        return cam(mix((x - .7, G + .8, z - 5.1), (x - .1, G + .95, z - 4.2), ss(f, s21.a, e)), (x - .1, G + 1.0, z), 620, 46)
for p, q in zip(SH, SH[1:]): p.b = q.a - 1
SH[-1].b = END
if __name__ == "__main__":
    mode, names = sys.argv[1], sys.argv[2:]; todo = [s for s in SH if not names or s.__name__ in names]
    if mode == "list": [print(s.__name__, s.a, s.b, s.b - s.a + 1) for s in SH]
    elif mode == "draft":
        from PIL import Image
        for s in todo:
            n = s.b - s.a; picks = [s.a + round(n * q) for q in (.08, .5, .95)]; film(s, picks); LAB_ = 0
            im = Image.new("RGB", (1080, 640))
            for i, f in enumerate(picks): im.paste(Image.open(OUT + f"/try/f{f:05d}.png").convert("RGB").resize((360, 640)), (360 * i, 0))
            im.save(f"C:/Users/Quan/mc-film/out/ot/v3 look/{s.__name__}.png")
    else:
        for s in todo: film(s)
