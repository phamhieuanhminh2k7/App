"""Jerky on purpose, the smallest settle, how long a cut and a far jump need, the limits, the sizes.
python "research/minecraft film/tests/camera/settle.py" jerky|settle|arrive|cuts|through|limits|roll|size"""
import json, os, sys
import numpy as np
from PIL import Image
from moves import *
from smooth import tell

P = move((X - 6, G + 3, -12), (X + 7, G + 3, -12), (X - 6, G + 3, 0), (X + 7, G + 3, 0), 60, linear)
A = mc_film.look((X + .5, G + 4, -14), mid)
B = mc_film.look((X + 5.5, G + 4, 8), mid)               # 22 blocks away, the other side: no wait by the mod


def grey(p):
    return np.asarray(Image.open(p).convert("L"), np.float32)


def strip(files, png, width=240):
    ims = [Image.open(f).convert("RGB") for f in files]
    h = round(width * ims[0].height / ims[0].width)
    s = Image.new("RGB", (width * len(ims), h))
    for k, im in enumerate(ims):
        s.paste(im.resize((width, h)), (k * width, 0))
    s.save(png)


def jerky():
    Q = list(P)
    Q[20] = Q[19]                      # picture 21 repeats 20
    Q = Q[:40] + Q[43:]                # from picture 40 to 41: three places left out
    out = film("jerky", shots(Q))
    tell(out)


def settle():
    for job, ss in (("settle a", (0, 1, 2, 3)), ("settle b", (0, 1, 2, 3))):
        root = film_many(job, {f"settle {s}": shots(P, settle=s) for s in ss})
        for s in ss:
            tell(os.path.join(root, f"settle {s}"))


def arrive():
    """The camera comes from another helper's plot: is the place drawn when the mod's own 60 ticks are over?"""
    out = os.path.join(OUT, "arrive")
    done = os.path.join(mc_film.FILM, "done")
    c = [X + .5, G + 4, -20, 0, 0]
    fr = [{"cam": c, "fov": 70, "settle": 1, "file": "f00001.png"}]
    fr += [{"settle": 1, "file": f"f{i:05d}.png"} for i in range(2, 61)] + [{"settle": 100, "file": "f00061.png"}]
    word = mc_film.run(fr, out, size=SIZE, name="camera")
    before = [f for f in sorted(os.listdir(done), key=lambda f: os.path.getmtime(os.path.join(done, f))) if f.endswith(".txt")][-2]
    last = grey(os.path.join(out, "f00061.png"))[641:]       # from the horizon (the middle row) down: no clouds
    d = [round(float(np.abs(grey(os.path.join(out, f"f{i:05d}.png"))[641:] - last).mean()), 2) for i in range(1, 61)]
    print("arrive", word, "| job before:", before, "| difference to the last picture:", d)
    strip([os.path.join(out, f"f{i:05d}.png") for i in (1, 5, 20, 61)], f"{HERE}/arrive sheet.png")


def cuts():
    out = os.path.join(OUT, "cuts")
    fr = [{"cmd": WORLD, "cam": A, "fov": 70, "settle": 40}]
    fr += [{"cam": A, "settle": 60, "file": "refA.png"}, {"cam": B, "settle": 60, "file": "refB.png"}]
    for s in (0, 1, 2):
        for k in range(8):
            fr.append({"cam": (A, B)[k % 2], "settle": s, "file": f"s{s}_{k}.png"})
    print("cuts", mc_film.run(fr, out, size=SIZE, name="camera"))
    ref = {c: grey(os.path.join(out, f"ref{c}.png"))[640:] for c in "AB"}
    print(" A against B", round(float(np.abs(ref["A"] - ref["B"]).mean()), 2))
    for s in (0, 1, 2):
        print(" settle", s, [round(float(np.abs(grey(os.path.join(out, f"s{s}_{k}.png"))[640:] - ref["AB"[k % 2]]).mean()), 2) for k in range(8)])


def through():
    p = move((X + .5, G + 3, -7), (X + .5, G + 3, 8), (X + .5, G + 3, 20), (X + .5, G + 3, 20), 60, linear)
    out = film("through blocks", shots(p), picks=[1, 20, 26, 27, 28, 29, 30, 31, 32, 33, 40])
    tell(out)


