# lays pictures of a video together for my own eyes: python show.py <out.png> <width of one> <columns> <files ...>   (files may have *)
import sys, glob
from PIL import Image
out, w, c, *F = sys.argv[1:]; w, c = int(w), int(c); F = [f for g in F for f in sorted(glob.glob(g))]; P = [Image.open(f).convert("RGB") for f in F]; P = [p.resize((w, p.height * w // p.width), Image.LANCZOS) for p in P]; rows = [P[i:i + c] for i in range(0, len(P), c)]; s = Image.new("RGB", (w * c, sum(max(p.height for p in r) for r in rows))); y = 0
for r in rows:
    for k, p in enumerate(r): s.paste(p, (k * w, y))
    y += max(p.height for p in r)
s.save(out); print(len(P), s.size)
