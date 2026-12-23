"""Holds the four clips against the SOURCE numbers, not against the module's own arithmetic. Every picture, not every third."""
from demos import *
import itertools
raw = {"nor": N, "chn": N, "wrl": N, "coal": C, "gas": C, "wind": C}
def raw_at(i, x):
    P = sorted((float(k), v) for k, v in json.load(open(HERE + "/../numbers/" + ("norway cars" if raw[i] is N else "coal uk") + ".json", encoding="utf-8"))["series"][i]["points"].items())
    return P
R = {i: raw_at(i, 0) for i in raw}
for name, ch in (("scale", A), ("race", B), ("guess", G), ("cross", K)):
    f, sec = D[name]; bad = {"names touch": 0, "number is not the height of its dot": 0, "number shown inside a gap": 0}; jump = (0, 0); old = {}; faintest = 1
    for k in range(round(sec * FPS)):
        t = k / FPS; p = Pic(t, dry=True); ch.draw(p, t); v = ch.track.at(t); T = [q for q in p.log if q["kind"] == "text" and q["a"] > .05 and q.get("role") in ("name", "value", "kept", "ring", "gap", "band", "guess", "axis", "scale", "year")]
        for a, b in itertools.combinations(T, 2):
            x, y = a["box"], b["box"]
            if min(x[2], y[2]) - max(x[0], y[0]) > 0 and min(x[3], y[3]) - max(x[1], y[1]) > 0: bad["names touch"] += 1; bad.setdefault("first", (round(t, 2), a["s"], b["s"]))
        heads = {q["id"]: q for q in p.log if q["kind"] == "dot"}
        for q in T:
            if q.get("role") != "value" or q["a"] < .3: continue
            h = heads[q["id"]]; b = ch.box; cy = (h["box"][1] + h["box"][3]) / 2; cx = (h["box"][0] + h["box"][2]) / 2
            val = v["lo"] + (b[3] - cy) / (b[3] - b[1]) * (v["hi"] - v["lo"]); year = ch.span[0] + (cx - b[0]) / (b[2] - b[0]) * (ch.span[1] - ch.span[0]); n = float(re.sub(r"[<%]", "", q["s"]))
            if abs(n - val) > (.6 if n >= 10 else .11): bad["number is not the height of its dot"] += 1; bad.setdefault("firstn", (round(t, 2), q["s"], round(val, 2)))
            c = max((x for x, _ in R[q["id"]] if x <= year + .001), default=0); d = min((x for x, _ in R[q["id"]] if x > c), default=c)
            if d - c > 1 and min(abs(year - c), abs(d - year)) > .35: bad["number shown inside a gap"] += 1; bad.setdefault("firstg", (round(t, 2), q["s"], round(year, 2)))
        L = ch.places(t)
        for i, y in L.items():
            if i in old and ch._seen(i, t) > .05 and abs(y - old[i]) > jump[0]: jump = (round(abs(y - old[i])), round(t, 2), i)
        old = L
    print(name, bad, "largest step of a visible name in one picture:", jump, "places changed:", {i: [round(s, 1) for s in q] for i, q in ch.swaps.items()})
# out of the finished pictures: where is the white heart of the bright pen?
import numpy as np
for name, ch, L in (("scale", A, [(3, 2013, 10), (5.8, 2013, 100), (8.6, 2020, 100), (11, 2025, 100)]), ("race", B, [(2.4, 2015, 100), (7, 2025, 100)]), ("guess", G, [(2.7, 2000, 70), (4.8, 2012, 70), (10, 2025, 70)]), ("cross", K, [(6.9, 2016, 70)])):
    for t, year, hi in L:
        im = np.asarray(picture(D[name][0], t)).astype(int); i = ch.ids[0]; X = ch.X(year); M = (im.min(2) > 215); M[:, :int(X - 12)] = 0; M[:, int(X + 12):] = 0; M[:ch.box[1] - 15] = 0; M[ch.box[3] + 15:] = 0
        ys, xs = np.nonzero(M); val = (ch.box[3] - ys.mean() - .5) / (ch.box[3] - ch.box[1]) * hi; print(f"{name} {t} s: {i} {year} read out of the picture {val:.2f}, source {dict(R[i])[year]}, x off by {xs.mean() + .5 - X:.1f}")
print("Norway through only 2011, 2015, 2020, 2025 would be off by", off_the_source(N.series("nor"), [2011, 2015, 2020, 2025]))
