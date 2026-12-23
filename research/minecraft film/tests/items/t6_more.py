"""4b: a REAL block at night lights up (a bright copy laid over it), beside a real lamp switched on.
2c: how late is a picture? A cube steps right each picture, with settle 2, 3, 4, 6."""
import sys; sys.path.insert(0, "research/minecraft film/tests/items")
from lib import *
from PIL import Image
def real():
    cam = mc_film.look((CX, -57.2, 7), (CX, -58.6, .5))
    ids = ["stone", "iron_ore", "diamond_ore", "redstone_lamp", "stone"]
    c = ["time set midnight"] + [f"setblock {MX-2+k} -60 0 {b}" for k, b in enumerate(ids)]
    c += [box("lit", "diamond_ore", (CX, -59.5, .5), (0, 0, 0), more=",glow_color_override:65535"),
          item("g", "crafting_table", (CX - 1.2, -57, .5), 1.2, "gui", rot=quat((0, 1, 0), 180), more=',billboard:"center"'),
          item("g2", "iron_pickaxe", (CX + 1.2, -57, .5), 1.2, "gui", rot=quat((0, 1, 0), 180), more=',billboard:"center"')]
    fr = start(c, cam)
    for i in range(75):
        cmd = []
        if 10 <= i <= 60:
            v = round(15 * math.sin(math.pi * (i - 10) / 50) ** .5)
            cmd = [merge("lit", f"brightness:{{sky:{v},block:{v}}},{boxtr((1.004,) * 3 if i < 60 else (0,) * 3)},Glowing:{int(20 <= i < 50)}b")]
        if i in (30, 55):
            cmd.append(f"setblock {MX+1} -60 0 redstone_lamp[lit={'true' if i == 30 else 'false'}]")
        a = math.radians(-25 + 50 * i / 74)
        fr.append({"cmd": cmd, "cam": mc_film.look((CX + 7 * math.sin(a), -57.2, 7 * math.cos(a)), (CX, -58.6, .5)), "settle": 2, "file": "x"})
    fr.append({"cmd": ["time set noon"], "settle": 2})
    shoot("4b a real block lights up", fr, [1, 14, 25, 35, 45, 58, 74])
def late():
    cam = front(8)
    fr = start([box("q", "white_concrete", (CX - 2, CY, .5), (.5, .5, .5))], cam, wall="black_concrete")
    S, n = [2, 3, 4, 6], 12
    for s in S:
        for i in range(n):
            fr.append({"cmd": [tp("q", (CX - 2 + 4 * i / (n - 1), CY, .5))], "cam": cam, "settle": s, "file": "x"})
    shoot("2c how late", fr, [2, 14, 26, 38], video=False)
    for j, s in enumerate(S):
        got = []
        for i in range(n):
            im = Image.open(OUT + f"2c how late\\f{j * n + i + 1:05d}.png").convert("RGB")
            v = [max(im.getpixel((x, 640))) for x in range(720)]
            xs = [x for x in range(720) if v[x] > max(v) - 8]
            got.append(round((sum(xs) / len(xs) - 105) / 509 * (n - 1), 1))
        print("settle", s, "place shown (should be 0..11):", got)
{"real": real, "late": late}[sys.argv[1]]()
