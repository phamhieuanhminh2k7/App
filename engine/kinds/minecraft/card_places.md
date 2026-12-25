THE CARD FOR PLACES
Coordinates: x to the RIGHT of the picture, y up (y = 0 stands on the ground, y = -1 is the ground's own top layer), z AWAY from the camera. 0, 0, 0 is the middle. A block at x, y, z has its middle there. x and z go from -58 to 58. The place is an empty flat meadow before your function runs. Whole numbers only.
Directions in block states: facing=north looks at the camera, south looks away, west to the picture's right, east to its left.
p.ground(block="grass_block", hills=12, trees=["oak", "birch"], flat=24, biome="plains")   call it first outside: the ground, hills round it that begin `flat` blocks from the middle (hills = their height, 0 = none), a wood on them. trees also: spruce, cherry, dark_oak, acacia. biome also: cherry_grove, desert, snowy_plains ...
p.fill(x1, y1, z1, x2, y2, z2, "block", hollow=False)     a box of blocks, the corners belong to it. "air" takes away
p.block(x, y, z, "furnace[facing=north,lit=true]")
p.house(x, z, width=9, deep=6)          a small wooden house; its front wall stands at z and looks at the camera, x = the middle of its front; about 8 high
p.ready_house("weaponsmith_1", x, z)    a house of the game's villages, its entrance at x, z toward the camera: small_house_1 to small_house_4, medium_house_1, big_house_1, weaponsmith_1, library_1, stable_1
p.tree("oak", x, z)   p.lamp(x, z)   p.path([(0, -14), (0, 8)], width=3, block="dirt_path")
p.water(x, z, rx, rz, deep=2)           a pond with a sand edge, rx and rz its half sizes; its surface lies just under the ground's height
p.room(z=-1, width=11, deep=8, high=5)  a furnished wooden room, open toward the camera, its near edge at z
p.free(x1, z1, x2, z2)                  clears everything above the ground there
Loops, sums and variables of Python work; import does not. Example:
def place_yard(p):
    p.ground(hills=14, trees=["oak", "birch"])
    p.house(0, 9, 11, 7)
    p.path([(0, -14), (0, 8)], 3)
    for x in (-7, 7): p.lamp(x, 7)
    p.fill(5, 0, 7, 7, 1, 7, "hay_block")
Known traps: a fence or glass pane needs its sides, like oak_fence[east=true,west=true]. Crops stand on farmland[moisture=7]: wheat[age=7]. Lanterns that hang: lantern[hanging=true]. Doors are two blocks: oak_door[half=lower,facing=south] and half=upper above it. Tall grass and flowers near the camera hide the picture. Grey on grey vanishes. Walls that look to the side are dark; what looks at the camera is lit.
