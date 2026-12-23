"""An item grows from nothing, turns once, shrinks away: every frame set by us. Four items one after another."""
import sys; sys.path.insert(0, "research/minecraft film/tests/items")
from lib import *
cam = front(6, up=1.2)
items = ["diamond_sword", "golden_apple", "crafting_table", "ender_pearl"]
fr = start([item("big", items[0], (CX, CY, .5), 0.0)], cam)
N = 60
for it in items:
    for i in range(N):
        s = (1.7 if it == 'crafting_table' else 2.4) * (pop(i / 12) if i < 48 else 1 - ease((i - 47) / 12))
        a = 360 * ease((i - 12) / 34)
        cmd = [merge("big", tr(s, rot=quat((0, 1, 0), a)))]
        if i == 0:
            # a block turns badly in "gui" (tilted: its bottom shows from behind); "on_shelf" stands straight
            ctx = "on_shelf" if it == "crafting_table" else "gui"
            cmd.insert(0, merge("big", f'item:{{id:"minecraft:{it}",count:1}},item_display:"{ctx}"'))
        fr.append({"cmd": cmd, "cam": cam, "settle": 2, "file": "x"})
shoot("1b grow turn shrink", fr, [4, 12, 22, 30, 40, 52, 72, 152, 192])
