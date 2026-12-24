"""The one world of the remake (plot middle 4000, 500): village square, house front, kitchen, lake, farm, field.
    python "research/minecraft film/remake/clock/world.py"      builds it and takes stills of every place"""
import sys, math, random
sys.path.insert(0, "tools"); sys.path.insert(0, "research/minecraft film/remake/clock")
from stage import *
from houses import HOUSES
X, Z = 4000, 500
VZ = 516                       # the village square's middle
LAKE = (3974, 470, 17, 12)     # middle and half sizes
KIT = (4040, 498)              # the kitchen: middle of its near wall
FARM = (4030, 468)

def height(x, z):
    e = min(x - (X - 59), (X + 59) - x, z - (Z - 59), (Z + 59) - z)       # how far from the plot's edge
    t = max(0, min(1, (15 - e) / 13))
    n = (math.sin(x * .13) + math.sin(z * .17 + 1) + math.sin((x + z) * .09 + 2)) / 3
    return t * t * (3 - 2 * t) * 12 * (.85 + .4 * n)

def kitchen():
    x, z = KIT; a, b, c, t = x - 6, x + 6, z + 9, G + 5
    o = box(a - 1, G, z - 2, b + 1, t + 6, c + 1, "air")
    o += [f"fill {a} {G-1} {z} {b} {G-1} {c} spruce_planks", f"fill {a} {G} {z} {b} {t} {c} white_terracotta hollow",
          f"fill {a+1} {G} {z+1} {b-1} {t-1} {c-1} air", f"fill {a} {t} {z} {b} {t} {c} spruce_planks",
          f"fill {a} {G} {c} {b} {G} {c} stone_bricks"]
    o += [f"fill {p} {G} {q} {p} {t} {q} oak_log" for p in (a, b) for q in (z, c)]
    o += [f"fill {p} {t-1} {z+1} {p} {t-1} {c-1} oak_log[axis=z]" for p in (x - 3, x + 3)]
    o += [f"fill {x-1} {G+2} {c} {x+2} {G+3} {c} glass", f"fill {b} {G+2} {z+3} {b} {G+3} {z+6} glass",
          # the counter along the back wall
          f"fill {x-5} {G} {c-1} {x-3} {G} {c-1} smooth_stone", f"setblock {x-2} {G} {c-1} furnace[facing=north,lit=true]",
          f"setblock {x-1} {G} {c-1} smoker[facing=north,lit=true]", f"fill {x} {G} {c-1} {x+2} {G} {c-1} smooth_stone",
          f"setblock {x+3} {G} {c-1} barrel[facing=up]", f"setblock {x+4} {G} {c-1} water_cauldron[level=3]", f"setblock {x+5} {G} {c-1} barrel[facing=north]",
          f"setblock {x+5} {G+1} {c-1} barrel[facing=north]", f"setblock {x-5} {G+1} {c-1} potted_red_tulip", f"setblock {x+1} {G+1} {c-1} lantern",
          f"setblock {x-3} {G+1} {c-1} flower_pot", f"fill {x-5} {G+3} {c-1} {x-3} {G+3} {c-1} bookshelf",
          f"setblock {x+4} {G+3} {c-1} spruce_trapdoor[half=bottom,facing=north,open=false]", f"setblock {x+4} {G+4} {c-1} potted_fern",
          f"setblock {x-3} {t-2} {z+5} lantern[hanging=true]", f"setblock {x+3} {t-2} {z+5} lantern[hanging=true]",
          f"setblock {a+1} {G} {c-2} crafting_table", f"setblock {b-1} {G} {c-3} hay_block", f"setblock {b-1} {G} {c-4} composter[level=5]"]
    o += [f"setblock {x+i} {G+4} {z+j} light[level=14]" for i in (-4, 0, 4) for j in (2, 6)]
    # the front, where the door and the button are
    o += [f"fill {a+1} {G+1} {z} {b-1} {t-1} {z} calcite", f"fill {a+1} {G} {z} {b-1} {G} {z} stone_bricks", f"fill {a} {t} {z} {b} {t} {z} stripped_oak_log[axis=x]",
          f"fill {a+1} {G} {z+1} {a+1} {t-1} {c-1} air", f"setblock {x} {G} {z} iron_door[half=lower,facing=south]", f"setblock {x} {G+1} {z} iron_door[half=upper,facing=south]",
          f"fill {x+3} {G+2} {z} {x+4} {G+2} {z} glass", f"fill {x+3} {G+1} {z-1} {x+4} {G+1} {z-1} spruce_trapdoor[half=top,facing=north,open=false]",
          f"setblock {x+3} {G+2} {z-1} potted_red_tulip", f"setblock {x+4} {G+2} {z-1} potted_oxeye_daisy", f"setblock {x+1} {G+3} {z-1} wall_torch[facing=north]",
          f"fill {x} {G-1} {z-4} {x} {G-1} {z-1} dirt_path", f"setblock {x+5} {G} {z-1} barrel[facing=up]", f"setblock {x-5} {G} {z-1} azalea",
          f"fill {a} {G+1} {z+1} {a} {t-1} {c-1} packed_mud replace white_terracotta", f"fill {b} {G+1} {z+1} {b} {t-1} {c-1} packed_mud replace white_terracotta", f"fill {a} {G+1} {c} {b} {t-1} {c} packed_mud replace white_terracotta"]
    o += [f"setblock {a+1} {G} {c-2} crafting_table"]
    # a slanted roof, for the view from outside
    for k in range(6):
        o += [f"fill {a-1} {t+1+k} {z-1+k} {b+1} {t+1+k} {z-1+k} dark_oak_stairs[facing=south]", f"fill {a-1} {t+1+k} {c+1-k} {b+1} {t+1+k} {c+1-k} dark_oak_stairs[facing=north]"]
        if c - k > z + k: o += [f"fill {p} {t+1+k} {z+k} {p} {t+1+k} {c-k} oak_planks" for p in (a, b)]
    return o

