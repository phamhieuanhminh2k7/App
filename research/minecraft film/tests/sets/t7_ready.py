from common import *
f = [warm(X, Z)] + build(env("noon") + clear(X, Z)) + [{"settle": 60}]
n = 0
def view(cmds, c, a, wait, fov=65):
    global n; n += 1; f.extend(build(cmds)); f.append(still(c, a, n, fov, wait))
c, a = (X - 22, G + 16, Z - 24), (X, G + 2, Z)
V = "minecraft:village/plains/"
view([f"place jigsaw {V}town_centers minecraft:bottom 3 {X} {G} {Z}"], c, a, 2)      # a village, held inside the plot
for w in (4, 14, 40, 100): view([], c, a, w)                                        # 6, 20, 60, 160 ticks after
view([], (X + 0.5, G + 60, Z - 50), (X, G, Z), 40, 70)
view([], (X - 8, G + 1.6, Z - 12), (X + 4, G + 3, Z + 6), 40, 70)
view(clear(X, Z) + [f"place template {V}houses/plains_small_house_1 {X-12} {G-1} {Z}", f"place template {V}houses/plains_library_1 {X} {G-1} {Z}",
                    f"place template {V}houses/plains_small_house_4 {X-12} {G-1} {Z+16} 180"], (X - 4, G + 5, Z - 14), (X, G + 2, Z + 6), 60)
view(clear(X, Z) + [f"place structure desert_pyramid {X} {G} {Z}"], (X - 22, G + 12, Z - 26), (X + 6, G + 4, Z + 6), 60)
view(clear(X, Z) + [f"place structure pillager_outpost {X} {G} {Z}"], (X - 20, G + 14, Z - 26), (X + 2, G + 8, Z + 2), 60)
view(clear(X, Z) + [f"place structure igloo {X} {G} {Z}"], (X - 6, G + 5, Z - 12), (X + 3, G + 1, Z + 3), 60)
view(clear(X, Z) + [f"place structure swamp_hut {X} {G} {Z}"], (X - 6, G + 5, Z - 12), (X + 3, G + 3, Z + 3), 60)
view(clear(X, Z), c, a, 60)
out, lines = shoot("ready", f)
print("\n".join(l[11:170] for l in lines if re.search("jigsaw|emplate|tructure|Failed", l)))
mc_film.sheet(out, HERE + "village appearing sheet.png", [1, 2, 3, 4, 5, 6, 7], 260)
mc_film.sheet(out, HERE + "ready made places sheet.png", range(8, n + 1), 280)
