# the skill's way: code merges the drawer's icons and the placer's rows, computes labels and flights
import copy
from common import *
import orders as O

def build(parts, rows, ing=BASE_ING, under=()):
    out = {"background": O.BG, "card": O.CARDC, "parts": parts, "items": []}
    tw = text_w(TEXT["title"], 140)
    out["items"].append({"id": "title", "text": TEXT["title"], "tx": round(540 - tw / 2), "ty": 140, "font": 140, "at": 0, "dur": 0})
    got = {r.get("id"): r for r in rows if isinstance(r, dict)}
    for i in ing + STEPS:
        r = got.get(i)
        if not r or not all(num(r.get(k)) for k in ("x", "y", "size", "at")): continue          # unknown keys dropped
        x, y, s = r["x"], r["y"], r["size"]
        font = 66                                                   # after the look: larger (code computes sizes)
        if i not in under:
            tx = x + s + 30
            while font > 46 and tx + text_w(TEXT[i], font) > 1000: font -= 2
            ty = y + s / 2 - font * .6
            if tx + text_w(TEXT[i], font) > 1005: under = tuple(under) + (i,)
        if i in under:
            font = 56
            tx = min(max(x + s / 2 - text_w(TEXT[i], font) / 2, 75), 1005 - text_w(TEXT[i], font)); ty = y + s + 8
        it = {"id": i, "text": TEXT[i], "part": i, "x": x, "y": y, "size": s, "tx": round(tx), "ty": round(ty), "font": font, "at": r["at"], "dur": 0}
        if i in ing:
            it["dur"] = 1.0
            it["from"] = {"left": [-s - 700, y], "right": [1100, y], "bottom": [x, 1960]}.get(r.get("from"), [1100, y])
        out["items"].append(it)
    return out

def tidy(parts, rows, ing=BASE_ING):
    """code first: for each faulty row try the label under, and the other sides to fly from; keep only if fewer faults"""
    rows = copy.deepcopy(rows); under = ()
    best = len(check(build(parts, rows, ing, under), ing))
    for r in rows:
        if not best: break
        u = tuple(under) + (r.get("id"),)
        n = len(check(build(parts, rows, ing, u), ing))
        if n < best: best, under = n, u
        if r.get("id") in ing:
            for side in ("right", "left", "bottom"):
                was = r.get("from"); r["from"] = side
                n = len(check(build(parts, rows, ing, under), ing))
                if n < best: best = n
                else: r["from"] = was
    return build(parts, rows, ing, under), rows, under

# added after the first stills of (b): the list hugged the left edge and the right third stood empty
def margins(d):
    bx = [b for it in d["items"] if it["id"] != "title" for b in boxes(it, 20)]
    return min(b[1] for b in bx) - CARD[0], CARD[2] - max(b[3] for b in bx)
def centred_check(d):
    l, r = margins(d); return [] if abs(l - r) <= 60 else [f"the list is not centred on the card (margin left {l:.0f}, right {r:.0f})"]
def centre(d):
    d = copy.deepcopy(d); l, r = margins(d); dx = round((r - l) / 2)
    for it in d["items"]:
        if it["id"] == "title": continue
        it["x"] += dx; it["tx"] += dx
        if it.get("from") and abs(it["from"][1] - it["y"]) < 1: it["from"][0] += dx if it["from"][0] > 0 else 0
        elif it.get("from"): it["from"][0] += dx
    return d
