"""Draws the shots as plain boxes WITHOUT the game, to judge framing and movement at once. sketch.py <shot> [n pictures]"""
from shots import *
from PIL import Image, ImageDraw
COL = dict(oak_planks=(180,140,85), oak_button=(205,165,100), white_concrete=(225,230,232), clay=(150,158,175), smooth_stone_slab=(170,170,170), crafting_table=(130,80,40), cobblestone=(120,120,120), hay_block=(200,170,30), snow_block=(250,250,255), cake=(230,200,190), oak_slab=(170,125,70), spruce_slab=(120,85,50), spruce_planks=(110,80,45), coarse_dirt=(110,80,55), glass=None)
class Sketch(Scene):
    def __init__(s, *a): super().__init__(*a); s.q = {}
    def box(s, name, block, mid, size, R=I3, props="", shape=None, more=""):
        super().box(name, block, mid, size, R, props, shape, more); s.q[name] = [(COL.get(block, (150,100,150)), np.array(mid, float), np.array(size, float), R)]
    def item(s, name, item, mid, size, R=I3, ctx="none", more=""):
        super().item(name, item, mid, size, R, ctx, more); m = np.array(mid, float)
        if item == "shield": s.q[name] = [((95,65,35), m + R @ (SHIELD_OFF * size), np.array([12,22,1]) * px * size, R), ((60,60,70), m + R @ ((SHIELD_OFF + [0,0,.2]) * size), np.array([2,6,6]) * px * size, R)]
        elif "axe" in item: s.q[name] = [((90,60,30), m + R @ (np.array([1.2, -.8, 0]) * px * size), np.array([1.6, 14.5, 1]) * px * size, R @ rz(34)), ((110,110,110), m + R @ (np.array([0, 4.5, 0]) * px * size), np.array([7, 5, 1]) * px * size, R @ rz(34))]
        else: s.q[name] = [((230,230,120), m, np.array([.8,.8,.06]) * size, R)]
    def label(s, name, words, mid, size, on=1.0, color="white", R=None):
        super().label(name, words, mid, size, on, color, R); s.q[name] = [(words, np.array(mid, float) + [0, .13 * size, 0], size * on, None)]
def draw(sc, c, fov, mobs):
    im = Image.new("RGB", (720, 1280), (150,185,235)); d = ImageDraw.Draw(im); hz = project(c, fov, (c[0] - 900 * math.sin(math.radians(c[3])), G, c[2] + 900 * math.cos(math.radians(c[3]))))[1]; d.rectangle([0, hz, 720, 1280], fill=(95,140,70))
    faces = []; y, q = math.radians(c[3]), math.radians(c[4]); F = np.array([-math.sin(y)*math.cos(q), -math.sin(q), math.cos(y)*math.cos(q)]); eye = np.array([c[0], c[1] + 1.62, c[2]])
    for parts in sc.q.values():
        for col, m, s, R in parts:
            if R is None: faces.append((0, col, m, s)); continue
            if col is None or max(s) < .01: continue
            for ax in range(3):
                for sg in (-1, 1):
                    n = np.zeros(3); n[ax] = sg; w = R @ n; ce = m + R @ (n * s / 2)
                    if (eye - ce) @ w <= 0: continue
                    u, v = [i for i in range(3) if i != ax]; pts = []
                    for a, b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                        o = n * s / 2; o[u] += a * s[u] / 2; o[v] += b * s[v] / 2; pts.append(m + R @ o)
                    if min((p - eye) @ F for p in pts) < .1: continue
                    k = .6 + .4 * abs(w[1]) if w[1] > 0 else .8 - .2 * abs(w[0]); faces.append((np.linalg.norm(ce - eye), tuple(int(q * k) for q in col), [project(c, fov, p) for p in pts], None))
    for dist, col, pts, s in sorted(faces, key=lambda t: -t[0]):
        if s is None: d.polygon(pts, fill=col, outline=(40,40,40))
        elif s > .05:
            p = project(c, fov, pts); h = project(c, fov, pts - np.array([0, .25 * s, 0]))[1] - p[1]; d.text(p, col, fill=(255,255,0), anchor="mm", font_size=max(8, h))
    d.line([(0,720),(720,720)], fill=(255,0,0)); d.line([(0,830),(720,830)], fill=(255,0,0)); return im
if __name__ == "__main__":
    n = int(sys.argv[-1]) if sys.argv[-1].isdigit() and len(sys.argv) > 2 else 6; ims = []
    for name, (a, b, fn, tod) in SHOTS.items():
        if not any(name.startswith(w) for w in sys.argv[1:]): continue
        o = fn.scene(); sc = Sketch(o.o, o.light)
        for f in np.linspace(a, b, n).round().astype(int):
            c, fov = fn(int(f), sc); im = draw(sc, c, fov, None); ImageDraw.Draw(im).text((8, 4), str(f), fill=(255,0,0), font_size=40); ims.append(im.resize((270, 480)))
    W = min(len(ims), max(n, 6)); s = Image.new("RGB", (270 * W, 480 * -(-len(ims) // W)))
    for i, im in enumerate(ims): s.paste(im, (270 * (i % W), 480 * (i // W)))
    s.save(OUT + " sketch.png")