def limits():
    """A row of things at z = +50; the camera backs away inside the plot. Then straight up. Then fields of view."""
    z = 50
    t = "transformation:{translation:[0f,0f,0f],scale:[2f,2f,2f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}"
    c = [f"fill {X-8} {G} {z+3} {X+8} {G+6} {z+3} white_concrete", f"setblock {X-6} {G} {z} chest", f"setblock {X-3} {G} {z} red_wool",
         f"summon block_display {X-1} {G} {z} {{Tags:[\"camera_thing\"],block_state:{{id:\"minecraft:diamond_block\"}},{t}}}",
         f"summon block_display {X+2} {G} {z} {{Tags:[\"camera_thing\"],view_range:5f,block_state:{{id:\"minecraft:gold_block\"}},{t}}}",
         f"summon armor_stand {X+5.5} {G} {z}.5 {{Tags:[\"camera_thing\"]}}", f"summon pig {X+7.5} {G} {z}.5 {{Tags:[\"camera_thing\"],NoAI:1b,Silent:1b}}"]
    out = os.path.join(OUT, "limits")
    see = (X + .5, G + 2, z)
    fr = [{"cmd": WORLD, "cam": mc_film.look((X + .5, G + 4, 30), see), "fov": 70, "settle": 40}, {"cmd": c, "settle": 40}]
    dist = (15, 30, 45, 60, 63, 66, 80, 95, 108)
    for d in dist:
        fr.append({"cam": mc_film.look((X + .5, G + 4, z - d), see), "fov": 30, "settle": 20, "file": f"d{d}.png"})
    ups = (20, 60, 100, 150, 190, 230, 300, 400)
    for u in ups:
        fr.append({"cam": [X + .5, G + u, .5, 180, 90], "fov": 30, "settle": 20, "file": f"u{u}.png"})
    fovs = (1, 10, 29, 30, 50, 70, 90, 110, 111, 150)
    for f in fovs:
        fr.append({"cam": A, "fov": 60, "settle": 5})
        fr.append({"fov": f, "settle": 5, "file": f"v{f}.png"})
    pit = (90, 120, 180, -120)
    for p in pit:
        fr.append({"cam": A[:4] + [p], "fov": 70, "settle": 5, "file": f"p{p}.png"})
    fr.append({"cmd": [f"execute positioned {X} {G} {z} run kill @e[tag=camera_thing,distance=..12]"], "fov": 70, "settle": 5})
    print("limits", mc_film.run(fr, out, size=SIZE, name="camera"))
    for tag, nums in (("d", dist), ("u", ups), ("v", fovs), ("p", pit)):
        strip([os.path.join(out, f"{tag}{n}.png") for n in nums], f"{HERE}/limits {dict(d='distance', u='height', v='field of view', p='pitch')[tag]} sheet.png")


def vanish():
    """What disappears with distance, seen from the side so that the tower hides nothing."""
    z, out = 50, os.path.join(OUT, "vanish")
    t = "transformation:{translation:[0f,0f,0f],scale:[%s],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}"
    tag, one, two = 'Tags:["camera_thing"]', t % "1f,1f,1f", t % "2f,2f,2f"
    x = X + 30
    c = [f"setblock {x-6} {G} {z} chest", f"setblock {x-4} {G} {z} red_wool",
         f'summon block_display {x-2} {G} {z} {{{tag},block_state:{{id:"minecraft:diamond_block"}},{one}}}',
         f'summon block_display {x} {G} {z} {{{tag},block_state:{{id:"minecraft:diamond_block"}},{two}}}',
         f'summon block_display {x+3} {G} {z} {{{tag},view_range:5f,block_state:{{id:"minecraft:gold_block"}},{one}}}',
         f"summon armor_stand {x+5.5} {G} {z}.5 {{{tag}}}", f"summon pig {x+7.5} {G} {z}.5 {{{tag},NoAI:1b,Silent:1b}}"]
    fr = [{"cmd": WORLD, "cam": mc_film.look((x + .5, G + 4, 30), (x + .5, G + 1, z)), "fov": 30, "settle": 40}, {"cmd": c, "settle": 40}]
    dist = (40, 60, 62, 66, 70, 78, 82, 90, 98, 108)
    for d in dist:
        fr.append({"cam": mc_film.look((x + .5, G + 4, z - d), (x + .5, G + 1, z)), "fov": 30, "settle": 20, "file": f"d{d}.png"})
    fr.append({"cmd": [f"execute positioned {x} {G} {z} run kill @e[tag=camera_thing,distance=..12]", f"fill {x-6} {G} {z} {x-4} {G} {z} air"], "settle": 5})
    print("vanish", mc_film.run(fr, out, size=SIZE, name="camera"))
    ims = []
    for d in dist:
        im = Image.open(os.path.join(out, f"d{d}.png")).convert("RGB")
        ims.append(im.crop((60, 560, 660, 720)))
    s = Image.new("RGB", (1200, 160 * 5))
    for k, im in enumerate(ims):
        s.paste(im, (600 * (k // 5), 160 * (k % 5)))
    s.save(f"{HERE}/vanish sheet.png")


def roll():
    """The game cannot tilt the picture sideways: film wider, turn the picture afterwards."""
    angles = [12 * smooth(i / 59) for i in range(60)]
    out = film("roll raw", shots(move(far, near, mid, mid, 60, smooth)), fov=86, mp4=False)
    fin = roll_finish(out, out + " done", angles)
    mc_film.video(fin, f"{HERE}/roll.mp4")
    mc_film.sheet(fin, f"{HERE}/roll sheet.png", [1, 20, 30, 40, 60], width=270)
    tell(fin)


def size():
    for s in ((1080, 1920), (540, 960), (720, 1280)):
        o = os.path.join(OUT, f"size {s[0]}")
        w = mc_film.run([{"cmd": WORLD, "cam": A, "fov": 70, "settle": 60}, {"settle": 2, "file": "f00001.png"}], o, size=s, name="camera")
        print("asked", s, "got", Image.open(os.path.join(o, "f00001.png")).size, w, flush=True)


if __name__ == "__main__":
    for w in sys.argv[1:]:
        globals()[w]()
