"""The skin painter: a worker writes a skin as data (skins.json), code paints the 64x64 player skin and lays a resource pack.
    python "research/workers by role/minecraft video/skins.py"            paint, preview.png, the pack
    python "research/workers by role/minecraft video/skins.py" mod        ... and switch it on in that game (which must be stopped)
"""
import json, os, random, shutil, sys, zlib
from PIL import Image, ImageDraw

D = "research/workers by role/minecraft video/"
PACK = D + "story_pack/"
TEX = PACK + "assets/film/textures/entity/"
# box: u, v, w, h, d  (base layer); second number pair: where the outer layer of that box lies
PARTS = {"head": (0, 0, 8, 8, 8), "body": (16, 16, 8, 12, 4), "right_arm": (40, 16, 4, 12, 4),
         "left_arm": (32, 48, 4, 12, 4), "right_leg": (0, 16, 4, 12, 4), "left_leg": (16, 48, 4, 12, 4)}
OUTER = {"head": (32, 0), "body": (16, 32), "right_arm": (40, 32), "left_arm": (48, 48), "right_leg": (0, 32), "left_leg": (0, 48)}
SIDES = ("front", "back", "left", "right")


def faces(u, v, w, h, d):
    return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h),
            "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def shade(c, k): return tuple(max(0, min(255, round(v * k))) for v in c)


class Skin:
    def __init__(self, seed):
        self.im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        self.r = random.Random(seed)

    def box(self, part, outer):
        u, v, w, h, d = PARTS[part]
        if outer: u, v = OUTER[part]
        return faces(u, v, w, h, d)

    def fill(self, part, face, x, y, w, h, colour, outer=False, noise=.05):
        """a rectangle on one face, clipped to it, with a little grain so it does not look flat"""
        fx, fy, fw, fh = self.box(part, outer)[face]
        c = rgb(colour) if isinstance(colour, str) else colour
        for j in range(max(0, y), min(fh, y + h)):
            for i in range(max(0, x), min(fw, x + w)):
                k = 1 + self.r.uniform(-noise, noise)
                self.im.putpixel((fx + i, fy + j), shade(c, k) + (255,))

    def band(self, part, y, h, colour, outer=False, sides=SIDES, **kw):
        for f in sides: self.fill(part, f, 0, y, 99, h, colour, outer, **kw)

    def whole(self, part, colour, outer=False):
        self.band(part, 0, 99, colour, outer)
        for f, k in (("top", 1.1), ("bottom", .7)): self.fill(part, f, 0, 0, 99, 99, shade(rgb(colour), k), outer)


