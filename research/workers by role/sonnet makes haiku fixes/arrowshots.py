# one still per arrow fix at the second where most was added; and numbers for "early" and "warm"
import json, os, sys, glob
from PIL import Image
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); sys.path.insert(0, H)
from shots import shoot, RUNS, subj, S
jobs = []; at = {}
for n in RUNS:
    a = json.load(open(f"{H}/runs/{n}/video.check.json")); b = json.load(open(f"{H}/fixes/arrow/{n}/video.check.json"))
    gain = [(y["n"] - x["n"], y["t"]) for x, y in zip(a["frames"], b["frames"])]
    plus = [t for d, t in gain if d > 0]; t = round(plus[len(plus) // 2], 2) if plus else 23
    at[n] = (t, len(plus), plus[:1], plus[-1:])
    jobs.append({"video": f"{H}/fixes/arrow/{n}/video.js", "times": f"{subj(n)}/times.json", "out": f"{H}/stills/arrow-at/{n}", "at": [t]})
    e = json.load(open(f"{H}/fixes/early/{n}/video.check.json"))
    d = [y["t"] for x, y in zip(a["frames"], e["frames"]) if x["h"] != y["h"]]
    def warm(k):
        v = []
        for i in range(3):
            im = Image.open(f"{H}/stills/fix/warm/{n}-{k}/{i}.png").convert("RGB").resize((54, 96)); px = list(im.getdata()); v.append(sum(p[0] - p[2] for p in px) / len(px))
        return sum(v) / 3
    print(n, "arrow", at[n], "| early: seconds changed", len(d), d[:2], d[-1:], "| warm R-B", round(warm("before")), "->", round(warm("after")))
shoot(jobs, "arrowat")
rows = [(n, f"at {at[n][0]} s\nshows in {at[n][1]} looks", [f"{H}/stills/arrow-at/{n}/0.png"]) for n in RUNS]
ims = [Image.open(r[2][0]) for r in rows]; W = Image.new("RGB", (5 * 410, 2 * 760), "white")
from PIL import ImageDraw
for i, (r, im) in enumerate(zip(rows, ims)):
    x, y = (i % 5) * 410, (i // 5) * 760; W.paste(im.resize((400, 711)), (x, y + 40)); ImageDraw.Draw(W).text((x + 4, y + 10), f"{r[0]} {r[1]}".replace(chr(10), " "), fill=(0, 0, 0))
W.save("C:/Users/Quan/AppData/Local/Temp/claude/s/537217195572/scratchpad/smhf/arrow_at.png")
