# what the stills show, as numbers: empty share (from the PNGs), smallest part and parts on each other (from the boxes code measured at the same seconds)
import json, os, sys
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); AT = json.load(open(f"{H}/base/seconds.json")); SIX = ["food", "thermostat", "evaporator", "compressor", "condenser", "valve"]
def empty_share(png):
    e = Image.open(png).convert("L").filter(ImageFilter.FIND_EDGES); n = flat = 0
    for y in range(4, 952, 24):
        if 680 <= y < 758: continue          # the subtitle band
        for x in range(4, 532, 24):
            c = e.crop((x, y, min(x + 24, 536), min(y + 24, 956))); n += 1; flat += sum(1 for v in c.tobytes() if v > 24) < 6
    return flat / n
def run(name, check="video.check.json", stills=None, at=AT):
    C = json.load(open(f"{H}/{name}/{check}", encoding="utf-8")); d = stills or f"{H}/stills/{name}"
    emp = [empty_share(f"{d}/{i}.png") for i in range(len(at))]; small = []; piled = []; cut = under = 0
    for t in at:
        f = min(C["boxes"], key=lambda f: abs(f["t"] - t)); c_ = u_ = 0
        for k, b in f["ids"].items():
            if k in SIX and b:
                area = max(1, (b[2] - b[0]) * (b[3] - b[1])); vis = max(0, min(1080, b[2]) - max(0, b[0])) * max(0, min(1920, b[3]) - max(0, b[1])) / area
                c_ |= .1 < vis < .9; u_ |= vis > .1 and max(0, min(1515, b[3]) - max(1385, b[1])) * (b[2] - b[0]) / area > .15
        cut += c_; under += u_
    for t in at:
        f = min(C["boxes"], key=lambda f: abs(f["t"] - t)); vis = {}
        for k, b in f["ids"].items():
            if k in SIX and b:
                c = [max(0, b[0]), max(0, b[1]), min(1080, b[2]), min(1920, b[3])]
                if c[2] > c[0] and c[3] > c[1] and (c[2] - c[0]) * (c[3] - c[1]) > .5 * (b[2] - b[0]) * (b[3] - b[1]): vis[k] = c
        if vis: small.append(min((max(c[2] - c[0], c[3] - c[1]), k) for k, c in vis.items()))
        ks = list(vis)
        for i in range(len(ks)):
            for j in range(i):
                a, b = vis[ks[i]], vis[ks[j]]; w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
                if w > 0 and h > 0 and w * h > .33 * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])): piled.append((t, ks[j], ks[i]))
    return {"empty_mean": round(sum(emp) / len(emp), 2), "empty_max": round(max(emp), 2), "stills_half_empty": sum(e > .6 for e in emp), "smallest": min(small) if small else None, "stills_piled": len({p[0] for p in piled}), "stills_part_cut": cut, "stills_part_under_subtitles": under, "pairs": sorted({f"{p[1]}+{p[2]}" for p in piled})}
if __name__ == "__main__":
    for n in sys.argv[1:]: print(n, run(n))
