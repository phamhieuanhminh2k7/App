"""Shared by the figure tests. Run every script from the app's folder."""
import sys; sys.path.insert(0, "tools")
import os, math, re, glob
import mc_film
G = -60                         # first free layer
X, Z = 1000, 0                  # the plot's middle
OUT = os.path.join(mc_film.HOME, "out", "figure")
HERE = "research/minecraft film/tests/figure/"
LOG = os.path.join(mc_film.HOME, "mod", "run", "logs", "latest.log")

START = ["tick unfreeze", "tick rate 20", "gamemode spectator @a", "time set noon", "weather clear",
         "gamerule spawn_mobs false", "gamerule advance_time false",
         f"execute positioned {X} {G} {Z} run kill @e[type=!player,distance=..70]"]
CLEAN = [f"fill {X-20} {G} {Z-20} {X+20} {G+9} {Z+20} air",
         f"fill {X-20} {G-1} {Z-20} {X+20} {G-1} {Z+20} grass_block"]
# The mod's settle counts the game window's ticks, not the server's: go to the plot first and wait, then build.
GO = {"cam": mc_film.look((X + .5, G + 3, -9), (X + .5, G + 1, .5)), "fov": 60, "settle": 100}


def setup(more=()):
    """The first frames of every job: go there, set the world, clear the plot, then put `more` in."""
    return [dict(GO, cmd=START[:7]), {"cmd": START[7:] + CLEAN, "settle": 30}, {"cmd": list(more), "settle": 40}]


END = {"cmd": ["tick unfreeze", "tick rate 20"], "settle": 2}


def shoot(name, frames, picks=None, size=(720, 1280), fps=30, clip=True):
    out = os.path.join(OUT, name)
    for f in glob.glob(os.path.join(out, "*.png")):
        os.remove(f)
    at = os.path.getsize(LOG)
    print(name, mc_film.run(frames, out, size=size, name="figure"))
    with open(LOG, encoding="utf-8", errors="replace") as f:
        f.seek(at)
        new = f.read().splitlines()
    seen = {}
    for l in new:
        if "Server thread" not in l or "were filled" in l or "Successfully filled" in l:
            continue
        l = re.sub(r"^\[[\d:]+\] ", "", l)
        l = re.sub(r"-?\d+(\.\d+)?", "#", l)
        seen[l] = seen.get(l, 0) + 1
    for l, n in list(seen.items())[:40]:
        print(f"  {n:4d} {l[:260]}")
    n = len(glob.glob(os.path.join(out, "f*.png")))
    if clip:
        mc_film.video(out, HERE + name + ".mp4", fps)
    picks = picks or [1 + round(i * (n - 1) / 5) for i in range(6)]
    mc_film.sheet(out, HERE + name + " sheet.png", picks)
    import shutil
    os.makedirs(OUT + "/sheets", exist_ok=True)
    shutil.copy(HERE + name + " sheet.png", OUT + "/sheets/" + name + ".png")   # a path without accents, to look at
    return out
