"""Builds places for a scene in a flat Minecraft world, by commands only (Java 26.4.1).

Every function returns a LIST OF COMMANDS; put it in a frame's "cmd". Nothing is sent by this file itself.
x, z = the middle of the stage; G = -60 = the first free layer. The camera is meant to stand at smaller z
and look toward bigger z (south); the house and the hills are on the far side.

    from stage import *
    frames = [warm(5000, 0)] + build(env("noon") + clear(5000, 0) + outdoor(5000, 0)) + [...]
"""
import math

G = -60
LIMIT = 32768                       # blocks one fill / clone may touch


def box(x1, y1, z1, x2, y2, z2, block, mode=""):
    """A fill of any size, cut into pieces under the limit. mode: "", "strict", "hollow", "replace <block>"..."""
    x1, x2 = sorted((x1, x2)); y1, y2 = sorted((y1, y2)); z1, z2 = sorted((z1, z2))
    out, layer = [], (x2 - x1 + 1) * (z2 - z1 + 1)
    if layer > LIMIT:
        m = (x1 + x2) // 2
        return box(x1, y1, z1, m, y2, z2, block, mode) + box(m + 1, y1, z1, x2, y2, z2, block, mode)
    step = LIMIT // layer
    for y in range(y1, y2 + 1, step):
        out.append(f"fill {x1} {y} {z1} {x2} {min(y + step - 1, y2)} {z2} {block} {mode}".strip())
    return out


def warm(x, z, ticks=60, up=8):
    """First frame of every job: bring the camera there and wait, or the commands find no loaded ground."""
    return {"cam": [x + 0.5, G + up, z + 0.5, 0, 20], "fov": 60, "settle": ticks}


def build(cmds, portion=400, settle=3):
    """The commands as frames, some hundreds at a time, so the game never chokes. Add them to the job's frames."""
    return [{"cmd": cmds[i:i + portion], "settle": settle} for i in range(0, len(cmds), portion)]


TIMES = {"morning": 1000, "noon": 6000, "afternoon": 10500, "sunset": 12600, "dusk": 13200, "night": 18000}


def env(time="noon", weather="clear"):
    return ["gamemode spectator @a", "gamerule advance_time false", "gamerule advance_weather false",
            "gamerule spawn_mobs false", f"time set {TIMES.get(time, time)}", f"weather {weather}"]


def clear(x, z, r=59, top=G + 50):
    """The plot back to flat grass: things, blocks, ground, biome."""
    kill = f"execute positioned {x} {G} {z} run kill @e[type=!player,distance=..70]"
    return ([kill] + box(x - r, G, z - r, x + r, top, z + r, "air", "strict")
            + box(x - r, G - 3, z - r, x + r, G - 2, z + r, "dirt", "strict")
            + box(x - r, G - 1, z - r, x + r, G - 1, z + r, "grass_block", "strict")
            + biome(x, z, r, "plains") + [kill])


def ready_house(name, x, z, face="north", y=G - 1):
    """A house of the game's own villages. x, z = its entrance, face = the side the entrance looks to
    (north = toward small z = toward the camera). Names: houses.py."""
    from houses import HOUSES
    side = ["north", "east", "south", "west"]
    size, (ex, ey, ez), way, joints = HOUSES[name]
    turn = (side.index(face) - side.index(way.split("_")[0])) % 4
    spin = lambda a, b: [(a, b), (-b, a), (-a, -b), (b, -a)][turn]
    ax, az = spin(ex, ez)
    ox, oz = x - ax, z - az
    word = ["none", "clockwise_90", "180", "counterclockwise_90"][turn]
    o = [f"place template village/plains/houses/plains_{name} {ox} {y} {oz} {word}"]
    for jx, jy, jz, state in joints:
        for f in side:
            if f"facing={f}" in state:
                state = state.replace(f"facing={f}", f"facing={side[(side.index(f) + turn) % 4]}")
                break
        a, b = spin(jx, jz)
        o.append(f"setblock {ox + a} {y + jy} {oz + b} {state}")
    return o


