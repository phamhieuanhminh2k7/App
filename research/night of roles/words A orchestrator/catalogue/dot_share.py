NAME = "dot_share"
LINE = "a field of dots appears and a part of them lights up: a share, how many out of how many"
KEYS = {"n": "count of dots 4..100", "lit": "how many light up", "start_word": "word number", "lit_word": "word number"}
ASK = '"n": dots in all (4..100), "lit": how many light (1..n); "start_word": on which word the dots appear; "lit_word": on which later word the last one lights.'
from _base import *
def draw(m, st):
    n = int(st["n"]); q = poster(m, st); q["lines"].append({"row": "dots", "n": n, "lit": int(st["lit"]), "cols": 10 if n > 40 else max(2, round(n ** .5)), "h": 420, "at": ref(m, st["start_word"]), "until": ref(m, st["lit_word"]), "colour": "accent"}); return q
