"""Things made of several parts, and the sums of their real sizes (see SHOTS.md)."""
from kit import *
# --- sizes. Volumes in pixels of the game's own models (16 pixels = 1 block = 1 metre)
BUTTON = (4096 / (6 * 4 * 2)) ** (1 / 3)                       # 1 block of planks into 1 button: 4.40 times
CAKE = ((3 + 50 / 770 + .02) / (.875 * .875 * .5)) ** (1 / 3)   # 3 m3 milk + 50 kg wheat + sugar and egg: 2.0 times
HULL = 28*16*3 + 18*6*2 + 16*6*2 + 2*28*6*2 + 2*(2*2*18 + 1*6*7)
BOAT = (5 * 4096 / HULL) ** (1 / 3)                             # 5 blocks: about 2 times
SHIELD = ((6 + 1 / 9) * 4096 / (12*22*1 + 2*6*6)) ** (1 / 3)     # 6 blocks + 1/9 iron block: 4.2 times
AXE = (4 * 4096 / 60) ** (1 / 3)                                # 3 stone + 2 sticks of half a block; the axe picture has 60 pixels, 1/16 thick: 6.49 times

PARTS = [("bot", (0, 1.5, 0), (28, 3, 16)), ("s1", (0, 6, 9), (28, 6, 2)), ("s2", (0, 6, -9), (28, 6, 2)),
         ("bk", (-15, 6, 0), (2, 6, 18)), ("fr", (15, 6, 0), (2, 6, 16))]
def boat(s, n):
    for p, _, _ in PARTS: s.block(n + p, "oak_planks" if p != "bot" else "spruce_planks")
    for p in ("o1", "o2"): s.block(n + p, "oak_planks"); s.block(n + p + "b", "oak_planks")
def put_boat(s, n, at, k=1.0, yaw=0, tip=0, nod=0, oar=0):
    """at = the middle of its underside. yaw 0: its nose to the east (+x)."""
    q = qm(ry(yaw), rz(nod), rx(tip)); u = k / 16
    for p, m, z in PARTS:
        s.put(n + p, add(at, mul(rot(q, m), u)), tuple(c * u * (.998 if p in ("bk", "fr") else 1) for c in z), q)
    for p, d in (("o1", 1), ("o2", -1)):
        o = qm(q, rx(28 * d), ry(d * (12 + oar)))
        b = add(at, mul(rot(q, (-1, 10, 9.5 * d)), u))
        s.put(n + p, add(b, mul(rot(o, (0, 0, 3 * d)), u)), (2 * u, 2 * u, 18 * u), o)
        s.put(n + p + "b", add(b, mul(rot(o, (0, 0, 12.5 * d)), u)), (1 * u, 6 * u, 7 * u), o)
    return q
def seat(at, k, yaw, x, z, tip=0, nod=0):
    q = qm(ry(yaw), rz(nod), rx(tip))
    return add(at, mul(rot(q, (x, 3, z)), k / 16))
def hold_axe(s, tag, hand, sc, turn=0):
    """In a fist: the shaft across the arm, the blade forward."""
    p, q = hand
    s.spr(tag, p, sc, qm(q, rx(90), rz(turn), ry(-90), rz(-45)), (-.27, -.33, 0))
if __name__ == "__main__":
    print("button x%.2f -> %.2f x %.2f x %.2f m" % (BUTTON, *(BUTTON * p / 16 for p in (6, 4, 2))))
    print("cake x%.2f -> %.2f wide, %.2f high" % (CAKE, CAKE * .875, CAKE * .5))
    print("boat x%.2f -> %.2f long (game %.2f), %.2f wide" % (BOAT, BOAT * 32 / 16, 2, BOAT * 20 / 16))
    print("shield x%.2f -> %.2f x %.2f m" % (SHIELD, SHIELD * .75, SHIELD * 22 / 16))
    print("axe x%.2f -> %.2f m from end to end, %.2f thick" % (AXE, AXE * math.hypot(12, 14) / 16, AXE / 16))
