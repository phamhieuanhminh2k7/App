# stills of drawings, one row per drawing file, one picture per state and per half-way; through the PC's lock (a short turn)
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
import drawer as D
sys.path.insert(0, os.path.join(D.APP, "engine")); from safe import heavy
def sheet(rows, out, px=230):
    """rows: (label, path or None, n_states, label_text, palette)"""
    f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15); cols = max(2 * r[2] - 1 for r in rows)
    im = Image.new("RGB", (cols * (px + 4), len(rows) * (px + 22)), (40, 40, 40)); d = ImageDraw.Draw(im)
    with heavy("the drawer stills"):
        for i, (name, path, n, label, pal) in enumerate(rows):
            y = i * (px + 22); d.text((4, y + 2), name, font=f, fill=(255, 255, 255))
            if not path or not os.path.exists(path): d.text((4, y + 40), "NO FILE", font=f, fill=(255, 80, 80)); continue
            try:
                fn = D.load_drawing(path)
                for k in range(2 * n - 1):
                    s = k / 2; t = Image.fromarray(D.picture(fn, s, .4, D.colours(pal, label), px))
                    if k % 2: t = Image.blend(t, Image.new("RGB", t.size, (90, 90, 90)), .25)
                    im.paste(t, (k * (px + 4), y + 20))
            except Exception as e: d.text((4, y + 40), str(e)[:100], font=f, fill=(255, 80, 80))
    im.save(out); print("sheet", os.path.basename(out))
