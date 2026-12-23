"""Builds the places of the video on the plot (3000, 500): home, farm, kitchen, lake, smithy. Run once."""
import random
from kit import *
import stage
from stage import box, biome, tree, lamp, house, ready_house, terrain, path, room
FX2 = X - 30
def P(dx, dz): return X + dx, Z + dz

def height(px, pz):
    dx, dz = px - X, pz - Z
    a = max(dz - 20, abs(dx) - 47, 0)
    if dz < -22 and abs(dx) < 57: a = 0
    n = (math.sin(px * .13) + math.sin(pz * .17 + 1) + math.sin((px + pz) * .09 + 2)) / 3
    t = clamp(a / 26); return t * t * (3 - 2 * t) * 15 * (.85 + .4 * n)

def lake(dx, dz): return ((dx - 33) / 14.5) ** 2 + ((dz + 3) / 15) ** 2 + .12 * math.sin(dx * .9) + .1 * math.sin(dz * .8)

def make():
    c = stage.clear(X, Z) + terrain(X - 58, Z - 58, X + 58, Z + 58, height)
    # ---- lake
    for dz in range(-22, 17):
        run = [dx for dx in range(14, 54) if lake(dx, dz) < 1.22]; wet = [dx for dx in range(14, 54) if lake(dx, dz) < 1]
        if run: c.append(f"fill {X+run[0]} {G-1} {Z+dz} {X+run[-1]} {G-1} {Z+dz} sand"); c.append(f"fill {X+run[0]} {G} {Z+dz} {X+run[-1]} {G+6} {Z+dz} air")
        if wet: c += [f"fill {X+wet[0]} {G-3} {Z+dz} {X+wet[-1]} {G-3} {Z+dz} sand", f"fill {X+wet[0]} {G-2} {Z+dz} {X+wet[-1]} {G-1} {Z+dz} water"]
    c += [f"fill {X+17} {G-1} {Z-1} {X+27} {G-1} {Z+1} spruce_planks"]                                              # the jetty
    c += [f"fill {X+dx} {G-3} {Z+dz} {X+dx} {G} {Z+dz} spruce_log" for dx in (20, 27) for dz in (-1, 1)]
    c += [f"setblock {X+27} {G+1} {Z+1} lantern"]
    # ---- home: house, yard, crafting table place
    c += path([(X, Z - 12), (X, Z + 7)], 3) + house(X, Z + 8, 11, 7)
    c += [f"fill {X-5} {G} {Z+8} {X+5} {G+3} {Z+8} stone_bricks replace oak_planks", f"setblock {X-1} {G+2} {Z+7} air"]
    c += [f"setblock {X-4} {G} {Z+7} air", f"setblock {X+4} {G} {Z+7} air"]
    c += lamp(X - 7, Z + 6) + lamp(X + 7, Z + 6)
    c += [f"fill {X-13} {G} {Z+9} {X-8} {G} {Z+9} oak_fence[east=true,west=true]", f"fill {X+8} {G} {Z+9} {X+12} {G} {Z+9} oak_fence[east=true,west=true]"]
    # ---- farm: wheat behind, a pen with cows, the stable
    fx, fz = X - 30, Z
    c += [f"fill {fx-14} {G-1} {fz+3} {fx+9} {G-1} {fz+11} farmland[moisture=7]", f"fill {fx-14} {G} {fz+3} {fx+9} {G} {fz+11} wheat[age=7]",
          f"fill {fx-14} {G-1} {fz+7} {fx+9} {G-1} {fz+7} water", f"fill {fx-14} {G} {fz+7} {fx+9} {G} {fz+7} air",
          f"fill {fx-7} {G-1} {fz-7} {fx+7} {G-1} {fz+1} dirt_path"]
    c += ready_house("stable_1", fx - 1, fz + 13, "north")
    c += [f"fill {fx+7} {G} {fz} {fx+7} {G+1} {fz+1} hay_block", f"setblock {fx+6} {G} {fz+1} hay_block", f"setblock {fx-7} {G} {fz+1} hay_block"]
    # ---- smithy yard
    sx, sz = X - 28, Z - 28
    c += ready_house("weaponsmith_1", sx, sz + 2, "north")
    c += [f"fill {sx-9} {G-1} {sz-12} {sx+9} {G-1} {sz-2} gravel", f"fill {sx-6} {G-1} {sz-10} {sx+6} {G-1} {sz-3} stone_bricks",
          f"fill {sx+8} {G} {sz+1} {sx+10} {G+3} {sz+1} stone_bricks", f"setblock {sx+7} {G} {sz-1} anvil", f"fill {sx-9} {G} {sz} {sx-7} {G+1} {sz+1} coal_block",
          f"setblock {sx-6} {G} {sz} stone", f"setblock {sx+8} {G} {sz} barrel"] + lamp(sx + 7, sz - 4)
    # ---- kitchen: open to the north, camera looks in
    kx, kz = X + 18, Z - 44
    c += [f"fill {kx-6} {G-1} {kz-6} {kx+6} {G-1} {kz+5} oak_planks", f"fill {kx-6} {G} {kz-6} {kx+6} {G+5} {kz+5} light_blue_concrete_powder hollow", f"fill {kx-5} {G} {kz-6} {kx+5} {G} {kz+4} air",
          f"fill {kx-5} {G} {kz-6} {kx+5} {G+4} {kz-6} air", f"fill {kx-5} {G-1} {kz-6} {kx+5} {G-1} {kz+4} spruce_planks"]
    for a in range(-5, 6):
        for b in range(-6, 5):
            if (a + b) % 2: c.append(f"setblock {kx+a} {G-1} {kz+b} smooth_quartz")
            else: c.append(f"setblock {kx+a} {G-1} {kz+b} terracotta")
    c += [f"fill {kx-6} {G+5} {kz-6} {kx+6} {G+5} {kz+5} spruce_planks", f"fill {kx-5} {G} {kz+4} {kx-3} {G} {kz+4} barrel", f"setblock {kx-2} {G} {kz+4} furnace[facing=north,lit=true]",
          f"setblock {kx-1} {G} {kz+4} smoker[facing=north,lit=true]", f"setblock {kx} {G} {kz+4} water_cauldron[level=3]", f"fill {kx+1} {G} {kz+4} {kx+2} {G} {kz+4} barrel",
          f"fill {kx+4} {G} {kz+3} {kx+5} {G+2} {kz+4} bookshelf", f"fill {kx-2} {G+2} {kz+5} {kx+1} {G+3} {kz+5} glass",
          f"fill {kx-5} {G+3} {kz+4} {kx-3} {G+3} {kz+4} spruce_trapdoor[half=top,facing=north]", f"setblock {kx-5} {G+1} {kz+4} potted_poppy", f"setblock {kx+2} {G+1} {kz+4} potted_azure_bluet",
          f"setblock {kx-3} {G+1} {kz+4} lantern", f"setblock {kx-3} {G+4} {kz+1} lantern[hanging=true]", f"setblock {kx+3} {G+4} {kz+1} lantern[hanging=true]", f"setblock {kx} {G+4} {kz-3} lantern[hanging=true]"]
    # ---- woods and flowers
    r = random.Random(7); spots = []
    for _ in range(3000):
        if len(spots) >= 62: break
        dx, dz = r.randint(-55, 55), r.randint(-6, 55)
        h = height(X + dx - (X + dx) % 2, Z + dz - (Z + dz) % 2)
        ok = dz > 21 or (abs(dx) > 49)
        if ok and all(math.hypot(dx - a, dz - b) > 6 for a, b in spots):
            spots.append((dx, dz)); c += tree(r.choice(["oak", "birch", "oak", "fancy_oak"]), X + dx, Z + dz, G + int(round(h)))
    for dx, dz, k in ((-12, 14, "oak"), (12, 15, "birch"), (-17, 6, "oak"), (13, 4, "oak"), (-9, 17, "birch"), (18, 17, "oak"), (28, 17, "birch"), (38, 16, "oak"), (-50, -8, "oak"), (-15, -14, "birch"), (-46, -16, "oak"), (-43, 14, "birch")):
        c += tree(k, X + dx, Z + dz)
    for _ in range(330):
        dx, dz = r.randint(-48, 48), r.randint(-24, 40); h = int(round(height(X + dx - (X + dx) % 2, Z + dz - (Z + dz) % 2)))
        b = r.choice(["short_grass"] * 7 + ["poppy", "dandelion", "oxeye_daisy", "cornflower", "azure_bluet"])
        if abs(dx) < 6 and -12 < dz < 8: continue
        c.append(f"execute if block {X+dx} {G+h} {Z+dz} air if block {X+dx} {G+h-1} {Z+dz} grass_block run setblock {X+dx} {G+h} {Z+dz} {b}")
    c += [f"fill {X-9} {G} {Z-24} {X+9} {G} {Z-9} air", f"fill {FX2-6} {G} {Z-10} {FX2+6} {G} {Z-3} air"]           # nothing before the lens
    return c + [f"kill @e[type=item,x={X},y={G},z={Z},distance=..70]"]

