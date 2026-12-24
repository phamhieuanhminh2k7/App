"""A recipe: nine places, items land one by one, then all move into the result. Every frame set by us."""
import sys; sys.path.insert(0, "research/minecraft film/tests/items")
from lib import *
cam = front(8)
P, GY, RY = 1.25, CY + 1.45, CY - 2.7
slot = [(CX + (k % 3 - 1) * P, GY + (1 - k // 3) * P, .5) for k in range(9)]
res = (CX, RY, .5)
c = [box("panel", "light_gray_concrete", (CX, GY, 0), (4.1, 4.1, .2)),
     box("panel", "light_gray_concrete", (CX, RY, 0), (1.9, 1.9, .2)),
     box("shaft", "white_concrete", (CX, GY - 2.65, .1), (.25, .5, .1))]
for i in range(4):
    c.append(box("head", "white_concrete", (CX, GY - 2.9 - i * .1, .1), (.8 - i * .2, .1, .1)))
c += [box("slot", "gray_concrete", (x, y, .08), (1.12, 1.12, .1)) for x, y, _ in slot]
c.append(box("slot", "gray_concrete", (CX, RY, .08), (1.5, 1.5, .1)))
order = [0, 1, 2, 3, 5, 6, 7, 8, 4]
for k in range(9):
    c.append(item(f"s{k}", "apple" if k == 4 else "gold_ingot", slot[k], 0))
c.append(item("res", "golden_apple", res, 0))
fr = start(c, cam)
N, GO, LEN = 170, 85, 26
for i in range(N):
    cmd = []
    for n, k in enumerate(order):
        a = n * 8
        if a <= i <= a + 10:
            cmd.append(merge(f"s{k}", tr(.95 * pop((i - a) / 10))))
        g = GO + n
        if g <= i <= g + LEN:
            t = ease((i - g) / LEN)
            p = mix(slot[k], res, t)
            p[2] += 1.2 * math.sin(math.pi * t) + .01 * n
            cmd.append(tp(f"s{k}", p))
            if i == g + LEN:
                cmd.append(merge(f"s{k}", tr(0)))
    e = GO + 8 + LEN
    if e - 4 <= i <= e + 10:
        cmd.append(merge("res", tr(1.35 * pop((i - e + 4) / 14))))
    if i == e:
        cmd.append(f"particle end_rod {CX} {RY} 0.9 0.2 0.2 0.1 0.08 25 force")
    fr.append({"cmd": cmd, "cam": cam, "settle": 2, "file": "x"})
shoot("2a recipe", fr, [6, 30, 60, 84, 98, 106, 116, 124, 165])
