# The two sets side by side on the light grey page: in each place the first set left, the second right, one blue word.   python sheet.py
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FIRST = os.path.join(HERE, "..", "objects", "out")
# (word, name in the second set, name in the first set or None)
CELLS = [("individual", "man", "standing-man"), ("founder", "woman", "standing-woman"), ("team", "group-of-three", "group-of-three"), ("audience", "crowd", "crowd"), ("army", "army-in-rows", "army-in-rows"), ("forever", "infinity-of-people", "infinity-of-people"),
         ("empire", "office-tower", "office-tower"), ("paperwork", "pile-of-paper", "pile-of-paper"), ("work", "desk-with-computer", "desk-with-computer"), ("content", "phone", "phone-blank-screen"), ("role", "name-badge", "name-badge"), ("revenue", "coins", "coin-stacks"), ("idea", "light-bulb", "light-bulb"),
         ("customer", "man-casual", None), ("creator", "woman-casual", None), ("expert", "man-older", None), ("home", "house", None), ("launch", "rocket", None), ("win", "trophy", None), ("brain", "brain", None), ("world", "globe", None), ("search", "magnifying-glass", None),
         ("announce", "megaphone", None), ("time", "alarm-clock", None), ("steps", "ladder", None), ("knowledge", "books", None), ("chance", "door", None)]
def page(w, h):
    g = Image.new("RGB", (1, 2)); g.putpixel((0, 0), (233, 233, 235)); g.putpixel((0, 1), (214, 214, 217)); return g.resize((w, h), Image.BILINEAR)
def put(S, f, x, y, w, h):
    if not os.path.isfile(f): return
    im = Image.open(f).convert("RGBA")
    box = im.getchannel("A").point(lambda v: 255 if v > 14 else 0).getbbox(); im = im.crop(box); im.thumbnail((w, h), Image.LANCZOS)
    S.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2), im)
def main():
    d0 = os.path.join(APP, "resources", "files", "fonts", "anton"); ttf = os.path.join(d0, [f for f in os.listdir(d0) if f.lower().endswith(".ttf")][0])
    big, small = ImageFont.truetype(ttf, 58), ImageFont.truetype(ttf, 30)
    CW, CH, COLS, TOP = 900, 470, 4, 90; rows = (len(CELLS) + COLS - 1) // COLS
    S = page(CW * COLS, TOP + CH * rows); d = ImageDraw.Draw(S)
    d.text((40, 24), "in every box: first set on the left, second set on the right  (one picture on the right only = new)", font=small, fill=(60, 60, 64))
    for i, (word, new, old) in enumerate(CELLS):
        x, y = i % COLS * CW, TOP + i // COLS * CH
        d.rectangle((x + 6, y + 6, x + CW - 7, y + CH - 7), outline=(196, 196, 200), width=2)
        d.text((x + 28, y + 16), word, font=big, fill=(44, 84, 170))
        if old: put(S, os.path.join(FIRST, f"{old}--turned.png"), x + 18, y + 100, 420, 345)
        else: d.text((x + 185, y + 250), "not in set 1", font=small, fill=(150, 150, 155))
        put(S, os.path.join(HERE, "out", f"{new}--turned.png"), x + 462, y + 100, 420, 345)
    S.save(os.path.join(HERE, "sheet.png"), optimize=True); print("sheet.png", S.size)
if __name__ == "__main__": main()
