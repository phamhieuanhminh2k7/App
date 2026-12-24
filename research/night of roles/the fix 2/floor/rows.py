# THE ROWS of any video built on the floor: every thing on screen with its id, the seat that owns it, its settings,
# its states with their words and seconds, what it is joined to. From the built page itself, so no hand-made copy. Code only.
import re, json, collections, colorsys
NAMES = {"white": "#f4f1e8", "black": "#141418", "grey": "#8a8f99", "red": "#e0402a", "orange": "#f2771f", "yellow": "#ffd23f", "gold": "#e9b22e", "green": "#2fa35a",
         "slate": "#545e75", "blue": "#2f62ff", "lightblue": "#6fb7ff", "navy": "#14213d", "purple": "#7a4bd6", "pink": "#ff6fa5", "brown": "#8a5a32", "cream": "#f4e9cc", "teal": "#2e7d6b", "darkgreen": "#0e3b2e"}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def colour_name(h):
    a = rgb(h); return min(NAMES, key=lambda n: sum(w * (x - y) ** 2 for w, x, y in zip((3, 4, 2), a, rgb(NAMES[n]))))
def place(box, W, H):
    cx, cy = (box[0] + box[2]) / 2 / W, (box[1] + box[3]) / 2 / H; a = max(0, box[2] - box[0]) * max(0, box[3] - box[1]) / (W * H)
    return f"{'top' if cy < .36 else 'bottom' if cy > .64 else 'middle'}{' left' if cx < .36 else ' right' if cx > .64 else ''}, {'huge' if a > .4 else 'big' if a > .15 else 'medium' if a > .04 else 'small'}"
def areas(frames, pal):
    """how much of a recorded drawing each colour covers"""
    out = collections.Counter()
    for f in frames[::max(1, len(frames) // 6)]:
        for t, a, c, al, _ in f:
            if al < .5: continue
            if t == "r": s = a[2] * a[3]
            elif t == "c": s = 3.14 * a[2] * a[2]
            elif t == "p": s = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(a, a[1:] + a[:1]))) / 2
            elif t == "l": s = a[4] * ((a[2] - a[0]) ** 2 + (a[3] - a[1]) ** 2) ** .5
            elif t == "o": s = 6 * (a[2] + a[3]) / 2 * a[4]
            else: s = a[3] * a[3]
            out[str(pal.get(c, c)).lower()] += s
    return [c for c, _ in out.most_common() if c.startswith("#")]
def rows_of(things, words, frame, drawings=None, catalogue=None, about=None, plan_targets=None):
    W, H = frame; groups = collections.OrderedDict()
    for t in things:
        stem = re.sub(r"(~.*)$", "", t["id"]); stem = re.sub(r"_?\d+$", "", stem) or stem
        if stem.startswith("ground"): key = ("bg",)
        elif stem in ("cap", "caption"): key = ("captions",)
        else: key = (t["owner"]["n"], t["owner"]["name"], stem, t["kind"] if t["kind"] != "kv_box" else "box")
        groups.setdefault(key, []).append(t)
    def word_at(sec): return max([i for i, w in enumerate(words) if w["s"] <= sec + .06] or [0])
    out = []
    for n, (key, L) in enumerate(groups.items(), 1):
        born, gone = min(t["born"] for t in L), max(t["gone"] for t in L)
        box = [min(t["mid"][0] for t in L), min(t["mid"][1] for t in L), max(t["mid"][2] for t in L), max(t["mid"][3] for t in L)]
        texts = list(dict.fromkeys(x for t in L for x in t["texts"]))
        if L[0]["kind"] == "shapes" and drawings:
            cols = []
            for t in L: cols += areas(drawings.get(t["id"]) or drawings.get(re.sub(r"_\d+$", "", t["id"])) or [], {})
        else: cols = [c for c, _ in collections.Counter(t["colours"][0] for t in L if t["colours"]).most_common()] + [c for t in L for c in t["colours"][1:]]
        cols = list(dict.fromkeys(cols))
        if key == ("bg",): kind, name = "background", "the background"
        elif key == ("captions",): kind, name = "words", "the words on screen (subtitles)"
        else:
            on, seat, stem, k = key; base = re.sub(r"[_\d]+$", "", stem)
            if stem.startswith("word"): kind, name = "words", "words on screen: " + " ".join(texts)[:60]
            elif k == "text": kind, name = ("number" if any(re.search(r"\d", x) for x in texts) else "text"), f"text '{' / '.join(texts)[:40]}'" + ("" if base in ("label", "") else f" ({base.replace('_', ' ')})")
            elif k == "shapes": kind, name = "drawing", f"drawing of the {base.replace('_', ' ')}"
            elif k == "map": kind, name = "map", "the map of the world with its coloured countries"
            else: kind, name = "shapes", f"{len(L)} x {stem.replace('_', ' ')}" + (f" ({k.replace('kv_', '')})" if k else "")
        info = (about or {}).get(re.sub(r"[_\d]+$", "", L[0]["id"]))
        what = f"{info['what']}" if info else ((catalogue or {}).get(key[1], "") if len(key) > 1 else "")
        ev = sorted({round(e["t"], 1) for t in L for e in t["events"] if e["t"] > born + .4 and e["key"] in ("s", "num", "h", "y", "text", "fill", "color", "part", "x")})
        states = []
        for s in ev:
            if not states or s - states[-1]["at"] > .5: states.append({"at": s, "word": words[word_at(s)]["w"], "i": word_at(s)})
        out.append({"id": f"i{n}", "name": name, "kind": kind, "what": what[:90], "seat": (f"{key[1]} (call {key[0]})" if len(key) > 1 else "captions" if key == ("captions",) else "the stage"),
                    "things": list(dict.fromkeys(t["id"] for t in L)), "born": round(born, 2), "gone": round(gone, 2), "box": box, "colours": [c for c in cols[:8]], "colour": colour_name(cols[0]) if cols else "", "place": place(box, W, H),
                    "texts": texts[:6], "states": states[:8], "words": [word_at(born), word_at(max(born, gone - .2))]})
    for t in things:                                           # a kind that holds coloured parts names them (countries of a map)
        for q in t.get("parts") or []:
            if q["to"] - q["from"] < 1: continue
            out.append({"id": f"i{len(out) + 1}", "name": q["name"], "kind": "part", "what": "a part of " + t["id"] + " painted on it", "seat": f"{t['owner']['name']} (call {t['owner']['n']})", "things": [t["id"]], "key": q["key"], "born": q["from"], "gone": q["to"],
                        "box": t["mid"], "colours": [q["colour"].lower()], "colour": colour_name(q["colour"]), "place": "on the " + t["id"], "texts": [], "states": [], "words": [word_at(q["from"]), word_at(q["to"])]})
    for r in out:                                              # joined: a text lying inside a shape of the same call
        if r["kind"] in ("text", "number"):
            h = next((o for o in out if o is not r and o["kind"] in ("shapes", "drawing") and o["born"] < r["gone"] and r["born"] < o["gone"] and o["box"][0] <= r["box"][0] + 5 and o["box"][1] <= r["box"][1] + 5 and o["box"][2] >= r["box"][2] - 5 and o["box"][3] >= r["box"][3] - 5), None)
            if h: r["on"] = h["id"]
    return out