def paint(c):
    s = Skin(zlib.crc32(c["id"].encode()))
    skin, hair, coat, legs = c["skin"], c["hair"], c["coat"], c["trousers"]
    s.whole("head", skin)
    # hair: top, back, sides
    st = c.get("hair_style", "short")
    if st != "bald":
        s.fill("head", "top", 0, 0, 8, 8, hair)
        s.fill("head", "back", 0, 0, 8, 5 if st == "cropped" else 6, hair)
        for f in ("left", "right"): s.fill("head", f, 0, 0, 8, 2 if st == "cropped" else 3, hair)
        s.fill("head", "front", 0, 0, 8, 1 if st == "cropped" else 2, hair)
        if st == "parted": s.fill("head", "front", 4, 1, 1, 1, skin); s.fill("head", "front", 0, 2, 1, 2, hair)
        if st == "messy":
            for x in (0, 2, 5, 7): s.fill("head", "front", x, 2, 1, 1, hair)
    else:
        s.fill("head", "back", 0, 3, 8, 3, hair)
        for f in ("left", "right"): s.fill("head", f, 0, 3, 8, 2, hair)
    # face: brows, eyes (white outside, colour inside), nose, mouth
    brow = shade(rgb(c.get("facial_colour") or hair), .75)
    s.fill("head", "front", 1, 3, 2, 1, brow); s.fill("head", "front", 5, 3, 2, 1, brow)
    for white, iris in ((1, 2), (6, 5)):
        s.fill("head", "front", white, 4, 1, 1, "#f4f4f4", noise=0); s.fill("head", "front", iris, 4, 1, 1, c["eyes"], noise=0)
    s.fill("head", "front", 3, 5, 2, 1, shade(rgb(skin), .84))
    s.fill("head", "front", 3, 6, 2, 1, shade(rgb(skin), .62))
    fc = c.get("facial_colour") or hair
    if c.get("facial") == "moustache":
        s.fill("head", "front", 1, 6, 6, 1, fc); s.fill("head", "front", 1, 7, 1, 1, fc); s.fill("head", "front", 6, 7, 1, 1, fc)
    if c.get("facial") == "beard":
        s.fill("head", "front", 0, 5, 1, 3, fc); s.fill("head", "front", 7, 5, 1, 3, fc)
        s.fill("head", "front", 1, 6, 6, 2, fc); s.fill("head", "front", 3, 6, 2, 1, shade(rgb(fc), .6))
        for f, x in (("left", 0), ("right", 4)): s.fill("head", f, x, 5, 4, 3, fc)
        # the beard stands out: outer layer
        s.fill("head", "front", 1, 7, 6, 1, fc, outer=True); s.fill("head", "front", 2, 6, 4, 1, shade(rgb(fc), 1.08), outer=True)
    if c.get("facial") == "stubble":
        s.fill("head", "front", 1, 6, 2, 2, shade(rgb(skin), .8)); s.fill("head", "front", 5, 6, 2, 2, shade(rgb(skin), .8)); s.fill("head", "front", 3, 7, 2, 1, shade(rgb(skin), .8))
    if c.get("glasses"):
        g = c["glasses"]
        for x0 in (0, 7): s.fill("head", "front", x0, 4, 1, 1, g, outer=True, noise=0)
        s.fill("head", "front", 3, 4, 2, 1, g, outer=True, noise=0)
        for f in ("left", "right"): s.fill("head", f, 0, 4, 8, 1, g, outer=True, noise=0)
    # hats on the outer layer of the head
    hat = c.get("hat")
    if hat and hat != "none":
        hc, hb = c.get("hat_colour") or coat, c.get("hat_band") or coat
        s.fill("head", "top", 0, 0, 8, 8, shade(rgb(hc), 1.12), outer=True)
        s.band("head", 0, 2, hc, outer=True)
        s.band("head", 2, 1, hb, outer=True)
        if hat == "peaked_cap":
            s.fill("head", "front", 0, 3, 8, 1, shade(rgb(hb), .55), outer=True, noise=0)
        if c.get("badge"): s.fill("head", "front", 3, 1, 2, 2, c["badge"], outer=True, noise=0)
        elif hat == "field_cap": s.fill("head", "front", 3, 2, 2, 1, "#e8e8e8", outer=True, noise=0)
    # coat on body and arms
    s.whole("body", coat); s.whole("right_arm", coat); s.whole("left_arm", coat)
    seam = shade(rgb(coat), .72)
    s.fill("body", "front", 3, 0, 1, 12, seam)
    s.band("body", 0, 1, c["collar"]); s.fill("body", "front", 2, 1, 1, 1, c["collar"]); s.fill("body", "front", 5, 1, 1, 1, c["collar"])
    for y in (2, 4, 6): s.fill("body", "front", 4, y, 1, 1, c["buttons"], noise=0)
    if c.get("pockets"):
        for x in (1, 5): s.fill("body", "front", x, 3, 2, 1, seam); s.fill("body", "front", x, 4, 2, 1, shade(rgb(coat), 1.12))
    s.band("body", 8, 1, c["belt"]); s.fill("body", "front", 3, 8, 2, 1, c["buttons"], noise=0)
    if c.get("strap") in ("diagonal", "cross"):
        for y in range(8):
            s.fill("body", "front", y, y, 1, 1, c.get("strap_colour") or c["belt"])
            if c["strap"] == "cross": s.fill("body", "front", 7 - y, y, 1, 1, c.get("strap_colour") or c["belt"])
    for arm in ("right_arm", "left_arm"):
        s.band(arm, 9, 1, seam)
        s.band(arm, 10, 2, c.get("gloves") or skin)
        s.fill(arm, "bottom", 0, 0, 4, 4, c.get("gloves") or skin)
        if c.get("stripes"):
            out = "right" if arm == "right_arm" else "left"
            for f in ("front", out):
                for row in (2, 3):
                    for x, dy in ((0, 0), (1, 1), (2, 1), (3, 0)): s.fill(arm, f, x, row + dy, 1, 1, c["stripes"], noise=0)
    # legs
    for leg in ("right_leg", "left_leg"):
        s.whole(leg, legs)
        if c.get("puttees"):
            for y in range(6, 10): s.band(leg, y, 1, shade(rgb(c["puttees"]), 1.12 if y % 2 else .85))
        s.band(leg, 9 if not c.get("puttees") else 10, 3, c["boots"])
        s.fill(leg, "bottom", 0, 0, 4, 4, c["boots"])
    s.fill("body", "front", 3, 11, 2, 1, shade(rgb(legs), .8))
    # a long coat hangs over the legs (outer layer)
    if c.get("long_coat"):
        for leg in ("right_leg", "left_leg"):
            s.band(leg, 0, 6, coat, outer=True); s.band(leg, 6, 1, seam, outer=True)
    # a scarf round the neck, one end hanging
    if c.get("scarf"):
        s.band("body", 0, 2, c["scarf"], outer=True)
        s.fill("body", "front", 1, 2, 2, 5, c["scarf"], outer=True)
        s.fill("body", "front", 1, 6, 2, 1, shade(rgb(c["scarf"]), 1.35), outer=True)
    for m in c.get("marks") or []:
        try: s.fill(m["part"], m["face"], int(m["x"]), int(m["y"]), int(m["w"]), int(m["h"]), m["colour"])
        except Exception as e: print("mark skipped", c["id"], e)
    return s.im


