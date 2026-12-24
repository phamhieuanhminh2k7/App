NAME = "echo_repeat"
LINE = "the key word echoes downward again and again: again, many, more and more, everyone"
KEYS = {"copies": "2..3"}
ASK = '"copies": 2 or 3. The stress word stands on the LAST line.'
from _base import *
def draw(m, st):
    st = alone(st, m["hero"])
    i = first_stress(st); q = {"lines": [{**ln, "size": 210 if "*" in ln["say"] else 130} for ln in lines(m, st)], "place": "top"}
    q["acts"] = [{"do": "repeat", "of": ref(m, i), "n": int(st["copies"]), "at": ref(m, i) + "+4", "dy": 230, "over": 8}]; return q
