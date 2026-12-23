"""tick rate, tick step with a big number, tick sprint; and TNT as a clip, twice."""
from lib import *
F = lambda i: f"f{i:05d}.png"
S = f"summon falling_block {X+.5} {G+13} 0.5 {{BlockState:{{id:\"minecraft:red_concrete\"}},Time:1,Tags:[\"clock_ck\"]}}"
Q = ["data get entity @e[tag=clock_ck,limit=1] Pos[1]", "time query gametime"]
def ys(o): return [None if not q else round(G + 7 + (640 - q[1]) / 68.2 - .5, 2) for q in (red(pic(o, i + 1)) for i in range(len(os.listdir(o))))]
def show(l, o):
    print("  game time:", [int(m) for m in re.findall(r"game time is (\d+)", "\n".join(x for x in l if "Server thread" in x))])
    print("  server y :", [round(v, 2) for v in numbers([x for x in l if "Server thread" in x])]); print("  picture y:", ys(o))
    for x in l:
        if re.search(r"rror|nvalid|ncorrect|sprint|Sprint|Unable|only|frozen", x): print("  log:", x[33:160])

def rate():
    for r in (5, 100):
        show(*film(f"rate-{r}", [], [{"cmd": ([S] if i == 0 else []) + Q + ([f"tick rate {r}"] if i == 0 else []), "settle": 2, "file": F(i + 1)} for i in range(12 if r < 20 else 8)]))
def rate_step():     # does a high rate make stepping cheaper?
    show(*film("rate-100-step", ["tick rate 100"], [{"cmd": ["tick freeze"], "settle": 6}] +
         [{"cmd": ([S] if i == 0 else []) + Q + ["tick step 1"], "settle": 2, "file": F(i + 1)} for i in range(20)]))
def big():           # one step of 10: too early a picture, then late enough; then a sprint while frozen
    fr = [{"cmd": ["tick freeze"], "settle": 6}, {"cmd": [S, "tick step 10"], "settle": 3, "file": F(1)}, {"cmd": Q, "settle": 12, "file": F(2)},
          {"cmd": ["tick step 10"], "settle": 14, "file": F(3)}, {"cmd": Q, "settle": 4, "file": F(4)},
          {"cmd": ["kill @e[tag=clock_ck]", "tick step 1"], "settle": 6}, {"cmd": [S, "tick sprint 15"], "settle": 20, "file": F(5)}, {"cmd": Q, "settle": 4, "file": F(6)},
          {"cmd": ["tick step 1"], "settle": 6, "file": F(7)}, {"cmd": Q, "settle": 4, "file": F(8)}]
    show(*film("big", [], fr))
FLOOR = [f"fill {X-8} {G-1} -5 {X+8} {G-1} 5 obsidian", f"fill {X-1} {G} 0 {X+1} {G+2} 2 bricks", f"fill {X-1} {G} -1 {X+1} {G} -1 oak_planks"]
BACK = [f"fill {X-12} {G-1} -8 {X+12} {G-1} 8 grass_block", f"fill {X-12} {G-4} -8 {X+12} {G-2} 8 dirt"]
def tnt(k):
    fr = [{"cmd": ["tick rate 5", "tick freeze"], "settle": 10}]
    for i in range(90):
        fr.append({"cmd": ([f"summon tnt {X+.5} {G+3} 0.5 {{fuse:30,Tags:[\"clock_ck\"]}}"] if i == 0 else []) + (["tick step 1"] if i % 3 else []), "settle": 6, "file": F(i + 1)})
    l, o = film(f"tnt-{k}", FLOOR, fr, stop=BACK, cam=mc_film.look((X + 5, G + 5, -13), (X + .5, G + 2.5, .5)), fov=50)
    return o
def boom():
    o, p = tnt(1), tnt(2)
    print("  two runs, pixels that differ:", [changed(pic(o, i), pic(p, i)) for i in range(1, 91, 4)])
    print("  picture to picture:", [changed(pic(o, i), pic(o, i + 1)) for i in range(1, 90)])
    mc_film.video(o, f"{HERE}/tnt.mp4"); mc_film.sheet(o, f"{HERE}/tnt sheet.png", [1, 20, 44, 47, 50, 56, 70, 90], 240)
    mc_film.sheet(p, f"{HERE}/tnt second run sheet.png", [1, 20, 44, 47, 50, 56, 70, 90], 240)
if __name__ == "__main__":
    for w in sys.argv[1:] or ["rate", "rate_step", "big", "boom"]: globals()[w]()
