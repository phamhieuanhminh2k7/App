"""One falling block as a clip of 30 pictures a second, four ways. The curve in the picture is compared with real falling."""
from lib import *
import subprocess
F = lambda i: f"f{i:05d}.png"
H = 13
S = f"summon falling_block {X+.5} {G+H} 0.5 {{BlockState:{{id:\"minecraft:red_concrete\"}},Time:1,Tags:[\"clock_ck\"]}}"
def real(t):                    # height after t game ticks (t may be a part of a tick: straight line between two ticks)
    y, v, k = float(G + H), 0., 0
    while k + 1 <= t: v -= .04; y += v; v *= .98; k += 1
    return max(G, y + (v - .04) * (t - k))
def report(name, o, ticks):
    n = len(os.listdir(o)); got = []
    for i in range(n):
        q = red(pic(o, i + 1)); got.append(None if not q else G + 7 + (640 - q[1]) / 68.2 - .5)
    err = [abs(g - real(ticks(i))) for i, g in enumerate(got) if g is not None]
    step = [round(a - b, 2) for a, b in zip(got, got[1:]) if a is not None and b is not None]
    print(name, "off from real falling: middle", round(float(np.median(err)), 3), "worst", round(max(err), 3), "blocks")
    print("   moved per picture:", step)

def share():                    # 2 ticks for 3 pictures: steps 1,1,0
    fr = [{"cmd": ["tick rate 5", "tick freeze"], "settle": 10}, {"cmd": [S], "settle": 25}]   # summoned in a frame of its own
    for i in range(48):
        fr.append({"cmd": (["tick step 1"] if i % 3 else []), "settle": 6, "file": F(i + 1)})
    l, o = film("clip-share", [], fr)
    report("share 2 for 3", o, lambda i: (i // 3) * 2 + i % 3)
    mc_film.video(o, f"{HERE}/fall share.mp4"); mc_film.sheet(o, f"{HERE}/fall share sheet.png", [1, 10, 20, 30, 40, 48], 240)
def one():                      # 1 tick a picture, played at 20 a second, then blended up to 30
    fr = [{"cmd": ["tick rate 5", "tick freeze"], "settle": 10}, {"cmd": [S], "settle": 25}]   # summoned in a frame of its own
    for i in range(32):
        fr.append({"cmd": ["tick step 1"], "settle": 6, "file": F(i + 1)})
    l, o = film("clip-one", [], fr)
    report("1 tick a picture (20 a second)", o, lambda i: i + 1)
    r = os.path.join(OUT, "clip-between"); os.makedirs(r, exist_ok=True)
    [os.remove(os.path.join(r, f)) for f in os.listdir(r)]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", os.path.join(o, "f%05d.png"), "-vf",
                    "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1", os.path.join(r, "f%05d.png")], check=True)
    report("the same, in-between pictures made by ffmpeg", r, lambda i: 1 + i * 2 / 3)
    mc_film.video(r, f"{HERE}/fall between.mp4"); mc_film.sheet(r, f"{HERE}/fall between sheet.png", [2, 11, 20, 30, 35, 40], 240)
def slowed():                   # the entity itself, put on the right height for every picture, one tick stepped each time
    fr = [{"cmd": ["tick freeze"], "settle": 6}]
    s = S.replace("Time:1", "Time:1,NoGravity:1b")
    for i in range(48):
        y = real(i * 2 / 3)
        if y <= G: c = ["kill @e[tag=clock_ck]", f"setblock {X} {G} 0 red_concrete"] if y <= G else []
        else: c = [s] if i == 0 else [f"tp @e[tag=clock_ck,limit=1] {X+.5} {y:.4f} 0.5"]
        fr.append({"cmd": c + ["tick step 1"], "settle": 3, "file": F(i + 1)})
    l, o = film("clip-tp-entity", [], fr)
    report("real falling block, put in place each picture", o, lambda i: i * 2 / 3)
def display():                  # a display block, put in place each picture
    fr = [{"cmd": ["tick freeze"], "settle": 6}]
    for i in range(48):
        y = real(i * 2 / 3)
        c = [f"summon block_display {X} {y:.4f} 0 {{Tags:[\"clock_ck\"],block_state:{{id:\"minecraft:red_concrete\"}}}}"] if i == 0 else [f"tp @e[tag=clock_ck,limit=1] {X} {y:.4f} 0"]
        fr.append({"cmd": c + ["tick step 1"], "settle": 3, "file": F(i + 1)})
    l, o = film("clip-tp-display", [], fr)
    report("display block, put in place each picture", o, lambda i: i * 2 / 3)
    mc_film.video(o, f"{HERE}/fall display.mp4"); mc_film.sheet(o, f"{HERE}/fall display sheet.png", [1, 10, 20, 30, 40, 48], 240)
if __name__ == "__main__":
    for w in sys.argv[1:] or ["share", "one", "slowed", "display"]: globals()[w]()
