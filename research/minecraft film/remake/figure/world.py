"""The land of the remake: one valley with five places, built once and kept. python world.py"""
from kit import *
sys.path.insert(0, "research/minecraft film/tests/sets")
import stage
from stage import box, path, tree, lamp
X, Z = CX, CZ


def height(px, pz):
    dx, dz = px - X, pz - Z
    r = max(abs(dx) * .97, abs(dz), math.hypot(dx, dz) * .86)
    t = clamp((r - 41) / 14)
    n = (math.sin(px * .13) + math.sin(pz * .17 + 1) + math.sin((px + pz) * .09 + 2)) / 3
    return t * t * (3 - 2 * t) * 15 * (.8 + .35 * n)


def disc(cx, cz, r, block, y=G - 1, wob=1.2):
    o = []
    for i in range(-r - 2, r + 3):
        q = r + wob * math.sin(i * .7)
        if abs(i) < q:
            w = int(math.sqrt(q * q - i * i))
            o.append(f"fill {cx - w} {y} {cz + i} {cx + w} {y} {cz + i} {block}")
    return o


def cmds():
    o = stage.env("noon") + stage.clear(X, Z, 59)
    o += stage.terrain(X - 58, Z - 58, X + 58, Z + 58, height)
    # lake in the west with a jetty
    o += disc(966, 492, 19, "sand") + disc(966, 492, 16, "water") + disc(966, 492, 14, "water", G - 2) + disc(966, 492, 12, "water", G - 3)
    o += [f"fill 976 {G - 1} 491 988 {G - 1} 493 spruce_planks", f"fill 976 {G - 3} 491 976 {G - 2} 491 spruce_log", f"fill 976 {G - 3} 493 976 {G - 2} 493 spruce_log"]
    o += [f"fill 977 {G} 494 977 {G} 494 air"]
    # house in the south, its front to the north
    o += path([(1000, 470), (1000, 511)], 3) + path([(985, 492), (1030, 492)], 3)
    o += stage.house(1000, 512, 13, 7)
    # barn with a big blank wall
    o += [f"fill 1014 {G} 512 1026 {G + 6} 520 spruce_planks", f"fill 1014 {G} 512 1026 {G} 512 cobblestone",
          f"fill 1014 {G} 512 1014 {G + 6} 512 spruce_log", f"fill 1026 {G} 512 1026 {G + 6} 512 spruce_log"]
    for i in range(6):
        o += [f"fill 1013 {G + 7 + i} {511 + i} 1027 {G + 7 + i} {511 + i} dark_oak_stairs[facing=south]", f"fill 1013 {G + 7 + i} {521 - i} 1027 {G + 7 + i} {521 - i} dark_oak_stairs[facing=north]"]
        if i < 5: o += [f"fill 1014 {G + 7 + i} {512 + i} 1026 {G + 7 + i} {520 - i} spruce_planks"]
    # farm in the east
    o += [f"fill 1027 {G - 1} 474 1042 {G - 1} 487 farmland[moisture=7]", f"fill 1027 {G} 474 1042 {G} 487 wheat[age=7]", f"fill 1034 {G - 1} 474 1034 {G - 1} 487 water", f"fill 1034 {G} 474 1034 {G} 487 air"]
    o += [f"fill 1026 {G} 473 1043 {G} 473 oak_fence[east=true,west=true]", f"fill 1043 {G} 474 1043 {G} 487 oak_fence[north=true,south=true]"]
    o += [f"fill 1036 {G} 490 1038 {G + 1} 491 hay_block", f"setblock 1037 {G + 2} 490 hay_block", f"setblock 1035 {G} 491 hay_block[axis=x]"]
    # smithy in the north: a paved yard before a rock face
    o += [f"fill 990 {G - 1} 456 1012 {G - 1} 472 stone_bricks"]
    r = random.Random(3)
    for _ in range(90):
        o.append(f"setblock {r.randint(990, 1012)} {G - 1} {r.randint(456, 472)} {r.choice(['cracked_stone_bricks', 'cobblestone', 'andesite', 'mossy_stone_bricks'])}")
    for i in range(986, 1017):
        for d in range(3):
            h = int(7 + 3 * math.sin(i * .5) + 2 * math.sin(i * 1.3 + 1)) - d * -2
            o.append(f"fill {i} {G} {455 - d} {i} {G + h} {455 - d} stone")
    for _ in range(80):
        o.append(f"setblock {r.randint(986, 1016)} {G + r.randint(0, 7)} 455 {r.choice(['andesite', 'cobblestone', 'coal_ore', 'iron_ore', 'andesite'])} replace")
    o += [f"fill 991 {G} 456 993 {G + 3} 457 bricks", f"fill 992 {G + 4} 456 992 {G + 8} 456 bricks", f"setblock 992 {G} 457 lava", f"setblock 992 {G + 1} 457 air",
          f"setblock 992 {G} 458 iron_bars[east=true,west=true]", f"setblock 995 {G} 457 anvil[facing=north]", f"setblock 1009 {G} 457 blast_furnace[facing=south,lit=true]",
          f"setblock 1010 {G} 457 blast_furnace[facing=south,lit=true]", f"setblock 1008 {G} 457 smithing_table", f"setblock 1011 {G} 458 barrel[facing=up]",
          f"setblock 994 {G + 3} 456 lantern", f"setblock 1009 {G + 1} 457 lantern"]
    # trees and small things
    for k, x, z in (("oak", 988, 514), ("birch", 984, 520), ("oak", 1008, 524), ("fancy_oak", 990, 527), ("oak", 1032, 518), ("birch", 1036, 508), ("oak", 1034, 502),
                    ("birch", 1020, 466), ("oak", 1026, 462), ("oak", 980, 466), ("birch", 976, 470), ("oak", 974, 514), ("birch", 966, 516), ("oak", 1021, 528)):
        o += tree(k, x, z)
    for _ in range(420):
        x, z = r.randint(X - 40, X + 40), r.randint(Z - 40, Z + 40)
        b = r.choice(["short_grass"] * 7 + ["poppy", "dandelion", "oxeye_daisy", "cornflower"])
        o.append(f"execute if block {x} {G} {z} air if block {x} {G - 1} {z} grass_block run setblock {x} {G} {z} {b}")
    for x, z in ((1003, 507), (996, 500), (986, 496), (1014, 508), (1024, 495), (998, 474)): o += lamp(x, z)
    o += stage.woods(X, Z, height, ("oak", "birch"), n=46, near=46, far=57)
    # the west ridge is cut down, so that the sun can be seen going down
    o += box(941, G + 3, 466, 958, G + 45, 518, "air") + [f"fill 941 {G + 2} 466 958 {G + 2} 518 grass_block replace dirt"]
    # clean floors where things are filmed
    for a, b, c, d in ((990, 494, 1008, 511), (1012, 496, 1026, 511), (1010, 474, 1025, 490), (983, 478, 1000, 498)):
        for f in ("short_grass", "poppy", "dandelion", "oxeye_daisy", "cornflower"):
            o.append(f"fill {a} {G} {b} {c} {G} {d} air replace {f}")
    return o


