"""stills of results. python research/foundation/designs/stills.py --good <id> ...   | from stills import sheet"""
import sys, os, json, importlib, tempfile, subprocess, shutil
sys.path[:0] = ["research/foundation/designs", "engine"]
from PIL import Image, ImageDraw, ImageFont
def shoot(items):
    """items: [(svg text, w, h)] -> pictures, in order (None where there is none)"""
    d = tempfile.mkdtemp(prefix="designs-svg-"); lst = []; out = []
    for i, (s, w, h) in enumerate(items):
        if not s: continue
        f = os.path.join(d, f"{i}.svg"); open(f, "w", encoding="utf-8").write(s); lst.append(dict(svg=f, png=f[:-3] + "png", w=w, h=h))
    json.dump(lst, open(os.path.join(d, "list.json"), "w")); 
    if lst: subprocess.run(["node", "research/foundation/designs/shoot.mjs", os.path.join(d, "list.json")], check=False, stdout=subprocess.DEVNULL, timeout=60 + 3 * len(lst))
    for i in range(len(items)):
        f = os.path.join(d, f"{i}.png"); out.append(Image.open(f).convert("RGB").copy() if os.path.exists(f) else None)
    shutil.rmtree(d, ignore_errors=True); return out
def sheet(job, results, labels, file, times=None, high=360):
    """one row per result (labelled), one column per moment"""
    times = times or job.STILLS; items = []
    for r in results:
        for t in times:
            try: s = job.svg(json.loads(json.dumps(r)), t)
            except Exception: s = None
            items.append((s, job.W, job.H))
    pics = shoot(items); w = round(high * job.W / job.H); n = len(times); L = 46
    im = Image.new("RGB", (L + n * (w + 6), 22 + len(results) * (high + 6)), "#222"); d = ImageDraw.Draw(im); f = ImageFont.truetype("arial.ttf", 15); g = ImageFont.truetype("arialbd.ttf", 26)
    for k, t in enumerate(times): d.text((L + k * (w + 6) + 4, 3), f"{t:g} s", font=f, fill="#ddd")
    for i, l in enumerate(labels):
        y = 22 + i * (high + 6); d.text((8, y + 6), str(l), font=g, fill="#fff")
        for k in range(n):
            p = pics[i * n + k]
            if p: im.paste(p.resize((w, high), Image.LANCZOS), (L + k * (w + 6), y))
    os.makedirs(os.path.dirname(file), exist_ok=True); im.save(file); return file
if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if a != "--good"]:
        j = importlib.import_module("jobs." + n); rs = [j.GOOD, j.build(json.loads(json.dumps(j.GOOD_CHOICE)))]
        if j.svg(rs[0], j.STILLS[0]) is None: print(n, "has no picture;\n" + j.text(rs[0]) + "\n---\n" + j.text(rs[1])); continue
        print(sheet(j, rs, ["G", "B"], f"research/foundation/designs/pictures/good/{n}.png"))
