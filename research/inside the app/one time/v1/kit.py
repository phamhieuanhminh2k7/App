"""The rig: a jointed figure, boxes and things of any size, a camera that keeps clear of the subtitles.
Everything is worked out here for each picture and sent as one command per part; the game moves nothing by itself."""
import json, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "tools"); sys.path.insert(0, HERE)
import mc_film
X, G, Z = 40000, -60, 0
GAME = "mod4"
mc_film.FILM = os.path.join(mc_film.HOME, GAME, "run", "film")      # my own game answers in its own folder
OUT = r"C:\Users\Quan\mc-film\out\ot\v1"
LOG = r"C:\Users\Quan\mc-film\mod4\run\logs\latest.log"
TAG = "ot1"

# ------------------------------------------------------------------ time
def clamp(t, a=0.0, b=1.0): return max(a, min(b, t))
def lin(f, a, b): return clamp((f - a) / (b - a)) if b != a else float(f >= a)
def smooth(t): t = clamp(t); return t * t * (3 - 2 * t)
def ss(f, a, b): return smooth(lin(f, a, b))
def out3(f, a, b): return 1 - (1 - lin(f, a, b)) ** 3
def in2(f, a, b): return lin(f, a, b) ** 2
def pop(f, a, b, over=1.9):
    t = lin(f, a, b) - 1
    return 1 + (over + 1) * t ** 3 + over * t ** 2
def keys(f, *kv):
    """keys(f, (10, 0), (20, 5), ...) : eased from one value to the next."""
    if f <= kv[0][0]: return kv[0][1]
    for (a, u), (b, v) in zip(kv, kv[1:]):
        if f <= b: return u + (v - u) * ss(f, a, b)
    return kv[-1][1]
def fall(f, hit, height, n=9):
    """Height above its place: falls for n pictures, lands at `hit`, one small bounce."""
    if f < hit: return height * (1 - (1 - clamp((hit - f) / n)) ** 2) if f > hit - n else height
    t = (f - hit) / 7
    return 0.16 * min(height, 1.4) * max(0, 4 * t * (1 - t)) if t < 1 else 0.0
def shake(f, at, power=.12, n=14):
    if f < at or f > at + n: return (0, 0)
    k = power * (1 - (f - at) / n) ** 2
    return (k * math.sin(f * 2.3), k * math.cos(f * 2.9))

# ------------------------------------------------------------------ turning
def rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]], float)
def ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]], float)
def rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]], float)
I3 = np.eye(3)
def quat(m):
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1) * 2; q = [(m[2,1]-m[1,2])/s, (m[0,2]-m[2,0])/s, (m[1,0]-m[0,1])/s, s/4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i+1) % 3, (i+2) % 3
        s = math.sqrt(max(1e-9, 1 + m[i,i] - m[j,j] - m[k,k])) * 2
        q = [0]*4; q[i] = s/4; q[j] = (m[j,i]+m[i,j])/s; q[k] = (m[k,i]+m[i,k])/s; q[3] = (m[k,j]-m[j,k])/s
    return q
def nbt(v): return "[" + ",".join(f"{q:.4f}f" for q in v) + "]"

# what part of its cell a block fills (from the game's own model files), in blocks
SHAPE = {"cake": ((1/16,0,1/16), (15/16,.5,15/16)), "slab": ((0,0,0), (1,.5,1)), "oak_button": ((5/16,0,6/16), (11/16,2/16,10/16))}

