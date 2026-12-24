from common import *
import statistics
from PIL import Image
cam, at = (X - 1.5, G + 1.4, Z - 13), (X + 0.5, G + 4, Z + 10)
f = [warm(X, Z), {"cmd": env("noon"), "cam": look(cam, at), "fov": 65, "settle": 100}]
n = 0; info = []
def burst(tag, cmd, waits):
    """the change, then pictures at growing times after it"""
    global n
    t = 0
    for w in waits:
        n += 1; info.append((tag, n, w))
        f.append({"cmd": cmd if t == 0 else [], "cam": look(cam, at), "settle": w - t, "file": pic(n)}); t = w
W = [2, 4, 6, 10, 20, 40, 80]
burst("noon to midnight", ["time set 18000"], W)
burst("midnight to sunset", ["time set 12600"], W)
burst("sunset to morning", ["time set 1000"], W)
burst("clear to rain", ["time set 6000", "weather rain"], [2, 10, 20, 40, 60, 80, 100, 120, 160])
burst("rain to thunder", ["weather thunder"], [2, 40, 80, 120, 160])
burst("thunder to clear", ["weather clear"], [2, 20, 40, 60, 80, 100, 120, 160])
stills = {}
for tag, cmd in (("noon", ["time set 6000", "weather clear"]), ("sunset", ["time set 12600"]), ("dusk", ["time set 13200"]), ("night", ["time set 18000"]),
                 ("rain", ["time set 6000", "weather rain"]), ("rain night", ["time set 18000"])):
    n += 1; stills[tag] = n
    f.append(still(cam, at, n, 65, 170, cmd))
# sunset seen on the sky: look west
n += 1; stills["sunset west"] = n
f.append(still((X + 14, G + 2, Z - 6), (X - 10, G + 8, Z - 4), n, 65, 170, ["weather clear", "time set 12600"]))
out, lines = shoot("time", f)
m = lambda k: round(statistics.mean(Image.open(out + "\\" + pic(k)).convert("L").resize((36, 64)).getdata()), 1)
for tag, k, w in info: print(f"{tag:20s} +{w:3d} ticks  brightness {m(k)}")
print(stills)
mc_film.sheet(out, HERE + "time and weather sheet.png", list(stills.values()))
