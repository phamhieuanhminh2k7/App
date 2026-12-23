import os, sys, time, re
sys.path.insert(0, "tools"); sys.path.insert(0, "research/minecraft film/tests/sets")
import mc_film
from mc_film import look
from stage import *
HERE = "research/minecraft film/tests/sets/"
OUT = r"C:\Users\Quan\mc-film\out\sets" + "\\"
LOG = r"C:\Users\Quan\mc-film\mod\run\logs\latest.log"
X, Z = 5000, 0
END = {"cmd": ["time set noon", "weather clear", "effect clear @a"], "settle": 2}      # leave the world as found

def shoot(name, frames, size=(720, 1280)):
    """Send a job, print how long it took and what the game complained about."""
    out = OUT + name
    if os.path.isdir(out):
        for f in os.listdir(out): os.remove(os.path.join(out, f))
    a, b = f"SETS-BEGIN-{name}-{os.getpid()}", f"SETS-END-{name}-{os.getpid()}"
    frames = [dict(frames[0], cmd=[f"say {a}"] + frames[0].get("cmd", []))] + frames[1:] + [END, {"cmd": [f"say {b}"], "settle": 2}]
    t = time.time(); w = mc_film.run(frames, out, size=size, name="sets")
    print(name, w, round(time.time() - t, 1), "s with the wait in the line")
    time.sleep(4)                                                        # the log is written a little late
    text = open(LOG, encoding="utf-8", errors="replace").read()
    lines = text[text.rfind(a):text.rfind(b)].splitlines() if a in text else []
    bad = [l[11:200] for l in lines if not re.search(r"Successfully filled|Changed the block|Rotated|Placed|Set the time|Killed|Gamerule|Summoned|biome entries|game mode|weather|Changing", l)]
    print("\n".join(dict.fromkeys(bad[:25])))
    return out, lines

def pic(n): return f"f{n:05d}.png"
def still(cam, at, n, fov=60, settle=10, cmd=()): return {"cmd": list(cmd), "cam": look(cam, at), "fov": fov, "settle": settle, "file": pic(n)}
