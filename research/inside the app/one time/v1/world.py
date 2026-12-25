"""The three places of video 1. Run once."""
from kit import *
import stage
from stage import box, tree, lamp, terrain, path, ready_house, hill_ring, woods
FIELD, POND = X + 160, X + 320
def flowers(x, z, r, n, seed, keep=lambda a, b: False):
    import random
    q = random.Random(seed); o = []
    for _ in range(n):
        a, b = q.randint(-r, r), q.randint(-r, r)
        if keep(a, b) or abs(a) < 7 and -13 < b < 6: continue
        o.append(f"execute if block {x+a} {G-1} {z+b} grass_block run setblock {x+a} {G} {z+b} " + q.choice(["short_grass"] * 6 + ["poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet"]))
    return o
def yard():
    h = hill_ring(X, Z, inner=30, outer=58, high=16); c = stage.clear(X, Z) + terrain(X-58, Z-58, X+58, Z+58, h)
    c += path([(X, Z-24), (X-1, Z-6), (X, Z+22)], 5) + path([(X-18, Z+6), (X+18, Z+6)], 3)
    c += ready_house("small_house_1", X-15, Z+8, "north") + ready_house("weaponsmith_1", X+16, Z+8, "north") + ready_house("small_house_2", X-18, Z-7, "east") + ready_house("small_house_3", X+18, Z-8, "west")
    c += lamp(X-6, Z+4) + lamp(X+6, Z+4)
    for k, a, b in (("oak", -9, 12), ("birch", 10, 13), ("oak", -24, 12), ("oak", 25, 14), ("birch", -13, 20), ("oak", 14, 23)): c += tree(k, X+a, Z+b)
    return c + flowers(X, Z, 22, 170, 1) + woods(X, Z, h, ("oak", "birch"))
def field():
    h = hill_ring(FIELD, Z, inner=38, outer=60, high=17); c = stage.clear(FIELD, Z) + terrain(FIELD-58, Z-58, FIELD+58, Z+58, h)
    return c + flowers(FIELD, Z, 36, 420, 2) + woods(FIELD, Z, h, ("spruce", "oak"), near=40, far=56)
def pond():
    x = POND; h = hill_ring(x, Z, inner=26, outer=58, high=15); c = stage.clear(x, Z) + terrain(x-58, Z-58, x+58, Z+58, h)
    for dz in range(-9, 10):
        w = [a for a in range(-4, 20) if ((a-8)/9.5)**2 + (dz/7.5)**2 + .1*math.sin(a) + .1*math.sin(dz*1.3) < 1.0]; e = [a for a in range(-6, 22) if ((a-8)/11)**2 + (dz/9)**2 + .1*math.sin(a) < 1.0]
        if e: c.append(f"fill {x+e[0]} {G-1} {Z+dz} {x+e[-1]} {G-1} {Z+dz} sand")
        if w: c += [f"fill {x+w[0]} {G-3} {Z+dz} {x+w[-1]} {G-3} {Z+dz} sand", f"fill {x+w[0]} {G-2} {Z+dz} {x+w[-1]} {G-1} {Z+dz} water"]
    c += path([(x-28, Z), (x-4, Z)], 3)
    c += [f"fill {x-26} {G} {Z+4} {x-8} {G} {Z+4} oak_fence[east=true,west=true]", f"setblock {x-8} {G+1} {Z+4} lantern", f"setblock {x-18} {G+1} {Z+4} lantern"]
    for k, a, b in (("oak", -14, 9), ("cherry", -6, 11), ("cherry", 9, 13), ("birch", 20, 9), ("cherry", 23, -2), ("oak", -22, 10)): c += tree(k, x+a, Z+b)
    c += [f"setblock {x+a} {G} {Z+b} sugar_cane" for a, b in ((-2, 5), (18, 5), (16, 7), (1, 7))] 
    return c + flowers(x, Z, 24, 200, 3, lambda a, b: -6 < a < 22 and abs(b) < 10 or abs(b) < 2) + woods(x, Z, h, ("cherry", "birch"))
if __name__ == "__main__":
    fr = []
    for x, c, look_ in ((X, yard(), (X+.5, G+1.4, Z)), (FIELD, field(), (FIELD+.5, G+1.4, Z)), (POND, pond(), (POND+6, G+.2, Z))):
        fr += [stage.warm(x, Z, 80)] + stage.build(stage.env("noon") + c) + [{"settle": 60}]
        for i, (e, a) in enumerate((((x+.5, G+2, Z-13), look_), ((x+.5, G+9, Z-20), (x+.5, G, Z+4)), ((x-7, G+1.2, Z-5), (x+3, G+2, Z+4)))):
            n = len([q for q in fr if "file" in q]) + 1; fr.append({"cam": mc_film.look(e, a), "fov": 55, "settle": 8, "file": f"f{n:05d}.png"})
    print(mc_film.run(fr, OUT + " world", size=(720, 1280), name="ot1w", game=GAME, wait=400)); sheet(OUT + " world", range(1, 10), sys.argv[1], w=260, cols=9, bands=False)
