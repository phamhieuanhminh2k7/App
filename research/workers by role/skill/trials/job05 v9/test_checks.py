# the checks on a small known good file, an empty one, and planted faults
import copy, sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
sq = [{"t": "rect", "x": 10 + i, "y": 10, "w": 60, "h": 60, "fill": "#884422"} for i in range(4)]
ids = ["flour", "eggs", "milk", "salt", "whisk", "rest", "fry"]
good = {"background": "#553322", "card": "#fff4dd", "parts": {i: sq for i in ids}, "items": [{"id": "title", "text": "Pancakes", "tx": 300, "ty": 140, "font": 100, "at": 0}]}
for n, i in enumerate(ids):
    ing = n < 4
    good["items"].append({"id": i, "text": TEXT[i], "part": i, "x": 120, "y": 320 + n * 210, "size": 160, "tx": 330, "ty": 370 + n * 210, "font": 56,
                          "at": 1 + n * 1.5 if ing else 8 + (n - 4) * 3, "from": [1200, 320 + n * 210] if ing else None, "dur": 1 if ing else 0})
print("good:", check(copy.deepcopy(good)))
print("empty:", len(check({})), check({})[:3])
bad = copy.deepcopy(good); bad["items"][2]["y"] = 330; bad["items"][5]["at"] = 3; bad["items"][7]["text"] = "Fry 2 minutes"
for f in check(bad): print("  ", f)