class Scene:
    """Collects the things of one shot. thing(...) names a part; put(...) gives its command for this picture."""
    def __init__(self, origin, light=(15, 0)):
        self.o, self.light, self.made, self.cmds, self.sent = np.array(origin, float), light, {}, [], {}
    def _set(self, name, summon, tr):
        if name not in self.made: self.made[name] = summon + tr + "}"
        if self.sent.get(name) != tr:
            self.sent[name] = tr
            self.cmds.append(f"data merge entity @e[tag={TAG}_{name},limit=1] {{{tr}}}")
    def _head(self, kind, name, extra):
        o = self.o; s, b = self.light
        return (f"summon {kind} {o[0]:.3f} {o[1]:.3f} {o[2]:.3f} {{Tags:[\"{TAG}\",\"{TAG}_{name}\"],view_range:6f,"
                f"brightness:{{sky:{s},block:{b}}},{extra},")
    def box(self, name, block, mid, size, R=I3, props="", shape=None, more=""):
        """A block (or any box of it) with its middle at `mid`, `size` big, turned by R."""
        size = np.maximum(np.array(size, float), .0005)
        key = shape or ("slab" if block.endswith("_slab") else block)
        a, b = (np.array(q) for q in SHAPE.get(key, ((0,0,0), (1,1,1))))
        s = size / (b - a); t = np.array(mid, float) - self.o - R @ (s * (a + b) / 2)
        p = f",properties:{{{props}}}" if props else ""
        self._set(name, self._head("block_display", name, f"block_state:{{id:\"minecraft:{block}\"{p}}}" + more),
                  f"transformation:{{translation:{nbt(t)},scale:{nbt(s)},left_rotation:{nbt(quat(R))},right_rotation:[0f,0f,0f,1f]}}")
    def item(self, name, item, mid, size, R=I3, ctx="none", more=""):
        t = np.array(mid, float) - self.o; s = [max(size, .0005)] * 3
        self._set(name, self._head("item_display", name, f"item:{{id:\"minecraft:{item}\",count:1}},item_display:\"{ctx}\"" + more),
                  f"transformation:{{translation:{nbt(t)},scale:{nbt(s)},left_rotation:{nbt(quat(R))},right_rotation:[0f,0f,0f,1f]}}")
    def model(self, name, model, mid, size, R=I3):
        """A piece of the figure's own resource pack. The model may change from picture to picture (a face)."""
        it = f"item:{{id:\"minecraft:stick\",count:1,components:{{\"minecraft:item_model\":\"film:{model}\"}}}}"
        t = np.array(mid, float) - self.o
        tr = f"{it},transformation:{{translation:{nbt(t)},scale:{nbt([size]*3)},left_rotation:{nbt(quat(R))},right_rotation:[0f,0f,0f,1f]}}"
        self._set(name, self._head("item_display", name, "item_display:\"none\""), tr)
    def label(self, name, words, mid, size, on=1.0, color="white", R=None):
        """A measure: white letters with a dark edge box, facing the camera. on = 0..1 (pops up)."""
        k = max(size * on, .0005)
        tr = (f"transformation:{{translation:[0f,0f,0f],scale:{nbt([k]*3)},left_rotation:{nbt(quat(R) if R is not None else [0,0,0,1])},right_rotation:[0f,0f,0f,1f]}},"
              f"text:{{text:\"{words}\",color:\"{color}\",bold:true}}")
        self._set(name, self._head("text_display", name, "background:-1442840576,see_through:0b,shadow:1b" + ("" if R is not None else ",billboard:\"center\"")).replace("brightness:{sky:%d,block:%d}" % self.light, "brightness:{sky:15,block:15}"), tr)
        c = f"tp @e[tag={TAG}_{name},limit=1] {mid[0]:.3f} {mid[1]:.3f} {mid[2]:.3f}"
        if self.sent.get(name + "@") != c: self.sent[name + "@"] = c; self.cmds.append(c)
    def shadow(self, name, pos, r, k=.55):
        """The soft round shadow on the ground."""
        if name not in self.made:
            self.made[name] = (f"summon item_display {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f} {{Tags:[\"{TAG}\",\"{TAG}_{name}\"],view_range:6f,"
                               f"shadow_radius:{r:.2f}f,shadow_strength:{k:.2f}f}}")
        c = f"tp @e[tag={TAG}_{name},limit=1] {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f}"
        d = f"data merge entity @e[tag={TAG}_{name},limit=1] {{shadow_radius:{r:.2f}f,shadow_strength:{k:.2f}f}}"
        if self.sent.get(name) != c + d: self.sent[name] = c + d; self.cmds += [c, d]
    def mob(self, name, kind, extra=""):
        """A creature of the game that stands still; moved with at()."""
        self.made[name] = (f"summon {kind} {self.o[0]:.2f} {self.o[1]:.2f} {self.o[2]:.2f} {{Tags:[\"{TAG}\",\"{TAG}_{name}\"],NoAI:1b,Silent:1b,"
                           f"NoGravity:1b,Invulnerable:1b,PersistenceRequired:1b,DeathLootTable:\"minecraft:empty\"{extra}}}")
    def at(self, name, pos, yaw=0, pitch=0):
        c = f"tp @e[tag={TAG}_{name},limit=1] {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f} {yaw:.1f} {pitch:.1f}"
        if self.sent.get(name) != c: self.sent[name] = c; self.cmds.append(c)
    def take(self): c, self.cmds = self.cmds, []; return c

    # -------------------------------------------------------------- the figure: a player's body, half a slab for a head
    def man(self, name, pos, yaw=0, la=0, ra=0, lo=6, ro=6, ll=0, rl=0, lean=0, hy=0, hp=0, tilt=0, side=0, sink=0, shadow=True,
            skin=("white_concrete", "clay", "smooth_stone_slab"), red=0, hold=None, holdl=None, k=1.0, face="normal"):
        """la/ra left and right arm forward, lo/ro outward, ll/rl legs forward, lean = body forward from the hip, hy/hp head turn and nod,
        tilt = the whole body forward round the feet, side = sideways. hold/holdl = f(hand place, arm turn) draws what is in the hand."""
        P = 1.8 / 29 * k                                              # 29 pixels tall with the slab head = 1.8 blocks
        top, leg, head = skin
        if red: top, leg, head = "red_concrete", "red_concrete", "red_nether_brick_slab"
        W = ry(-yaw) @ rx(tilt) @ rz(side)
        root = np.array(pos, float) + np.array([0, -sink, 0])
        rd = "_red" if red else ""
        MODEL = {"ll": "part_left_leg", "rl": "part_right_leg", "la": "part_left_arm", "ra": "part_right_arm", "body": "part_body"}
        def place(part, block, mid, size, R): self.model(f"{name}_{part}", MODEL[part] + rd, root + W @ np.array(mid), 16 * P, W @ R)
        for s, a, part in ((1, ll, "ll"), (-1, rl, "rl")):
            R = rx(-a); place(part, leg, np.array([s*2.02*P, 12*P, 0]) + R @ np.array([0, -6*P, 0]), (3.95, 12, 4), R)
        B = rx(lean); hip = np.array([0, 12*P, 0])
        up = lambda v: hip + B @ (np.array(v) * P)
        place("body", top, up([0, 6, 0]), (8, 12, 4), B)
        for s, a, o, part, h in ((1, la, lo, "la", holdl), (-1, ra, ro, "ra", hold)):
            R = B @ rx(-a) @ rz(s * o); sh = up([s*6.02, 11, 0])
            place(part, top, sh + R @ np.array([0, -5*P, 0]), (4, 12, 4), R)
            if h: h(root + W @ (sh + R @ np.array([0, -10.5*P, 0])), W @ R, W @ B)
        H = B @ ry(-hy) @ rx(hp); neck = up([0, 12, 0])
        self.model(f"{name}_head", "slab_head_" + ("hurt" if red else face), root + W @ (neck + H @ np.array([0, 4*P, 0])), 10 * P, W @ H)
        if shadow: self.shadow(f"{name}_sh", (pos[0], pos[1] + .02, pos[2]), .45 * k)

