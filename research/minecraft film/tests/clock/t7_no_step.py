"""The clock frozen and never stepped: what does a display still obey? tp, rotate, a new transformation, a new block."""
from lib import *
F = lambda i: f"f{i:05d}.png"
D = "@e[tag=clock_ck,limit=1]"
s = f"summon block_display {X} {G+6} 0 {{Tags:[\"clock_ck\"],block_state:{{id:\"minecraft:red_concrete\"}}}}"
T = lambda n: f"data merge entity {D} {{transformation:{{translation:[0f,{n}f,0f],scale:[2f,2f,2f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}"
steps = [("nothing", []), ("tp", [f"tp {D} {X-2} {G+6} 0"]), ("rotate", [f"rotate {D} 30 0"]), ("transformation", [T(1)]),
         ("one step after", ["tick step 1"]), ("rotate and a step", [f"rotate {D} 60 0", "tick step 1"]), ("block", [f"data merge entity {D} {{block_state:{{id:\"minecraft:gold_block\"}}}}"]), ("one step after", ["tick step 1"])]
l, o = film("no-step", [], [{"cmd": ["tick freeze"], "settle": 10}, {"cmd": [s, "tick step 1"], "settle": 10}] + [{"cmd": c, "settle": 8, "file": F(i + 1)} for i, (n, c) in enumerate(steps)])
for i, (n, c) in enumerate(steps[1:]): print(f"{n:20} pixels changed:", changed(pic(o, i + 1), pic(o, i + 2)))
mc_film.sheet(o, f"{HERE}/no step sheet.png", list(range(1, 9)), 200)