def village(x, z):
    """A small village square open to the camera, from the game's own houses; about 50 x 45 blocks."""
    o = path([(x, z - 26), (x, z + 12)], 5) + path([(x - 22, z + 10), (x + 22, z + 10)], 3) + path([(x - 12, z - 12), (x - 12, z + 10)], 3) + path([(x + 12, z - 12), (x + 12, z + 10)], 3)
    o += [f"place template village/plains/town_centers/plains_fountain_01 {x - 4} {G - 1} {z - 4}"]
    from houses import FOUNTAIN
    o += [f"setblock {x - 4 + a} {G - 1 + b} {z - 4 + c} {s}" for a, b, c, s in FOUNTAIN]
    for name, dx, dz, face in (("temple_3", 0, 13, "north"), ("small_house_1", -14, 13, "north"), ("library_1", 14, 13, "north"),
                               ("small_house_4", -15, 2, "east"), ("weaponsmith_1", 15, 0, "west"),
                               ("small_house_2", -15, -9, "east"), ("small_house_3", 15, -11, "west")):
        o += ready_house(name, x + dx, z + dz, face)
    o += lamp(x - 4, z + 8) + lamp(x + 4, z + 8) + tree("oak", x - 8, z + 8) + tree("oak", x + 8, z - 14)
    return o


def biome(x, z, r, name, bottom=-64, top=0):
    """fillbiome has the same limit, so it is cut the same way."""
    out = []
    s = 48
    for a in range(x - r, x + r + 1, s):
        for b in range(z - r, z + r + 1, s):
            for y in range(bottom, top, 14):
                out.append(f"fillbiome {a} {y} {b} {min(a + s - 1, x + r)} {min(y + 13, top)} {min(b + s - 1, z + r)} {name}")
    return out


