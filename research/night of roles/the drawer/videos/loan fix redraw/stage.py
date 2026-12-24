# the picture side of a film, for every video: which drawing, where, in which state, at frame f. Code only.
# One drawing is ONE function of time: its place and its state glide, so it is carried as one motion across screens.
import json, os, sys, importlib.util
H = os.environ.get("DRAWER_HOME") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
if H not in sys.path: sys.path.insert(0, H)
import drawer as D
ST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stage.json"), encoding="utf-8"))
PLACES = {"big": (540, 745, 860), "low": (540, 1125, 640), "top": (540, 630, 660), "small": (330, 1290, 340)}
FN = {n: D.load_drawing(os.path.join(H, d["path"])) for n, d in ST["drawings"].items()}
def state_at(goes, f, over=18):
    s = 0.0
    for at, to in goes:
        if f >= at: s += (to - s) * D.soft((f - at) / min(over, max(8, abs(to - s) * 14)))
    return s
def stage(k, f, sc):
    i = None
    for n, a in enumerate(ST["shots"]):
        if a["from"] <= f < a["to"]: i = n
    if i is None: return
    a = ST["shots"][i]; prev = ST["shots"][i - 1] if i else None; d = ST["drawings"][a["name"]]
    cx, cy, size = PLACES[a["place"]]; pop = 1.0
    if prev and prev["name"] == a["name"] and prev["to"] >= a["from"] - 2:           # the same thing: it travels
        px, py, ps = PLACES[prev["place"]]; q = D.soft((f - a["from"]) / 14); cx, cy, size = px + (cx - px) * q, py + (cy - py) * q, ps + (size - ps) * q
    else: pop = .55 + .45 * D.back((f - a["from"]) / 10)                             # another thing: it comes in
    put_style = ST.get("style") or D.STYLE
    D.put(k, FN[a["name"]], cx, cy, size * pop, state_at(d["goes"], f), f / 30.0, D.colours(ST["palette"], d["label"]), put_style)
