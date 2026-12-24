NAME = "circle_point"
LINE = "a hand-drawn ring or underline goes around the word that matters"
KEYS = {"mark": ["ring", "underline", "box"]}
ASK = '"mark": "ring", "underline" or "box".'
from _base import *
def draw(m, st):
    i = first_stress(st); q = poster(m, st)
    mk = st["mark"] if st["mark"] != "ring" else "underline"      # a ring round a giant word leaves the picture
    q["marks"] = [{"do": mk, "of": ref(m, i), "at": ref(m, i) + "+4", "colour": m["text"]}]; q["gap"] = 80; return q
