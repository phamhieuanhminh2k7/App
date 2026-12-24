import os, json, glob, shutil, tempfile, sys
exec(open("research/night of roles/designer skill/trials/sheets.py", encoding="utf-8").read().split("REFS = ")[0])
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17)
R = "research/kinds by skill/map story/remake/one move"; out = f"{HERE}/F"; os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp(prefix="stills_")
with safe.heavy("designer skill: small stills F"):
    r = programs.run(["ffmpeg", "-v", "error", "-threads", "2", "-i", f"{R}/with voice.mp4", "-vf", "fps=2,scale=216:-2", f"{tmp}/%04d.png"], 300)
assert r.returncode == 0, r.stderr
files = sorted(glob.glob(f"{tmp}/*.png")); w, h = Image.open(files[0]).size
for k in range(0, len(files), 32):
    sheet = Image.new("RGB", (8 * (w + 4), 4 * (h + 22)), (128, 0, 128)); d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files[k:k + 32]):
        x, y = i % 8 * (w + 4), i // 8 * (h + 22); sheet.paste(Image.open(f), (x, y + 20)); d.text((x + 4, y + 1), f"{(k + i + 0.5) / 2:.1f} s", font=font, fill=(255, 255, 255))
    sheet.save(f"{out}/sheet {k // 32 + 1}.png")
shutil.rmtree(tmp)
d = json.load(open("research/kinds by skill/map story/remake/voice/words.json", encoding="utf-8")); ws = d.get("words") or [x for l in d.get("lines", []) for x in l.get("words", [])]
open(f"{out}/words.txt", "w", encoding="utf-8").write("n\tstart\tend\tword\n" + "".join(f"{i+1}\t{x.get('s', 0):.2f}\t{x.get('e', 0):.2f}\t{x.get('w', x.get('word',''))}\n" for i, x in enumerate(ws)))
print(len(files), "stills", len(ws), "words")
