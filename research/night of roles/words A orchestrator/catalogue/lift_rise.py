NAME = "lift_rise"
LINE = "an arrow shoots upward beside rising words: higher, taller, passed, beyond"
KEYS = {"arrow_word": "word number"}
ASK = '"arrow_word": the word on which the arrow shoots up.'
from _base import *
def draw(m, st):
    q = poster(m, st, zone=[90, 288, 720, 1440])
    q["shapes"] = [{"kind": "arrow", "x": 860, "y": 1420, "x2": 860, "y2": 330, "thick": 40, "colour": "accent", "at": ref(m, st["arrow_word"]), "over": 16}]; return q
