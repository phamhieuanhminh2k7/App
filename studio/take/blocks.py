# Takes the block textures, block shapes, sky, particles and letters out of the person's own Minecraft into a texture pack of the studio.
#   python take/blocks.py <the game's .jar> <studio data>/packs/minecraft
# Nothing of the game lies in the program: another pack with the same files can take its place. Only read from the jar; nothing in it is run.
import io, json, os, sys, zipfile
import numpy as np
from PIL import Image
jar, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
Z = zipfile.ZipFile(jar); names = set(Z.namelist()); A = "assets/minecraft/"
pic = lambda p: Image.open(io.BytesIO(Z.read(A + "textures/" + p + ".png"))).convert("RGBA")
bare = lambda s: s.split(":")[-1]
# ---- shapes: every block model with its parents followed
def model(n, seen={}):
    if n in seen: return seen[n]
    f = A + "models/" + n + ".json"
    if f not in names: return {"textures": {}, "elements": [], "ao": True}
    d = json.loads(Z.read(f)); up = model(bare(d["parent"])) if d.get("parent") else {"textures": {}, "elements": [], "ao": True}
    t = {k: (v if isinstance(v, str) else v.get("sprite", "")) for k, v in d.get("textures", {}).items()}
    seen[n] = {"textures": {**up["textures"], **t}, "elements": d.get("elements", up["elements"]), "ao": d.get("ambientocclusion", up["ao"])}; return seen[n]
def sprite(t, ref):
    for _ in range(9):
        if not ref.startswith("#"): break
        ref = t.get(ref[1:], "")
    return bare(ref)
used, shapes = {}, {}
def layer(s): return used.setdefault(s, len(used))
for f in sorted(names):
    if not f.startswith(A + "models/block/") or not f.endswith(".json"): continue
    n = f[len(A + "models/"):-5]; m = model(n)
    if not m["elements"]: continue
    E = []
    for e in m["elements"]:
        F = {}
        for side, c in e.get("faces", {}).items():
            s = sprite(m["textures"], c["texture"] if c["texture"].startswith("#") else "#" + c["texture"])
            if A + "textures/" + s + ".png" not in names: break
            F[side] = [layer(s), c.get("uv"), c.get("rotation", 0), 1 if "tintindex" in c else 0, c.get("cullface", "")]
        else:
            r = e.get("rotation"); E.append({"a": e["from"], "b": e["to"], "f": F, **({"r": r} if r else {}), **({} if e.get("shade", True) else {"flat": 1})})
    if E: shapes[n[6:]] = {"e": E, "ao": m["ao"]}
states = {}
for f in sorted(names):
    if f.startswith(A + "blockstates/") and f.endswith(".json"):
        d = json.loads(Z.read(f)); pick = lambda v: [{k: (bare(x)[6:] if k == "model" else x) for k, x in w.items() if k in ("model", "x", "y", "uvlock")} for w in (v if isinstance(v, list) else [v])]
        if "variants" in d: states[f.split("/")[-1][:-5]] = {"v": {k: pick(v) for k, v in d["variants"].items()}}
        else: states[f.split("/")[-1][:-5]] = {"m": [{"when": p.get("when"), "a": pick(p["apply"])[:1]} for p in d["multipart"]]}
# ---- pictures: one layer of 16 x 16 each; a moving one gives its first picture
L = np.zeros((len(used), 16, 16, 4), np.uint8); clear = []
for s, i in used.items():
    im = pic(s); w = im.width; im = im.crop((0, 0, w, w))
    L[i] = np.array(im if w == 16 else im.resize((16, 16), Image.NEAREST)); clear.append(int((L[i][..., 3] < 255).any()))
L.tofile(os.path.join(out, "blocks.rgba"))
json.dump({"layers": list(used), "clear": clear, "shapes": shapes, "states": states}, open(os.path.join(out, "blocks.json"), "w"), separators=(",", ":"))
for a, b in {"environment/clouds": "clouds", "environment/celestial/sun": "sun", "environment/celestial/moon/full_moon": "moon", "environment/rain": "rain", "environment/snow": "snow", "misc/shadow": "shadow", "font/ascii": "letters", "colormap/grass": "grass_colours", "colormap/foliage": "leaf_colours", "block/water_still": "water"}.items():
    if A + "textures/" + a + ".png" in names: pic(a).save(os.path.join(out, b + ".png"))
# ---- particles: one sheet of 8 x 8 and 16 x 16 pictures
P = {}; S = Image.new("RGBA", (512, 512)); x = y = h = 0
for f in sorted(names):
    if f.startswith(A + "textures/particle/") and f.endswith(".png"):
        n = f.split("/")[-1][:-4]
        if n.startswith("sga") or "poplar" in n: continue
        im = pic("particle/" + n); im = im.crop((0, 0, im.width, min(im.height, im.width)))
        if x + im.width > 512: x, y, h = 0, y + h, 0
        if y + im.height > 512: continue
        S.paste(im, (x, y)); P[n] = [x, y, im.width, im.height]; x += im.width; h = max(h, im.height)
S.save(os.path.join(out, "particles.png")); json.dump(P, open(os.path.join(out, "particles.json"), "w"), separators=(",", ":"))
open(os.path.join(out, "where from.txt"), "w").write("Taken from the person's own Minecraft (" + os.path.basename(jar) + "). Owner of these pictures: Mojang. For trying out; another pack with the same files can take their place.\n")
print(len(shapes), "shapes,", len(used), "pictures,", len(states), "blocks,", len(P), "particles")
