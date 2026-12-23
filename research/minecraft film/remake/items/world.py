"""Builds the place all shots are filmed in: a valley between hills, a house (NW), a farm (NE), a lake (SW), a quarry with a smithy (SE)."""
import sys; sys.path.insert(0, "research/minecraft film/remake/items")
from kit import *
R = 60
def noise(x, z, s, k):
    x0, z0 = math.floor(x / s), math.floor(z / s); a, b = x / s - x0, z / s - z0
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda i, j: rnd("n", k, x0 + i, z0 + j)
    return lerp(lerp(g(0, 0), g(1, 0), a), lerp(g(0, 1), g(1, 1), a), b)
LAKE = (-26, 27, 18, 14)
def lake(x, z): return ((x - LAKE[0]) / LAKE[2]) ** 2 + ((z - LAKE[1]) / LAKE[3]) ** 2 + .25 * (noise(x, z, 6, 9) - .5)
def height(x, z):
    """Top layer over the flat ground (0 = the flat ground itself)."""
    r = max(abs(x), abs(z)) * .6 + math.hypot(x, z) * .4
    h = max(0, (r - 43) / 14) ** 1.3 * 13 * (.65 + .7 * noise(x, z, 14, 1)) + max(0, r - 42) * .12 * noise(x, z, 5, 2)
    if x > 12 and z > 12:                                   # the quarry's cliff comes nearer, in steps
        d = max(x - 41, z - 43)
        if d > 0: h = max(h, 4 * math.floor(d / 3 + 1.5 * noise(x, z, 7, 3)) + 2)
    return int(min(h, 24))
def stone(x, z): return x > 12 and z > 12
def at(x, y, z): return f"{OX + x} {OY + y} {OZ + z}"
def land():
    c = []
    for z in range(-R, R + 1):
        x = -R
        while x <= R:
            k = (height(x, z), stone(x, z), lake(x, z) < 1)
            x2 = x
            while x2 < R and (height(x2 + 1, z), stone(x2 + 1, z), lake(x2 + 1, z) < 1) == k: x2 += 1
            h, st, lk = k
            if lk:
                c += [f"fill {at(x, -3, z)} {at(x2, -3, z)} sand", f"fill {at(x, -2, z)} {at(x2, -1, z)} water"]
            elif st:
                c.append(f"fill {at(x, -2, z)} {at(x2, h - 1, z)} stone")
            elif h:
                c += [f"fill {at(x, -2, z)} {at(x2, h - 2, z)} moss_block", f"fill {at(x, h - 1, z)} {at(x2, h - 1, z)} {'moss_block' if h > 1 else 'grass_block'}"]
            x = x2 + 1
    for x in range(-R, R + 1):                             # what grows and lies about
        for z in range(-R, R + 1):
            h, q = height(x, z), rnd("p", x, z)
            if lake(x, z) < 1: continue
            if lake(x, z) < 1.18 and not stone(x, z): c.append(f"setblock {at(x, -1, z)} {'sand' if q < .7 else 'grass_block'}"); continue
            if stone(x, z):
                b = "cobblestone" if q < .16 else "andesite" if q < .3 else "gravel" if q < .36 and h == 0 else "coal_ore" if q > .985 and h else "iron_ore" if q > .975 and h else ""
                if b: c.append(f"setblock {at(x, h - 1, z)} {b}")
                continue
            if busy(x, z): continue
            b = "short_grass" if q < .2 else "dandelion" if q < .215 else "poppy" if q < .228 else "oxeye_daisy" if q < .24 else "azure_bluet" if q < .25 else ""
            if b: c.append(f"setblock {at(x, h, z)} {b}")
    return c
def busy(x, z): return (-40 < x < -8 and -36 < z < -8) or (14 < x < 42 and -44 < z < -4) or (abs(x) < 3 and -14 < z < 14)
def trees():
    c = []
    for i in range(900):
        x, z = round((rnd("tx", i) - .5) * 2 * (R - 4)), round((rnd("tz", i) - .5) * 2 * (R - 4))
        h = height(x, z)
        if stone(x, z) or lake(x, z) < 1.5 or (h < 1 and i % 5): continue
        if h < 1 and (abs(x) < 34 and abs(z) < 34 or busy(x, z)): continue
        if abs(x + 26) < 9 and z > 38: continue
        c.append(f"place feature minecraft:{['oak', 'oak', 'birch', 'fancy_oak'][i % 4]} {at(x, h, z)}")
    return c
