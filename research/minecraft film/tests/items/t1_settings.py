"""Which display setting looks right from the front (yaw 180 and yaw 0), and the billboard."""
import sys; sys.path.insert(0, "research/minecraft film/tests/items")
from lib import *
rows = [("gui 180", "gui", 180, ""), ("none 180", "none", 180, ""), ("fixed 0", "fixed", 0, ""), ("on_shelf 180", "on_shelf", 180, ""),
        ("gui 0", "gui", 0, ""), ("gui 0 center", "gui", 0, ',billboard:"center"'), ("gui 180 center", "gui", 180, ',billboard:"center"'),
        ("fixed 0 center", "fixed", 0, ',billboard:"center"')]
c = []
for i, (w, x, yaw, more) in enumerate(rows):
    y = CY + 5.2 - i * 1.5
    c.append(text("t", w, (CX - 2.4, y - .1, .5), 1.2, "black"))
    for k, it in enumerate(["diamond_sword", "iron_pickaxe", "crafting_table", "chest"]):
        c.append(item("a", it, (CX - .6 + k * 1.25, y, .5), 1.0, x, yaw=yaw, more=more))
fr = start(c, front(12.5)) + [{"cam": front(12.5), "settle": 3, "file": "x"},
  {"cam": front(11, side=7, up=2), "settle": 5, "file": "x"}]
shoot("1a display settings", fr, [1, 2], video=False)
