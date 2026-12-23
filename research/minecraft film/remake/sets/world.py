"""The land of the video: one valley with a workshop, a kitchen, a farm, a lake and a smithy. python world.py builds it."""
from kit import *
import stage
from stage import box, clear, terrain, hill_ring, woods, path, tree, ready_house, lamp, build, warm, env
Y = G - 1

def disc(cx, cz, rx, rz, y1, y2, b):
    o = []
    for z in range(-rz, rz + 1):
        w = int(rx * math.sqrt(max(0, 1 - z * z / (rz * rz + .5))) + .5)
        o.append(f"fill {cx - w} {y1} {cz + z} {cx + w} {y2} {cz + z} {b}")
    return o

def workshop():
    o = box(4990, Y, 490, 5010, Y, 505, "grass_block") + box(4990, Y, 503, 5010, Y, 505, "dirt_path") + [f"fill 4999 {Y} 490 5001 {Y} 494 dirt_path"] + [f"fill {x} {Y} {z} {x + 1} {Y} {z + 1} {b}" for x, z, b in
        [(4991 + int(18 * a), 492 + int(12 * c), ("coarse_dirt", "grass_block", "grass_block", "dirt_path")[int(4 * d)]) for a, c, d in (rnd(40 + k, 3) for k in range(26))]]
    o += box(4991, G, 506, 5009, G + 5, 512, "mangrove_planks") + box(4991, G, 506, 5009, G, 512, "stone_bricks")
    for x in (4991, 5009): o.append(f"fill {x} {G} 506 {x} {G + 5} 506 dark_oak_log")
    o += [f"fill 4991 {G + 5} 506 5009 {G + 5} 506 dark_oak_log[axis=x]"]
    for k in range(5): o += [f"fill 4990 {G + 6 + k} {505 + k} 5010 {G + 6 + k} {505 + k} dark_oak_stairs[facing=south]", f"fill 4990 {G + 6 + k} {506 + k} 5010 {G + 6 + k} 512 spruce_planks"]
    o += [f"setblock 4995 {G} 506 iron_door[half=lower,facing=south]", f"setblock 4995 {G + 1} 506 iron_door[half=upper,facing=south]",
          f"setblock 4995 {G + 2} 506 dark_oak_log[axis=x]", f"setblock 4993 {G + 3} 505 wall_torch[facing=north]",
          f"setblock 5000 {G} 498 crafting_table", f"setblock 5008 {G} 504 barrel", f"setblock 5009 {G} 504 barrel", f"setblock 5009 {G + 1} 504 barrel",
          f"setblock 4992 {G} 504 potted_spruce_sapling", f"setblock 5009 {G} 500 stonecutter[facing=west]"]
    return o

def kitchen():
    a, b, n, c, t = 5021, 5035, 450, 462, G + 5
    o = [f"fill {a} {Y} {n} {b} {Y} {c} spruce_planks", f"fill {a} {G} {c} {b} {t} {c} bricks", f"fill {a} {G} {n} {a} {t} {c} bricks",
         f"fill {b} {G} {n} {b} {t} {c} bricks", f"fill {a} {t} {n} {b} {t} {c} spruce_planks", f"fill {a} {G} {c} {b} {G} {c} stone_bricks"]
    for x in (a, a + 5, b - 5, b): o.append(f"fill {x} {G} {c} {x} {t} {c} dark_oak_log")
    for z in (n, n + 4, n + 8): o.append(f"fill {a} {t - 1} {z} {b} {t - 1} {z} dark_oak_log[axis=x]")
    o += [f"fill 5027 {G + 2} {c} 5029 {G + 3} {c} glass", f"fill 5026 {G} 461 5030 {G} 461 spruce_slab[type=top]",
          f"setblock 5026 {G + 1} 461 potted_poppy", f"setblock 5030 {G + 1} 461 lantern",
          f"setblock 5022 {G} 461 smoker[facing=north,lit=true]", f"setblock 5023 {G} 461 crafting_table", f"setblock 5024 {G} 461 barrel[facing=up]",
          f"setblock 5032 {G} 461 water_cauldron[level=3]", f"fill 5033 {G} 461 5034 {G + 2} 461 bookshelf", f"setblock 5034 {G} 458 barrel", f"setblock 5034 {G + 1} 458 barrel",
          f"setblock 5022 {G} 457 bookshelf", f"setblock 5022 {G + 1} 457 lantern",
          f"fill 5027 {G} 456 5029 {G} 457 spruce_slab[type=top]", f"fill 5026 {G} 453 5030 {G} 458 red_carpet replace air"]
    for x, z in ((5024, 454), (5032, 454), (5024, 458), (5032, 458)): o.append(f"setblock {x} {t - 2} {z} lantern[hanging=true]")
    for x, z in ((5028, 455), (5025, 459), (5031, 459)): o.append(f"setblock {x} {t - 1} {z + 1} light[level=15]")
    return o

