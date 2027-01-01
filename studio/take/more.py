# Adds blocks the game does not have to the studio's pack: sandbags, barbed wire, trench boards (Trenchline, MIT). Run it after blocks.py; twice does no harm.
#   python take/more.py <folder of trenchline> <studio data>/packs/minecraft
import json, os, shutil, sys
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; A = os.path.join(src, "assets", "trenchline"); J, R = os.path.join(out, "blocks.json"), os.path.join(out, "blocks.rgba")
for f in (J, R):
    if not os.path.exists(f + ".before"): shutil.copy2(f, f + ".before")
P = json.load(open(J, encoding="utf8")); L = np.fromfile(R, np.uint8).reshape(-1, 16, 16, 4); add = []; bare = lambda s: s.split(":")[-1]; SIX = ("down", "up", "north", "south", "west", "east")
CUBES = {"sandbags": "sandbags", "trench_boards": "trench_boards", "corrugated_iron": "corrugated_iron", "bunker_concrete": "bunker_concrete"}       # full blocks: one stands on them
SHAPES = {"sandbag_pile": {"": "sandbags"}, "sandbag_slab": {"type=bottom": "sandbag_slab", "type=top": "sandbag_slab_top"}, "barbed_wire": {"": "barbed_wire"}, "concertina_wire": {"": "concertina_wire"}, "low_wire": {"": "low_wire"}, "duckboards": {"facing=north": "duckboards", "facing=east": ("duckboards", 90)}}
def layer(n):
    """the number of a picture; a new one is put at the end, one that is there is painted anew"""
    global L
    im = np.array(Image.open(os.path.join(A, "textures", "block", n + ".png")).convert("RGBA").crop((0, 0, 16, 16))); k = "block/" + n
    if k in P["layers"] and k not in P.get("added", []): raise SystemExit(f"The pack has its own picture called {n}.")
    if k not in P["layers"]: P["layers"].append(k); P["clear"].append(0); P.setdefault("added", []).append(k); L = np.concatenate([L, im[None]])
    i = P["layers"].index(k); L[i] = im; P["clear"][i] = int((im[..., 3] < 255).any()); return i
def shape(n):
    d = json.load(open(os.path.join(A, "models", "block", n + ".json"))); t = d["textures"]; E = []
    for e in d["elements"]: r = e.get("rotation"); E.append({"a": e["from"], "b": e["to"], "f": {s: [layer(bare(t[c["texture"][1:]]).split("/")[-1]), c.get("uv"), c.get("rotation", 0), 0, ""] for s, c in e["faces"].items()}, **({"r": r} if r else {})})
    return {"e": E, "ao": True}
for n, tex in CUBES.items(): i = layer(tex); P["shapes"][n] = {"e": [{"a": [0, 0, 0], "b": [16, 16, 16], "f": {s: [i, None, 0, 0, s] for s in SIX}}], "ao": True}; P["states"][n] = {"v": {"": [{"model": n}]}}
for n, V in SHAPES.items():
    S = {}
    for st, m in V.items(): m, y = m if isinstance(m, tuple) else (m, 0); P["shapes"]["tl_" + m] = shape(m); S[st] = [{"model": "tl_" + m, **({"y": y} if y else {})}]
    P["states"][n] = {"v": S}
assert len(L) == len(P["layers"]) == len(P["clear"])
L.tofile(R); json.dump(P, open(J, "w", encoding="utf8"), separators=(",", ":"))
w = os.path.join(out, "where from.txt"); s = open(w, encoding="utf8").read()
if "Trenchline" not in s: open(w, "a", encoding="utf8").write("Sandbags, wire, trench boards, iron and concrete: Trenchline, MIT licence.\n")
print("added:", ", ".join([*CUBES, *SHAPES]), "-", len(P["layers"]), "pictures in all")
