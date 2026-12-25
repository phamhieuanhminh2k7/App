def place_yard(p):
    p.ground(block="grass_block", hills=12, trees=["oak", "birch"], flat=24, biome="plains")
    # sawdust and shavings, set into the ground so it stays flat
    for x in range(-7, 8):
        for z in range(-7, 6):
            k = (x * 7 + z * 13) % 11
            if k in (0, 4):
                p.block(x, -1, z, "stripped_oak_wood")
            elif k == 7:
                p.block(x, -1, z, "stripped_birch_wood")
            else:
                p.block(x, -1, z, "coarse_dirt")
    # plank back wall with a top beam
    p.fill(-9, 0, 6, 9, 5, 6, "spruce_planks")
    p.fill(-9, 6, 6, 9, 6, 6, "stripped_oak_log[axis=x]")
    # oak door in the wall, right of the middle
    p.block(2, 0, 6, "oak_door[half=lower,facing=south,hinge=right]")
    p.block(2, 1, 6, "oak_door[half=upper,facing=south,hinge=right]")
    # log posts with lanterns
    for x in (-5, 5):
        p.fill(x, 0, 5, x, 6, 5, "oak_log[axis=y]")
        p.block(x, 3, 4, "oak_fence[south=true]")
        p.block(x, 2, 4, "lantern[hanging=true]")
    # log piles, the cut ends toward the camera
    for s in (-1, 1):
        for x, h in ((6, 3), (7, 2), (8, 1)):
            for y in range(h):
                p.fill(s * x, y, 3, s * x, y, 5, "oak_log[axis=z]")
    # crafting table and a chopping stump at the sides
    p.block(-5, 0, 2, "crafting_table")
    p.block(5, 0, 2, "stripped_oak_log[axis=y]")
    # tall gable of the workshop behind the wall
    p.fill(-7, 0, 10, 1, 7, 13, "oak_planks")
    for x in (-7, 1):
        p.fill(x, 0, 10, x, 7, 10, "stripped_spruce_log[axis=y]")
    p.fill(-4, 6, 10, -2, 7, 10, "glass")
    for i in range(5):
        y = 8 + i
        left, right = -8 + i, 2 - i
        p.fill(left + 1, y, 10, right - 1, y, 13, "oak_planks")
        p.fill(left, y, 9, left, y, 14, "dark_oak_stairs[facing=west]")
        p.fill(right, y, 9, right, y, 14, "dark_oak_stairs[facing=east]")
    p.fill(-3, 13, 9, -3, 13, 14, "dark_oak_planks")
    p.tree("oak", 6, 10)
    p.tree("oak", 11, 9)
    p.tree("oak", -11, 9)
    p.tree("birch", 9, 15)


def place_bakery(p):
    p.ground(block="grass_block", hills=10, trees=["oak", "birch"], flat=26, biome="plains")
    # flat wildflowers at the front and sides
    for x, z in ((-4, -1), (-3, -4), (4, -2), (3, -5), (-5, 1), (5, 0), (-2, -7), (2, -8), (4, 3), (-4, 4)):
        p.block(x, -1, z, "grass_block")
        p.block(x, 0, z, "wildflowers[flower_amount=3,facing=north]")
    # wheat field
    p.fill(-3, -1, 7, 10, -1, 9, "farmland[moisture=7]")
    p.fill(-3, 0, 7, 10, 0, 9, "wheat[age=7]")
    # brick oven with a chimney, back left
    p.fill(-8, 0, 7, -4, 2, 9, "bricks")
    p.fill(-7, 3, 7, -5, 3, 9, "bricks")
    p.fill(-6, 4, 8, -6, 7, 8, "bricks")
    p.block(-6, 8, 8, "campfire[lit=true,facing=north]")
    p.block(-6, 1, 7, "furnace[facing=north,lit=true]")
    p.block(-5, 1, 7, "furnace[facing=north,lit=true]")
    p.block(-7, 0, 6, "barrel[facing=up]")
    p.block(-4, 0, 6, "barrel[facing=north]")
    # red barn behind the wheat
    p.fill(-3, 0, 12, 7, 5, 15, "red_concrete")
    for x in (-3, 7):
        p.fill(x, 0, 12, x, 5, 12, "quartz_block")
    p.fill(-3, 5, 12, 7, 5, 12, "quartz_block")
    p.fill(0, 0, 12, 4, 3, 12, "quartz_block")
    p.fill(1, 0, 12, 3, 2, 12, "dark_oak_planks")
    for i in range(6):
        y = 6 + i
        left, right = -4 + i, 8 - i
        if left + 1 <= right - 1:
            p.fill(left + 1, y, 12, right - 1, y, 15, "red_concrete")
        p.fill(left, y, 11, left, y, 15, "deepslate_tile_stairs[facing=west]")
        p.fill(right, y, 11, right, y, 15, "deepslate_tile_stairs[facing=east]")
    p.fill(2, 12, 11, 2, 12, 15, "deepslate_tiles")
    p.fill(1, 7, 12, 3, 8, 12, "quartz_block")
    p.block(2, 7, 12, "dark_oak_planks")
    # hay bales and barrels at the sides
    p.fill(5, 0, 5, 7, 0, 6, "hay_block[axis=x]")
    p.fill(6, 1, 6, 7, 1, 6, "hay_block[axis=x]")
    p.fill(-7, 0, 3, -6, 0, 4, "hay_block[axis=z]")
    p.block(-6, 1, 4, "hay_block[axis=x]")
    p.block(5, 0, 3, "barrel[facing=up]")
    p.block(6, 0, 3, "barrel[facing=north]")
    for x, z in ((-5, 5), (-9, 4), (8, 3), (9, 5)):
        p.block(x, 0, z, "poppy")
    for x, z in ((-8, 2), (7, 2), (-10, 6), (10, 4)):
        p.block(x, 0, z, "dandelion")
    p.tree("oak", -11, 11)
    p.tree("oak", 12, 12)
    p.tree("birch", -8, 15)
```
yard: spruce-plank back wall at z=6 (front face z=5.5), x -9..9, y 0..5, oak beam at y=6; oak door at x=2, y 0..1, z=6 (closed leaf on the camera side); log posts x=±5, z=5 with lanterns at z=4, y=2; log piles x ±6..8, z 3..5; crafting table (-5,0,2); stump (5,0,2); flat shavings in the ground; tall workshop gable x -8..2, z 9..14, up to y=13; oaks behind. For shot 8, the wall is clear between x=-4 and the door, so a 1.65 m giant button centred near x=0 fits, with the figure near x=-1.4. The props of shots 1, 2 and 6 (action table, plank block, stump) are not built.

bakery: brick oven x -8..-4, z 7..9, lit fronts at z=7, chimney to y=8; wheat x -3..10, z 7..9; red barn x -3..7, z 12..15, door x 1..3, roof to y=12; hay x 5..7, z 5..6 and x -7..-6, z 3..4; barrels (5,0,3), (6,0,3), (-7,0,6), (-4,0,6); flat wildflowers in the foreground. The cows are not built.