def farm():
    o = box(4948, Y, 470, 4970, Y, 484, "farmland[moisture=7]") + box(4948, G, 470, 4970, G, 484, "wheat[age=7]")
    o += [f"fill {x} {Y} 470 {x} {Y} 484 water" for x in (4953, 4965)] + [f"fill {x} {G} 470 {x} {G} 484 air" for x in (4953, 4965)]
    o += box(4958, Y, 466, 4960, Y, 484, "dirt_path") + box(4958, G, 466, 4960, G, 484, "air")
    for x1, z1, x2, z2, p in ((4974, 457, 4992, 457, "east=true,west=true"), (4974, 480, 4992, 480, "east=true,west=true"), (4974, 458, 4974, 479, "north=true,south=true"), (4992, 458, 4992, 479, "north=true,south=true")):
        o.append(f"fill {x1} {G} {z1} {x2} {G} {z2} oak_fence[{p}]")
    o += ready_house("stable_1", 4984, 484, "north") + [f"fill 4988 {G} 476 4990 {G + 1} 477 hay_block", f"setblock 4989 {G + 2} 476 hay_block"]
    return o

def lake():
    o = disc(5031, 521, 18, 15, Y, Y, "sand") + disc(5031, 521, 16, 13, Y - 2, Y - 2, "clay") + disc(5031, 521, 16, 13, Y - 1, Y, "water")
    o += [f"fill 5011 {Y} 518 5020 {Y} 521 spruce_planks", f"fill 5011 {G} 518 5020 {G} 521 air"]
    for x, z in ((5020, 517), (5015, 522), (5020, 522)): o += [f"fill {x} {Y - 2} {z} {x} {G} {z} spruce_log"]
    o += [f"setblock 5020 {G + 1} 517 lantern", f"setblock 5015 {G + 1} 522 lantern"]
    for k in range(26):
        a = k * 2.4; x, z = round(5031 + 17.4 * math.cos(a)), round(521 + 14.4 * math.sin(a))
        if x > 5021: o.append(f"execute if block {x} {Y} {z} sand run setblock {x} {G} {z} {'sugar_cane' if k % 3 else 'fern'}")
    for k in range(18):
        r = rnd(300 + k, 2); o.append(f"execute if block {5036 + int(9 * r[0])} {Y} {512 + int(18 * r[1])} water run setblock {5036 + int(9 * r[0])} {G} {512 + int(18 * r[1])} lily_pad")
    return o

def smithy():
    o = disc(4965, 514, 13, 10, Y, Y, "grass_block") + disc(4964, 519, 4, 2, Y, Y, "dirt_path") + disc(4970, 510, 2, 1, Y, Y, "coarse_dirt") + disc(4961, 511, 2, 2, Y, Y, "grass_block")
    o += ready_house("weaponsmith_1", 4963, 526, "north") + ready_house("small_house_4", 4978, 520, "west") + ready_house("library_1", 4974, 536, "north") + ready_house("small_house_2", 4952, 530, "east")
    o += [f"setblock 4959 {G} 518 anvil[facing=east]", f"setblock 4970 {G} 519 grindstone[face=floor,facing=north]"]
    return o

