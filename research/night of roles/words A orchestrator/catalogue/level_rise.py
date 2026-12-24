NAME = "level_rise"
LINE = "a colour level rises up the whole screen in doubling steps: something that seems nothing, then fills all"
KEYS = {"at_words": "list of word numbers"}
ASK = '"at_words": 2 to 5 rising word numbers; the level doubles on each and fills the screen at the last.'
from _base import *
def draw(m, st):
    st = dict(st, at_words=[i for i in st["at_words"] if m["words"][i]["s"] <= m["words"][-1]["s"] - .3] or st["at_words"][:1])      # the last step needs time to be seen
    big = {"colour": m["text"]}
    return {"poster": True, "lines": lines(m, st, big=big), "zone": [90, 288, 950, 900], "paint": "level", "note": {"at": [ref(m, i) for i in st["at_words"]], "colour": "accent", "height": 960}}
