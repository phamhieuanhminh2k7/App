# the designer's sheets: 8x4 stills, 4 px gap, a 20 px label with the second; words file with seconds
import sys, os, json, glob
sys.path.insert(0, "engine"); import safe, programs
from PIL import Image, ImageDraw, ImageFont
src, out, tmp = sys.argv[1], sys.argv[2], sys.argv[3]; fps = 2.5
os.makedirs(tmp, exist_ok=True); os.makedirs(out, exist_ok=True)
with safe.heavy("whole road: stills of the reference"):
    p = programs.run(["ffmpeg", "-y", "-v", "error", "-threads", "2", "-i", src, "-vf", f"fps={fps},scale=216:384", "-threads", "2", os.path.join(tmp, "%04d.png")], 300, "stills")
assert not p.returncode, p.stderr[-800:]
fs = sorted(glob.glob(os.path.join(tmp, "*.png"))); F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
for s in range(0, len(fs), 32):
    S = Image.new("RGB", (1760, 1624), (128, 0, 128)); g = ImageDraw.Draw(S)
    for i, f in enumerate(fs[s:s+32]):
        x, y = i % 8 * 220, i // 8 * 406; g.rectangle((x, y, x+215, y+19), fill=(30, 30, 30)); g.text((x+4, y+2), f"{(s+i)/fps:.1f}", font=F, fill=(255, 220, 0)); S.paste(Image.open(f), (x, y+20))
    S.save(os.path.join(out, f"sheet {s//32+1}.png"))
T = json.load(open(os.path.join(os.path.dirname(src), "times.json"), encoding="utf-8"))
with open(os.path.join(out, "words.txt"), "w", encoding="utf-8") as h:
    h.write("n\tstart\tend\tword\n" + "".join(f"{i}\t{w['s']:.2f}\t{w['e']:.2f}\t{w['w']}\n" for i, w in enumerate(T["words"], 1)))
print(len(fs), "stills")
