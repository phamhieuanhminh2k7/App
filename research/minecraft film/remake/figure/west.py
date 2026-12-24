"""Later changes to the land that stands already (also in world.py): west ridge down, a wheat field in the north, the north shore cleared."""
from kit import *
LAND = [f"fill 941 {G+y} 466 958 {G+y+9} 518 air" for y in range(3, 45, 10)] + [f"fill 941 {G+2} 466 958 {G+2} 518 grass_block replace dirt"]
LAND += [f"fill 1007 {G} 461 1034 {G+16} 473 air", f"fill 1007 {G-1} 461 1034 {G-1} 473 grass_block", f"fill 1013 {G-1} 463 1032 {G-1} 472 farmland[moisture=7]",
         f"fill 1013 {G} 463 1032 {G} 472 wheat[age=7]", f"fill 1013 {G-1} 466 1032 {G-1} 466 water", f"fill 1013 {G} 466 1032 {G} 466 air",
         f"fill 960 {G} 459 983 {G+16} 472 air", f"fill 960 {G-1} 459 983 {G-1} 470 grass_block"]
r = random.Random(5)
for _ in range(60): LAND.append(f"execute if block {(x := r.randint(961, 982))} {G-1} {(z := r.randint(471, 474))} grass_block run setblock {x} {G} {z} {r.choice(['short_grass', 'short_grass', 'poppy', 'dandelion'])}")
LAND += [f"fill 1007 {G-1} 461 1012 {G-1} 472 stone_bricks"] + [f"setblock {r.randint(1007, 1012)} {G-1} {r.randint(461, 472)} {r.choice(['cracked_stone_bricks', 'cobblestone', 'andesite'])}" for _ in range(18)]
LAND += [f"fill 964 {G} 459 977 {G} 472 air"]
if __name__ == "__main__":
    ITEMS = [f"kill @e[type=item,x={CX},y={G},z={CZ},distance=..80]"]
    send("west", [{"cam": mc_film.look((1003, G + 1.2, 482), (985, G + 3, 485)), "cmd": ENV, "settle": 40}, {"cmd": LAND, "settle": 30}, {"cmd": ITEMS, "settle": 5}], LOOK)