if __name__ == "__main__":
    c = cmds()
    hold = [f"forceload add {X - 60} {Z - 60} {X + 60} {Z + 60}"]
    fr = [{"cam": mc_film.look((X, G + 30, Z - 45), (X, G, Z)), "fov": 70, "cmd": ENV + hold, "settle": 100}] + stage.build(c, 300, 4) + [{"cmd": ["kill @e[type=item,x=1000,y=-60,z=500,distance=..80]"], "settle": 60}]
    v = [((1000, G + 34, 446), (1000, G, 505)), ((1000, G + 2.2, 497), (1000, G + 2, 512)), ((1020, G + 2.2, 499), (1020, G + 3, 512)), ((1014, G + 3, 492), (1034, G + 1, 480)),
         ((990, G + 3, 489), (966, G, 492)), ((1001, G + 3, 472), (1001, G + 3, 456)), ((1000, G + 2, 488), (960, G + 4, 490))]
    for i, (a, b) in enumerate(v):
        f = {"cam": mc_film.look(a, b), "fov": 60, "settle": 40, "file": f"w{i + 1}.png"}
        if i == 6: f["cmd"] = ["time set 12300"]
        fr.append(f)
    print(len(c), "commands")
    send("world", fr, LOOK)      # then run west.py: the later changes
    grid([LOOK + f"/w{i + 1}.png" for i in range(7)], "world.png", 7, 360)
