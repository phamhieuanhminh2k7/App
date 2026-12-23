import sys; sys.path.insert(0, "research/minecraft film/remake/items")
from kit import *
s = Shot("axe", 1, 2, (0, 0, 0), fov=30)
s.item("sh", "stone_axe"); s.block("r", "red_concrete"); s.block("w", "white_wool"); C = (0, 4, 0)
def draw(f): s.spr("sh", C, 3.0); s.put("r", add(C, (-1.8, 0, 0)), (.1, 3, .1)); s.put("w", add(C, (0, 0, -3)), (9, 9, .1))
s.draw = draw; s.cam = lambda f: (add(C, (0, 0, 14)), C); s.film(1)
