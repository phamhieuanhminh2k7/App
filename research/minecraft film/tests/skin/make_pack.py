"""Draws the Half Slab figure's skin and slab heads, and lays them as a resource pack.
Run from the app's folder:
    python "research/minecraft film/tests/skin/make_pack.py"            draw the pack beside this file
    python "research/minecraft film/tests/skin/make_pack.py" mod2       ... and switch it on in that game (which must be stopped)
"""
import json, os, random, shutil, sys
from PIL import Image

HERE = "research/minecraft film/tests/skin/"
PACK = HERE + "half_slab_pack/"
A = PACK + "assets/film/"


def rgb(v, warm=0):
    v = max(0, min(255, round(v)))
    return (min(255, v + warm), v, min(255, v + 3), 255)


# ---------------------------------------------------------------- the 64 x 64 skin
def faces(u, v, w, h, d):
    """The six sides of one box of the skin: name -> (x, y, wide, high). `front` is the side he looks to."""
    return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h),
            "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}


PARTS = {"head": (0, 0, 8, 8, 8), "body": (16, 16, 8, 12, 4), "right_arm": (40, 16, 4, 12, 4),
         "left_arm": (32, 48, 4, 12, 4), "right_leg": (0, 16, 4, 12, 4), "left_leg": (16, 48, 4, 12, 4)}
BASE = {"body": 206, "right_arm": 226, "left_arm": 226, "right_leg": 166, "left_leg": 172}


