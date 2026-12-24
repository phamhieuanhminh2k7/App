# small stills from a film at named seconds, through the PC's lock:  python frames.py OUT.png "video@t,t,t" ...   (one row per video)
import sys, os, subprocess, io
sys.path.insert(0, "engine"); import safe
from PIL import Image, ImageDraw, ImageFont
def grab(v, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", "scale=270:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")
if __name__ == "__main__":
    out, rows = sys.argv[1], [a.split("@") for a in sys.argv[2:]]; font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
    with safe.heavy("the stage: stills"):
        P = [[(t, grab(v, t)) for t in ts.split(",")] for v, ts in rows]
    w = 270; h = max(p.height for r in P for _, p in r); n = max(len(r) for r in P)
    im = Image.new("RGB", (n * (w + 6), len(P) * (h + 22)), (70, 70, 70)); d = ImageDraw.Draw(im)
    for y, r in enumerate(P):
        for x, (t, p) in enumerate(r):
            im.paste(p, (x * (w + 6), y * (h + 22) + 20)); d.text((x * (w + 6) + 4, y * (h + 22) + 2), f"{t} s", font=font, fill=(255, 220, 0))
    im.save(out)
