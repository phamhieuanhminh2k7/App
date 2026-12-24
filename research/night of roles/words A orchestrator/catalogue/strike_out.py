NAME = "strike_out"
LINE = "a word is struck through right after it is heard: no, not that, wrong"
KEYS = {"struck": "list of word numbers"}
ASK = '"struck": the numbers of the denied words (one or two); a line is drawn through each.'
from _base import *
def draw(m, st):
    q = poster(m, st); S = st["struck"] if isinstance(st["struck"], list) else [st["struck"]]
    q["marks"] = [{"do": "strike", "of": ref(m, i), "at": ref(m, i) + "+6", "colour": m["text"]} for i in S]; return q
