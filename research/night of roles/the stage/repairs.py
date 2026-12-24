# THE REPAIRS CODE CAN DO, no model, decided from the check's own findings:
#   join a lone little word to its phrase; hold a screen until its last word was seen 0.5 s; clear a leftover (the join
#   becomes a cut); drop a drawing's label that says a word the line says; grow a too small word; hold the picture before a
#   blank one; scale an empty screen's layout up into the safe zone (easing between screens).
#   python "research/night of roles/the stage/repairs.py" NAME ...      (NAME from results.json) -> traces/NAME repaired, before after.png
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path[:0] = ["research/night of roles/the stage", "engine"]
import safe, pixels, trace_words as TW, stage_checks as C, kinetic as K
from run import save, H
SAFE = (60, 220, 1020, 1580)

def decide(tr, out, plan=None):
    """the faults -> a list of repairs (plain data)"""
    out = C.check(tr, plan, merge=False)
    R = {"cut": [], "drop": {}, "grow": {}, "hold": [], "join": []}; frames = tr["frames"]
    def at(t): return min(frames, key=lambda f: abs(f["t"] - t))
    for a, b, what in out["LEFTOVER"]:
        ss = [w["s"] for w in at(a)["words"] if w["s"]]
        if ss: R["cut"].append(max(ss))
    for a, b, what in out["DOUBLE"]:
        k = what.split("'")[1]; L = [w for w in at((a + b) / 2)["words"] if C.norm(w["txt"]) == k]
        types = [w for w in L if w["src"] == "type"]; labels = [w for w in L if w["src"] == "label"]
        if labels and types: R["drop"].setdefault(f"{types[0]['s']}|{k}", "all")
        elif len(labels) > 1: R["drop"][f"{labels[0]['s']}|{k}"] = max(labels, key=lambda w: w.get("seen", 0))["col"]
    for a, b, what in out["TINY"]:
        k = what.split("'")[1]; h = int(what.split("' ")[1].split()[0])
        R["grow"][k] = max(R["grow"].get(k, 1), min(1.6, 60 / max(h, 1)))
    for a, b, what in out["TIMING"]:
        if "is gone after" in what: R["hold"].append((a, b))
    for a, b, what in out["LONE"]: R["join"].append(a)
    return R

def apply_film(F, R):
    S = F.screens
    for n in set(R.get("cut", [])):
        x = S[n - 1]; x.enter = {"how": "cut", "over": 0, "to": "up"}; S[n - 2].stay = x.t0
    for a, b in R.get("hold", []):                                    # the word's screen stays until the word was seen half a second
        f = round(b * 30)
        for x, y in zip(S, S[1:]):
            if abs(y.t0 - f) <= 6:
                d = min(9, max(0, round((a + .5) * 30) - y.t0))
                if d and y.t0 + d < y.t1 - 6: y.t0 += d; x.t1 += d; x.stay = x.t1 + y.enter["over"]
    for a in R.get("join", []):                                       # the second word comes with the first: never one little word alone
        f = a * 30
        for x in S:
            if x.t0 - 3 <= f < x.t1:
                w = sorted([t for t in x.things if t.kind == "word" and t.on is not None], key=lambda t: t.on)
                if len(w) > 1 and w[1].on - w[0].on <= 12: w[1].born = w[0].born
                break

_word = K.Kit.word
CURRENT = {"drop": {}, "grow": {}}
def word(kit, text, size, colour, M, name="black", track=-.01, alpha=1.0):
    k = C.norm(text); th = TW.CUR["thing"]; key = f"{TW.CUR['screen']}|{k}"
    d = CURRENT["drop"].get(key)
    if d is not None and th is None and (d == "all" or list(kit.colour(colour)) != d): return
    g = CURRENT["grow"].get(k, 1)
    if g > 1:                                                  # bigger about its own middle
        l, t, r, b = K.ink(text, name, track); cx, cy = (l + r) / 2 * size, (t + b) / 2 * size
        M = M @ K.T(cx, cy) @ K.S(g) @ K.T(-cx, -cy)
    _word(kit, text, size, colour, M, name, track, alpha)
K.Kit.word = word

def zooms(F, raw):
    """per screen: (scale, dx, dy) that fills the safe zone, only for screens that leave much of it empty"""
    Z = {}
    for x in F.screens:
        B = []
        for f, img, words, shapes, names in raw:
            if not (x.t0 + max(8, x.enter["over"], int(.6 * (x.t1 - x.t0))) <= f < x.t1): continue          # where things have settled
            B += [w["b"] for w in words if w["a"] > .7] + [s[1] for s in shapes if (s[1][2] - s[1][0]) < 1000]
        if not B: continue
        x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)
        if x0 < 0 or y0 < 0 or x1 > 1080 or y1 > 1920 or x1 - x0 < 50: continue
        k = min((SAFE[2] - SAFE[0]) / (x1 - x0), (SAFE[3] - SAFE[1]) / (y1 - y0), 1.45)
        if k < 1.08: k = 1.0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        tx, ty = (SAFE[0] + SAFE[2]) / 2, (SAFE[1] + SAFE[3]) / 2
        # also move it to the middle of the zone when it sits far off it
        if k == 1.0 and abs(cy - ty) < 150: tx, ty = cx, cy
        Z[x.n] = (k, tx - k * cx, ty - k * cy)
    return Z

