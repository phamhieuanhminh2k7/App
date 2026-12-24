# one small picture of every piece, to see them once
import sys, os
sys.path.insert(0, "research/night of roles/words A orchestrator"); import pipe as W, pics, safe
K = W.K
DEMO = {"sheet": {"label": "paper", "flat": "no"}, "hairline": {"label": "0.1 mm"}, "folding": {"faces": [["paper", 0], ["two", 1], ["four", 2]]}, "block": {"label": "fold 7", "from": 3, "to": 6}, "push": {"label": "fold 7", "give_word": 3}, "column": {"from": 10, "to": 23, "counter_word": "fold"},
        "beside": {"thing": "building", "name": "building", "from": 10, "to": 23, "counter_word": "fold", "win": "column"}, "space": {"from": 23, "to": 30, "counter_word": "fold"}, "moon": {"from": 30, "to": 42, "counter_word": "fold", "pass_word": 2}, "figure": {"text": "42"}, "crowd": {"n": 30, "lit": 8}, "container": {"from": 0, "to": .7, "label": "honey"},
        "icon": {"thing": "clock", "move": "pop"}, "many": {"thing": "flower", "count": 30}, "travel": {"thing": "bee"}, "beat": {"thing": "bee", "rate_text": "200/s"}, "fall": {"thing": "paper"}, "parade": {"sign": "x2"}, "line_burst": {"at_words": [1, 2]}, "grid": {"at_words": [0, 1, 2, 3]}, "tiny": {"label": "fold 7", "near": "no"}}
words = [{"w": w, "s": .3 + i * .5, "e": .7 + i * .5} for i, w in enumerate("one two three four five".split())]
screens = []; ws = []
for j, (n, st) in enumerate(DEMO.items()):
    g = "night" if n in ("space", "moon", "beside", "column") else "paper"; txt = "paper" if g == "night" else "ink"
    ws += [{"w": f"{w['w']}", "s": w["s"] + j * 3, "e": w["e"] + j * 3} for w in words]
    screens.append({"enter": {"how": "cut"}, "ground": g, "text": txt, "poster": True, "zone": [90, 250, 950, 700], "lines": ["one two three four five"], "paint": "picture", "note": {"piece": n, "set": st, "ink": txt, "key": "sun" if g == "night" else "accent", "refs": "one two three four five".split()}})
D = "research/night of roles/words A orchestrator/runs/pieces"
W.write(D + "/times.json", {"words": ws, "length": ws[-1]["e"] + 1, "audio": None})
W.write(D + "/score.json", {"title": "pieces", "times": "times.json", "code": "../../pics.py", "look": {"font": "impact", "ground": "paper", "text": "ink", "accent": "accent", "colours": W.LOOK["colours"]}, "screens": screens})
with safe.heavy("words A pieces"):
    F = K.Film(D + "/score.json")
    K.sheet([(F.picture(x.t1 - 3, .25), n) for x, n in zip(F.screens, DEMO)], 7, D + "/pieces.png", 210)
print(len(DEMO), "drawn")
