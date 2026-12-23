"""Which order of commands shows every step in its own picture? A red box is moved 0.1 a picture by its transformation; its place is measured."""
from kit import *
from PIL import Image
C = cam((5000, G + 40, 480), (5000, G + 40, 490), .5, 60); N = 40; o = OUT + " lag"
def job(name, freeze, per, settle):
    x = lambda i: -2 + .1 * i
    mv = lambda i: f'data merge entity @e[tag=rm_sets_l,limit=1] {{transformation:{{translation:[{x(i):.3f}f,0f,0f],scale:[1f,1f,1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}'
    fr = [{"cmd": ["tick unfreeze", "tick rate 20", "gamemode spectator @a", f"kill {ALL}"], "cam": C, "fov": 60, "settle": 20},
          {"cmd": [f'summon block_display 5000 {G + 40} 490 {{Tags:["rm_sets","rm_sets_l"],block_state:{{id:"minecraft:red_concrete"}},brightness:{{sky:15,block:15}},{mv(0).split("{", 1)[1][:-1]}}}'], "settle": 30}]
    if freeze: fr.append({"cmd": ["tick freeze"], "settle": 6})
    for i in range(N):
        f = f"{name}{i:03d}.png"
        if per == "two": fr += [{"cmd": [mv(i)], "settle": 1}, {"cmd": ["tick step 1"], "settle": settle, "file": f}]
        elif per == "one": fr.append({"cmd": [mv(i), "tick step 1"], "settle": settle, "file": f})
        else: fr.append({"cmd": [mv(i)], "settle": settle, "file": f})
    fr.append({"cmd": ["tick unfreeze", f"kill {ALL}"], "settle": 2}); t = time.time(); w = mc_film.run(fr, o, size=(720, 1280), name="sets"); dt = time.time() - t; e = []
    for i in range(N):
        a = np.asarray(Image.open(f"{o}\\{name}{i:03d}.png").convert("RGB")).astype(int); m = (a[..., 0] > a[..., 1] + 60) & (a[..., 0] > a[..., 2] + 60); e.append(np.where(m)[1].mean() if m.any() else -1)
    st = -np.diff(e); print(name, w, f"{N / dt:.1f} pictures/s", "steps", np.round(st, 1).tolist())
for a in (("A", 1, "one", 3), ("B", 1, "one", 5), ("C", 1, "two", 2), ("D", 1, "two", 3), ("E", 0, "run", 2), ("F", 0, "run", 3)): job(*a)
