"""One strip of consecutive pictures, larger: python strip.py out.png w1:640-649 ...  (each argument a row of up to 12)"""
import sys, subprocess, numpy as np
sys.path.insert(0, "research/inside the app/watched")
import films as F
from strips import f0
from PIL import Image, ImageDraw
rows = []
for a in sys.argv[2:]:
    n, r = a.split(":"); step = 1
    if "/" in r: r, step = r.split("/")
    p, q = map(int, r.split("-")); step = int(step); w, h = (200, 356) if n != "cat" else (400, 225); c = subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-ss", str(max(0, (p - 1) / 30 - .002)), "-i", F.film(n), "-frames:v", str(q - p + 1), "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    V = np.frombuffer(c, np.uint8).reshape(-1, h, w, 3)[::step]; S = Image.new("RGB", (len(V) * (w + 4), h + 22), (24, 24, 24)); D = ImageDraw.Draw(S)
    for k, v in enumerate(V): S.paste(Image.fromarray(v), (k * (w + 4) + 2, 20)); D.text((k * (w + 4) + 4, 1), f"{n} {p + k * step}", fill="white", font=f0)
    rows.append(S)
O = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), (24, 24, 24)); y = 0
for r in rows: O.paste(r, (0, y)); y += r.height
O.save(sys.argv[1])
