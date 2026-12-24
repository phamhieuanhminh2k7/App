NAME = "burst_wall"
LINE = "copies of the key word burst up and down into a wall: everywhere, everybody, everything"
KEYS = {}
ASK = "The stress word stands alone on its line, and it is the only line with it."
from _base import *
def draw(m, st):
    st = alone(st, m["hero"])
    i = first_stress(st); q = {"lines": [{**ln, "size": 190 if "*" in ln["say"] else 110} for ln in lines(m, st)], "paint": "burst", "note": {"word": split(m["words"][i]["w"])[0], "n": 3, "every": 3, "colours": [m["text"], "accent"]}}; return q
