# before and after stills, two small pictures a note, each note one short turn at the PC's lock.   python look.py METHOD ROUND ids sheet.png
import os, sys, json
HERE = os.path.dirname(os.path.relpath(os.path.abspath(__file__))) or "."
sys.path[:0] = [HERE, "tools", "engine"]
sys.dont_write_bytecode = True
import model as M, path as P, safe
from run import before_of, NOTES
from PIL import Image, ImageDraw, ImageFont
method, rnd, ids, out = sys.argv[1], sys.argv[2], sys.argv[3].split(","), sys.argv[4]
tiles = []
for i in ids:
    n = next(x for x in NOTES if x["id"] == i); B = before_of(n)
    r = json.load(open(f"{HERE}/runs/{method}_{rnd}/{i}_1.json", encoding="utf-8")); V = r["V"]
    ch = P.diff(M.trace(B, B["V"]), M.trace(B, V)); fr = sorted({f for f, k, q in ch})
    sec = fr[int(len(fr) * .6)] / 10 if fr else (n["at"] or B["length"] / 2)
    try:
        pair = []
        for v in (B["V"], V):
            p = f"{HERE}/stills/_t.png"
            with safe.heavy("the fix: a still"): M.still(B, v, [sec], p)
            pair.append(Image.open(p).convert("RGB").resize((200, 356)))
    except Exception as e: print(i, "no still:", repr(e)); continue
    t = Image.new("RGB", (408, 396), (50, 50, 55)); d = ImageDraw.Draw(t); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 12)
    d.text((4, 3), f"{i} {sec:.1f}s: {n['note'][:56]}", font=f, fill=(255, 220, 60)); d.text((4, 19), "before                               after", font=f, fill=(255, 255, 255))
    t.paste(pair[0], (0, 38)); t.paste(pair[1], (208, 38)); tiles.append(t)
cols = 4; rows = (len(tiles) + cols - 1) // cols
im = Image.new("RGB", (cols * 416, rows * 404), (20, 20, 22))
for k, t in enumerate(tiles): im.paste(t, ((k % cols) * 416, (k // cols) * 404))
im.save(out); os.remove(f"{HERE}/stills/_t.png"); print(out, len(tiles))
