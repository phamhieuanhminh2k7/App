# Puts the game's own art for the animation kit (engine/animkit.py) into the skill's resources folder, each with its source.
#   python tools/animkit_resources.py            (again: a file that is there already is left alone)
# Read only from the owner's Among Us folder; the copies are private (skills/* resources/ is never committed).
import os, sys, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, os.path.join(APP, "engine"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import resources as R

GAME = r"D:/Claude/Among us (2)/resources"
SKILL = "among_us_short"
WIKI = "https://among-us.fandom.com/wiki/File:"
SE = "https://github.com/space-elephant/among-us-sprites (player/Walk)"
AA = "https://github.com/AlvajoyAsante/among-us-assets (Players/)"

def walk(dest):
    """the 12 walk frames, all on one canvas, top and back aligned (as cut from the game's sheet) -> an animated png, 24 frames a second"""
    fr = [Image.open(os.path.join(GAME, "characters", "walk_frames", f"walkcolor{k:04d}.png")).convert("RGBA") for k in range(1, 13)]
    W, H = max(f.width for f in fr), max(f.height for f in fr); out = []
    for f in fr: c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.paste(f, (0, 0)); out.append(c)
    out[0].save(dest, save_all=True, append_images=out[1:], duration=42, loop=0, disposal=1)
def skeld(dest):
    """the full map; outside the hull the transparent part becomes deep space"""
    im = Image.open(os.path.join(GAME, "map", "The_Skeld_map.png")).convert("RGBA")
    bg = Image.new("RGBA", im.size, (6, 8, 16, 255)); bg.alpha_composite(im); bg.convert("RGB").save(dest, quality=92)
def stars(dest, w=2400, h=2600, seed=7):
    """deep space with small stars (a picture, drawn by code): the background of an ejection"""
    rng = np.random.default_rng(seed); a = np.zeros((h, w, 3), np.float32); a[...] = (4, 6, 14)
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y, r, v = rng.uniform(0, w), rng.uniform(0, h), rng.choice([1, 1, 1, 1.5, 2, 2.5]), int(rng.uniform(120, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, min(255, v + 20)))
    im.filter(ImageFilter.GaussianBlur(0.6)).save(dest)

ITEMS = [   # name, how it is made, source facts
    ("walk", walk, {"title": "animkit walk cycle", "from": "characters/walk_frames/walkcolor0001-0012.png", "page": SE, "note": "the 12 frames put on one canvas, 24 a second"}),
    ("skeld", skeld, {"title": "animkit skeld map", "from": "map/The_Skeld_map.png", "page": WIKI + "The_Skeld_map.png", "note": "outside the hull filled with deep space"}),
    ("sheet", "characters/gh_Player-sharedassets0.assets-55.png", {"title": "animkit player sheet", "from": "characters/gh_Player-sharedassets0.assets-55.png", "page": AA, "note": "standing crewmate and the dead body"}),
    ("ejected", "characters/gh_se_ejected.png", {"title": "animkit ejected", "from": "characters/gh_se_ejected.png", "page": "https://github.com/space-elephant/among-us-sprites (player/ejected.png)"}),
    ("egg", "shapeshift/egg animation.gif", {"title": "animkit egg", "from": "shapeshift/egg animation.gif", "page": WIKI + "Shapeshifter_transformation_bubble.gif"}),
    ("stars", stars, {"title": "animkit stars", "from": "drawn by code (tools/animkit_resources.py)", "page": "", "note": "a picture, not a sound"}),
]

def have():
    return {t: x for x in R.index("skill", SKILL)["items"] for t in x.get("tags", []) if t.startswith("animkit_")}
def main():
    sys.stdout.reconfigure(encoding="utf-8"); got = have(); tmp = tempfile.mkdtemp(prefix="animkit_")
    try:
        for name, how, src in ITEMS:
            if "animkit_" + name in got: print("there:", name, got["animkit_" + name]["file"]); continue
            if callable(how): ext = {"walk": ".png", "skeld": ".jpg", "stars": ".png"}[name]; p = os.path.join(tmp, name + ext); how(p); move = True
            else: p = os.path.join(GAME, how); move = False
            e = R.file_in("skill", SKILL, p, "picture", tags=["animkit", "animkit_" + name], for_="animation kit: " + name, source={**src, "site": "Among Us (2)\\resources"},
                          licence="the game's own art (Innersloth), for the owner's own videos" if name != "stars" else "made here", description=src.get("note", ""), move=move)
            print("filed:", name, e["file"])
    finally: shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__": main()
