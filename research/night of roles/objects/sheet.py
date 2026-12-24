# One sheet: every object on the light grey page, both angles, one blue word beside it.   python sheet.py [out.png]
import os, sys; sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
WORDS = [("standing-man", "individual"), ("standing-woman", "founder"), ("group-of-three", "team"), ("crowd", "audience"), ("army-in-rows", "army"), ("infinity-of-people", "forever"),
         ("office-tower", "empire"), ("pile-of-paper", "paperwork"), ("name-badge", "role"), ("phone-blank-screen", "content"), ("desk-with-computer", "work"), ("coin-stacks", "revenue"), ("light-bulb", "idea")]
font = ImageFont.truetype(next(os.path.join(APP, "resources", "files", "fonts", "anton", f) for f in os.listdir(os.path.join(APP, "resources", "files", "fonts", "anton")) if f.lower().endswith(".ttf")), 62)
CW, CH, COLS = 940, 500, 3
rows = (len(WORDS) + COLS - 1) // COLS
grad = Image.new("RGB", (1, 2)); grad.putpixel((0, 0), (233, 233, 235)); grad.putpixel((0, 1), (212, 212, 215))
S = grad.resize((CW * COLS, CH * rows), Image.BILINEAR); d = ImageDraw.Draw(S)
for i, (n, w) in enumerate(WORDS):
    x, y = i % COLS * CW, i // COLS * CH
    d.text((x + 44, y + 20), w, font=font, fill=(44, 84, 170))
    for k, a in enumerate(("front", "turned")):
        f = os.path.join(HERE, "out", f"{n}--{a}.png")
        if not os.path.isfile(f): continue
        im = Image.open(f).convert("RGBA"); im.thumbnail((450, 390), Image.LANCZOS)
        S.paste(im, (x + 14 + k * 462 + (450 - im.width) // 2, y + 105 + (390 - im.height) // 2), im)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "sheet.png")
S.save(out); print(out, S.size)