def lake():
    cx, cz, rx, rz = LAKE; o = []
    for i in range(-rz - 2, rz + 3):
        for (dx, dz, b, y0, y1) in ((2, 2, "sand", G - 1, G - 1), (0, 0, "water", G - 3, G - 1)):
            u = 1 - (i / (rz + dz)) ** 2
            if u <= 0: continue
            w = int((rx + dx) * math.sqrt(u))
            if b == "water": o.append(f"fill {cx-w-1} {G-4} {cz+i} {cx+w+1} {G-4} {cz+i} sand")
            o.append(f"fill {cx-w} {y0} {cz+i} {cx+w} {y1} {cz+i} {b}")
    # a jetty from the south bank
    o += [f"fill {cx+2} {G} {cz+4} {cx+7} {G} {cz+16} spruce_slab"]
    o += [f"fill {p} {G-3} {q} {p} {G-1} {q} spruce_log" for p in (cx + 2, cx + 7) for q in (cz + 4, cz + 9)]
    o += [f"fill {cx+7} {G+1} {cz+4} {cx+7} {G+1} {cz+4} spruce_fence", f"setblock {cx+7} {G+2} {cz+4} lantern"]
    r = random.Random(3)
    for _ in range(26):
        a = r.random() * 6.28; px, pz = round(cx + (rx + 1.2) * math.cos(a)), round(cz + (rz + 1.2) * math.sin(a))
        o.append(f"execute if block {px} {G-1} {pz} sand run fill {px} {G} {pz} {px} {G+r.randint(0,2)} {pz} sugar_cane")
    for _ in range(14):
        px, pz = cx + r.randint(-rx, rx), cz + r.randint(-rz, rz)
        if abs(px - cx) + abs(pz - cz) > 13: o.append(f"execute if block {px} {G-1} {pz} water run setblock {px} {G} {pz} lily_pad")
    return o

def farm():
    x, z = FARM
    o = [f"fill {x-9} {G-1} {z-3} {x+13} {G-1} {z+13} farmland[moisture=7]", f"fill {x-9} {G} {z-3} {x+13} {G} {z+13} wheat[age=7]"]
    o += [f"fill {x-9} {G-1} {q} {x+13} {G-1} {q} water" for q in (z + 1, z + 9)] + [f"fill {x-9} {G} {q} {x+13} {G} {q} air" for q in (z + 1, z + 9)]
    o += [f"fill {x-3} {G-1} {z-3} {x+3} {G-1} {z+4} dirt_path", f"fill {x-3} {G} {z-3} {x+3} {G} {z+4} air",        # a clearing to act in
          f"setblock {x+7} {G} {z+5} hay_block", f"setblock {x+8} {G} {z+5} hay_block[axis=x]", f"setblock {x+7} {G+1} {z+5} hay_block[axis=z]"]
    # the pasture beside it, west
    o += [f"fill {x-24} {G} {z-8} {x-11} {G} {z-8} oak_fence", f"fill {x-24} {G} {z+9} {x-11} {G} {z+9} oak_fence"]
    return o

