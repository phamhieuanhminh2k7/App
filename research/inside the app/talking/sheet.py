# One sheet: the same shot from every way, a row each, six stills in their order.  python "research/inside the app/talking/sheet.py" <shot> <out.png> <film name part> [...]
import os, re, sys, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "..", "..", "..", "cache", "talking", "videos")
n, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]; w, h, side = 178, 316, 150; f = ImageFont.truetype("arialbd.ttf", 19); rows = []
for x in names:
    g = sorted(glob.glob(os.path.join(V, f"film_*{n}*_{x}", "flow", "mc", "drafts", f"Shot {n} *.png")), key=os.path.getmtime)
    if g: rows.append((x, Image.open(g[-1]).convert("RGB")))
s = Image.new("RGB", (side + 6 * w, len(rows) * h), "white"); d = ImageDraw.Draw(s)
for r, (x, im) in enumerate(rows):
    d.multiline_text((8, r * h + 12), re.sub(r"_(?=[^_]*$)", "\nrun ", x).replace("_", " ").replace(" v2", "\ncontract 2").replace(" v3", "\ncontract 3"), font=f, fill="black")
    for k in range(6): W = im.width // 3; H = W * 1280 // 720; s.paste(im.crop((k % 3 * W, k // 3 * H, k % 3 * W + W, k // 3 * H + H)).resize((w, h), Image.LANCZOS), (side + k * w, r * h))
    d.line([(0, r * h), (s.width, r * h)], fill="black", width=2)
s.save(out); print(out, s.size, [x for x, _ in rows])
