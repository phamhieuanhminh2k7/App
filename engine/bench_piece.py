# THE WORKBENCH FOR "A PIECE OF A REFERENCE, MADE WITH FREE FOOTAGE" (28 December 2026, research/inside the app/who tells whom): on top of engine/bench.py.
#   its own: material (sees the clips it was given at any second), decide (the record of why, one short entry at the moment of deciding). The rest is the bench's.
import json, os, time
import bench as B, safe, places
from bench import No, say, spec, s_, n_, b_
MAT = os.path.join(B.places.STATE, "night28", "materials")
def materials(): return safe.read_json(os.path.join(MAT, "materials.json"), {}) or {}
def tool(n): return dict(next(t for t in B.TOOLS if t["name"] == n))
WHEN = {**B.WHEN, "crop": {**B.WHEN["crop"], "description": "[x, y, width, height] in the 1280 x 720 picture: only that part, enlarged"}}
WHEN["count"] = {**n_, "description": "how many pictures between from and to (at most 16)"}
TOOLS = [
    spec("reference", "See the reference piece at any second. One second alone is shown large; several side by side; from and to give consecutive pictures (it has 30 a second), which is how you see how things move, ease and blur.", **WHEN),
    spec("words", "The words spoken in the sound, each with the second it begins and ends.", **{"from": n_, "to": n_}),
    spec("material", "See the free clips you were given. Without anything: one still of each, with its name. clip and at: that clip at these seconds of its own.", clip=s_, at=WHEN["at"]),
    *[tool(n) for n in ("files", "read", "write", "change")],
    spec("look", "See your own picture at any second, the way it will be filmed, with the reference's picture of the same second above it (beside: false = only yours). Same ways to ask as for the reference.", **WHEN, beside=b_),
    {**tool("film"), "description": "Films every picture of your page, whole or from second to second, and tells what code saw in them: standstills, single wrong pictures, empty ones, letters cut off by the edge. After it, look is fast until you change a file."},
    spec("decide", "The decision log of the film, for the people who will make the next one: one short entry each time you settle something that could have been done another way (a design, a method, a repair), at the moment you settle it. work: the sort of work in one or two words, the same words for the same sort. seconds: which seconds. chose: what was chosen. instead_of: what else would have been possible. because: the reason, one sentence. assumed: what was taken for granted without being told, or none.",
         ["work", "chose", "instead_of", "because", "assumed"], work=s_, seconds=s_, chose=s_, instead_of=s_, because=s_, assumed=s_)]
NAMES = [t["name"] for t in TOOLS]; B.LINES["reference"] = "reference"; B.REMIND = 14
def frame(clip, t):
    C = materials()["clips"]
    if clip not in C: raise No(f"there is no clip '{clip}'; there are: {', '.join(C)}")
    n = max(1, min(int(C[clip]["seconds"] * 30), round(float(t) * 30) + 1)); return os.path.join(MAT, "frames", clip, f"f{n:05d}.jpg")
def material(d, a):
    C = materials()["clips"]
    if a.get("clip"):
        at = (a.get("at") or [0, C.get(a["clip"], {}).get("seconds", 6) / 2])[:12]; cells = [(frame(a["clip"], t), f"{a['clip']} {t:g} s") for t in at]
    else: cells = [(frame(c, x["seconds"] * .4), f"{c} ({x['seconds']} s)") for c, x in C.items()]
    cols = min(4, len(cells)); w = B.WIDE // cols - 4 if cols > 1 else 1000
    return say("\n".join(f"{c}: {x['about']}" for c, x in C.items()) if not a.get("clip") else C[a["clip"]]["about"], B.jpg(d, B.board([cells[k:k + cols] for k in range(0, len(cells), cols)], cols, w), "material"))
def decide(d, a):
    B.line(d, "log.jsonl", {"at": time.strftime("%H:%M:%S"), "t": round(time.time(), 1), "kind": str(a.get("work") or "?"), "seconds": str(a.get("seconds") or ""), "made": str(a.get("chose") or ""), "reference": "instead of: " + str(a.get("instead_of") or ""), "checked": "because: " + str(a.get("because") or ""), "changed": "assumed: " + str(a.get("assumed") or "")}); return say("kept")
B.EXTRA.update(material=material, decide=decide); do = B.do