def world():
    o = env("noon") + clear(X, Z) + terrain(X - 59, Z - 59, X + 59, Z + 59, height)
    o += lake() + farm() + village(X, VZ) + kitchen() + path([(X, VZ - 24), (X, Z - 22)], 3) + path([(X, Z - 6), (KIT[0], Z - 6)], 3)
    r = random.Random(11); spots = []
    def free(px, pz, d):
        cx, cz, rx, rz = LAKE
        return (((px - cx) / (rx + 5)) ** 2 + ((pz - cz) / (rz + 5)) ** 2 > 1 and not (FARM[0] - 26 < px < FARM[0] + 15 and FARM[1] - 10 < pz < FARM[1] + 16)
                and not (abs(px - KIT[0]) < 12 and KIT[1] - 14 < pz < KIT[1] + 14) and not (abs(px - X) < 28 and pz > VZ - 40)
                and all(math.hypot(px - a, pz - b) > d for a, b in spots))
    for _ in range(6000):
        px, pz = r.randint(X - 56, X + 56), r.randint(Z - 56, Z + 56)
        e = min(px - X + 59, X + 59 - px, pz - Z + 59, Z + 59 - pz)
        if e > 22 or not free(px, pz, 6): continue
        spots.append((px, pz)); o += tree(r.choice(("oak", "birch", "oak")), px, pz, G + int(round(height(px - px % 2, pz - pz % 2))))
        if len(spots) > 70: break
    for _ in range(500):
        px, pz = r.randint(X - 50, X + 50), r.randint(Z - 50, Z + 50); y = G + int(round(height(px - px % 2, pz - pz % 2)))
        o.append(f"execute if block {px} {y} {pz} air if block {px} {y-1} {pz} grass_block run setblock {px} {y} {pz} {r.choice(('short_grass',)*7+('poppy','dandelion','oxeye_daisy'))}")
    return o + [f"execute positioned {X} {G} {Z} run kill @e[type=!player,distance=..85]"]

VIEWS = [((4037, G+2.2, 489), (4039, G+1.5, 498), 60), ((4000, G+30, 445), (4000, G, 510), 80), ((3994, G+3, 500), (4001, G+3, 518), 70), ((4003, G+2.5, 505), (3986, G+2, 508), 60),
         ((4037, G+2.6, 499.6), (4041, G+1.4, 506), 80), ((4038, G+5, 486), (4040, G+4, 500), 70), ((3984, G+3, 456), (3976, G, 474), 70),
         ((4030, G+3, 458), (4030, G+1, 474), 70), ((4012, G+3, 462), (4002, G+4, 486), 70), ((4000, G+70, 499), (4000, G, 500), 75)]
if __name__ == "__main__":
    import mc_film, re, time, os
    LOG = r"C:\Users\Quan\mc-film\mod4\run\logs\latest.log"; OUT = r"C:\Users\Quan\mc-film\out\remake clock stills"
    c = world() if "look" not in sys.argv else []
    fr = [warm(X, Z, 100)] + [{"cmd": ["tick unfreeze", "tick rate 20", f"forceload add {X-59} {Z-59} {X+59} {Z+59}", "say RMCLOCK world"], "settle": 60}] + build(c) + [{"settle": 80}]
    fr += [{"cam": mc_film.look(a, b), "fov": f, "settle": 30, "file": f"f{i+1:05d}.png"} for i, (a, b, f) in enumerate(VIEWS)]
    print(len(c), mc_film.run(fr, OUT, size=(720, 1280), name="clock")); time.sleep(3)
    t = open(LOG, encoding="utf-8", errors="replace").read(); t = t[t.rfind("RMCLOCK world"):]
    bad = [l[45:230] for l in t.splitlines() if re.search("nknown|rror|xpected|not loaded|nvalid|Incorrect|too many", l)]
    print(len(bad), "\n".join(dict.fromkeys(bad[:20])))
    mc_film.sheet(OUT, "research/minecraft film/remake/clock/places.png", range(1, len(VIEWS) + 1), 300)
