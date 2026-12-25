from kit import *
import stage as S
M, L, C, K, H = 42060, 42180, 42272, 42312, 42352         # meadow, lake, lava cave, kitchen, mineshaft
def load(x, r=60): return [f"forceload add {x-r} {-r} {x+r} -1", f"forceload add {x-r} 0 {x+r} {r}"]
def cave(x, z0, z1, half, high, wall, seed):
    """Solid rock with a rough hollow in it, open to nothing."""
    r = random.Random(seed); o = S.box(x-half-6, G-4, z0-5, x+half+6, G+high+6, z1+6, wall[0]) + S.box(x-half, G, z0, x+half, G+high, z1, "air")
    for _ in range(130):
        s = r.choice(["l", "r", "b", "t", "t"]); a, b, c = r.randint(1, 4), r.randint(1, 4), r.randint(1, 3); w = r.choice(wall)
        z = r.randint(z0, z1); y = G + r.randint(0, high)
        if s == "l": o.append(f"fill {x-half} {y} {z} {x-half+c-1} {min(y+b,G+high)} {min(z+a,z1)} {w}")
        if s == "r": o.append(f"fill {x+half-c+1} {y} {z} {x+half} {min(y+b,G+high)} {min(z+a,z1)} {w}")
        if s == "b": q = x + r.randint(-half, half-3); o.append(f"fill {q} {y} {z1-c+1} {min(q+a,x+half)} {min(y+b,G+high)} {z1} {w}")
        if s == "t": q = x + r.randint(-half, half-3); o.append(f"fill {q} {G+high-c+1} {z} {min(q+a,x+half)} {G+high} {min(z+b,z1)} {w}")
    return o
def outdoors(x, trees): return S.clear(x, 0, r=58, top=G+30) + S.outdoor(x, 0, trees)
def meadow():
    x = M; o = outdoors(x, ("oak", "birch"))
    return o + S.path([(x+8, -24), (x+8, -9)], 3) + [f"fill {x-14} {G} -20 {x+14} {G+1} -8 air replace short_grass"]
def lake():
    x = L; o = outdoors(x, ("cherry", "birch"))
    o += [f"fill {x-7} {G-1} 8 {x+7} {G+9} 18 air", f"fill {x-7} {G-1} 8 {x+7} {G-1} 18 grass_block", f"fill {x-9} {G} -20 {x+9} {G+5} 6 air",
          f"fill {x-9} {G-1} -20 {x+9} {G-1} 6 grass_block"]
    for z in range(-18, -2):
        w = 9 + round(1.5 * math.sin(z * .8)); o += [f"fill {x-w-1} {G-1} {z} {x+w+1} {G-1} {z} sand", f"fill {x-w} {G-2} {z} {x+w} {G-2} {z} sand"]
    for z in range(-17, -3):
        w = 8 + round(1.5 * math.sin(z * .8)); o.append(f"fill {x-w} {G-1} {z} {x+w} {G-1} {z} water")
    for a, b in ((-4, 10), (4, 11), (-7, 6), (7, 7), (0, 14)): o += S.tree("cherry", x+a, b)
    r = random.Random(3)
    for _ in range(50): o.append(f"execute if block {x+(q:=r.randint(-9,9))} {G-1} {(z:=r.randint(-1,9))} grass_block if block {x+q} {G} {z} air run setblock {x+q} {G} {z} {r.choice(['short_grass','pink_petals[flower_amount=4]','pink_petals[flower_amount=3]','poppy','allium'])}")
    return o
def lava():
    x = C; o = [f"execute positioned {x} {G} 0 run kill @e[type=item,distance=..20]"] + cave(x, -11, 9, 9, 9, ["deepslate", "blackstone", "basalt", "tuff", "deepslate"], 5)
    o += S.box(x-9, G-1, -11, x+9, G-1, 9, "deepslate")
    for z in range(-11, -1): o.append(f"fill {x-8+abs(z+6)//3} {G-1} {z} {x+8-abs(z+6)//3} {G-1} {z} lava")
    r = random.Random(8)
    for _ in range(26): o.append(f"setblock {x+r.randint(-8,8)} {G-1} {r.randint(-1,8)} {r.choice(['magma_block','blackstone','tuff','cobbled_deepslate'])}")
    return o + [f"setblock {x+5} {G+6} 8 lava", f"setblock {x-6} {G+5} 8 lava", f"setblock {x-3} {G} 5 pointed_dripstone", f"setblock {x+3} {G} 6 magma_block",
                f"fill {x-7} {G} 3 {x-7} {G+9} 3 basalt", f"setblock {x} {G+7} 1 light[level=9]"]
