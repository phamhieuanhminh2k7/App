NAME = "double_fill"
LINE = "one word becomes 2, 4, 8 copies until they fill the screen: doubling, spreading, multiplying"
KEYS = {"word": "word number", "at_words": "list of word numbers"}
ASK = '"word": the word that multiplies; "at_words": 3 or 4 LATER word numbers, one doubling on each. "lines" still holds every word.'
from _base import *
def draw(m, st):
    st = dict(st, at_words=[i for i in st["at_words"] if m["words"][i]["s"] <= m["words"][-1]["s"] - .3] or st["at_words"][:1])      # the last step needs time to be seen
    w = st["word"]; L = [x for x in lines(m, st)]
    return {"poster": True, "lines": L, "zone": [90, 288, 950, 720], "paint": "double_words",
            "note": {"word": split(m["words"][w]["w"])[0], "at": [ref(m, i) for i in st["at_words"]], "first": [540, 1090, 860, 300], "all": [540, 1150, 1000, 640], "colour": "accent"}}