def front_view(im, face="front"):
    """the figure seen flat from one side, both layers (for a look before the game)"""
    v = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    lx, rx = (12, 0) if face == "front" else (0, 12)
    at = {"head": (4, 0), "body": (4, 8), "right_arm": (rx, 8), "left_arm": (lx, 8), "right_leg": (rx // 12 * 4 + 4, 20), "left_leg": (lx // 12 * 4 + 4, 20)}
    for outer in (False, True):
        for part, pos in at.items():
            u, vv, w, h, d = PARTS[part]
            if outer: u, vv = OUTER[part]
            x, y, fw, fh = faces(u, vv, w, h, d)[face]
            v.alpha_composite(im.crop((x, y, x + fw, y + fh)), pos)
    return v


def build():
    data = json.load(open(D + "skins.json", encoding="utf-8"))["characters"]
    os.makedirs(TEX, exist_ok=True)
    os.makedirs(PACK + "assets/film/items", exist_ok=True)
    open(PACK + "assets/film/items/nothing.json", "w").write(json.dumps({"model": {"type": "minecraft:empty"}}))      # held, not seen
    open(PACK + "pack.mcmeta", "w").write(json.dumps({"pack": {"description": "Christmas truce figures", "min_format": [104, 0], "max_format": [104, 0]}}))
    sheet = Image.new("RGB", (len(data) * 2 * 180, 360), (60, 90, 110))
    for n, c in enumerate(data):
        im = paint(c)
        im.save(TEX + f"story_{c['id']}.png")
        for k, f in enumerate(("front", "back")):
            v = front_view(im, f).resize((160, 320), Image.NEAREST)
            sheet.paste(v, (n * 360 + k * 180 + 10, 20), v)
        ImageDraw.Draw(sheet).text((n * 360 + 10, 345), c["id"], fill=(255, 255, 255))
    sheet.save(D + "skins flat.png")


def switch_on(game):
    run = os.path.join(os.path.expanduser("~"), "mc-film", game, "run")
    to = os.path.join(run, "resourcepacks", "story_pack")
    shutil.copytree(PACK, to, dirs_exist_ok=True)
    p = os.path.join(run, "options.txt")
    lines = open(p, encoding="utf-8").read().splitlines()
    for i, l in enumerate(lines):
        if l.startswith("resourcePacks:"):
            on = json.loads(l.split(":", 1)[1]) or ["vanilla"]
            if "file/story_pack" not in on: on.append("file/story_pack")
            lines[i] = "resourcePacks:" + json.dumps(on)
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("pack switched on in", game)


if __name__ == "__main__":
    build()
    if len(sys.argv) > 1: switch_on(sys.argv[1])
