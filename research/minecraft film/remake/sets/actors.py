"""The figure with the half-slab head, and the things with their true sizes."""
from kit import *

BODY, LIMB, HEAD = "smooth_stone", "light_gray_concrete_powder", "smooth_stone_slab[type=bottom]"

def figure(s, n, pos, yaw=0, head=(0, 0), arms=(0, 0), out_=(4, 4), legs=(0, 0), lean=0, roll=0, hold=None, off=None, sit=False, hurt=False, scale=1.0, shadow=True, tint=None):
    """yaw 0 looks to +z, 180 to -z. arms / legs: degrees forward (right, left); out_: degrees to the side.
    hold / off: function(matrix of the hand) that draws what is held."""
    b, l, h = (tint or BODY, LIMB, HEAD) if not hurt else ("red_terracotta", "red_terracotta", "red_sandstone_slab[type=bottom]")
    root = T(*pos) @ R("y", yaw) @ R("x", lean) @ R("z", roll) @ S(scale)          # after yaw: +z ahead, +x = its LEFT hand
    if sit: legs = (82, 82); root = root @ T(0, -0.62, 0)
    def part(k, b, m, w, hh, d): s.block(f"{n}_{k}", b, m @ S(w, hh, d) @ T(-.5, -.5, -.5))
    part("body", b, root @ T(0, 1.125, 0), .5, .75, .25)
    s.block(f"{n}_head", h, root @ T(0, 1.5, 0) @ R("y", head[0]) @ R("x", head[1]) @ S(.66) @ T(-.5, 0, -.5))
    for k, sx, a, o in (("ar", -1, arms[0], out_[0]), ("al", 1, arms[1], out_[1])):
        j = root @ T(sx * .375, 1.44, 0) @ R("z", sx * o) @ R("x", -a)
        part(k, l, j @ T(0, -.315, 0), .245, .75, .245)
        f = hold if sx < 0 else off
        if f: f(j @ T(0, -.62, .06))
    for k, sx, a in (("lr", -1, legs[0]), ("ll", 1, legs[1])):
        part(k, l, root @ T(sx * .125, .75, 0) @ R("x", -a) @ T(0, -.375, 0), .248, .75, .248)
    if shadow: s.shadow(f"{n}_sh", (pos[0], G + .02 if not sit else pos[1], pos[2]), .5 * scale)

def walk(k, amp=38, speed=.33): a = amp * math.sin(k * speed); return (a, -a), (-a * .8, a * .8)      # legs, arms

# ---- true sizes, in blocks (1 block = 1 metre). The sums are in SHOTS.md
BUTTON = 4096 / 48                                       # 85.33 buttons in a block
BIG_BUTTON = BUTTON ** (1 / 3)                           # x 4.40
BIG_CAKE = (3.09 / (14 * 14 * 8 / 4096)) ** (1 / 3)      # x 2.01
BIG_BOAT = (5 / (2652 / 4096)) ** (1 / 3)                # x 1.98
BIG_SHIELD = ((6 + 1 / 9) / (336 / 4096)) ** (1 / 3)     # x 4.21
AXE = 16 * (4 / 60) ** (1 / 3)                           # the axe picture's side: 6.49 (0.85 in the hand)
STICK = 16 * (.5 / 37) ** (1 / 3)                        # 3.81
INGOT = 16 * (1 / 9 / 135) ** (1 / 3)                    # 1.50

def button(s, n, at, k=1.0, face=0, press=0.0, rot=None):
    """A button on a wall that looks to -z. at = middle of its back, k = times game size."""
    s.block(n, "oak_button[face=wall,facing=north,powered=false]", T(*at) @ (np.eye(4) if rot is None else rot) @ S(k, k, k * (1 - .5 * press)) @ T(-.5, -.5, -1))

def cake(s, n, at, k=1.0, rot=None):
    s.block(n, "cake", T(*at) @ (np.eye(4) if rot is None else rot) @ S(k) @ T(-.5, 0, -.5))

def boat(s, n, at, k=1.0, yaw=0, roll=0, row=0.0):
    """The game's boat from its own measures (pixels); at = middle of its bottom; its nose looks to +x."""
    root = T(*at) @ R("y", yaw) @ R("z", roll) @ S(k / 16)
    P = "oak_planks"
    for q, mid, size in (("f", (0, 1.5, 0), (28, 3, 16)), ("r", (0, 6, -9), (28, 6, 2)), ("l", (0, 6, 9), (28, 6, 2)), ("a", (15, 6, 0), (2, 6, 16)), ("b", (-15, 6, 0), (2, 6, 18))):
        s.block(f"{n}{q}", "stripped_oak_wood" if q == "f" else P, root @ T(*mid) @ S(*size) @ T(-.5, -.5, -.5))
    for q, sz in (("p", 1), ("q", -1)):
        j = root @ T(1, 9.6, sz * 9) @ R("y", 18 * math.sin(row) * sz) @ R("x", sz * (30 + 9 * math.cos(row)))
        s.block(f"{n}{q}1", P, j @ T(0, 0, sz * 4) @ S(1.6, 1.6, 18) @ T(-.5, -.5, -.5))
        s.block(f"{n}{q}2", P, j @ T(0, 0, sz * 13) @ S(1.2, 6, 7) @ T(-.5, -.5, -.5))

def shield(s, n, m, k=1.0):
    """The game's shield: front to +z of m, upright, its middle at m."""
    s.item(n, "shield", m @ S(k) @ R("y", 180) @ T(-.5, .5, -.4))   # the game puts it beside its own middle (t_shield.py)

def axe(s, n, m, side=.85):
    """Stone axe; m = where the hand holds it: the handle's lower part at m, the head up along +y, the blade to +z."""
    s.item(n, "stone_axe", m @ S(side) @ R("y", -90) @ R("z", -45) @ T(-.28, .28, 0))

def debris(s, n, b, at, i0, count=16, size=.22, power=.16, seed=1, ground=G):
    """Pieces that fly off and fall, by the game's own fall: speed - 0.04 a tick."""
    i = s.i - i0
    if i < 0: return
    for k in range(count):
        r = rnd(seed * 100 + k, 6); a = r[0] * 6.283; v = power * (.5 + r[1]); sz = size * (.5 + r[2])
        y = at[1] + (.18 + .3 * r[3]) * i * power / .16 - .02 * i * i; land = max(y, ground + sz / 2); f = i if y > ground + sz / 2 else min(i, 26)
        s.cube(f"{n}{k}", b, (at[0] + math.cos(a) * v * f, land, at[2] + math.sin(a) * v * f), sz, R("y", 300 * r[4] + f * 9) @ R("x", f * 14 * r[5]))
