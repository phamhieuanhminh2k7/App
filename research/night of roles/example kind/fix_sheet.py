# fixes.png: before and after, at a second where each note shows
import os, sys, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from shoot import node
from PIL import Image, ImageDraw, ImageFont
rows = [("fix_1", 18.9, "another idea for 'holiday'  ($0.052, 29 s)"), ("fix_2", 34.6, "less pictures  ($0.0006, 6 s)"), ("fix_3", 6.7, "slant 'me' in line 3  ($0.0002, 2 s)")]
w, h = 480, 270; im = Image.new("RGB", (w * 2 + 12, 3 * (h + 30)), (45, 45, 50)); d = ImageDraw.Draw(im); font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)
for k, (name, t, text) in enumerate(rows):
    for col, run in enumerate(("a_opus", name)):
        tmp = tempfile.mkdtemp(prefix="exk-"); node(os.path.join(H, "runs", run, "job.json"), "stills", str(t), tmp)
        y = k * (h + 30); im.paste(Image.open(os.path.join(tmp, "s00.jpg")).resize((w, h), Image.LANCZOS), (col * (w + 12), y + 26))
        d.text((col * (w + 12) + 4, y + 4), ("after: " if col else "before: ") + text, font=font, fill=(255, 220, 60)); shutil.rmtree(tmp, True)
im.save(os.path.join(H, "fixes.png"))