def stone(im, box, base, seed, rim=True):
    """One side: stone with small patches of light and dark, a light upper edge and dark lower and side edges."""
    x0, y0, w, h = box
    r = random.Random(seed)
    tone = [[r.choice((0, 0, 0, -7, 6)) for _ in range(w + 2)] for _ in range(h + 1)]
    for y in range(h):
        for x in range(w):
            v = base + tone[y][(x + (y % 2)) // 2]          # patches two wide, like the game's smooth stone
            v -= 10 * y / h                                  # a little darker downwards
            if rim:
                if y == 0: v += 14
                if y == h - 1: v -= 26
                if x in (0, w - 1): v -= 16
            im.putpixel((x0 + x, y0 + y), rgb(v))


def skin(head):
    """head: "none" = the head is see-through (for a slab set on the neck), "drawn" = a whole head with a slab drawn on it,
    "cut" = only the lower half of the head is drawn."""
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    for part, base in BASE.items():
        for k, (name, box) in enumerate(faces(*PARTS[part]).items()):
            stone(im, box, base + {"top": 8, "bottom": -34, "back": -6}.get(name, 0), f"{part}{k}")
    # the seam of two half slabs laid on each other, round the body: light line over a dark one
    for name, (x, y, w, h) in faces(*PARTS["body"]).items():
        if name in ("top", "bottom"): continue
        for i in range(w):
            im.putpixel((x + i, y + 5), rgb(170)); im.putpixel((x + i, y + 6), rgb(224))
    # hands and feet: darker ends, so that a limb shows where it stops
    for part, dark in (("right_arm", 40), ("left_arm", 40), ("right_leg", 46), ("left_leg", 46)):
        for name, (x, y, w, h) in faces(*PARTS[part]).items():
            if name in ("top", "bottom"): continue
            for yy in range(h - 3, h):
                for xx in range(w):
                    v = im.getpixel((x + xx, y + yy))[1]; im.putpixel((x + xx, y + yy), rgb(v - dark + (14 if yy == h - 3 else 0)))
    if head != "none":
        for k, (name, (x, y, w, h)) in enumerate(faces(*PARTS["head"]).items()):
            if name in ("top", "bottom"):
                if head == "drawn" or name == "bottom": stone(im, (x, y, w, h), 172 if name == "top" else 140, k)
                continue
            stone(im, (x, y + 4, w, 4), 176, k)
            if head == "drawn": stone(im, (x, y, w, 4), 226, k + 9, rim=False)
        x, y = 8, 8
        for ex in (1, 5):
            for i in range(2):
                for j in range(2): im.putpixel((x + ex + i, y + 5 + j), (22, 22, 28, 255))
    return im


# ---------------------------------------------------------------- the slab heads (worn on the head slot)
def slab_side(seed, eyes=None, red=False):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    stone(im, (0, 8, 16, 8), 178, seed)
    for x in range(16): im.putpixel((x, 8), rgb(214 - (8 if x % 7 > 4 else 0)))
    dark, glint = (20, 20, 26, 255), (236, 238, 242, 255)
    # an eye is 3 wide; x of its left edge: 2 and 11
    if red: im = reddened(im)
    for ex in (2, 11) if eyes else ():
        if eyes == "happy": spots = [(0, 2), (0, 1), (1, 0), (2, 1), (2, 2)]; top = 10          # two little bows
        if eyes == "sad":                                   # the outer upper corner is cut lower
            spots = [(i, j) for i in range(3) for j in range(4) if j >= ((2 - i) if ex == 2 else i)]; top = 10
        if eyes == "normal": spots = [(i, j) for i in range(3) for j in range(3)]; top = 10
        if eyes == "blink": spots = [(i, 2) for i in range(3)]; top = 10
        if eyes == "wide": spots = [(i, j) for i in range(3) for j in range(5)]; top = 9
        if eyes == "angry":                                 # the inner upper corner is cut lower
            inner = 1 if ex == 2 else -1
            spots = [(i, j) for i in range(3) for j in range(4) if j >= (i if inner > 0 else 2 - i)]; top = 10
        for i, j in spots: im.putpixel((ex + i, top + j), dark)
        if eyes == "wide" and ex == 2:                      # a small open mouth between the eyes
            for i in range(6, 10): im.putpixel((i, 14), dark)
        if eyes in ("normal", "wide"): im.putpixel((ex, top), glint)
    return im


def reddened(im):
    """the same picture as the game shows a body that is hurt"""
    out = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            a, b, c, d = im.getpixel((x, y)); d and out.putpixel((x, y), (min(255, int(a * .55 + 115)), int(b * .42), int(c * .42), d))
    return out


FACES = ("normal", "blink", "wide", "angry", "happy", "sad")


def build():
    # written over, not emptied first: OneDrive may hold a folder for a moment
    for d in ("textures/entity", "textures/item", "models/item", "items"): os.makedirs(A + d, exist_ok=True)
    js = lambda p, o: open(p, "w", encoding="utf-8").write(json.dumps(o, indent=1))
    js(PACK + "pack.mcmeta", {"pack": {"description": "The Half Slab figure", "min_format": [104, 0], "max_format": [104, 0]}})
    skin("none").save(A + "textures/entity/half_slab.png")
    skin("drawn").save(A + "textures/entity/half_slab_drawn.png")
    skin("cut").save(A + "textures/entity/half_slab_cut.png")
    slab_side(3).save(A + "textures/item/slab_side.png")
    top = Image.new("RGBA", (16, 16)); stone(top, (0, 0, 16, 16), 192, 5); top.save(A + "textures/item/slab_top.png")
    slab_side(3, None, True).save(A + "textures/item/slab_side_red.png"); reddened(top).save(A + "textures/item/slab_top_red.png"); slab_side(7, "wide", True).save(A + "textures/item/slab_face_hurt.png")
    for f in (*FACES, "hurt"):
        red = "_red" if f == "hurt" else ""
        if not red: slab_side(7, f).save(A + f"textures/item/slab_face_{f}.png")
        side = lambda t: {"uv": [0, 8, 16, 16], "texture": t}
        # in the head slot 16 of these units are 10 skin pixels; y 1.6 is the neck, so the slab is 10 x 5 x 10 and sits on it
        js(A + f"models/item/slab_head_{f}.json", {
            "gui_light": "side", "textures": {"particle": "film:item/slab_side", "side": "film:item/slab_side" + red, "top": "film:item/slab_top" + red, "face": f"film:item/slab_face_{f}"},
            "elements": [{"from": [0, 1.6, 0], "to": [16, 9.6, 16], "faces": {
                "north": side("#face"), "south": side("#side"), "west": side("#side"), "east": side("#side"),
                "up": {"uv": [0, 0, 16, 16], "texture": "#top"}, "down": {"uv": [0, 0, 16, 16], "texture": "#top"}}}]})
        js(A + f"items/slab_head_{f}.json", {"model": {"type": "minecraft:model", "model": f"film:item/slab_head_{f}"}})
    # the twin: every part of the body as an item of its own, cut from the same skin (for poses a mannequin cannot do)
    skin("none").save(A + "textures/item/skin.png"); reddened(skin("none")).save(A + "textures/item/skin_red.png")
    for part, (u, v, w, h, d), red in [(p, b, r) for p, b in PARTS.items() for r in ("", "_red")]:
        if part == "head": continue
        uv = {k: [x / 4, y / 4, (x + a) / 4, (y + b) / 4] for k, (x, y, a, b) in faces(u, v, w, h, d).items()}
        uv["top"] = uv["top"][2:] + uv["top"][:2]
        js(A + f"models/item/part_{part}{red}.json", {"gui_light": "side", "textures": {"particle": "film:item/skin", "s": "film:item/skin" + red}, "elements": [{
            "from": [8 - w / 2, 8 - h / 2, 8 - d / 2], "to": [8 + w / 2, 8 + h / 2, 8 + d / 2], "faces": {
                side: {"uv": uv[k], "texture": "#s"} for side, k in
                (("north", "front"), ("south", "back"), ("east", "right"), ("west", "left"), ("up", "top"), ("down", "bottom"))}}]})
        js(A + f"items/part_{part}{red}.json", {"model": {"type": "minecraft:model", "model": f"film:item/part_{part}{red}"}})
    js(A + "models/item/nothing.json", {"textures": {}, "elements": []})
    js(A + "items/nothing.json", {"model": {"type": "minecraft:empty"}})      # an item that is held but not seen


def switch_on(game):
    run = os.path.join(os.path.expanduser("~"), "mc-film", game, "run")
    to = os.path.join(run, "resourcepacks", "half_slab_pack")
    shutil.copytree(PACK, to, dirs_exist_ok=True)      # laid over: Windows may hold the old folder for a moment
    p = os.path.join(run, "options.txt")
    lines = open(p, encoding="utf-8").read().splitlines()
    for i, l in enumerate(lines):
        if l.startswith("resourcePacks:"):
            on = json.loads(l.split(":", 1)[1]) or ["vanilla"]
            if "file/half_slab_pack" not in on: on.append("file/half_slab_pack")
            lines[i] = "resourcePacks:" + json.dumps(on)
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("switched on in", game, "(start the game now)")


if __name__ == "__main__":
    build()
    if len(sys.argv) > 1: switch_on(sys.argv[1])
