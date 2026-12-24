# small stills of several versions at the same seconds, one row each, through the PC's lock for heavy work
#   python stills.py out.png 2.5,8.5 v0=folder v1=folder ...   ("yesterday" = the old score itself)
import os, sys, importlib.util
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "../../../engine"))
from build import K, KS
from safe import heavy
from PIL import Image, ImageDraw, ImageFont
def main(out, secs, rows):
    secs = [float(v) for v in secs.split(",")]; w = 270; h = 480
    im = Image.new("RGB", (len(secs) * (w + 6), len(rows) * (h + 36)), (60, 60, 60)); d = ImageDraw.Draw(im); font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    with heavy("words C stills"):
        for r, row in enumerate(rows):
            label, path = row.split("=", 1)
            path = os.path.join(KS, "remake/hero/score.json") if path == "yesterday" else os.path.join(H, path, "score.json")
            F = K.Film(path); d.text((6, r * (h + 36) + 6), label, font=font, fill=(255, 255, 255))
            for i, s in enumerate(secs):
                p = Image.fromarray(F.picture(min(F.frames - 1, round(s * 30)), .25)).resize((w, h), Image.LANCZOS)
                im.paste(p, (i * (w + 6), r * (h + 36) + 32)); d.text((i * (w + 6) + 6, r * (h + 36) + 36), f"{s:g} s", font=font, fill=(255, 220, 0), stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(out); print("sheet", out)
main(sys.argv[1], sys.argv[2], sys.argv[3:])
