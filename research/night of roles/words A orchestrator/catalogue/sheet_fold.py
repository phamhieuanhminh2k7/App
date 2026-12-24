NAME = "sheet_fold"
LINE = "a drawn sheet of paper with a word on it folds in half and gets thicker (the object of a folding or layering story)"
KEYS = {"faces": "list of [text, word number]"}
ASK = '"faces": [[word written on the sheet, word number], ...]: the first pair stands from the start (use word number 0), each next pair is one fold, on that word. At most 3 pairs; each text at most 8 letters.'
from _base import *
def draw(m, st):
    F = [[t, "start" if k == 0 else ref(m, int(i))] for k, (t, i) in enumerate(st["faces"])]
    return {"poster": True, "lines": lines(m, st), "zone": [90, 288, 950, 640], "paint": "fold_sheet", "note": {"faces": F, "x": 540, "y": 1100, "box": [860, 700]}}