def house():
    X0, X1, Z0, Z1 = -35, -22, -34, -26
    c = [f"fill {at(X0, -1, Z0)} {at(X1, -1, Z1)} spruce_planks", f"fill {at(X0, 0, Z0)} {at(X1, 4, Z1)} white_wool hollow", f"fill {at(X0+1, 0, Z0+1)} {at(X1-1, 4, Z1-1)} air",
         f"fill {at(X0, 0, Z1)} {at(X1, 0, Z1)} cobblestone", f"fill {at(X1, 0, Z0)} {at(X1, 0, Z1)} cobblestone", f"fill {at(X0, 0, Z0)} {at(X0, 0, Z1)} cobblestone",
         f"fill {at(X0, 5, Z0)} {at(X1, 5, Z1)} dark_oak_planks"]
    for x in (X0, -31, X1): c.append(f"fill {at(x, 0, Z1)} {at(x, 4, Z1)} dark_oak_log")
    for z in (Z0,): c += [f"fill {at(X0, 0, z)} {at(X0, 4, z)} dark_oak_log", f"fill {at(X1, 0, z)} {at(X1, 4, z)} dark_oak_log"]
    c.append(f"fill {at(X0, 5, Z1)} {at(X1, 5, Z1)} dark_oak_log[axis=x]")
    for k in range(6):                                                      # the roof, its slopes to south and north
        for z, f in ((Z1 + 1 - k, "north"), (Z0 - 1 + k, "south")):
            c.append(f"fill {at(X0-1, 5+k, z)} {at(X1+1, 5+k, z)} spruce_stairs[facing={f}]")
        if k: c += [f"fill {at(X0, 5+k, Z0-1+k+1)} {at(X0, 5+k, Z1+1-k-1)} white_wool", f"fill {at(X1, 5+k, Z0-1+k+1)} {at(X1, 5+k, Z1+1-k-1)} white_wool"] if k < 5 else []
    c += [f"setblock {at(-33, 0, Z1)} oak_door[facing=north,half=lower]", f"setblock {at(-33, 1, Z1)} oak_door[facing=north,half=upper]",
          f"setblock {at(-33, 3, Z1+1)} lantern", f"fill {at(-33, -1, Z1+1)} {at(-33, -1, -9)} dirt_path", f"fill {at(-32, -1, Z1+3)} {at(-10, -1, Z1+4)} dirt_path",
          f"fill {at(X1, 2, -31)} {at(X1, 3, -29)} glass_pane", f"setblock {at(-21, 0, -25)} composter", f"setblock {at(-21, 0, -26)} barrel"]
    for x in (-36, -20): c.append(f"setblock {at(x, 0, -24)} flowering_azalea")
    return c
def farm():
    c = [f"fill {at(16, -1, -30)} {at(26, -1, -22)} farmland[moisture=7]", f"fill {at(16, 0, -30)} {at(26, 0, -22)} wheat[age=7]",
         f"fill {at(21, -1, -30)} {at(21, -1, -22)} water", f"fill {at(21, 0, -30)} {at(21, 0, -22)} air"]
    c += [f"fill {at(28, -1, -26)} {at(40, -1, -16)} grass_block", f"fill {at(28, 0, -26)} {at(40, 0, -26)} oak_fence", f"fill {at(40, 0, -26)} {at(40, 0, -16)} oak_fence",
          f"fill {at(28, 0, -26)} {at(28, 0, -16)} oak_fence"]
    # the barn
    c += [f"fill {at(27, 0, -40)} {at(39, 5, -31)} red_terracotta hollow", f"fill {at(28, 0, -39)} {at(38, 5, -32)} air", f"fill {at(31, 0, -31)} {at(35, 3, -31)} air",
          f"fill {at(30, 0, -31)} {at(30, 4, -31)} stripped_oak_log", f"fill {at(36, 0, -31)} {at(36, 4, -31)} stripped_oak_log", f"fill {at(30, 4, -31)} {at(36, 4, -31)} stripped_oak_log[axis=x]",
          f"fill {at(28, 0, -38)} {at(38, 2, -36)} hay_block"]
    for k in range(7):
        for x, f in ((26 + k, "east"), (40 - k, "west")): c.append(f"fill {at(x, 6+k, -41)} {at(x, 6+k, -30)} dark_oak_stairs[facing={f}]")
        c += [f"fill {at(27+k, 6+k, z)} {at(39-k, 6+k, z)} red_terracotta" for z in (-40, -31) if k < 6]
    c.append(f"fill {at(33, 12, -41)} {at(33, 12, -30)} dark_oak_planks")
    for x, z in ((25, -13), (24, -13), (25, -14)): c.append(f"setblock {at(x, 0, z)} hay_block")
    c.append(f"setblock {at(25, 1, -13)} hay_block")
    for x, z, y in ((31, -21, 40), (34, -23, -120), (37, -20, 90), (33, -18, -30), (36, -24, 10)):
        c.append(f'summon cow {OX+x+.5} {OY} {OZ+z+.5} {{NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,Rotation:[{y}f,0f],Tags:["rmset_items"]}}')
    return c
