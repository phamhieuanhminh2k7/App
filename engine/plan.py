# The plan the preview draws from: every time worked out, every style filled in, every word and character as a small
# picture. So the preview never has to understand the language, and its timing cannot differ from the finished video.
import os, json, math, hashlib
from PIL import Image
from draw import EPS

def make(dr, folder):
    """-> the plan (plain data). Pictures go to folder. The still frames it needs must be there already (see stills)."""
    os.makedirs(folder, exist_ok=True); made = {}
    def once(key, work):
        """the names of pictures made before, or makes them now"""
        key = ("plan", *key)
        if key not in dr.known: dr.known[key] = work()
        for name in dr.known[key][0]: made[name] = True
        return dr.known[key]
    def keep(im):
        name = hashlib.sha1(im.tobytes() + str(im.size).encode()).hexdigest()[:16] + ".png"
        if name not in made:
            if not os.path.exists(os.path.join(folder, name)): im.save(os.path.join(folder, name), compress_level=1)
            made[name] = True
        return name
    def item(i):
        it = dr.it[i]; a, b = dr.span(i); k = it["kind"]; par = dr.proj.parent[i]
        o = {x: y for x, y in it.items() if x not in ("start", "end", "length", "style", "note", "locked", "source", "parts", "text", "font", "made_up", "changes", "effects")}
        o.update(a=a, b=b); dr.val(i, "x", 0, a); dr.effects(i, a, ())
        o["changes"] = [{"at": at, "over": c.get("over", 0), "ease": c.get("ease", "straight"), "set": c["set"], **({"every": every, "until": until} if every else {})}
                        for (at, _, _, _, every, until), c in zip(dr._ch[i], sorted(it.get("changes", []), key=lambda c: dr.proj.time(c["at"], i)))]
        o["effects"] = [{**{x: y for x, y in e.items() if x not in ("start", "end", "length")}, "s": s, "f": f} for e, s, f in dr._fx[i]]
        if k in ("clip", "cutout") or (k == "image" and dr.p["resources"][it["resource"]]["type"] == "animation"): o["src"] = list(dr.proj.from_to(i))
        if k == "cutout":
            wide, _, box = dr.piece_size(i, a); o["box"] = box; st = dr.stacked(i); o["k"] = dr.base_scale(i, a)
            if it.get("piece"):                 # a ready-made piece is its own picture (wrapped words, count badges): the page shows that picture
                im, _ = dr.piece(i, a); o["piece_pic"] = once(("piece", i, json.dumps(dr.resolved(i)), im.size), lambda: [[keep(im.convert("RGB"))]])[0][0]; o["box"] = [0, 0, im.width, im.height]
            if st: o["at"] = list(st[:2])
            if "cover" in it:
                fr = dr.media.frame(it["resource"], dr.second(i, a))
                o["cover"] = [{"area": c["area"], "color": list(fr.getpixel(tuple(map(int, c["color_from"]))) if "color_from" in c else c.get("color", (0, 0, 0)))} for c in it["cover"]]
        if k == "box": rn = dr.it[it["on"]]["resource"] if "on" in it else dr.it[par]["resource"]; o["around"] = dr.region(rn, it["around"])
        if k == "text":
            o["words"] = it["text"]
            look = {x: it.get(x) for x in ("text", "size", "font", "color", "label_box", "align", "width", "height", "shadow", "outline", "reveal")}
            def pic(now=None):
                def write(): im, ax, ay, half = dr.words(it, now); return [keep(im)], ax, ay, half
                f, ax, ay, half = once(("text", json.dumps(look), now), write); return {"file": f[0], "ax": ax, "ay": ay, "half": half}
            o["pic"] = pic()
            if "reveal" in it:                  # as far as the words have come, at every frame: the preview takes the last step before its moment
                o["steps"] = []
                for n in range(math.ceil(a * dr.fps - 1e-6), math.ceil(b * dr.fps - 1e-6)):
                    now = dr.shown(i, n / dr.fps)
                    if not o["steps"] or o["steps"][-1][1] != now: o["steps"].append([n / dr.fps, now])
                o["steps"] = [[at, pic(now) if now else None] for at, now in o["steps"]]
        if k == "image":
            rn = it["resource"]; r = dr.p["resources"][rn]
            def open_it(): pics = [dr.media.picture(rn, it.get("recolor"), it.get("faces") == "left", j) for j in range(len(dr.media.opened(rn)[0]))]; return [keep(p[0]) for p in pics], pics[0][1:]
            o["pics"], (o["ax"], o["ay"], o["tall"]) = once(("image", dr.media.mark(rn), json.dumps([r, dr.p["resources"].get(r.get("same_colors_as"), {}).get("recolor"), it.get("recolor"), it.get("faces")])), open_it); o["lasts"] = dr.proj.m[rn].get("length", 0)
        if k == "scene":
            bg = it.get("background", {})
            if "blur_at" in bg or "blur" in bg:
                rn, s, cut = dr.blur_from(i, a); m = dr.proj.m[rn]; own = "blur_at" not in bg; c = [m["width"] / 2, m["height"] / 2]
                if cut and own and not it.get("layout", {}).get("stack"): r = dr.region(rn, dr.it[cut]["crop"]); c = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
                o["blur"] = {"resource": rn, "center": c, "strength": bg.get("strength", 0.32), **({"of": cut} if own else {"second": s})}
            elif "glow" in bg:
                size = tuple(map(int, dr.zone_of(i))); steps = sorted([(a, 0)] + [(c["at"], c["over"]) for c in o["changes"] if "glow" in c["set"]])
                o["glows"] = [{"at": at, "over": over, "file": once(("glow", size, bg.get("strength"), tuple(dr.val(i, "glow", bg["glow"], at + over + EPS))), lambda: [[keep(dr.background(i, at + over + EPS, size))]])[0][0]} for at, over in steps]
        if it.get("enter", {}).get("how") == "mask":
            sh = dr.media.picture(it["enter"]["shape"])[0]; o["enter"] = {**it["enter"], "pic": once(("shape", dr.media.mark(it["enter"]["shape"])), lambda: [[keep(sh)]])[0][0], "w": sh.width, "h": sh.height}
        if "parts" in it: o["parts"] = [item(c["id"]) for c in it["parts"]]
        return o
    def rim(w, h): dr.edges(Image.new("RGB", (w, h)), (0, 0, 0), 0); return [[keep(Image.merge("LA", (Image.new("L", (w, h)), dr._vig[(w, h)])).convert("RGBA"))]]
    vig = {f"{w}x{h}": once(("rim", w, h), lambda: rim(w, h))[0][0] for w, h in {tuple(map(int, z[2:])) for z in dr.zones.values()} | {(m["width"], m["height"]) for n, m in dr.proj.m.items() if dr.p["resources"].get(n, {}).get("type") == "footage"}}
    tracks = [{"id": t["id"], "kind": t["kind"], "zone": list(map(int, dr.zones[t.get("zone", "frame")])), "zone_name": t.get("zone", "frame"), "items": [item(i["id"]) for i in t["items"]]} for t in dr.p["tracks"] if t["kind"] in ("shots", "overlay")]
    def spoken(i): s = dr.it[i].get("source", {}); a, b = dr.span(i); at = lambda w: a + (w["s"] - s.get("from", 0)) / s.get("speed", 1); return [[w["w"], round(at(w), 2)] for w in dr.proj.m[dr.it[i]["resource"]].get("words", []) if a - 0.05 <= at(w) < b]
    say = [{"a": dr.span(i["id"])[0], "b": dr.span(i["id"])[1], "id": i["id"], "text": " ".join(w for w, _ in spoken(i["id"])), "words": spoken(i["id"])} for t in dr.p["tracks"] if t["kind"] == "voice" for i in t["items"]]
    sounds = [{"id": t["id"], "kind": t["kind"], "items": [{"id": i["id"], "a": dr.span(i["id"])[0], "b": dr.span(i["id"])[1], "resource": i["resource"], "text": dr.p["resources"][i["resource"]].get("text", "")} for i in t["items"]]} for t in dr.p["tracks"] if t["kind"] in ("voice", "music", "sound")]
    media = {n: {"mark": dr.media.mark(n), "w": m["width"], "h": m["height"], "fps": m["fps"], "last": int(round(m["length"] * m["fps"])) - 1} for n, m in dr.proj.m.items() if n in dr.p["resources"] and dr.p["resources"][n]["type"] == "footage"}
    return {"title": dr.p["title"], "W": dr.W, "H": dr.H, "fps": dr.fps, "total": dr.total, "count": dr.count, "outside": dr.p["canvas"].get("outside", {"fill": "color"}), "media": media, "edges": vig, "tracks": tracks, "sounds": sounds, "say": say, "pictures": list(made)}

def stills(dr):
    """the few footage frames needed before the plan can be made: the cut-outs whose empty side is trimmed or covered"""
    out = {}
    for i, it in dr.it.items():
        if it["kind"] == "cutout": out.setdefault(it["resource"], set()).add(dr.media.index(it["resource"], dr.second(i, dr.span(i)[0])))
    return out
