# the stills of a video's shots as one sheet to look at: stills.py <video> <out.jpg>
import glob, os, re, sys
from PIL import Image
v, out = sys.argv[1:3]; F = {}
for f in sorted(glob.glob(f"projects/{v}/flow/mc/stills/Shot*.png"), key=os.path.getmtime): F[re.search(r"Shot (\d+)", f)[1]] = f
I = [Image.open(F[k]).convert("RGB") for k in sorted(F)]; W = 480; I = [i.resize((W, i.height * W // i.width)) for i in I]; h = max(i.height for i in I); c = 5; o = Image.new("RGB", (W * c, h * ((len(I) + c - 1) // c)), "white")
for n, i in enumerate(I): o.paste(i, (n % c * W, n // c * h))
o.save(out, quality=85); print(len(I), o.size)
