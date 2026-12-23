"""Stills of many shots in ONE job, to judge the framing before filming. tries.py [shot names...] [per 3]"""
from shots import *
def tries(names=(), per=3, picks=None):
    fr = [{"cmd": [f"fill {X-9} {G} {Z-24} {X+9} {G} {Z-9} air", f"fill {FX-6} {G} {Z-10} {FX+6} {G} {Z-3} air"], "cam": mc_film.look((X, G+4, Z-14), (X, G, Z)), "settle": 5}]; nums = []
    for name, (a, b, fn, tod) in SHOTS.items():
        if names and not any(name.startswith(w) for w in names): continue
        fs = [f for f in picks if a <= f <= b] if picks else sorted({round(a + (b - a) * (k + .7) / per) for k in range(per)})
        if not fs: continue
        sc = fn.scene(); got = [(f, *reversed((fn(f, sc), sc.take()))) for f in fs]
        fr += [{"cmd": WORLD + [f"time set {tod}"], "cam": got[0][2][0], "fov": got[0][2][1], "settle": 3}, {"cmd": list(sc.made.values()), "settle": 4}, {"cmd": got[0][1], "settle": 12}]
        for f, cmds, (c, fov) in got: fr.append({"cmd": cmds, "cam": c, "fov": fov, "settle": 5, "file": f"f{f:05d}.png"}); nums.append(f)
    fr[0]["cmd"] = [f"say rm_camera-tries-A"] + fr[0]["cmd"]; fr.append({"cmd": [f"kill @e[tag={TAG}]", "time set noon", "say rm_camera-tries-B"], "settle": 2})
    t = time.time(); o = OUT + " try"; print(mc_film.run(fr, o, size=(720, 1280), name="camera"), round(time.time() - t), "s", log_of("rm_camera-tries"))
    for k in range(0, len(nums), 12): sheet(o, nums[k:k+12], OUT + f" try{k//12+1}.png", w=330)
    print(len(nums), "pictures", nums)
if __name__ == "__main__":
    a = sys.argv[1:]; per = 3
    if "per" in a: i = a.index("per"); per = int(a[i+1]); a = a[:i]
    if "at" in a: i = a.index("at"); tries(picks=[int(q) for q in a[i+1].split(",")])
    else: tries(a, per)
