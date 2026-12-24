NAME = "flood_hit"
LINE = "the biggest moment: the screen takes a new colour on the word and one or two giant words fill it"
KEYS = {}
ASK = "Two lines at most; the stress word stands alone on its line."
from _base import *
def draw(m, st): return poster(m, st, big={"in": "slam"}, camera=[{"do": "punch", "at": ref(m, first_stress(st)), "power": .1}])