def dock():
    c = [f"fill {at(-28, 0, 10)} {at(-25, 0, 18)} spruce_slab"]
    for x in (-28, -25):
        for z in (14, 18): c += [f"fill {at(x, -3, z)} {at(x, 0, z)} spruce_log", f"setblock {at(x, 1, z)} lantern"]
    c += [f"setblock {at(-24, 0, 11)} barrel", f"setblock {at(-29, 0, 11)} barrel[facing=up]"]
    for i in range(26):
        x, z = round(LAKE[0] + (rnd("l", i) - .5) * 34), round(LAKE[1] + (rnd("m", i) - .5) * 26)
        if .72 < lake(x, z) < .97: c.append(f"setblock {at(x, 0, z)} lily_pad")
    return c
def smithy():
    c = [f"setblock {at(18, 0, 38)} anvil[facing=east]", f"setblock {at(16, 0, 39)} blast_furnace[facing=north,lit=true]", f"setblock {at(17, 0, 39)} smithing_table",
         f"setblock {at(19, 0, 39)} furnace[facing=north,lit=true]", f"fill {at(15, 0, 40)} {at(21, 2, 40)} cobblestone", f"fill {at(16, 3, 40)} {at(20, 3, 40)} cobblestone_slab",
         f"setblock {at(15, 0, 39)} cobblestone_wall", f"setblock {at(15, 1, 39)} lantern", f"setblock {at(21, 0, 39)} cobblestone_wall", f"setblock {at(21, 1, 39)} lantern"]
    for x, z in ((38, 20), (39, 21), (38, 21), (36, 38), (37, 39)): c.append(f"setblock {at(x, 0, z)} cobblestone")
    return c
if __name__ == "__main__":
    look = lambda e, a: mc_film.look(add(e, (OX, OY, OZ)), add(a, (OX, OY, OZ)))
    c0 = look((0, 45, 58), (0, 0, 0))
    L = land(); print(len(L), "commands for the land")
    fr = [{"cmd": ["say rm-items-begin", "tick unfreeze", "tick rate 20", "time set noon", "weather clear", "gamerule advance_time false", "gamerule spawn_mobs false",
                   f"forceload add {OX-60} {OZ-60} {OX+60} {OZ+60}"], "cam": c0, "fov": 70, "settle": 100},
          {"cmd": [f"kill @e[type=!player,{ME}]"] + [f"fill {at(x, y, z)} {at(min(x+29, 60), y+7, min(z+29, 60))} air" for x in range(-60, 61, 30) for z in range(-60, 61, 30) for y in range(0, 40, 8)]
                  + [f"fill {at(x, -1, z)} {at(min(x+29, 60), -1, min(z+29, 60))} grass_block" for x in range(-60, 61, 30) for z in range(-60, 61, 30)], "settle": 40}]
    for i in range(0, len(L), 1500): fr.append({"cmd": L[i:i+1500], "settle": 10})
    fr.append({"cmd": trees(), "settle": 40})
    fr.append({"cmd": house() + farm() + dock() + smithy(), "settle": 60})
    fr.append({"cmd": [f"kill @e[type=item,{ME}]"], "settle": 40})
    views = [((0, 45, 58), (0, 0, 0)), ((-20, 3, -12), (-28, 3, -28)), ((27, 3, -6), (28, 2, -30)), ((-20, 3, 34), (-27, 1, 12)), ((20, 3, 18), (34, 4, 42)), ((38, 2.5, 28), (0, 6, 24))]
    for i, (e, a) in enumerate(views): fr.append({"cam": look(e, a), "fov": 60, "settle": 60, "file": f"f{i+1:05d}.png"})
    at0 = os.path.getsize(LOG)
    out = PREV + r"\world"
    print(mc_film.run(fr, out, size=(720, 1280), name="items"))
    bad = {}
    for l in open(LOG, encoding="utf-8", errors="replace").read()[-6000000:].split("rm-items-begin")[-1].splitlines():
        if "System chat" in l and "Render" not in l:
            import re
            m = re.sub(r"-?\d+", "#", l.split("System chat: ")[-1])[:160]; bad[m] = bad.get(m, 0) + 1
    print(bad)
    mc_film.sheet(out, PREV + r"\sheets\world.png", range(1, len(views) + 1), 420) if os.makedirs(PREV + r"\sheets", exist_ok=True) is None else 0
