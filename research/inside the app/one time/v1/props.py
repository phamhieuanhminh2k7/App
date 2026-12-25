"""The things of video 1. Every prop: (sc, name, pos = middle of its underside, yaw, k = size, R = an extra turn of the whole thing round pos)."""
from things import burst, ring
from kit import *
def parts(sc, name, pos, yaw, k, L, R=I3):
    W = R @ ry(-yaw); o = np.array(pos, float)
    for i, (b, m, s, *r) in enumerate(L):
        q = W @ (r[0] if r else I3); sc.box(f"{name}_{i}", b, o + W @ (np.array(m, float) * k), np.array(s, float) * k, q)
def gold(sc, name, pos, k=1.0, R=I3): sc.box(name, "gold_block", np.array(pos, float) + R @ np.array([0, k / 2, 0]), (k, k, k), R)
def elephant(sc, name, pos, yaw=0, k=1.0, R=I3, trunk=0, ears=0, step=0):
    """3.2 m tall, 4.6 m long at k=1; looks along its yaw (local +z). trunk 0..90 lifts it."""
    g, d, w = "light_gray_concrete", "gray_concrete_powder", "quartz_block"; g = "andesite"
    g = "light_gray_terracotta" if False else "polished_andesite"
    L = [(g, (0, 2.0, 0), (1.7, 1.5, 2.9)), (g, (0, 2.5, 1.85), (1.15, 1.2, 1.0)), (g, (0, 2.75, 0), (1.3, .3, 2.2))]
    for i, (x, z) in enumerate(((-.55, 1.05), (.55, 1.05), (-.55, -1.05), (.55, -1.05))):
        a = step * (1 if i in (0, 3) else -1); Q = rx(a); L.append((g, np.array([x, 1.3, z]) + Q @ np.array([0, -.65, 0]), (.55, 1.3, .55), Q)); 
    for s in (-1, 1):
        L += [(d, (s * .8, 2.55, 1.6), (.12, 1.15, .95), ry(s * (25 + ears))), (w, (s * .36, 1.75, 2.55), (.13, .13, .75), rx(-18)), ("black_concrete", (s * .585, 2.72, 2.1), (.02, .16, .16))]
    p, a = np.array([0, 2.35, 2.35]), 0                                      # the trunk: four pieces that bend
    for i, (l, t) in enumerate(((.55, .42), (.5, .36), (.45, .3), (.35, .25))):
        a = 12 + trunk * (i + 1) / 3; Q = rx(-a); L.append((g, p + Q @ np.array([0, -l / 2, 0]), (t, l + .06, t), Q)); p = p + Q @ np.array([0, -l, 0])
    L.append((d, (0, 1.9, -1.55), (.1, 1.0, .1), rx(12)))
    parts(sc, name, pos, yaw, k, L, R)
def jet(sc, name, pos, yaw=0, k=1.0, R=I3):
    """A jumbo jet: 14 long, 12.6 wide, 4.4 tall at k=1 (a real one is 5 times that); nose along its yaw."""
    w, r, d = "white_concrete", "red_concrete", "gray_concrete"
    L = [(w, (0, 1.6, 0), (1.35, 1.35, 11)), (w, (0, 1.6, 5.9), (1.05, 1.05, 1.1)), (w, (0, 1.5, 6.6), (.65, .65, .6)), (w, (0, 2.35, 3.6), (1.0, .55, 3.4)), (w, (0, 1.75, -6.1), (.8, .8, 1.6)),
         ("black_concrete", (0, 2.4, 5.32), (.8, .22, .06)), (r, (0, 1.6, 0), (1.37, .16, 11.02)), (r, (0, 3.3, -5.9), (.16, 2.3, 1.7), rx(-22))]
    for s in (-1, 1):
        L += [(w, (s * 3.4, 1.35, -.4), (6, .18, 1.9), ry(s * 24)), (w, (s * 1.4, 1.95, -6.2), (2.4, .12, .95), ry(s * 24)), (d, (s * 2.2, .85, .75), (.62, .62, 1.5)), (d, (s * 4.2, .9, -.2), (.55, .55, 1.3)), ("light_blue_concrete", (s * .685, 1.95, .6), (.02, .16, 8.6))]
        L += [(d, (s * .8, .35, -.8), (.25, .7, .7))]
    L.append((d, (0, .35, 4.6), (.25, .7, .5))); parts(sc, name, pos, yaw, k, L, R)
