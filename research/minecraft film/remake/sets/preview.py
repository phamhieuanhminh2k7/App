"""A rough drawing of any picture without the game: boxes, flat colours, right camera. python preview.py out.png 1 14 27 ..."""
from shots import *
from PIL import Image, ImageDraw
COL = {"oak_planks": (190, 152, 95), "smooth_stone": (165, 165, 165), "light_gray": (150, 152, 148), "white": (235, 235, 235), "glass": (200, 225, 235), "hay": (200, 170, 30), "cobble": (120, 120, 120), "oak_button": (205, 165, 105),
       "cake": (240, 225, 215), "crafting": (130, 85, 50), "iron": (215, 215, 215), "sea": (190, 225, 220), "red": (170, 60, 40), "stripped": (175, 140, 85), "coarse": (110, 80, 55), "light_blue": (120, 115, 145), "orange": (165, 85, 40), "lime": (105, 120, 55), "yellow": (185, 135, 40), "magenta": (150, 90, 110), "cyan": (87, 92, 92)}
BOX = {"smooth_stone_slab[type=bottom]": ((0, 0, 0), (1, .5, 1)), "red_sandstone_slab[type=bottom]": ((0, 0, 0), (1, .5, 1)), "cake": ((1/16, 0, 1/16), (15/16, .5, 15/16)), "oak_button[face=wall,facing=north,powered=false]": ((5/16, 6/16, 14/16), (11/16, 10/16, 1))}
WALLS = [((4991, G, 506), (5009, G + 6, 512), (87, 92, 92)), ((5000, G, 498), (5001, G + 1, 499), (130, 85, 50)), ((5021, G, 462), (5035, G + 5, 463), (150, 95, 80)), ((5027, G + .5, 456), (5030, G + 1, 458), (110, 80, 50)),
         ((5011, G - 1, 518), (5021, G, 522), (115, 85, 50)), ((4978, G, 517), (4985, G + 5, 524), (170, 140, 90)), ((4958, G, 526), (4969, G + 6, 535), (130, 130, 130))]
def draw(shot, i, W=180, H=320):
    n = shot.b - shot.a + 1; shot.i, shot.now, shot.cmds = i, {}, []; shot.draw(shot, i, i / max(1, n - 1)); (cx, cy, cz, yaw, pit), fov = shot.c
    ya, pi = math.radians(yaw), math.radians(pit); fw = np.array([-math.sin(ya) * math.cos(pi), -math.sin(pi), math.cos(ya) * math.cos(pi)]); rt = np.array([-math.cos(ya), 0, -math.sin(ya)]); up = np.cross(rt, fw)
    e = np.array([cx, cy + 1.62, cz]); k = H / 2 / math.tan(math.radians(fov * 1.1 / 2)); im = Image.new("RGB", (W, H), (150, 185, 255)); d = ImageDraw.Draw(im); faces = []
    def add(corners, col):
        p = [np.array(c) - e for c in corners]; z = [q @ fw for q in p]
        if min(z) < .05: return
        faces.append((sum(z) / 4, [(W / 2 + k * (q @ rt) / w, H / 2 - k * (q @ up) / w) for q, w in zip(p, z)], col))
    def cub(m, lo, hi, col):
        c = [(m @ np.array([(lo, hi)[a][0], (lo, hi)[b][1], (lo, hi)[g][2], 1]))[:3] for a in (0, 1) for b in (0, 1) for g in (0, 1)]
        for q, s in (((0, 1, 3, 2), .7), ((4, 5, 7, 6), .7), ((0, 1, 5, 4), .5), ((2, 3, 7, 6), 1), ((0, 2, 6, 4), .85), ((1, 3, 7, 5), .85)): add([c[j] for j in q], tuple(int(v * s) for v in col))
    gx, gz = round(e[0]), round(e[2])
    for x in range(gx - 14, gx + 14):
        for z in range(gz - 14, gz + 14): add([(x, G, z), (x + 1, G, z), (x + 1, G, z + 1), (x, G, z + 1)], (110, 150, 80) if (x + z) % 2 else (120, 160, 90))
    n0 = len(faces); faces[:] = [(z + 900, p, c) for z, p, c in faces]
    for lo, hi, c in WALLS: cub(np.eye(4), lo, hi, c)
    T_ = []
    for nm, v in shot.now.items():
        if v[0] == "block":
            lo, hi = BOX.get(v[1], ((0, 0, 0), (1, 1, 1))); cub(v[2], lo, hi, next((c for q, c in COL.items() if v[1].startswith(q)), (200, 0, 200)))
        if v[0] == "item":
            w = v[1].split("|")[0]
            if w == "shield": cub(v[2], (.125, -1.19, .36), (.875, .19, .44), (120, 85, 50))
            elif w in ("stone_axe", "stick"): cub(v[2] @ R("z", 45), (-.05, -.6, -.03), (.05, .6, .03), (110, 80, 40)); w == "stone_axe" and cub(v[2] @ R("z", 45), (-.2, .25, -.03), (.25, .6, .03), (140, 140, 140))
            else: cub(v[2], (-.4, -.35, -.04), (.4, .35, .04), (225, 225, 215))
        if v[0] == "text":
            (pos, size) = v[2]; q = np.array(pos) - e; z = q @ fw; T_.append((v[1][0], W / 2 + k * (q @ rt) / z, H / 2 - k * (q @ up) / z, k * size * .25 / z))
    for z, p, c in sorted(faces, key=lambda f: -f[0]): d.polygon(p, fill=c, outline=tuple(int(v * .8) for v in c))
    for w, x, y, h in T_: d.text((x, y), w, anchor="mm", font_size=max(6, h), fill="white", stroke_width=1, stroke_fill="black")
    d.rectangle((0, H * .5625, 2, H * .648), fill="red"); d.text((3, 2), str(shot.a + i), fill="red"); return im
if __name__ == "__main__":
    a, b, k, cols = (int(q) for q in sys.argv[2:6]); ims = []
    for s in pick(a, b): n = s.b - s.a; ims += [draw(s, round(n * q / (k - 1))) for q in range(k)]
    sh = Image.new("RGB", (cols * 182, -(-len(ims) // cols) * 322)); [sh.paste(m, (j % cols * 182, j // cols * 322)) for j, m in enumerate(ims)]; sh.save(sys.argv[1])
