NAME = "stretch_word"
LINE = "the key word grows or stretches with its meaning: wide, long, tall, bigger"
KEYS = {"way": ["wider", "taller"]}
ASK = '"way": "wider" or "taller", as the meaning asks.'
from _base import *
def draw(m, st):
    st = alone(st, m["hero"])
    i = first_stress(st); q = {"poster": True, "lines": lines(m, st), "zone": [170, 288, 910, 1440] if st["way"] == "wider" else [90, 288, 950, 1440]}
    q["acts"] = [{"do": "stretch", "of": ref(m, i), "at": ref(m, i) + "+4", "over": 12, "sx": 1.18 if st["way"] == "wider" else 1.0, "sy": 1.0 if st["way"] == "wider" else 1.25}]; return q
