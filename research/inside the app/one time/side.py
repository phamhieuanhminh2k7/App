"""python side.py <the workflow's film> <the one-time film> out.png 0.7 2.0 ...  -> the same seconds of both, the workflow above."""
import subprocess, sys, io
from PIL import Image, ImageDraw, ImageFont
a, b, out, *t = sys.argv[1:]; w, h = 200, 356; f = ImageFont.truetype("arial.ttf", 20); im = Image.new("RGB", (w * len(t), 2 * h + 60), "white"); d = ImageDraw.Draw(im)
for r, (p, n) in enumerate(((a, "the workflow of agents in the app"), (b, "built once by one strong model with helpers"))):
    d.text((6, r * (h + 30) + 4), n, fill="black", font=f)
    for i, s in enumerate(t): im.paste(Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", s, "-i", p, "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout)), (i * w, r * (h + 30) + 28))
im.save(out)
