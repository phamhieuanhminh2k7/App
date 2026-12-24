# the distance: 8 stills of the reference (cut from the designer's sheets, in order, spread evenly) above 8 stills of ours.
#   python floor/beside.py JOB "<reference sheet folder>" OUT.png
import sys, glob
from PIL import Image
job, ref, out = sys.argv[1:4]
tiles = []
for f in sorted(glob.glob(glob.escape(ref) + "/sheet *.png")):
    im = Image.open(f).convert("RGB")
    for r in range(4):
        for c in range(8):
            t = im.crop((c * 220, r * 406 + 20, c * 220 + 216, r * 406 + 404))
            if t.getextrema() != ((128, 128), (0, 0), (128, 128)): tiles.append(t)
pick = [tiles[int((i + .5) * len(tiles) / 8)] for i in range(8)]
ours = [Image.open(f).convert("RGB").resize((216, 384)) for f in sorted(glob.glob(glob.escape(job) + "/out/stills/stills/*.jpg"))]
S = Image.new("RGB", (8 * 222, 2 * 384 + 14), (255, 255, 255))
for i in range(8): S.paste(pick[i], (i * 222, 0)); S.paste(ours[i], (i * 222, 398))
S.save(out); print(out, len(tiles))
