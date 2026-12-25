"""Wait until the pause menu is gone (one small picture a try), then film again only the shots it spoiled."""
import sys, time; import menu; import shots as Q; from kit import *
def free():
    w = mc_film.run([{"cam": [M_ + .5, G + 6, -20, 0, 20], "fov": 60, "settle": 8, "file": "f00001.png"}], OUT + "/probe", size=(720, 1280), name="ot3", game="mod4", wait=120)
    return w.startswith("done") and not menu.bad([OUT + "/probe/f00001.png"])
M_ = Q.M; t = time.time(); ok = False
while time.time() - t < float(sys.argv[1]):
    if free(): ok = True; break
    time.sleep(25)
print("menu gone" if ok else "menu still open", round(time.time() - t), "s", time.strftime("%H:%M:%S"), flush=True)
if ok:
    for s in Q.SH:
        fs = [f"{OUT}/full/f{f:05d}.png" for f in range(s.a, s.b + 1)]
        if menu.bad(fs):
            film(s); b = menu.bad(fs)
            if b: print(s.__name__, "spoiled again", len(b)); break
