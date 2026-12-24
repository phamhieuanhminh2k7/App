"""Lay out filmed pictures: python look.py out.png from to step [columns]"""
import sys, os
from PIL import Image, ImageDraw
o = r"C:\Users\Quan\mc-film\out\remake sets"; a, b, k = (int(q) for q in sys.argv[2:5]); c = int(sys.argv[5]) if len(sys.argv) > 5 else 12; w = int(sys.argv[6]) if len(sys.argv) > 6 else 200; h = w * 16 // 9
f = [q for q in range(a, b + 1, k) if os.path.exists(f"{o}\\f{q:05d}.png")]; s = Image.new("RGB", (c * w, -(-len(f) // c) * h))
for j, q in enumerate(f):
    im = Image.open(f"{o}\\f{q:05d}.png").convert("RGB").resize((w - 2, h - 2)); d = ImageDraw.Draw(im); d.text((3, 2), str(q), fill="red"); d.rectangle((0, h * .5625, 2, h * .648), fill="red"); s.paste(im, (j % c * w, j // c * h))
s.save(sys.argv[1])