def walk(f, speed=.72, size=32):
    a = math.sin(f * speed / 2) * size
    return dict(ll=a, rl=-a, la=-a * .9, ra=a * .9)

# ------------------------------------------------------------------ camera
FOVK = 1.1            # measured: a flying spectator sees 1.1 times the field of view that was asked for
def cam(eye, at, sy=560, fov=45, sh=(0, 0)):
    """Look so that the point `at` stands in the middle of the width, `sy` pixels from the top (of 1280)."""
    e = np.array(eye, float) + np.array([sh[0], sh[1], 0]); p = mc_film.look(tuple(e), tuple(at))
    p[4] = round(p[4] + math.degrees(math.atan((640 - sy) / 640 * math.tan(math.radians(fov * FOVK / 2)))), 3)
    return p
def project(c, fov, p):
    """Where a point of the world stands in the picture (720 x 1280)."""
    v = np.array(p, float) - np.array([c[0], c[1] + 1.62, c[2]])
    y, q = math.radians(c[3]), math.radians(c[4])
    f = np.array([-math.sin(y)*math.cos(q), -math.sin(q), math.cos(y)*math.cos(q)]); r = np.array([-math.cos(y), 0, -math.sin(y)]); u = np.cross(r, f)
    d = v @ f; k = 640 / math.tan(math.radians(fov * FOVK / 2)) / d
    return round(360 + (v @ r) * k), round(640 - (v @ u) * k)
