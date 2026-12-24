NAME = "fall_away"
LINE = "words lean and drop out of the picture: giving up, losing, failing"
KEYS = {"falls": "word number"}
ASK = '"falls": the number of the word that tips and falls; choose a word that is NOT the last one.'
from _base import *
def draw(m, st):
    i = st["falls"]; return poster(m, st, acts=[{"do": "lean", "of": ref(m, i), "at": ref(m, i) + "+6", "turn": 9}, {"do": "press", "of": ref(m, i), "at": ref(m, i) + "+12"}])
