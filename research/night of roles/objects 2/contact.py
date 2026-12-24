# A quick look: python contact.py out.png names...   (front and turned side by side on the light page)
import sys, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
def main(out, names):
    C = 420; S = Image.new("RGB", (C * 4, C * ((len(names) + 1) // 2)), (223, 223, 226)); d = ImageDraw.Draw(S)
    for i, n in enumerate(names):
        for k, v in enumerate(("front", "turned")):
            f = os.path.join(HERE, "out", f"{n}--{v}.png")
            if not os.path.isfile(f): continue
            im = Image.open(f).convert("RGBA"); im.thumbnail((C - 8, C - 8)); x = (i % 2 * 2 + k) * C; y = i // 2 * C
            S.paste(im, (x + (C - im.width) // 2, y + (C - im.height) // 2), im)
        d.text((i % 2 * 2 * C + 8, i // 2 * C + 8), n, fill=(40, 40, 40))
    S.save(out)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
