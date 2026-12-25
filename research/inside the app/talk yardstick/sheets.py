"""Pictures to look at. python sheets.py every FILM OUTDIR          every picture, numbered, on sheets
   python sheets.py rows FILM PLAN OUTDIR       one strip a row of the plan (6 pictures over it), with the sentence only
   python sheets.py strip FILM OUT.jpg A-B[/step] [A-B ...] [w=240]      strips of consecutive pictures (numbers from 0)"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
font = lambda s: ImageFont.load_default(size=s)
def size(p): return tuple(map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().strip(",").split(",")[:2]))
def frames(p, w, h, a=0, n=None):
    c = ["ffmpeg", "-v", "error", "-threads", "6"] + (["-ss", f"{max(0, a / 30 - .002):.4f}"] if a else []) + ["-i", p] + (["-frames:v", str(n)] if n else []) + ["-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w, 3)
def rows(plan):
    out = []
    for l in open(plan, encoding="utf8"):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        m = len(c) >= 10 and re.match(r"([\d.]+)-([\d.]+)$", c[1])
        if m: out.append(dict(row=int(c[0]), a=float(m[1]), b=float(m[2]), sentence=c[2], feel=c[3], speaker=c[4], picture=c[5], why=c[6], stressed=c[7], moves=c[8]))
    return out
def sheet(P, L, cols, out, head=""):
    h, w = P[0].shape[:2]; R = -(-len(P) // cols); S = Image.new("RGB", (cols * (w + 4), R * (h + 20) + (34 if head else 0)), (24, 24, 24)); D = ImageDraw.Draw(S); y0 = 34 if head else 0
    if head: D.text((6, 6), head, fill="white", font=font(20))
    for i, (p, l) in enumerate(zip(P, L)): x, y = i % cols * (w + 4) + 2, y0 + i // cols * (h + 20); S.paste(Image.fromarray(p), (x, y + 18)); D.text((x + 2, y), l, fill="white", font=font(14))
    S.save(out, quality=88)
if __name__ == "__main__":
    do, film, *a = sys.argv[1:]; W, H = size(film); up = H > W
    if do == "every":
        os.makedirs(a[0], exist_ok=True); w, h, cols, per = (156, 278, 12, 36) if up else (316, 178, 6, 30); V = frames(film, w, h)
        for s in range(0, len(V), per): sheet(V[s:s + per], [f"{i} {i / 30:.2f}s" for i in range(s, min(len(V), s + per))], cols, os.path.join(a[0], f"{s:04d}.jpg"))
        print(len(V))
    elif do == "rows":
        os.makedirs(a[1], exist_ok=True); w, h = (300, 534) if up else (620, 349); V = frames(film, w, h)
        for r in rows(a[0]):
            t = np.linspace(r["a"] + .25 * min(1, r["b"] - r["a"]), r["b"] - .12, 6); k = [min(len(V) - 1, int(x * 30)) for x in t]; sheet(V[k], [f"{x:.2f}s" for x in t], 6 if up else 3, os.path.join(a[1], f"{r['row']:02d}.jpg"), f"{r['row']}: \"{r['sentence']}\"")
    else:
        w = next((int(x[2:]) for x in a if x.startswith("w=")), 240 if up else 380); h = w * H // W // 2 * 2; P, L = [], []; n = 0
        for x in a[1:]:
            if x.startswith("w="): continue
            r, _, st = x.partition("/"); p, q = map(int, r.split("-")); st = int(st or 1); V = frames(film, w, h, p, q - p + 1)[::st]; P += list(V); L += [f"{p + i * st}  {(p + i * st) / 30:.2f}s" for i in range(len(V))]; n = max(n, len(V))
        sheet(P, L, min(n, 1960 // (w + 4)), a[0])
