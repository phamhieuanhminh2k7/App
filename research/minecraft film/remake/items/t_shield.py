"""How big is the shield's own model, and where is its middle? Beside a box of known size, seen from far."""
import sys; sys.path.insert(0, "research/minecraft film/remake/items")
from kit import *
s = Shot("shield", 1, 3, (0, 0, 0), fov=30)
s.item("sh", "shield"); s.block("r", "red_concrete"); s.block("c", "lime_concrete"); s.block("w", "white_wool")
C = (0, 4, 0)
def draw(f):
    s.spr("sh", C, 2.0, ry(0 if f < 3 else 90)); s.put("r", add(C, (-1.6, 0, 0)), (.1, 2.75, .1)); s.put("c", add(C, (0, 0, .9 if f == 1 else 5)), .06); s.put("w", add(C, (0, 0, -3)), (9, 9, .1))
s.draw = draw; s.cam = lambda f: (add(C, (0, 0, 14)), C); s.film(1)
