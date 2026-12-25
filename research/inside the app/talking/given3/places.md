def place_yard(p):
    p.ground(block="grass_block", hills=9, trees=["oak"], flat=24, biome="plains")
    # low stepped hill close behind the fence, 1 to 6 high, fills the horizon
    for i in range(6):
        p.fill(-24 + i * 2, 0, 13 + i, 24 - i * 2, i, 13 + i, "dirt")
        p.fill(-24 + i * 2, i, 13 + i, 24 - i * 2, i, 13 + i, "grass_block")

    # long running path, from before the camera to the foot of the hill
    p.path([(0, -20), (0, 12)], width=3, block="dirt_path")

    # water source, 1 x 1, sunk in the grass
    p.block(-3, -2, 1, "dirt")
    p.block(-3, -1, 1, "water")
    # the stone block that the scooped cube is shown on
    p.block(-4, 0, 2, "stone")

    # oak fence across the back, open where the path goes through
    for x in range(-16, 17):
        if x < -1 or x > 1:
            p.block(x, 0, 9, "oak_fence[east=true,west=true]")
    for x in (-2, 2):
        p.fill(x, 0, 9, x, 1, 9, "oak_log")
        p.block(x, 2, 9, "lantern")

    # two oak trees
    p.tree("oak", -5, 11)
    p.tree("oak", 4, 11)

    # cooking corner: table, campfire, cauldron, seat
    p.block(5, 0, 4, "oak_stairs[facing=west,half=top]")
    p.block(6, 0, 4, "oak_stairs[facing=east,half=top]")
    p.block(5, 0, 7, "campfire[lit=true,facing=north]")
    p.block(7, 0, 7, "cauldron")
    p.fill(7, 0, 4, 7, 0, 5, "oak_log[axis=z]")
    p.block(7, 0, 8, "barrel[facing=up]")

    # a few things along the fence
    p.fill(-9, 0, 7, -7, 0, 8, "hay_block")
    p.block(-8, 1, 8, "hay_block")
    p.block(-6, 0, 8, "poppy")
    p.block(-4, 0, 8, "dandelion")
    p.block(-3, 0, 8, "oxeye_daisy")
    p.block(3, 0, 8, "dandelion")
    p.block(4, 0, 8, "poppy")