def glide(a, b, t): return [p + (q - p) * t for p, q in zip(a, b)]

# ------------------------------------------------------------------ filming
WORLD = ["gamemode spectator @a", "tick unfreeze", "tick rate 20", "gamerule advance_time false", "gamerule advance_weather false",
         "gamerule spawn_mobs false", "weather clear", f"tp @e[tag={TAG}] {X} -100 {Z}", f"kill @e[tag={TAG}]", f"execute positioned {X} {G} {Z} run kill @e[type=item,distance=..85]"]

def log_of(mark):
    time.sleep(1.5)
    t = open(LOG, encoding="utf-8", errors="replace").read(); i = t.rfind(mark + "-A"); j = t.rfind(mark + "-B")
    ok = ("Modified entity", "Summoned", "Teleported", "Killed", "Successfully", "Set the", "Changed the", "Placed", "Game rule", "Gamerule", "game mode", "weather", "Nothing changed", "No entity was found", "Rotated", "Changing", "is already", "tick rate", "is running", "is not frozen", "ot1-")
    bad = [l[11:260] for l in t[i:j].splitlines()[1:] if not any(o in l for o in ok)]
    return list(dict.fromkeys(bad))[:12]

def film(name, first, last, shot, time_of_day=6000, only=None, big=False, out=None, settle=2):
    """shot(f, scene) -> (camera pose, fov); f is the number of the picture in the whole video. only = pictures to try."""
    out = out or (OUT if only is None else OUT + " try")
    os.makedirs(out, exist_ok=True)
    nums = list(only) if only is not None else list(range(first, last + 1))
    sc = shot.scene(); got = []
    for f in nums:
        c, fov = shot(f, sc); got.append((f, sc.take(), c, fov))
    mark = f"ot1-{name}-{int(time.time())}".replace(" ", "_")
    made = list(sc.made.values())
    fr = [{"cmd": [f"say {mark}-A"] + WORLD + [f"time set {time_of_day}"], "cam": got[0][2], "fov": got[0][3], "settle": 5},
          {"cmd": made, "settle": 4}, {"cmd": got[0][1], "settle": 30}]
    for f, cmds, c, fov in got:
        fr.append({"cmd": cmds, "cam": c, "fov": fov, "settle": settle if only is None else 5, "file": f"f{f:05d}.png"})
    fr.append({"cmd": [f"tp @e[tag={TAG}] {X} -100 {Z}", f"kill @e[tag={TAG}]", "time set noon", f"say {mark}-B"], "settle": 2})
    t = time.time()
    to, out = out, out + " big" if big else out
    w = mc_film.run(fr, out, size=(1080, 1920) if big else (720, 1280), name="ot1", game=GAME)
    print(f"{name} f{first}-f{last}: {w}, {len(made)} things, {round(time.time() - t)} s", log_of(mark) or "", flush=True)
    if big:                                             # filmed at one and a half times the size, then shrunk: quiet edges
        from PIL import Image
        os.makedirs(to, exist_ok=True)
        for f in nums: Image.open(os.path.join(out, f"f{f:05d}.png")).convert("RGB").resize((720, 1280), Image.LANCZOS).save(os.path.join(to, f"f{f:05d}.png"))
    return to

def sheet(out, nums, png, w=300, cols=6, bands=True):
    from PIL import Image, ImageDraw
    h = w * 16 // 9; rows = -(-len(nums) // cols); s = Image.new("RGB", (w * cols, h * rows))
    for k, n in enumerate(nums):
        im = Image.open(os.path.join(out, f"f{n:05d}.png")).convert("RGB").resize((w, h)); d = ImageDraw.Draw(im)
        if bands: d.line([(0, h*720//1280), (w, h*720//1280)], fill=(255,0,0)); d.line([(0, h*830//1280), (w, h*830//1280)], fill=(255,0,0))
        d.text((4, 2), str(n), fill=(255,255,0)); s.paste(im, (w * (k % cols), h * (k // cols)))
    s.save(png)