def terrain(x0, z0, x1, z1, height, top="grass_block", cell=2):
    """Hills from a height function height(x, z) -> layers above the ground. Equal cells are joined into boxes."""
    def rects(cells):
        cells, out = set(cells), []
        while cells:
            x, z = min(cells, key=lambda c: (c[1], c[0]))
            w = 1
            while (x + w, z) in cells:
                w += 1
            d = 1
            while all((x + i, z + d) in cells for i in range(w)):
                d += 1
            cells -= {(x + i, z + j) for i in range(w) for j in range(d)}
            out.append((x, z, x + w - 1, z + d - 1))
        return out
    # heights are taken on squares of `cell` blocks: far fewer commands, and it looks like Minecraft's own hills
    g = lambda v: v - v % cell
    h = {(x, z): max(0, int(round(height(g(x), g(z))))) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    out = []
    for y in range(max(h.values())):
        for a, b, c, d in rects([c for c, v in h.items() if v > y]):
            out.append(f"fill {a} {G + y} {b} {c} {G + y} {d} {top} strict")
    return out


def hill_ring(x, z, inner=24, outer=58, high=15):
    """Height function: flat stage in the middle, hills growing toward the edge, open toward small z (the camera)."""
    def height(px, pz):
        dx, dz = px - x, pz - z
        r = math.hypot(dx, dz * 1.1)
        t = max(0, min(1, (r - inner) / (outer - inner - 12)))
        n = (math.sin(px * 0.13) + math.sin(pz * 0.17 + 1) + math.sin((px + pz) * 0.09 + 2)) / 3
        return (t * t * (3 - 2 * t)) * high * (0.8 + 0.35 * n)
    return height


def tree(kind, x, z, y=G):
    """A real tree of the game: oak, birch, spruce, cherry, fancy_oak, dark_oak, acacia, azalea_tree, pale_oak...
    Its shape is random each time."""
    return [f"place feature {kind} {x} {y} {z}"]


def woods(x, z, height, kinds, n=34, near=30, far=54, cell=2, seed=4):
    """Trees and grass on the hills, so the steps do not show. The places are the same every time (seed)."""
    import random
    rnd, o, spots = random.Random(seed), [], []
    for _ in range(4000):
        if len(spots) >= n:
            break
        px, pz = x + rnd.randint(-far, far), z + rnd.randint(-far, far)
        if math.hypot(px - x, pz - z) < near or any(math.hypot(px - a, pz - b) < 7 for a, b in spots):
            continue
        spots.append((px, pz))
        o += tree(rnd.choice(kinds), px, pz, G + int(round(height(px - px % cell, pz - pz % cell))))
    for _ in range(150):
        px, pz = x + rnd.randint(-40, 40), z + rnd.randint(-24, 44)
        y = G + int(round(height(px - px % cell, pz - pz % cell)))
        o.append(f"execute if block {px} {y} {pz} air if block {px} {y - 1} {pz} grass_block run setblock {px} {y} {pz} short_grass")
    return o


def path(points, width=3, block="dirt_path"):
    out = []
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        n = max(abs(bx - ax), abs(bz - az), 1)
        for i in range(n + 1):
            x, z = round(ax + (bx - ax) * i / n), round(az + (bz - az) * i / n)
            w = width // 2
            out.append(f"fill {x - w} {G - 1} {z} {x + w} {G - 1} {z} {block}")
            out.append(f"fill {x - w} {G} {z} {x + w} {G} {z} air")
    return out


def house(x, z, w=9, d=6):
    """A small house whose front looks at the camera (toward small z). x = middle of the front, z = the front wall."""
    a, b, c = x - w // 2, x + w // 2, z + d - 1
    o = [f"fill {a} {G - 1} {z} {b} {G - 1} {c} cobblestone",
         f"fill {a} {G} {z} {b} {G + 3} {c} oak_planks hollow",
         f"fill {a} {G} {z} {b} {G} {z} cobblestone", f"fill {a + 1} {G} {z + 1} {b - 1} {G + 3} {c - 1} air"]
    for px, pz in ((a, z), (b, z), (a, c), (b, c)):
        o.append(f"fill {px} {G} {pz} {px} {G + 3} {pz} oak_log")
    o += [f"setblock {x} {G} {z} oak_door[half=lower,facing=south]", f"setblock {x} {G + 1} {z} oak_door[half=upper,facing=south]"]
    for wx in (a + 2, b - 2):
        o += [f"setblock {wx} {G + 1} {z} glass_pane[east=true,west=true]",
              f"setblock {wx} {G} {z - 1} spruce_trapdoor[half=top,facing=north,open=false]",
              f"setblock {wx} {G + 1} {z - 1} potted_poppy"]
    # roof: stairs climbing from the front and the back to a ridge
    y, f, k = G + 4, z - 1, c + 1
    while f < k:
        o += [f"fill {a - 1} {y} {f} {b + 1} {y} {f} dark_oak_stairs[facing=south]",
              f"fill {a - 1} {y} {k} {b + 1} {y} {k} dark_oak_stairs[facing=north]"]
        if k - f > 1:
            o += [f"fill {a} {y} {f + 1} {a} {y} {k - 1} oak_planks", f"fill {b} {y} {f + 1} {b} {y} {k - 1} oak_planks"]
        y, f, k = y + 1, f + 1, k - 1
    if f == k:
        o.append(f"fill {a - 1} {y} {f} {b + 1} {y} {f} dark_oak_slab")
    o += [f"setblock {x - 1} {G + 2} {z - 1} wall_torch[facing=north]", f"setblock {x + 1} {G + 2} {z - 1} wall_torch[facing=north]",
          f"setblock {x} {G + 3} {z + 2} lantern[hanging=true]"]
    return o


def lamp(x, z):
    return [f"fill {x} {G} {z} {x} {G + 2} {z} spruce_fence", f"setblock {x} {G + 3} {z} lantern"]


def outdoor(x, z, trees=("oak", "birch"), high=15):
    """The whole outdoor stage: hills round it, several grounds, a pond, a path, trees, a house front, lamps."""
    o = terrain(x - 58, z - 58, x + 58, z + 58, hill_ring(x, z, high=high))
    for cx, cz, r, b in ((-8, 2, 3, "coarse_dirt"), (9, -5, 3, "gravel"), (-12, -8, 2, "podzol"), (13, 8, 3, "moss_block")):
        for i in range(-r, r + 1):
            w = int(math.sqrt(r * r - i * i) + 0.4)
            o.append(f"fill {x + cx - w} {G - 1} {z + cz + i} {x + cx + w} {G - 1} {z + cz + i} {b}")
    for i in range(-3, 4):                                          # pond with a sand edge
        w = int(math.sqrt(9 - i * i) + 0.4)
        o.append(f"fill {x + 9 - w - 1} {G - 1} {z + 1 + i} {x + 9 + w + 1} {G - 1} {z + 1 + i} sand")
        if abs(i) < 3:
            o.append(f"fill {x + 9 - w} {G - 1} {z + 1 + i} {x + 9 + w} {G - 1} {z + 1 + i} water")
    o += path([(x, z - 24), (x - 2, z - 8), (x, z + 9)]) + house(x, z + 10)
    A, B = trees
    for k, tx, tz in ((A, -9, 7), (B, 10, 9), (A, -13, -2), (B, 15, -3), (A, -16, 12), (A, 17, 14), (B, -7, 19), (A, 6, 20),
                      (B, -20, 3), (A, 21, 5)):
        o += tree(k, x + tx, z + tz)
    for fx, fz, b in ((-4, 3, "poppy"), (-5, 4, "dandelion"), (3, 5, "cornflower"), (4, 4, "oxeye_daisy"), (-5, -4, "short_grass"),
                      (-4, -5, "short_grass"), (3, -6, "short_grass"), (4, -4, "fern"), (-6, 1, "short_grass"), (4, 7, "azure_bluet"),
                      (-3, 6, "short_grass"), (5, -8, "short_grass"), (-6, -9, "poppy"), (-4, -11, "short_grass"), (3, -12, "dandelion")):
        o.append(f"setblock {x + fx} {G} {z + fz} {b}")
    for i in (-14, -13, -12, -11):
        o.append(f"setblock {x + i + 6} {G} {z + 9} oak_fence[east=true,west=true]")
    o += lamp(x + 3, z + 6) + lamp(x - 5, z - 3)
    return o + woods(x, z, hill_ring(x, z, high=high), trees)


def room(x, z, w=9, d=7, h=4, front=False, roof=True, light="lantern"):
    """A room. x = middle, z = the near wall. front=False leaves the near wall out: the camera sees in like a doll's house."""
    a, b, c = x - w // 2, x + w // 2, z + d - 1
    t = G + h
    o = [f"fill {a} {G - 1} {z} {b} {G - 1} {c} spruce_planks", f"fill {a} {G} {c} {b} {t - 1} {c} oak_planks",
         f"fill {a} {G} {z} {a} {t - 1} {c} oak_planks", f"fill {b} {G} {z} {b} {t - 1} {c} oak_planks"]
    if front:
        o.append(f"fill {a} {G} {z} {b} {t - 1} {z} oak_planks")
    if roof:
        o.append(f"fill {a} {t} {z} {b} {t} {c} spruce_planks")
    for px, pz in ((a, z), (b, z), (a, c), (b, c)):
        o.append(f"fill {px} {G} {pz} {px} {t} {pz} oak_log")
    o += [f"fill {x - 1} {G + 1} {c} {x + 1} {G + 2} {c} glass",                         # window in the back wall
          f"setblock {a + 1} {G} {c - 1} crafting_table", f"setblock {a + 1} {G} {c - 2} furnace[facing=east,lit=true]",
          f"setblock {a + 1} {G} {c - 3} chest[facing=east]",
          f"fill {b - 1} {G} {c - 1} {b - 1} {G + 2} {c - 1} bookshelf", f"setblock {b - 2} {G} {c - 1} bookshelf",
          f"setblock {b - 1} {G} {c - 4} red_bed[part=foot,facing=south]", f"setblock {b - 1} {G} {c - 3} red_bed[part=head,facing=south]",
          f"fill {x - 1} {G} {c - 3} {x + 1} {G} {c - 2} red_carpet",
          f"setblock {b - 2} {G + 1} {c - 1} potted_blue_orchid"]
    if light == "torch":
        o += [f"setblock {x - 2} {G + 2} {c - 1} wall_torch[facing=north]", f"setblock {x + 2} {G + 2} {c - 1} wall_torch[facing=north]"]
    elif light == "lantern":
        o += [f"setblock {a + 1} {G + 1} {c - 1} lantern"]
        if roof:
            o += [f"setblock {x - 2} {t - 1} {c - 3} lantern[hanging=true]", f"setblock {x + 2} {t - 1} {c - 3} lantern[hanging=true]"]
    return o


def nether(x, z, r=20):
    """A corner of the Nether from its own blocks: netherrack ground and back wall, lava, a crimson wood."""
    def h(px, pz):
        n = (math.sin(px * 0.5) + math.sin(pz * 0.4 + px * 0.2)) / 2
        edge = max(abs(px - x) - (r - 7), (pz - z) - (r - 8))
        return 0 if edge < 0 else 2 + edge * 2.6 + n * 2
    o = box(x - r, G - 1, z - r, x + r, G - 1, z + r, "crimson_nylium")
    o += terrain(x - r, z - r, x + r, z + r, h, top="netherrack")
    o += [f"fill {x + 3} {G - 1} {z - 3} {x + 7} {G - 1} {z + 4} lava", f"fill {x + 2} {G - 1} {z - 1} {x + 2} {G - 1} {z + 3} lava",
          f"fill {x - 12} {G - 1} {z - 9} {x - 7} {G - 1} {z - 5} soul_sand", f"setblock {x - 9} {G} {z - 7} soul_fire",
          f"fill {x + 10} {G + 14} {z + 12} {x + 10} {G + 6} {z + 12} glowstone"]
    for tx, tz in ((-7, 3), (-4, 8), (8, 8), (-11, 7), (2, 9), (11, -4)):
        o += [f"setblock {x + tx} {G - 1} {z + tz} crimson_nylium", f"place feature crimson_fungus_planted {x + tx} {G} {z + tz}"]
    for tx, tz in ((-2, 1), (-5, -2), (0, 5), (-3, 4), (1, -5)):
        o.append(f"setblock {x + tx} {G} {z + tz} {'crimson_roots' if tx % 2 else 'crimson_fungus'}")
    return o


def end(x, z, r=20):
    """A piece of the End: end stone, two obsidian towers with a crystal, chorus plants, a bit of city wall."""
    o = box(x - r, G - 1, z - r, x + r, G - 1, z + r, "end_stone")
    o += terrain(x - r, z - r, x + r, z + r, lambda px, pz: max(0, (pz - z - 9) * 0.5 + math.sin(px * 0.4) * 1.2),
                 top="end_stone")
    for tx, tz, t in ((-7, 9, 14), (9, 12, 20)):
        o += [f"fill {x + tx - 1} {G} {z + tz - 1} {x + tx + 1} {G + t} {z + tz + 1} obsidian",
              f"setblock {x + tx} {G + t + 1} {z + tz} bedrock", f"summon end_crystal {x + tx + 0.5} {G + t + 2} {z + tz + 0.5}"]
    for tx, tz in ((-3, 4), (4, 6), (-10, 2), (7, 0)):
        o += tree("chorus_plant", x + tx, z + tz)
    o += [f"fill {x - 1} {G} {z + 7} {x + 1} {G + 4} {z + 7} purpur_block", f"setblock {x} {G + 5} {z + 7} end_rod"]
    return o


def keep(x1, y1, z1, x2, y2, z2, name):
    """Remember a set (at most 48 blocks each way) under a name until the game is closed.
    Bring it back anywhere with bring(name, x, y, z). The memory block stands one below-left of the set."""
    s = f'{{mode:"SAVE",name:"{name}",posX:1,posY:1,posZ:1,sizeX:{x2 - x1 + 1},sizeY:{y2 - y1 + 1},sizeZ:{z2 - z1 + 1},ignoreEntities:0b,showboundingbox:0b}}'
    return [f"setblock {x1 - 1} {y1 - 1} {z1 - 1} structure_block{s}", f"setblock {x1 - 2} {y1 - 1} {z1 - 1} redstone_block",
            f"fill {x1 - 2} {y1 - 1} {z1 - 1} {x1 - 1} {y1 - 1} {z1 - 1} dirt"]              # or its white frame is in the picture


def bring(name, x, y, z):
    return [f"place template {name} {x} {y} {z}"]