def zoom_at(F, Z, f):
    x = F.screens[max(i for i, s in enumerate(F.screens) if s.t0 <= f or i == 0)]; z = Z.get(x.n, (1, 0, 0))
    q = (f - x.t0) / 9
    if x.n > 1 and q < 1 and x.enter["how"] != "cut":
        p = Z.get(x.n - 1, (1, 0, 0)); q = q * q * (3 - 2 * q); z = tuple(a + (b - a) * q for a, b in zip(p, z))
    return z

def render(score, R, step=3, only=None):
    """-> the repaired trace and its pictures"""
    CURRENT["drop"], CURRENT["grow"] = R.get("drop", {}), R.get("grow", {})
    F = K.Film(os.path.abspath(score)); apply_film(F, R)
    raw = [(f, *TW.one_frame(F, f)) for f in range(0, F.frames, step)]
    Z = zooms(F, raw) if R.get("fit", True) else {}; frames, images, prev, held = [], [], None, None
    for f, img, words, shapes, names in raw:
        k, dx, dy = zoom_at(F, Z, f)
        if abs(k - 1) > .001 or abs(dx) > 1 or abs(dy) > 1:
            s = .25; ground = tuple(int(v) for v in img[2, 2])
            img = np.asarray(Image.fromarray(img).transform((img.shape[1], img.shape[0]), Image.AFFINE, (1 / k, 0, -dx * s / k, 0, 1 / k, -dy * s / k), Image.BICUBIC, fillcolor=ground))
            mv = lambda b: [int(k * b[0] + dx), int(k * b[1] + dy), int(k * b[2] + dx), int(k * b[3] + dy)]
            for w in words: w["b"] = mv(w["b"])
            shapes = [(a, mv(b), c, d) for a, b, c, d in shapes]
        m = pixels.measure(img, prev)
        if R.get("fit", True) and m["used"] < .005 and held is not None and f > 6:
            img, words, shapes, names = held; m = pixels.measure(img, prev)
        else: held = (img, words, shapes, names)
        prev = img
        frames.append({"t": round(f / 30, 3), "words": words, "pic": TW.pic_item(shapes), "names": names, **m}); images.append(img)
    tr = {"painted": sorted({t.spoken for x in F.screens for t in x.things if t.kind == "word" and t.spoken is not None and getattr(t, "painted", False)}), "w": 1080, "h": 1920, "fps": 10, "kind": "words",
          "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in F.words], "screens": [{"n": x.n, "t0": x.t0 / 30, "t1": x.t1 / 30} for x in F.screens], "frames": frames}
    return tr, images

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ALL = json.load(open(H + "/results.json", encoding="utf-8")); rows, report = [], {}
    for name in sys.argv[1:]:
        r = next(x for x in ALL if x["name"] == name); before = C.load(name); o0 = C.check(before, r.get("plan")); R = decide(before, o0, r.get("plan"))
        with safe.heavy("the stage: repair " + name):
            CURRENT["drop"], CURRENT["grow"] = {}, {}
            _, raw0 = render(r["score"], {"fit": False})
            after, raw1 = render(r["score"], R)
        save(name + " repaired", after); o1 = C.check(after, r.get("plan"))
        c0, c1 = C.counts(o0), C.counts(o1); report[name] = {"before": c0, "after": c1, "repairs": R, "left": o1}
        print(name, "\n  before", {k: v for k, v in c0.items() if v}, "\n  after ", {k: v for k, v in c1.items() if v}, "\n  repairs", R)
        # the two moments of this result where most was repaired
        worst = []
        for k in ("DOUBLE", "EMPTY", "LONE", "TINY", "LEFTOVER", "STATE"):
            for a, b, w in o0[k]: worst.append((k, round((a + b) / 2, 1) if k != "LONE" else a + .1, w))
        picked = []
        for w in worst:
            if len(picked) < 2 and w[0] not in [p[0] for p in picked]: picked.append(w)
        for k, t, what in picked:
            i = min(range(len(raw0)), key=lambda i: abs(i / 10 - t))
            rows.append((name, t, k, raw0[i], raw1[i]))
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15); w, h = 270, 480
    im = Image.new("RGB", (len(rows) * (w + 10), 2 * (h + 26) + 40), (60, 60, 60)); d = ImageDraw.Draw(im)
    for i, (name, t, k, a, b) in enumerate(rows):
        x = i * (w + 10); d.text((x + 4, 4), f"{name} {t} s", font=font, fill=(255, 255, 255)); d.text((x + 4, 22), f"fault: {k}", font=font, fill=(255, 210, 0))
        im.paste(Image.fromarray(a), (x, 62)); d.text((x + 4, 44), "before", font=font, fill=(255, 140, 140))
        im.paste(Image.fromarray(b), (x, 62 + h + 26)); d.text((x + 4, 62 + h + 5), "after", font=font, fill=(140, 255, 140))
    im.save(H + "/before after.png")
    json.dump(report, open(H + "/repairs.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
