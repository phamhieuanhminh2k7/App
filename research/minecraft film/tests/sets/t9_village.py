from common import *
# the village square with hills and woods round it: a walk in, then a whole day in 3 seconds, then rain begins
h = hill_ring(X, Z, inner=30, high=13)
f = [warm(X, Z)] + build(env("noon") + clear(X, Z) + terrain(X - 58, Z - 58, X + 58, Z + 58, h) + village(X, Z)
     + woods(X, Z, h, ("oak", "birch"), near=34)) + [{"settle": 60}]
n = 0
ease = lambda t: t * t * (3 - 2 * t)
mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
for i in range(90):
    n += 1; t = ease(i / 89); f.append(still(mix((X - 9, G + 14, Z - 32), (X - 5, G + 2, Z - 13), t), mix((X, G, Z), (X + 1, G + 3, Z + 10), t), n, 68, 2))
cam, at = (X - 5, G + 2, Z - 13), (X + 1, G + 3, Z + 10)
for i in range(90):
    n += 1; f.append(still(cam, at, n, 68, 2, [f"time set {6000 + round(12000 * i / 89)}"]))
f.append({"cmd": ["time set 6000", "weather rain"], "settle": 2})
for i in range(60):
    n += 1; f.append(still(cam, at, n, 68, 2))
out, lines = shoot("village", f)
print("failed:", sum("Failed to place feature" in l for l in lines))
mc_film.video(out, HERE + "village day and rain.mp4")
mc_film.sheet(out, HERE + "village day and rain sheet.png", [1, 45, 90, 130, 150, 180, 185, 240], 280)
# a closed room at midnight: nothing, night vision, an invisible light; each alone
eye, far = (X - 2.5, G + 1.9, Z + 1.3), (X + 1.8, G + 1.0, Z + 6)
bare = clear(X, Z) + room(X, Z, front=True, light="none") + [f"setblock {X - 3} {G} {Z + 4} furnace[facing=east,lit=false]"]
f = [warm(X, Z)] + build(env("night") + bare) + [{"settle": 40},
     still(eye, far, 1, 80, 30), still(eye, far, 2, 80, 30, ["effect give @a night_vision infinite 0 true"]),
     still(eye, far, 3, 80, 30, ["effect clear @a", f"setblock {X} {G + 3} {Z + 2} light[level=15]"]),
     still(eye, far, 4, 80, 30, [f"setblock {X} {G + 3} {Z + 2} light[level=8]"])] + build(clear(X, Z))
out, lines = shoot("room night", f)
mc_film.sheet(out, HERE + "room night sheet.png", [1, 2, 3, 4], 300)
