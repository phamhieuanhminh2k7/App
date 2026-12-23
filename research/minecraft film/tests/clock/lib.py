"""Shared by the clock tests. Run every script from the app's folder."""
import os, re, sys, time
sys.path.insert(0, "tools")
import mc_film
import numpy as np
from PIL import Image

X, G = 4000, -60
HERE = "research/minecraft film/tests/clock"
OUT = r"C:\Users\Quan\mc-film\out\clock"
LOG = r"C:\Users\Quan\mc-film\mod\run\logs\latest.log"
CAM = mc_film.look((X + .5, G + 7, -22), (X + .5, G + 7, .5))
CLEAR = [f"execute positioned {X} {G} 0 run kill @e[type=!player,distance=..70]",
         f"fill {X-12} {G} -6 {X+12} {G+16} 6 air"]
START = ["tick unfreeze", "tick rate 20", "time set noon", "weather clear", "gamerule spawn_mobs false",
         "gamerule advance_time false", "gamemode spectator @a"] + CLEAR
WALL = [f"fill {X-8} {G+y} 3 {X+8} {G+y} 3 {'white' if y % 2 else 'light_gray'}_concrete" for y in range(16)]
STOP = ["tick unfreeze", "tick rate 20"]


def film(scene, setup, frames, stop=(), settle=60, size=(720, 1280), cam=CAM, fov=42):
    """Setup, the frames, then the clock put back. -> (word, log lines of the job, seconds, folder)"""
    out = os.path.join(OUT, scene)
    for f in os.listdir(out) if os.path.isdir(out) else []:
        os.remove(os.path.join(out, f))
    fr = [{"cmd": START + WALL + [f"say BEGIN {scene}"] + list(setup), "cam": cam, "fov": fov, "settle": settle}]
    fr += frames
    fr += [{"cmd": [f"say END {scene}"] + list(stop) + STOP + CLEAR, "settle": 3}]
    word = mc_film.run(fr, out, size=size, name="clock")
    time.sleep(.5)
    text = open(LOG, encoding="utf-8", errors="replace").read()
    part = text[text.rfind(f"BEGIN {scene}\n"):]
    end = part.find(f"END {scene}\n")
    lines = part[:end if end > 0 else None].splitlines()
    shots = sorted(f for f in os.listdir(out) if f.endswith(".png"))
    t = [os.path.getmtime(os.path.join(out, f)) for f in shots]
    rate = (len(t) - 1) / (t[-1] - t[0]) if len(t) > 1 else 0
    print(scene, "|", word, "|", len(shots), f"pictures, {rate:.2f} a second")
    return lines, out


def pic(out, i):
    return np.asarray(Image.open(os.path.join(out, f"f{i:05d}.png")).convert("RGB")).astype(int)


def red(a):
    """Middle (x, y) in pixels and size of the red things in a picture."""
    m = (a[..., 0] > 90) & (a[..., 0] > 2 * a[..., 1]) & (a[..., 0] > 2 * a[..., 2])
    y, x = np.nonzero(m)
    return (round(float(x.mean()), 1), round(float(y.mean()), 1), len(x)) if len(x) > 20 else None


def changed(a, b, lim=8):
    d = np.abs(a - b).max(axis=2) > lim
    return int(d.sum())


def numbers(lines, word="entity data"):
    return [float(re.search(r"(-?[\d.]+)d?$", l.strip()).group(1)) for l in lines if word in l and re.search(r"-?[\d.]+d?$", l.strip())]
