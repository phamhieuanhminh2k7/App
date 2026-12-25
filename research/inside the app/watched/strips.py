"""Every picture of a film on sheets of 48 (12 a row) with its number; cuts marked: python strips.py w1 ..."""
import sys, os, subprocess
sys.path.insert(0, "research/inside the app/watched")
import numpy as np, films as F
from PIL import Image, ImageDraw, ImageFont
f0 = ImageFont.load_default(size=16)
def frames(p, w, h): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-threads", "6", "-i", p, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w, 3)
if __name__ == "__main__":
    for n in sys.argv[1:]:
        V = frames(F.film(n), 156, 278) if n != "cat" else frames(F.film(n), 316, 178); d = f"C:/Users/Quan/AppData/Local/Temp/claude/s/537217195572/scratchpad/watched/{n}"; os.makedirs(d, exist_ok=True); dd = np.array([99] + [np.abs(a.astype(int) - b).mean() for a, b in zip(V, V[1:])])
        C, R, X, Y = (12, 4, 160, 300) if n != "cat" else (6, 6, 320, 200)
        for s in range(0, len(V), C * R):
            S = Image.new("RGB", (C * X, R * Y), (24, 24, 24)); D = ImageDraw.Draw(S)
            for k in range(s, min(len(V), s + C * R)):
                x, y = (k - s) % C * X + 2, (k - s) // C * Y + 20; S.paste(Image.fromarray(V[k]), (x, y)); cut = dd[k] > 14 and dd[k] > 3 * np.median(dd[max(0, k - 8):k + 9]); D.text((x + 2, y - 19), f"{k + 1}" + (" CUT" if cut else ""), fill=(255, 90, 80) if cut else (255, 255, 255), font=f0)
            S.save(f"{d}/{s + 1:04d}.jpg", quality=88)
        print(n, len(V))