if __name__ == "__main__":
    c = make(); print(len(c), "commands")
    looks = [((0, 4, -14), (0, 3, 8)), ((-30, 4, -14), (-30, 1, 5)), ((-28, 4, -46), (-28, 2, -28)), ((18, 2.5, -56), (18, 1.6, -40)), ((30, 5, -24), (30, 0, 0)), ((0, 40, -50), (0, 0, 10))]
    fr = [{"cmd": WORLD + ["say rm_camera-world-A", "time set 6000", f"forceload add {X-58} {Z-58} {X+58} {Z+58}"], "cam": mc_film.look((X, G + 20, Z - 30), (X, G, Z)), "fov": 70, "settle": 100}]
    fr += stage.build(c) + [{"cmd": ["say rm_camera-world-B"], "settle": 60}]
    for i, (e, a) in enumerate(looks, 1):
        fr.append({"cam": mc_film.look((X + e[0], G + e[1], Z + e[2]), (X + a[0], G + a[1], Z + a[2])), "settle": 30, "file": f"f{i:05d}.png"})
    o = OUT + " world"
    print(mc_film.run(fr, o, size=(720, 1280), name="camera"), log_of("rm_camera-world"))
    sheet(o, range(1, 7), OUT + " world.png", w=400, cols=3, bands=False)
