"""Nine things that move by themselves in one picture. Modes: frozen (nothing stepped), step (1 tick a picture), run."""
from lib import *
F = lambda i: f"f{i:05d}.png"
A, B = G + 11, G + 6          # the floors of the two upper shelves
SET = [f"fill {X-4} {A-1} 0 {X+4} {A-1} 1 stone", f"fill {X-4} {B-1} 0 {X+4} {B-1} 1 stone",
       f"setblock {X-3} {B} 0 piston[facing=up]", f"setblock {X-3} {B+1} 0 red_concrete",
       f"setblock {X} {B-1} 0 netherrack", f"setblock {X} {B} 0 fire", f"setblock {X+3} {B} 0 campfire",
       f"fill {X-4} {G} -1 {X} {G} 1 glass", f"fill {X-3} {G} 0 {X} {G} 0 air",         # trough for water
       f"fill {X+1} {G} -1 {X+4} {G} -1 glass"]
GO = [f"summon block_display {X-3} {A+1} 0.5 {{Tags:[\"clock_ck\",\"clock_disp\"],block_state:{{id:\"minecraft:red_concrete\"}}}}",
      f"summon item {X+.5} {A+3} 0.5 {{Item:{{id:\"minecraft:diamond\",count:1}},Tags:[\"clock_ck\",\"clock_item\"]}}",
      f"setblock {X-3} {B} 1 redstone_block", f"setblock {X-3} {G} 0 water",
      f"summon pig {X+3.5} {G} 0.5 {{Tags:[\"clock_ck\",\"clock_pig\"],Rotation:[90f,0f]}}"]
TURN = ["data merge entity @e[tag=clock_disp,limit=1] {start_interpolation:0,interpolation_duration:20,transformation:"
        "{translation:[0f,1f,0f],scale:[1f,1f,1f],left_rotation:[0f,0f,0.7071f,0.7071f],right_rotation:[0f,0f,0f,1f]}}"]
PUFF = [f"particle flame {X+3.5} {A+1} 0.5 0.3 0.3 0.1 0.05 20 force"]
Q = ["data get entity @e[tag=clock_item,limit=1] Pos[1]", "data get entity @e[tag=clock_pig,limit=1] Pos[0]"]
def box(x0, x1, y0, y1):       # blocks -> pixels
    s = 68
    return (max(0, int(360 - (x1 - X - .5) * s)), int(360 - (x0 - X - .5) * s), int(640 - (y1 - G - 7) * s), int(640 - (y0 - G - 7) * s))
AREA = {"display": box(X-4, X-1.5, A, A+3.4), "item": box(X-.9, X+1.6, A, A+3.4), "particles": box(X+1.7, X+5, A, A+3.4),
        "piston": box(X-4, X-1.5, B, B+3.5), "fire": box(X-.9, X+1.6, B-.2, B+3.5), "campfire": box(X+1.7, X+5, B, B+3.5),
        "water": box(X-4, X+1, G, G+1), "pig": box(X+1, X+5, G, G+3)}

def go(scene, mode, n=40):
    ff = lambda i, cmd, s: {"cmd": cmd, "settle": s, "file": F(i)}
    if mode == "frozen":        # started with the clock running, then frozen; new things after the freeze
        fr = [{"cmd": GO, "settle": 4}, {"cmd": TURN + PUFF, "settle": 8}, {"cmd": ["tick freeze"], "settle": 10}]
        fr += [ff(i + 1, Q, 7) for i in range(10)]
        fr += [ff(11, [f"summon cow {X+2.5} {G} 0.5", f"summon block_display {X} {A} 0.5 {{block_state:{{id:\"minecraft:red_concrete\"}}}}",
                       f"setblock {X+1} {B} 0 gold_block"] + PUFF, 10), ff(12, ["tick step 1"], 4), ff(13, ["tick step 1"], 4)]
        l, o = film(scene, SET, fr)
    else:
        fr = [{"cmd": ["tick freeze"], "settle": 6}]
        for i in range(n):
            c = GO if i == 0 else TURN if i == 2 else PUFF if i == 4 else []
            fr.append(ff(i + 1, c + Q + (["tick step 1"] if mode == "step" else []), 3))
        l, o = film(scene, SET, fr)
    print("item y", numbers([x for x in l if "Diamond" in x or "Item" in x]))
    print("pig x ", numbers([x for x in l if "Pig" in x]))
    k = len(os.listdir(o)); a = [pic(o, i + 1) for i in range(k)]
    for name, (x0, x1, y0, y1) in AREA.items():
        print(f"{name:10}", [changed(a[i][y0:y1, x0:x1], a[i+1][y0:y1, x0:x1]) for i in range(k - 1)])
    return a, o

if __name__ == "__main__":
    if "twice" not in sys.argv: go("all-frozen", "frozen")
    a, o = go("all-step-1", "step")
    b, p = go("all-step-2", "step")
    print("two runs, pixels that differ, picture by picture")
    for name, (x0, x1, y0, y1) in list(AREA.items()) + [("everything", (0, 720, 0, 1280))]:
        print(f"{name:10}", [changed(u[y0:y1, x0:x1], v[y0:y1, x0:x1]) for u, v in zip(a, b)])
    mc_film.sheet(o, f"{HERE}/all step sheet.png", [1, 4, 6, 10, 20, 40])
    mc_film.sheet(p, f"{HERE}/all step second run sheet.png", [1, 4, 6, 10, 20, 40])
    mc_film.sheet(os.path.join(OUT, "all-frozen"), f"{HERE}/all frozen sheet.png", [1, 5, 10, 11, 12, 13])
    mc_film.video(o, f"{HERE}/all step.mp4", fps=20)      # 1 tick a picture = 20 pictures a second
