NAME = "tip_over"
LINE = "the key word tips over, nearly falls and catches itself: doubt, risk, near failure"
KEYS = {"up_word": "word number"}
ASK = '"up_word": a word after the stress word, on which it stands up again.'
from _base import *
def draw(m, st):
    st = alone(st, m["hero"])
    i = first_stress(st); L = lines(m, st)
    for ln, idx in zip(L, st["lines"]):
        ln["size"] = 260 if i in idx else 130
        if i in idx: ln["painted"] = True
    return {"lines": L, "paint": "tip", "note": {"word": split(m["words"][i]["w"])[0], "at": ref(m, i) + "+6", "up": ref(m, st["up_word"]), "far": 22}, "gap": 90}
