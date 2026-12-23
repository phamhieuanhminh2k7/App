"""Five ways to say "this one", 45 frames each, on the middle block of five."""
import sys; sys.path.insert(0, "research/minecraft film/tests/items")
from lib import *
Y = -59.5
cam = mc_film.look((CX, -57.2, 8.5), (CX, -58.9, .5))
X = [CX - 2.4 + 1.2 * k for k in range(5)]
ids = ["iron_ore", "gold_ore", "diamond_ore", "redstone_ore", "coal_ore"]
M = (CX, Y, .5)
c = [box(f"b{k}", ids[k], (X[k], Y, .5), (1, 1, 1), more=",glow_color_override:16776960" if k == 2 else "") for k in range(5)]
c.append(box("shaft", "red_concrete", (CX, 0 - 50, .5), (0, 0, 0)))
c += [box(f"h{i}", "red_concrete", (CX, -50, .5), (0, 0, 0)) for i in range(5)]
R = 20
c += [box(f"r{i}", "yellow_concrete", (CX, Y, 1.15), (0, 0, 0)) for i in range(R)]
c.append(text("cap", "", (CX, -56.4, .5), 1.6, "white", argb(200, 0, 0, 0)))
fr = start(c, cam, wall="light_blue_concrete")
names = ["1 arrow", "2 ring", "3 glow outline", "4 particles", "5 the others go dark"]
for part, nm in enumerate(names):
    for i in range(45):
        t, off = i / 44, min(pop(i / 8), 1.2) * (1 if i < 38 else 1 - ease((i - 37) / 7))
        cmd = [merge("cap", f'text:{{text:"{nm}"}}')] if i == 0 else []
        if part == 0:
            b = -58.6 + .18 * math.sin(i / 45 * 6 * math.pi)
            cmd += [tp("shaft", (CX, b + .85, .5)), merge("shaft", boxtr((.25 * off, .6 * off, .25 * off)))]
            for k in range(5):
                w = (.12 + .16 * k) * off
                cmd += [tp(f"h{k}", (CX, b + .05 + .11 * k, .5)), merge(f"h{k}", boxtr((w, .11 * off, .25 * off)))]
        if part == 1:
            for k in range(R):
                a = 2 * math.pi * k / R + t * 2
                r = .85 + (1 - min(1, i / 8)) * 1.2
                cmd += [tp(f"r{k}", (CX + r * math.cos(a), Y + r * math.sin(a), 1.15)),
                        merge(f"r{k}", boxtr((.2 * off,) * 3, quat((0, 0, 1), math.degrees(a))))]
        if part == 2 and i in (0, 40):
            cmd.append(merge("b2", f"Glowing:{1 if i == 0 else 0}b"))
        if part == 3 and i < 38:
            for k in range(12):
                a = 2 * math.pi * k / 12 + t * 6
                cmd.append(f"particle dust{{color:[1.0,0.9,0.1],scale:1.2}} {CX + .85 * math.cos(a):.3f} {Y + .85 * math.sin(a):.3f} 1.2 0 0 0 0 1 force")
        if part == 4:
            d = ease(i / 10) if i < 34 else 1 - ease((i - 34) / 10)
            for k in (0, 1, 3, 4):
                v = round(15 - 12 * d)
                cmd.append(merge(f"b{k}", f"brightness:{{sky:{v},block:{v}}}"))
            cmd.append(merge("b2", boxtr((1 + .25 * d,) * 3)))
        fr.append({"cmd": cmd, "cam": cam, "settle": 2, "file": "x"})
shoot("4 markers", fr, [10, 25, 55, 70, 110, 155, 165, 205])
