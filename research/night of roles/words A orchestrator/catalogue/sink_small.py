NAME = "sink_small"
LINE = "the key word shrinks to a speck in the empty screen: nothing, tiny, small, gone"
KEYS = {}
ASK = ""
from _base import *
def draw(m, st):
    st = alone(st, m["hero"])
    i = first_stress(st); return {"poster": True, "lines": lines(m, st), "acts": [{"do": "shrink", "of": ref(m, i), "at": ref(m, i) + "+8", "over": 12, "scale": .4}]}
