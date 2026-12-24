# the user's wish. Its check is written first: sugar present with its own icon, fourth... third of the ingredients, everything else still true
import sys, os, json, copy, time
HERE = os.path.dirname(__file__); sys.path[:0] = [HERE, "tools"]
from concurrent.futures import ThreadPoolExecutor
from role_run import call
from common import *
import orders as O, build as B

WISH = "Add 1 tbsp sugar as a new ingredient, right after the eggs."
ING = ["flour", "eggs", "sugar", "milk", "salt"]
def wcheck(d): return check(d, ING)          # sugar listed with its exact text, own icon, in order after eggs and before milk, no overlap, all other rules
L = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
def save(n, d): json.dump(d, open(os.path.join(HERE, n), "w", encoding="utf-8"), indent=1)
def parsed(text):
    try: d = load(text); return d, wcheck(d)
    except Exception as e: return None, [f"file does not parse as JSON ({str(e)[:80]})"]

PLAIN = (O.PLAIN.replace('ids title, flour, eggs, milk, salt,', 'ids title, flour, eggs, sugar (text "1 tbsp sugar"), milk, salt,')
         .replace("in the order flour, eggs, milk, salt.", "in the order flour, eggs, sugar, milk, salt."))
assert PLAIN.count("sugar") == 3 and "eggs, sugar, milk, salt." in PLAIN

def untouched(old, new):
    """what the wish did not need but changed: icons, colours, texts"""
    out = [f"icon {n} redrawn" for n in old["parts"] if new["parts"].get(n) != old["parts"][n]]
    out += [k + " colour changed" for k in ("background", "card") if old[k] != new.get(k)]
    a = {i["id"]: i for i in old["items"]}; b = {i["id"]: i for i in new["items"]}
    out += [f"{i}: row moved or retimed" for i in a if i in b and any(a[i].get(k) != b[i].get(k) for k in ("x", "y", "size", "at", "font"))]
    return out

def alone(way, model):
    run = os.path.join(HERE, way + "_fix"); old = L(way + ".json"); t = time.time()
    order = PLAIN + "\n\nThe user asks for a change: " + WISH
    ask = order + "\n\nYour file so far:\n" + json.dumps(old, separators=(",", ":")) + "\n\nChange only what this needs, keep everything else, and answer with the whole file."
    r = call(run, "fix", model, ask, os.path.join(run, "answer1.txt"), timeout=600)
    d, f = parsed(r["text"]); hist = [len(f)]; print(way, "fix first:", len(f), f[:10], flush=True)
    if f:
        r2 = call(run, "fix-repair", model, O.repair(order, r["text"], f), os.path.join(run, "answer2.txt"), timeout=600)
        d2, f2 = parsed(r2["text"]); hist.append(len(f2)); print(way, "fix after repair:", len(f2), f2[:10], flush=True)
        if d2 is not None and len(f2) <= len(f): d, f = d2, f2
    if d: save(way + "_fixed.json", d)
    save(way + "_fix.result.json", {"history": hist, "faults": f, "clock": round(time.time() - t, 1), "also_changed": untouched(old, d) if d else None})

# ---------- the skill's way: sheet, order and check changed; the new icon to its drawer, the places to the placer; code keeps the rest ----------
SHEET = O.SHEET.replace('eggs "2 eggs", milk', 'eggs "2 eggs", sugar "1 tbsp sugar", milk')
DRAW = SHEET + """

The user asked: """ + WISH + """
Draw ONE new icon, "sugar" (a sugar bowl or bag with a spoonful of sugar), in the same style as the others, in its own box 0..100: 8 to 25 shapes, parts that belong together overlap, outlines brown #3a2a1a stroke width 2 to 4, palette colours only, nothing painted only in the card colour.
A shape is one of: {"t":"rect","x","y","w","h","r","fill","stroke","width"}, {"t":"circle","cx","cy","r","fill","stroke","width"}, {"t":"ellipse","cx","cy","rx","ry","fill","stroke","width"}, {"t":"line","x1","y1","x2","y2","stroke","width"}, {"t":"poly","pts":[[x,y],...],"fill","stroke","width"}. Only these shape kinds and keys exist.
The icons already there (do not draw them again; match their style): """
PLACE = (O.PLACE.replace(O.SHEET, SHEET).replace("For each of the 7 ids flour, eggs, milk", "For each of the 8 ids flour, eggs, sugar, milk")
         .replace("for the four ingredients", "for the five ingredients").replace("order flour, eggs, milk, salt, each", "order flour, eggs, sugar, milk, salt, each")
         + "\n\nAdded rule: the free gap between the bottom of the salt icon and the top of the whisk icon is at least 50 px larger than every other gap between rows.\n\nThe user asked: " + WISH)
assert "sugar" in PLACE and "8 ids" in PLACE

def gapcheck(d):
    it = {i["id"]: i for i in d["items"]}; ids = ING + ["whisk", "rest", "fry"]
    if any(i not in it for i in ids): return []
    g = [it[b]["y"] - it[a]["y"] - it[a]["size"] for a, b in zip(ids, ids[1:])]; k = len(ING) - 1
    return [] if g[k] >= max(g[:k] + g[k+1:]) + 50 else [f"the free gap between the salt row and the whisk row is {g[k]} px; it must be at least 50 px larger than every other gap between rows (gaps now {g}): move rows or make icons a little smaller (not under 140)"]

def skill():
    run = os.path.join(HERE, "b_fix"); old = L("b.json"); parts = L("b_parts.json"); keep = L("b_rows.json"); t = time.time()
    r = call(run, "drawer", "sonnet", DRAW + json.dumps({"flour": parts["flour"]}, separators=(",", ":")) + '\nAnswer with ONLY {"parts":{"sugar":[...]}}. Check your answer against every rule before you give it.', os.path.join(run, "sugar.txt"), timeout=600)
    parts = {**parts, "sugar": load(r["text"])["parts"]["sugar"]}                     # code takes only the new icon
    def made(rows):
        d, rows2, under = B.tidy(parts, rows, ING); d = B.centre(d); return d, rows2, wcheck(d) + gapcheck(d) + B.centred_check(d)
    ask = PLACE + "\n\nYour answer before the change:\n" + json.dumps({"items": keep["rows"]}, separators=(",", ":"))
    p = call(run, "placer", "haiku", ask, os.path.join(run, "place1.txt"), timeout=600)
    d, rows, f = made(load(p["text"])["items"]); hist = [len(f)]; print("b fix first:", len(f), f[:10], flush=True)
    if f:
        p2 = call(run, "placer-repair", "haiku", O.repair(PLACE, p["text"], f), os.path.join(run, "place2.txt"), timeout=600)
        d2, rows2, f2 = made(load(p2["text"])["items"]); hist.append(len(f2)); print("b fix after repair:", len(f2), f2[:10], flush=True)
        if len(f2) <= len(f): d, rows, f = d2, rows2, f2
    save("b_fixed.json", d); save("b_fix.result.json", {"history": hist, "faults": f, "clock": round(time.time() - t, 1), "also_changed": untouched(old, d)})

with ThreadPoolExecutor(3) as pool:
    for x in [pool.submit(alone, "a", "haiku"), pool.submit(alone, "c", "sonnet"), pool.submit(skill)]: x.result()
for w in "abc": print(w, json.dumps(L(w + "_fix.result.json")))
