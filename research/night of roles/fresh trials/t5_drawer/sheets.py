# every piece, every settled state, both input sets (final pieces) -> sheet.png, stills4.png, look strips
import os, sys, json, base64, io
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from PIL import Image, ImageDraw, ImageFont
import piececheck as check, specs
run = os.path.relpath(HERE) + "/runs/second"; ids = list(specs.ALL)
check.build(run, ids); jobs = []
for i in ids:
    for tag in "AB":
        fr, st = check.timeline(specs.ALL[i], tag); jobs.append({"id": i, "tag": tag, "frames": fr, "shots": st})
out = check.shoot(run, jobs, "trial t5 stills"); os.remove(run + "/frames.json"); os.remove(run + "/jobs.json")
pics = {(R["id"], R["tag"]): [Image.open(io.BytesIO(base64.b64decode(s))).convert("RGB").crop((0, 300, 1080, 1500)) for s in R["shots"]] for R in out}
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
def tile(im, w=270, h=300): return im.resize((w, h), Image.LANCZOS)
S = Image.new("RGB", (8 * 274 + 16, len(ids) * 304), (128, 128, 128)); g = ImageDraw.Draw(S)
for r, i in enumerate(ids):
    for c, tag in enumerate("AB"):
        for k, im in enumerate(pics[(i, tag)]): S.paste(tile(im), (c * (4 * 274 + 16) + k * 274, r * 304))
    g.text((4, r * 304 + 2), i, font=font, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
S.save(HERE + "/sheet.png")
four = [("diver", 1), ("tank", 2), ("reefmap", 3), ("divecomputer", 2)]
W = Image.new("RGB", (4 * 274 - 4, 300), (128, 128, 128))
for j, (i, k) in enumerate(four): W.paste(tile(pics[(i, "A")][k]), (j * 274, 0))
W.save(HERE + "/stills4.png")
# strips for the look: the same layout as the original look.py (3 x 2 tiles of 216 x 240)
os.makedirs(HERE + "/runs/look", exist_ok=True)
for i in ids:
    L = Image.new("RGB", (3 * 222, 2 * 266), (128, 128, 128)); d = ImageDraw.Draw(L)
    items = [(im, f"s={k}") for k, im in enumerate(pics[(i, "A")])] + [(pics[(i, "B")][-1], "other inputs")]
    for j, (im, cap) in enumerate(items):
        x, y = (j % 3) * 222, (j // 3) * 266; L.paste(tile(im, 216, 240), (x, y + 24)); d.text((x + 4, y + 2), cap, font=font, fill=(0, 0, 0))
    L.save(f"{HERE}/runs/look/{i}.png")
