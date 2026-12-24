NAME = "split_word"
LINE = "the key word is cut in two halves: split, break, cut, divide"
KEYS = {}
ASK = ""
from _base import *
def draw(m, st):
    st = alone(st, m["hero"])
    i = first_stress(st); return poster(m, st, acts=[{"do": "split", "of": ref(m, i), "at": ref(m, i) + "+5"}])