def place_lava(p):
    p.ground(block="stone", hills=9, trees=["spruce"], flat=24, biome="plains")
    # gravel patches, away from the clear middle of the floor
    for x in range(-14, 15):
        for z in range(-12, 10):
            if (x * 7 + z * 13 + x * z) % 11 < 3 and (x < -3 or x > 3 or z > 5):
                p.block(x, -1, z, "gravel")

    # still lava pool, 4 x 4, sunk in the ground
    p.fill(-3, -2, -1, 2, -2, 4, "stone")
    p.fill(-3, -1, -1, 2, -1, 4, "stone")
    p.fill(-2, -1, 0, 1, -1, 3, "lava")

    # tall cliff, dark grey so that a light grey animal stands out
    steps = [0, 1, 2, 2, 0, -1, 0, 2, 3, 1, 0]
    for x in range(-20, 21):
        h = 10 + steps[(x + 20) % 11]
        p.fill(x, 0, 11, x, h, 15, "tuff")
        p.fill(x, 3 + (x % 7) // 4, 11, x, 4 + (x % 5) // 3, 11, "deepslate")
        p.block(x, 8 + (x % 9) // 5, 11, "andesite")
        p.block(x, h, 11, "stone")
        # ledges and rubble at the foot
        foot = (x * 5 + 3) % 7
        if foot < 4:
            rock = "cobblestone" if foot % 2 else "tuff"
            p.fill(x, 0, 10, x, foot // 2, 10, rock)

    # boulders at the sides
    for x in (-8, 7):
        p.fill(x, 0, 6, x + 1, 1, 8, "cobblestone")
        p.block(x, 2, 7, "andesite")
        p.block(x + 1, 0, 5, "cobblestone")


def place_hole(p):
    p.ground(block="grass_block", hills=10, trees=["oak", "birch"], flat=24, biome="plains")

    # hillside with the mine in it
    for x in range(-13, 14):
        side = x if x >= 0 else -x
        for z in range(7, 15):
            h = 8 - side // 2 + (z - 7) // 2 + (x * 3 + 40) % 4 // 3
            if h >= 1:
                p.fill(x, 0, z, x, h - 1, z, "stone")
                p.block(x, h, z, "grass_block")
    # patches on the face
    for x in range(-9, 10):
        side = x if x >= 0 else -x
        for y in range(0, 6):
            if (x * 5 + y * 7 + 60) % 9 < 2 and y < 8 - side // 2:
                p.block(x, y, 7, "andesite" if (x + y) % 2 else "coarse_dirt")

    # mine mouth: tunnel with a black end
    p.fill(-1, 0, 7, 1, 2, 11, "air")
    p.fill(-1, 0, 12, 1, 2, 12, "black_concrete")

    # wooden posts and beam
    for x in (-2, 2):
        p.fill(x, 0, 6, x, 2, 6, "oak_log")
    p.fill(-2, 3, 6, 2, 3, 6, "oak_log[axis=x]")
    p.fill(-1, 2, 9, 1, 2, 9, "oak_planks")
    p.block(1, 2, 6, "lantern[hanging=true]")
    p.block(-1, 1, 9, "lantern[hanging=true]")

    # cobwebs
    p.block(-1, 2, 7, "cobweb")
    p.block(1, 2, 8, "cobweb")
    p.block(1, 0, 10, "cobweb")
    p.block(3, 2, 6, "cobweb")

    # short rail
    for z in range(4, 12):
        p.block(0, 0, z, "rail[shape=north_south]")

    # barrel by the mine
    p.block(-3, 0, 4, "barrel[facing=up]")

    # empty hole, 2 x 2, 1 deep, stone sides and bottom
    p.fill(-2, -2, -1, 1, -1, 2, "stone")
    p.fill(-1, -1, 0, 0, -1, 1, "air")

    p.tree("oak", -15, 9)
    p.tree("birch", 15, 10)
    for x in (-6, 6):
        p.lamp(x, 6)
```

HANDED ON yard: The dirt path is at x -1 to 1 (z -20 to 12). The water source is (-3,-1,1), yours to empty and refill, and the 1 m stone block at (-4,0,2) stays in every yard shot with its top free. The table is at (5..6,0,4), top 1 m high (bowl, steam and cloth are yours), with the campfire at (5,0,7), cauldron at (7,0,7) and log seat at (7,0,4..5). The fence is at z=9 (open x -1 to 1), the oaks are now at (-5,11) and (4,11), the hill rises from z=13 to 18 (1 to 6 high), and hay is at x -9 to -7, z 7 to 8. Free ground is x -2 to 4, z -20 to 6; keep the camera out of the fence, trees, hill, table and stone block.

HANDED ON lava: The lava pool is x -2 to 1, z 0 to 3, at y=-1, with a stone rim and stone beneath; when he scoops, empty only one of these blocks, and put the figure and bucket at that edge from picture 299. He can kneel at z=4 facing the camera, so the cliff (face at z=11, ledges at z=10, 9 to 13 high) is behind him. The cliff is dark, so build the elephant in light grey. Boulders are at x -8 to -7 and 7 to 8, z 5 to 8; free ground is x -6 to 6, z -20 to 9 apart from the pool, with room above for the cars and elephant.

HANDED ON hole: The empty hole is x -1 to 0, z 0 to 1, at y=-1 (middle x=-0.5, z=0.5), with a stone rim x -2 to 1, z -1 to 2; the measure lines belong on its edges, and the water in it is yours (two diagonal corners at 606, all four from 629). The tower goes at x 2 to 3, z 4, y 0 to 4. The barrel is at (-3,0,4), top 1 m high, and the mine mouth is x -1 to 1, y 0 to 2, from z=7 to a black end at z=12, with posts at x=±2, z=6, the beam at y=3 and the rail at x=0, z 4 to 11. The spider can crawl out of the mouth or sit on the post at (-2,0..2,6); keep the camera out of the hillside (z 7 and beyond), posts and barrel.

HANDED ON check: The pictures the reviewer saw showed a bare meadow, although the earlier code already held the fence, mine and lava pool. I could not find the cause in the code and cannot run it, so before judging the new pictures, make sure each shot really runs its place function (`place_yard`, `place_lava`, `place_hole`) without an error.