CLEAN = [f"fill 4955 {G} 500 4976 {G} 517 air replace short_grass", f"fill 4988 {G} 490 5010 {G} 505 air replace short_grass"] + [f"fill 4966 {G} 498 4984 {G} 514 air replace {b}" for b in ("short_grass", "poppy", "dandelion", "oxeye_daisy", "cornflower")]
def rest():
    o = path([(5000, 460), (5000, 492)], 3) + path([(4992, 490), (4975, 508)], 3) + path([(5008, 500), (5014, 519)], 3) + path([(5000, 470), (5020, 456)], 3)
    o += ready_house("temple_3", 5006, 530, "west") + ready_house("small_house_3", 4992, 528, "north") + ready_house("medium_house_1", 5012, 480, "west", G - 2) + ready_house("small_house_1", 4990, 538, "north")
    for k, x, z in (("oak", 4986, 498), ("oak", 5014, 494), ("birch", 5013, 507), ("oak", 4984, 514), ("birch", 4972, 487), ("oak", 4996, 480), ("birch", 5006, 484), ("oak", 4954, 508), ("oak", 5020, 542), ("birch", 5000, 545),
                    ("cherry", 5038, 541), ("oak", 5040, 472), ("birch", 5030, 474), ("oak", 4950, 520), ("birch", 4960, 542), ("oak", 4956, 462), ("cherry", 5046, 504), ("fancy_oak", 5022, 488)):
        o += tree(k, x, z)
    o += lamp(4989, 503) + lamp(5011, 503) + lamp(4998, 488) + lamp(4957, 512)
    return o

HILL = hill_ring(X, Z, inner=43, outer=66, high=15)
PADS = ((5016, 440, 5042, 466), (4945, 456, 4994, 488), (4950, 500, 4990, 541), (4984, 528, 5014, 547))      # x1 z1 x2 z2: no hill here
def H(x, z):
    """The hills, but flat where a set stands: a house built in a hill is full of earth and black inside."""
    near = min(math.hypot(max(a - x, 0, x - c), max(b - z, 0, z - d)) for a, b, c, d in PADS)
    return HILL(x, z) * ease(near / 7)
def everything():
    return (clear(X, Z) + terrain(X - 59, Z - 59, X + 59, Z + 59, H) + workshop() + kitchen() + farm() + lake() + smithy() + rest()
            + woods(X, Z, H, ("oak", "birch"), n=46, near=50, far=57)
            + [f"execute if block {x} {Y} {z} grass_block if block {x} {G} {z} air run setblock {x} {G} {z} {b}" for x, z, b in
               [(4942 + int(116 * a), 442 + int(116 * c), "short_grass" if d < .8 else ("poppy", "dandelion", "cornflower", "oxeye_daisy")[int(d * 40) % 4]) for a, c, d in (rnd(900 + k, 3) for k in range(700))]]
            + CLEAN
            + [f"execute positioned {X} {G} {Z} run kill @e[type=item,distance=..90]", f"execute positioned {X} {G} {Z} run kill @e[type=villager,distance=..90]"]
            + [f'summon cow {x} {G} {z} {{NoAI:1b,Silent:1b,Rotation:[{r}f,0f],Tags:["rm_sets_cow"]}}' for x, z, r in ((4980.5, 469.5, 60), (4984.5, 473.5, -30), (4988.5, 467.5, 100), (4978.5, 475.5, -150), (4986.5, 477.5, 10))])

if __name__ == "__main__":
    c = everything(); print(len(c), "commands", mc_film.run([warm(X, Z), {"cmd": ["say SETS-BEGIN world"] + env("noon"), "settle": 5}] + build(c) + [{"cmd": ["say SETS-END world"], "settle": 30}], OUT + " trial", name="sets")); mistakes(["world"])
