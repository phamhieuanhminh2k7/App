NAME = "pile_up"
LINE = "a pile of slabs doubles with a counter on top: a stack growing, thickness, layers"
KEYS = {"at_words": "list of word numbers"}
ASK = '"at_words": 1 to 6 word numbers; on each one the pile doubles.'
from _base import *
def draw(m, st):
    st = dict(st, at_words=[i for i in st["at_words"] if m["words"][i]["s"] <= m["words"][-1]["s"] - .3] or st["at_words"][:1])      # the last step needs time to be seen
    return {"poster": True, "lines": lines(m, st), "zone": [90, 288, 950, 700], "paint": "double_pile",
            "note": {"at": [ref(m, i) for i in st["at_words"]], "top": 420, "base": 1440, "ink": m["text"], "line": m["text"], "paper": "accent", "t": 60}}
