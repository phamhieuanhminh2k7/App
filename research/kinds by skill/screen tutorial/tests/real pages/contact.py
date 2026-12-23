"""One sheet of the map pictures: python contact.py <out.png> name ..."""
import os, sys
from PIL import Image, ImageDraw
B = os.path.expanduser("~/kinds-work/screen tutorial/"); out, *N = sys.argv[1:]; c = 5; w, h = 380, 418
im = Image.new("RGB", (c * w, -(-len(N) // c) * (h + 24)), "white"); d = ImageDraw.Draw(im)
for i, n in enumerate(N):
    p = f"{B}real pages map {n}/map/p00000.jpg"; x, y = i % c * w, i // c * (h + 24); d.text((x + 5, y + 5), n, fill="red")
    if os.path.isfile(p): im.paste(Image.open(p).resize((w - 6, h)), (x, y + 22))
im.save(out)
