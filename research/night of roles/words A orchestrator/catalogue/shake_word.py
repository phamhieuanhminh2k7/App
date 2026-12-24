NAME = "shake_word"
LINE = "the key word trembles hard: fight, fear, strain, resistance"
KEYS = {}
ASK = ""
from _base import *
def draw(m, st):
    st = alone(st, m["hero"])
    i = first_stress(st); return poster(m, st, big={"in": "slam"}, acts=[{"do": "shake", "of": ref(m, i), "at": ref(m, i) + "+5", "over": 16, "by": 24}])