def tower(sc, name, pos, h=14.0, R=I3, yaw=0):
    """An Eiffel tower h blocks tall."""
    b, p = "granite", "polished_granite"; L = []
    def leg(y0, r0, y1, r1, t0):
        for sx in (-1, 1):
            for sz in (-1, 1):
                a, e = np.array([sx * r0, y0, sz * r0]), np.array([sx * r1, y1, sz * r1]); v = e - a; l = np.linalg.norm(v); v /= l
                u = np.cross([0, 1, 0], v); n = np.linalg.norm(u); u = u / n if n > 1e-6 else np.array([1., 0, 0]); c = v[1]; s = n; K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); Q = I3 + s * K + (1 - c) * K @ K
                L.append((b, (a + e) / 2, (t0, l, t0), Q))
    leg(0, .18, .19, .105, .055); leg(.19, .1, .38, .05, .04); leg(.38, .042, .86, .008, .022)
    L += [(p, (0, .19, 0), (.26, .022, .26)), (p, (0, .38, 0), (.135, .018, .135)), (p, (0, .6, 0), (.05, .01, .05)), (p, (0, .87, 0), (.04, .02, .04)), (b, (0, .94, 0), (.012, .13, .012))]
    for a in (0, 90, 180, 270):                                              # the arches between the feet
        for x, y, t in ((-.085, .125, 38), (0, .152, 0), (.085, .125, -38)): L.append((p, ry(a) @ np.array([x, y, .125]), (.1, .014, .014), ry(a) @ rz(t)))
    parts(sc, name, pos, yaw, h, L, R)
def slot(sc, name, mid, k=1.0, yaw=180, full=1.0, count="", spin=0, bright=False):
    """One slot of the inventory, standing upright, k wide, its face looking along yaw (180 = north, to the camera). full 0..1: the gold block in it. count: the white number."""
    W = ry(-yaw); o = np.array(mid, float); b = lambda n, bl, m, s: sc.box(f"{name}_{n}", bl, o + W @ (np.array(m, float) * k), np.array(s, float) * k, W)
    b("bg", "yellow_terracotta" if bright else "light_gray_concrete", (0, 0, 0), (1, 1, .08)); t = .055
    b("u", "gray_concrete", (0, .5 - t / 2, .03), (1, t, .08)); b("l", "gray_concrete", (.5 - t / 2, 0, .03), (t, 1, .08)); b("d", "white_concrete", (0, -.5 + t / 2, .03), (1, t, .08)); b("r", "white_concrete", (-.5 + t / 2, 0, .03), (t, 1, .08))
    g = .5 * k * full; sc.box(f"{name}_g", "gold_block", o + W @ (np.array([0, 0, .36]) * k), (g, g, g), W @ rx(28) @ ry(45 + spin))
    if count != "" or f"{name}_n" in sc.made: sc.label(f"{name}_n", str(count), o + W @ (np.array([-.27, -.42, .8]) * k), k * 1.25, 1 if count != "" else 0)
def seesaw(sc, name, pos, a, L=9.0, w=2.6, h=1.7):
    """A plank on a stone, its length along x. a = degrees, + means the EAST end (bigger x, LEFT on the picture) is up. Gives place(x, dy): a point on the plank and the plank's turn."""
    o = np.array(pos, float); R = rz(a)
    for i, (s, y) in enumerate(((1.5, 0), (1.05, .55), (.6, 1.1))): sc.box(f"{name}_s{i}", "stone_bricks", o + [0, y + .28, 0], (s, .56, w * .9))
    t = o + [0, h, 0]; sc.box(f"{name}_p", "spruce_planks", t + R @ np.array([0, .12, 0]), (L, .24, w), R)
    return lambda x, dy=0: (t + R @ np.array([x, .24 + dy, 0]), R)
def crack(sc, name, f, at, pos, r=1.6, n=9, seed=3):
    """Dark cracks that run out from pos on the ground from picture `at` on, and stay."""
    q = random.Random(seed); t = out3(f, at, at + 7)
    for i in range(n):
        a = i * 360 / n + q.uniform(-14, 14); l = r * q.uniform(.6, 1.1); R = ry(a); on = l * t
        sc.box(f"{name}{i}", "black_concrete", np.array(pos, float) + R @ np.array([0, .012, on / 2 + .1]), (.09, .02, on) if t > 0 else (0, 0, 0), R)
import random
