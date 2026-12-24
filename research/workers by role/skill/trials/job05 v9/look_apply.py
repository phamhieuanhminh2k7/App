# the look's two changes: size is code's (build.py, 58 -> 66); the gap between ingredients and steps goes to the placer, with a check of its own
import sys, os, json
HERE = os.path.dirname(__file__); sys.path[:0] = [HERE, "tools"]
from role_run import call
from common import *
import orders as O, build as B

def gapcheck(d):
    it = {i["id"]: i for i in d["items"]}; ids = ["flour", "eggs", "milk", "salt", "whisk", "rest", "fry"]
    g = [it[b]["y"] - it[a]["y"] - it[a]["size"] for a, b in zip(ids, ids[1:])]
    return [] if g[3] >= max(g[:3] + g[4:]) + 50 else [f"the free gap between the salt row and the whisk row is {g[3]} px; it must be at least 50 px larger than every other gap between rows (gaps now {g}): move rows or make icons a little smaller (not under 140)"]

keep = json.load(open(os.path.join(HERE, "b_rows.json"))); parts = json.load(open(os.path.join(HERE, "b_parts.json")))
full = lambda d: check(d) + gapcheck(d)
d, rows, under = B.tidy(parts, keep["rows"]); print("size change by code, faults:", full(d))
wish = O.PLACE + "\n\nAdded rule: the free gap between the bottom of the salt icon and the top of the whisk icon is at least 50 px larger than every other gap between rows, so ingredients and steps read as two groups."
r = call(os.path.join(HERE, "b"), "placer-look", "haiku", O.repair(wish, json.dumps({"items": rows, "note": ""}), full(d)), os.path.join(HERE, "b", "place_look.txt"), timeout=600)
d2, rows2, u2 = B.tidy(parts, load(r["text"])["items"]); f2 = full(d2); print("after placer:", len(f2), f2, "under", u2)
if len(f2) <= len(full(d)): d, rows, under = d2, rows2, u2
json.dump(d, open(os.path.join(HERE, "b_look.json"), "w"), indent=1); json.dump({"rows": rows, "under": under}, open(os.path.join(HERE, "b_rows.json"), "w"), indent=1)
print("final", full(d))
for i in d["items"]: print(i["id"], i.get("x"), i.get("y"), i.get("size"), i["font"], i["at"])
