# two rows, ten moments: yesterday's film on top, this one below. Through the one lock.
import sys, os, subprocess
sys.path.insert(0, "engine"); import safe
from PIL import Image, ImageDraw, ImageFont
import io
HERE = os.path.dirname(os.path.relpath(__file__)) or "."
T = [0.8, 3.0, 6.0, 11.6, 13.6, 20.6, 23.2, 28.6, 38.8, 46.2]
rows = [("YESTERDAY", "research/kinds by skill/words on screen/remake/hero/remake voice.mp4"), ("WORDS D (v3)", HERE + "/video v3.mp4")]
W, H = 270, 480; im = Image.new("RGB", (len(T) * (W + 6), 2 * (H + 40)), (110, 110, 110)); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
with safe.heavy("words D: side by side"):
    for r, (name, src) in enumerate(rows):
        d.text((8, r * (H + 40) + 8), name, font=f, fill=(255, 255, 255))
        for i, t in enumerate(T):
            b = subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
            x, y = i * (W + 6), r * (H + 40) + 40; im.paste(Image.open(io.BytesIO(b)).convert("RGB"), (x, y)); d.text((x + 6, y + 4), f"{t:g} s", font=f, fill=(255, 230, 0), stroke_width=3, stroke_fill=(0, 0, 0))
im.save(HERE + "/side by side.png")
