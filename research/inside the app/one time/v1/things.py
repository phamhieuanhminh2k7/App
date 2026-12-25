"""The things of the video and their real sizes (the sums stand in SHOTS.md)."""
import random
from kit import *
px = 1 / 16
BUTTON = np.array([6, 2, 4]) * px;            BUTTON_K = (4096 / 48) ** (1 / 3)              # 4.40 : 1.65 x 1.10 x 0.55 m
CAKE = np.array([14, 8, 14]) * px;            CAKE_K = ((3 + 1 / 3) / (14 * 8 * 14 / 4096)) ** (1 / 3)   # 2.06 : 1.80 m
BOAT_K = (5 / (2652 / 4096)) ** (1 / 3)                                                      # 1.98 : 4.0 m
SHIELD_K = ((6 + 1 / 9) / (336 / 4096)) ** (1 / 3)                                           # 4.21 : 5.8 m
AXE_K = (4 / (60 / 4096)) ** (1 / 3)                                                         # 6.49 : 7.0 m along the handle
FLOOR = 'face:"floor",facing:"north"'
WALL = rx(90)                                                                                 # a button on a wall that looks north
SHIELD_OFF = np.array([.5, -.5, .406])                        # measured: where the plate hangs from the item's middle
WY = G - .11                                                                                  # the water

def button(sc, name, mid, k=1.0, R=WALL): sc.box(name, "oak_button", mid, BUTTON * k, R, FLOOR)
def cake(sc, name, bottom, k=1.0, R=I3, squash=1.0):
    s = CAKE * np.array([k / math.sqrt(squash), k * squash, k / math.sqrt(squash)])
    sc.box(name, "cake", np.array(bottom) + R @ np.array([0, s[1] / 2, 0]), s, R)
def shield(sc, name, mid, k=1.0, R=I3): sc.item(name, "shield", np.array(mid) - R @ (SHIELD_OFF * k), k, R)
def axe(sc, name, grip, k=1.0, R=I3, what="stone_axe"):
    """grip = the lower end of the handle. Upright: the handle stands up (local +y), the blade to local +x or -x."""
    # in the picture of the item the handle runs from (2.5,14.5) to (11,2) px; turn it upright
    T = R @ rz(AXE_TURN); end = np.array(AXE_END) * k
    sc.item(name, what, np.array(grip) - T @ end, k, T)
AXE_TURN, AXE_END = -34, (5.3 * px, -6.3 * px, 0)

def boat(sc, name, pos, yaw=0, k=1.0, row=0, tilt=0, roll=0, oars=True):
    """The game's boat out of planks: 32 x 20 pixels, its underside at `pos`. Its length runs along the yaw."""
    W = ry(-yaw) @ rx(tilt) @ rz(roll); u = px * k; o = np.array(pos, float)
    def b(n, block, mid, size, R=I3): sc.box(f"{name}_{n}", block, o + W @ (np.array(mid) * u), np.array(size) * u, W @ R)
    for i, z in ((0, -7), (1, 7)): b(f"b{i}", "oak_planks", (0, 1.5, z), (16, 3, 14))
    for s in (-1, 1):
        for i, z in ((0, -7), (1, 7)): b(f"s{s}{i}", "oak_slab", (s * 9, 5, z), (2, 6, 14))
    b("e0", "spruce_slab", (0, 5, -15), (18, 6, 2)); b("e1", "spruce_slab", (0, 5, 15), (18, 6, 2))
    b("t0", "stripped_oak_log", (0, 5.6, -6), (16, .9, 3.4))
    if oars:
        for s in (-1, 1):
            R = ry(s * (90 + 22 * math.sin(row))) @ rx(24 + 9 * math.cos(row))
            c = np.array([s * 9.5, 8.6, 2.5])
            b(f"o{s}", "stripped_spruce_log", c + R @ np.array([0, 0, 3.5]), (1.3, 1.3, 17), R)
            b(f"p{s}", "spruce_planks", c + R @ np.array([0, 0, 14]), (1, 4.4, 6), R)
    return lambda x, y, z: o + W @ (np.array([x, y, z], float) * u)          # a place inside, in the boat's pixels

def pieces():
    """One block cut into buttons: 84 whole ones and a last cube. (middle in the block 0..1, turn)."""
    a = []; B = np.array([[0,0,1],[1,0,0],[0,1,0]], float)
    for x in range(2):
        for y in range(4):
            for z in range(8): a.append(((x*6+3, y*4+2, z*2+1), rx(90)))
    for y in range(2):
        for z in range(8): a.append(((14, y*6+3, z*2+1), B))
    for y in range(2):
        for z in range(2): a.append(((14, 12+y*2+1, z*6+3), ry(90)))
    return [(np.array(m) * px, R) for m, R in a]

def burst(sc, name, f, at, pos, blocks, n=22, speed=.16, size=.13, life=22, up=1.0, seed=1, floor=G):
    """Splinters that fly from pos at picture `at`, fall and shrink away."""
    r = random.Random(seed); t = f - at
    for i in range(n):
        a, v, w, s = r.uniform(0, 6.283), r.uniform(.35, 1) * speed, r.uniform(.4, 1.2) * speed * up, r.uniform(.5, 1.2) * size
        sp, b = r.uniform(-25, 25), blocks[i % len(blocks)]
        if t < 0 or t > life: q, k = np.array(pos, float), 0
        else:
            q = np.array(pos) + np.array([math.cos(a) * v * t, w * t - .011 * t * t, math.sin(a) * v * t]); k = s * (1 - (t / life) ** 3)
            q[1] = max(q[1], floor + k / 2)
        sc.box(f"{name}{i}", b, q, (k, k, k), ry(sp * t) @ rx(sp * t * .7))

def ring(sc, name, f, at, pos, block="coarse_dirt", n=18, r1=2.2, size=.22, life=16):
    size *= .75
    """Dust that runs out along the ground from a heavy landing."""
    t = (f - at) / life
    for i in range(n):
        a = i * 6.283 / n + .3 * (i % 3); ok = 0 <= t <= 1
        d = r1 * (1 - (1 - clamp(t)) ** 2) * (.8 + .25 * (i % 2)); k = size * (1 - clamp(t) ** 2) * (.7 + .5 * (i % 3) / 2) if ok else 0
        sc.box(f"{name}{i}", block, (pos[0] + math.cos(a) * d, pos[1] + k / 2 + .25 * clamp(t), pos[2] + math.sin(a) * d), (k, k, k), ry(40 * i))
