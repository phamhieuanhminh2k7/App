NAME = "bar_grow"
LINE = "a wide bar fills or drains as the words say more, less, or so much of it"
KEYS = {"from": "0..1", "to": "0..1", "start_word": "word number"}
ASK = '"from", "to": how full the bar is before and after (0..1), matching what the words say; "start_word": the word on which it moves.'
from _base import *
def draw(m, st):
    q = poster(m, st); q["lines"].append({"row": "bar", "from": float(st["from"]), "to": float(st["to"]), "h": 130, "at": ref(m, st["start_word"]), "over": 18, "colour": "accent"}); return q
