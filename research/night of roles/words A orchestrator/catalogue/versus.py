NAME = "versus"
LINE = "two things stand against each other, top against bottom, a bar between them"
KEYS = {"split_after": "word number"}
ASK = '"split_after": the number of the last word of the first side. "lines" must put no line across that border.'
from _base import *
def draw(m, st):
    top = [L for L in st["lines"] if L[-1] <= st["split_after"]]; bot = [L for L in st["lines"] if L[0] > st["split_after"]]; out = []
    for side, y0, y1 in ((top, 330, 780), (bot, 960, 1420)):
        for k, ln in enumerate(lines(m, {"lines": side, "stress": st["stress"]})):
            y = y0 + (y1 - y0) * (k + .5) / len(side); ln.update(xy=[520, round(y)], size=min(190 if "*" in ln["say"] else 140, round((y1 - y0) / len(side) * .8)), fit=None); ln.pop("fit"); out.append(ln)
    return {"lines": out, "shapes": [{"kind": "rect", "x": 520, "y": 872, "w": 760, "h": 22, "colour": "accent", "at": ref(m, st["split_after"]) + "+4"}]}
