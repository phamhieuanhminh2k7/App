NAME = "count_up"
LINE = "a counter runs up (or down) and lands on the figure as its word is heard: growth, a climbing amount"
KEYS = {"from": "number", "to": "number", "unit": "short text", "land_word": "word number"}
ASK = '"from", "to": the counter runs between these plain numbers and ends on "to"; "unit": a short unit after the number or ""; "land_word": the word on which it arrives (at least the third word).'
from _base import *
def draw(m, st):
    q = poster(m, st)
    for ln in q["lines"]: ln["weight"] = .8 if "*" not in ln["say"] else 1
    q["lines"].append({"row": "count", "from": float(st["from"]), "to": float(st["to"]), "format": "{:,.0f}" + (" " + st["unit"] if st["unit"] else ""), "h": 560, "at": "start", "until": ref(m, st["land_word"]), "over": 30, "colour": "accent"}); return q
