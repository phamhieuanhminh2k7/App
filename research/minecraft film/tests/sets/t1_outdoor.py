from common import *
cmds = clear(X, Z) + outdoor(X, Z)
print("commands", len(cmds), "of them hills", len(terrain(X-58, Z-58, X+58, Z+58, hill_ring(X, Z))))
f = [warm(X, Z)] + build(env("noon") + cmds) + [{"settle": 100},
     still((X-1.5, G+1.2, Z-13), (X+0.5, G+3.5, Z+10), 1),
     still((X+0.5, G+26, Z-20), (X+0.5, G, Z+6), 2),
     still((X-14, G+6, Z-16), (X+2, G+2, Z+6), 3),
     still((X+9, G+1.4, Z-6), (X-3, G+2.5, Z+10), 4)]
out, lines = shoot("stage1", f)
mc_film.sheet(out, HERE + "stage first look.png", [1, 2, 3, 4])

# the clip: a low walk toward the house, then a rise that ends looking down on it (4 + 3 seconds)
ease = lambda t: t * t * (3 - 2 * t)
mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
f, n = [warm(X, Z)] + build(env("noon")) + [{"settle": 40}], 0
for i in range(120):
    t = ease(i / 119); n += 1
    f.append(still(mix((X - 1.5, G + 1.1, Z - 20), (X + 0.2, G + 1.5, Z - 1), t), mix((X + 0.5, G + 4, Z + 10), (X + 0.5, G + 3, Z + 10), t), n, 65, 2))
for i in range(90):
    t = ease(i / 89); n += 1
    f.append(still(mix((X + 0.2, G + 1.5, Z - 1), (X - 14, G + 24, Z - 20), t), mix((X + 0.5, G + 3, Z + 10), (X + 0.5, G + 2, Z + 8), t), n, 65, 2))
out, lines = shoot("stage clip", f)
mc_film.video(out, HERE + "stage.mp4")
mc_film.sheet(out, HERE + "stage sheet.png", [1, 60, 120, 150, 180, 210])
