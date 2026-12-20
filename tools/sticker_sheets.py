# The pictures for the owner: contact sheets of the whole library (library_1.jpg ...) and one sheet of 12 example picks (examples.jpg), in cache\short\stickers\.
#   SKILLS_HOME=D:/Claude/App/skills python tools/sticker_sheets.py library | examples
import os, sys, textwrap
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import resources as R, stickers as K, sticker_sentences as SS
from PIL import Image, ImageDraw, ImageFont, ImageSequence
OUT = "D:/Claude/App/cache/short/stickers"; SKILL = "among_us_short"
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15); FS = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14); FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
def bg(w, h):
    im = Image.new("RGB", (w, h), (70, 72, 78)); d = ImageDraw.Draw(im)
    for y in range(0, h, 20):
        for x in range(0, w, 20):
            if (x // 20 + y // 20) % 2: d.rectangle([x, y, x + 19, y + 19], fill=(84, 86, 92))
    return im
def thumb(path, side):
    with Image.open(path) as im:
        n = getattr(im, "n_frames", 1)
        if n > 1: im.seek(n // 3)
        im = im.convert("RGBA"); im.thumbnail((side, side), Image.LANCZOS); return im
def library():
    os.makedirs(OUT, exist_ok=True); items = [e for e in R.items("skill", SKILL, "picture") if e.get("feeling") and e.get("keep") is not False]
    G = {}
    for e in items:
        g = G.setdefault(e["group"], e)
        if g.get("animated") and not e.get("animated"): G[e["group"]] = e
    order = sorted(G.values(), key=lambda e: (e["feeling"], e["group"])); per = 70; cols = 10; cw, ch = 150, 142; n = 0
    for k in range(0, len(order), per):
        part = order[k:k + per]; rows = (len(part) + cols - 1) // cols; S = bg(cols * cw, rows * ch + 40); d = ImageDraw.Draw(S); d.text((10, 8), f"among_us_short stickers, sheet {k // per + 1}  (sorted by feeling; ~ = also moving)", font=FB, fill=(255, 255, 255))
        for i, e in enumerate(part):
            x, y = (i % cols) * cw, 40 + (i // cols) * ch; im = thumb(e["path"], 110); S.paste(im, (x + (cw - im.width) // 2, y + 6 + (110 - im.height) // 2), im)
            twin = any(o["group"] == e["group"] and o["id"] != e["id"] for o in items); d.text((x + 4, y + 118), f"{e['feeling']}{' ~' if twin or e.get('animated') else ''}", font=F, fill=(255, 235, 120)); d.text((x + 4, y + 130), e["group"].replace("game: ", "")[:22], font=FS, fill=(230, 230, 230))
        S.save(os.path.join(OUT, f"library_{k // per + 1}.jpg"), quality=88); n += 1
    print(n, "sheets,", len(order), "pieces")
def examples(picks):
    """picks: [(sentence, piece id)] -> examples.jpg"""
    path = {e["id"]: e["path"] for e in R.items("skill", SKILL, "picture")}; W, H = 1700, 1180; S = Image.new("RGB", (W, H), (28, 28, 32)); d = ImageDraw.Draw(S); d.text((20, 10), "12 sentences of the owner's scripts and the sticker picked (each sentence tested alone, so the stopwatch can repeat here; in a video the rule forbids it)", font=FB, fill=(255, 255, 255))
    for i, (s, pid, why) in enumerate(picks[:12]):
        col, row = i % 2, i // 2; x, y = 20 + col * 840, 60 + row * 185; d.rectangle([x, y, x + 820, y + 170], fill=(46, 46, 52)); S.paste(bg(160, 160), (x + 6, y + 5)); im = thumb(path[pid], 150); S.paste(im, (x + 11 + (150 - im.width) // 2, y + 10 + (150 - im.height) // 2), im)
        t = textwrap.fill(s, 52); d.text((x + 180, y + 12), t, font=FB, fill=(255, 255, 255)); d.text((x + 180, y + 140), why[:70], font=FS, fill=(255, 235, 120))
    S.save(os.path.join(OUT, "examples.jpg"), quality=90)
if __name__ == "__main__":
    for step in sys.argv[1:]:
        if step == "library": library()
