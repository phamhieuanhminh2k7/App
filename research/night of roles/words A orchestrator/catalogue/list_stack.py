NAME = "list_stack"
LINE = "items of a list land one under the other, each with its own block: first, second, third"
KEYS = {}
ASK = 'Every item of the list gets its own line.'
from _base import *
def draw(m, st):
    q = poster(m, st, align="left", zone=[220, 288, 950, 1440]); n = len(st["lines"]); h = 1152 / n
    q["shapes"] = [{"kind": "rect", "x": 140, "y": round(288 + h * (k + .5)), "w": 70, "h": 70, "colour": "accent", "at": ref(m, L[0])} for k, L in enumerate(st["lines"])]; return q