def kitchen():
    x = K; o = S.clear(x, 0, r=14, top=G+12) + S.room(x, 0, w=9, d=8, h=4)
    return o + [f"fill {x-3} {G} 4 {x+3} {G+2} 6 air", f"fill {x-3} {G} 6 {x+3} {G} 6 stripped_oak_log[axis=x]", f"setblock {x-2} {G} 6 smoker[facing=north,lit=true]", f"setblock {x+2} {G} 6 furnace[facing=north,lit=true]",
                f"setblock {x+2} {G+1} 6 potted_red_tulip", f"setblock {x-2} {G+1} 6 lantern", f"fill {x-1} {G+1} 7 {x+1} {G+2} 7 glass_pane[east=true,west=true]", f"setblock {x+3} {G+1} 6 decorated_pot",
                f"setblock {x} {G+3} 4 light[level=14]", f"setblock {x-3} {G+1} 6 cake"] + S.tree("oak", x+2, 12) + S.tree("birch", x-3, 13)
def shaft():
    x = H; o = cave(x, -9, 20, 4, 5, ["stone", "andesite", "cobblestone", "stone", "coal_ore"], 11) + S.box(x-4, G-1, -9, x+4, G-1, 20, "stone")
    r = random.Random(4)
    for _ in range(45): o.append(f"setblock {x+r.randint(-4,4)} {G-1} {r.randint(-9,20)} {r.choice(['gravel','cobblestone','oak_planks','coarse_dirt','andesite'])}")
    o += [f"fill {x-2} {G} -9 {x+2} {G+3} 20 air"]
    for z in (-4, 6, 11, 16):
        o += [f"fill {x-3} {G} {z} {x-3} {G+3} {z} oak_fence", f"fill {x+3} {G} {z} {x+3} {G+3} {z} oak_fence", f"fill {x-3} {G+4} {z} {x+3} {G+4} {z} oak_planks",
              f"setblock {x-2} {G+3} {z-1} wall_torch[facing=north]", f"setblock {x-2} {G+3} {z} oak_planks", f"setblock {x+2} {G+3} {z} oak_planks", f"setblock {x+2} {G+3} {z-1} wall_torch[facing=north]"]
    for a, b, z in ((-3, 3, 4), (3, 3, 3), (-3, 2, 7), (2, 3, 8), (-2, 3, 9), (3, 0, 7), (3, 1, 10), (-3, 0, 12), (0, 3, 12), (1, 3, 13), (-1, 2, 14)): o.append(f"setblock {x+a} {G+b} {z} cobweb")
    o += [f"fill {x} {G} 8 {x} {G} 20 rail", f"setblock {x+3} {G} 4 chest[facing=west]", f"setblock {x-2} {G} 13 spawner"]
    return o + [f"setblock {x} {G+4} {z} light[level=11]" for z in (-3, 1, 9)]
if __name__ == "__main__":
    want = sys.argv[1:] or ["meadow", "lake", "lava", "kitchen", "shaft"]
    at = dict(meadow=M, lake=L, lava=C, kitchen=K, shaft=H)
    see = dict(meadow=[(M+.5, G+5, -24), (M, G+2, 5)], lake=[(L+.5, G+3, -16), (L, G+2, 5)], lava=[(C+.5, G+4, -10), (C, G+2, 5)], kitchen=[(K+.5, G+1.7, 3), (K+.5, G+1, 6)], shaft=[(H+.5, G+2, -6), (H, G+1, 9)])
    for n in want:
        x = at[n]; fr = [{"cmd": WORLD + load(x, 60 if n in ("meadow", "lake") else 30), "cam": [x+.5, G+8, .5, 0, 20], "fov": 60, "settle": 60}] + S.build(globals()[n]())
        fr += [{"cmd": [f"execute positioned {x} {G} 0 run kill @e[type=item,distance=..60]"], "cam": mc_film.look(*see[n]), "fov": 60, "settle": 70, "file": "f00001.png"}]
        out = OUT + "/place " + n; t = time.time(); print(n, mc_film.run(fr, out, size=(720, 1280), name="ot3", game="mod4"), round(time.time()-t), "s", flush=True)
