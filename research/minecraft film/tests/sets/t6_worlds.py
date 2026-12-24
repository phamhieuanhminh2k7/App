from common import *
f = [warm(X, Z)] + build(env("noon"))
n = 0
def view(cmds, c, a, wait=100, fov=65):
    global n; n += 1; f.extend(build(cmds)); f.append(still(c, a, n, fov, wait))
c1, a1 = (X - 1, G + 2, Z - 12), (X + 0.5, G + 4.5, Z + 8)
view(clear(X, Z) + nether(X, Z), c1, a1)                                            # nether blocks, overworld sky
view(biome(X, Z, 59, "crimson_forest") + ["time set 18000"], c1, a1)                # with its biome, midnight
view(["time set 6000"], (X + 10, G + 12, Z - 14), (X, G, Z + 4))
view(["time set 6000"] + clear(X, Z) + end(X, Z), c1, a1)
view(biome(X, Z, 59, "the_end") + ["time set 18000"], c1, a1)
view([], (X + 14, G + 13, Z - 14), (X, G + 3, Z + 6))
out, lines = shoot("worlds", f)
mc_film.sheet(out, HERE + "nether and end sheet.png", range(1, n + 1), 280)
