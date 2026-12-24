NAME = "thick_word"
LINE = "the key word gets deep, thick 3D sides that grow: weight, thickness, depth"
KEYS = {}
ASK = ""
from _base import *
def draw(m, st):
    st = alone(st, m["hero"])
    i = first_stress(st); return {"poster": True, "lines": lines(m, st), "paint": "thick_word", "note": {"word": split(m["words"][i]["w"])[0], "at": [ref(m, i) + "+4"], "first": 3, "colour": "accent"}, "gap": 80}
