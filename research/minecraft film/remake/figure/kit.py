"""Kit of the remake (helper `figure`). A shot is a function draw(S, k, n): it says for picture k of n what is there.
Everything that moves is a display; the figure too (own boxes), so every angle is ours and follows the picture number."""
import glob, math, os, random, re, sys
sys.path.insert(0, "tools")
import numpy as np
import mc_film

G = -60
CX, CZ = 1000, 500
OUT = r"C:\Users\Quan\mc-film\out\remake figure"
LOOK = r"C:\Users\Quan\mc-film\out\remake figure look"
LOG = r"C:\Users\Quan\mc-film\mod2\run\logs\latest.log"
PX = 0.05625                                 # a player's pixel in metres (32 of them = 1.8)


# ---- numbers
def clamp(t, a=0.0, b=1.0): return max(a, min(b, t))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def seg(k, a, b): return clamp((k - a) / max(1e-9, b - a))          # 0..1 between picture a and b
def pop(t): t = clamp(t) - 1; return 1 + 2.7 * t ** 3 + 1.7 * t ** 2
def lerp(a, b, t): return a + (b - a) * t
def mix(a, b, t): return [p + (q - p) * t for p, q in zip(a, b)]
def fall(k, land, h=6.0, g=0.045):
    """Height above its place of a thing that lands on picture `land`, with one small bounce."""
    d = land - k
    if d > 0: return min(h, g * d * d)
    d = -d
    return max(0.0, 0.10 * d - 0.022 * d * d) if d < 5 else 0.0


def Rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
I = np.eye(3)
def yawR(y): return Ry(-y)                    # the game's yaw: 0 south, 90 west, 180 north, -90 east


def quat(R):
    m = R
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2
        q = [0, 0, 0, (m[k, j] - m[j, k]) / s]
        q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s
    return q


def state(b):
    """'oak_slab[type=top]' -> the snbt of a block state."""
    m = re.match(r"([a-z_]+)(?:\[(.*)\])?$", b)
    p = ",".join(f'{a}:"{c}"' for a, c in (x.split("=") for x in m[2].split(","))) if m[2] else ""
    return f'{{id:"minecraft:{m[1]}"' + (f",properties:{{{p}}}" if p else "") + "}"


class Move:
    """Carries a whole shot (things and camera) to another place and turns it: (from x, z), (to x, z), degrees."""
    def __init__(self, a=(0, 0), b=(0, 0), deg=0): self.a, self.b, self.R = a, b, Ry(deg) if deg else I
    def p(self, q):
        q = np.array(q, float)
        return self.R @ (q - [self.a[0], 0, self.a[1]]) + [self.b[0], 0, self.b[1]]


class Scene:
    def __init__(self, anchor, sky=15, block=0, move=None):
        self.move = move or Move()
        self.a = self.move.p(anchor)
        self.light = f"brightness:{{sky:{sky},block:{block}}}"
        self.now = {}

    def _put(self, tag, kind, body, trs, extra=""):
        self.now[tag] = (kind, body, trs, extra)

    def box(self, tag, block, mid, size, R=I):
        """A block (any state) stretched to `size`, its unit cube's middle at `mid`."""
        s = np.array(size if hasattr(size, "__len__") else [size] * 3, float)
        self._put(tag, "block_display", f"block_state:{state(block)}", self._tr(np.array(mid) - R @ (s / 2), s, R))

    def item(self, tag, id, mid, scale, R=I, ctx="none"):
        s = np.array(scale if hasattr(scale, "__len__") else [scale] * 3, float)
        self._put(tag, "item_display", f'item:{{id:"minecraft:{id}",count:1}},item_display:"{ctx}"', self._tr(mid, s, R))

    def text(self, tag, words, mid, scale=1.0, color="white"):
        """Always faces the camera. Its place is the entity's own (a translation would turn with the camera)."""
        self._put(tag, "text_display", f'text:{{text:"{words}",color:"{color}",bold:true}},background:0,shadow:1b,see_through:1b,billboard:"center"',
                  self._tr(None, np.array([scale] * 3), I), tuple(round(float(q), 3) for q in self.move.p(mid)))

    def shadow(self, tag, x, y, z, r):
        x, y, z = (float(q) for q in self.move.p((x, y, z)))
        self._put(tag, "shadow", (round(x, 3), round(y, 3), round(z, 3)), round(r, 2))

    def _tr(self, p, s, R):
        f = lambda v: "[" + ",".join(f"{q:.4f}f" for q in v) + "]"
        p = self.a if p is None else self.move.p(p)
        if p is not self.a: R = self.move.R @ R
        return (f"transformation:{{translation:{f(p - self.a)},scale:{f(np.maximum(s, 0.0004))},"
                f"left_rotation:{f(quat(R))},right_rotation:[0f,0f,0f,1f]}}")

    def shield(self, tag, mid, face, s=1.0, up=(0, 1, 0)):
        """The game's shield; face = where its front looks. Measured: its middle lies (.5, -.5, .5) off, its front is local -z."""
        z = -np.array(face, float); z /= np.linalg.norm(z)
        y = np.array(up, float); y = y - z * (y @ z); y /= np.linalg.norm(y)
        R = np.column_stack([np.cross(y, z), y, z])
        self.item(tag, "shield", np.array(mid) - R @ (np.array([.5, -.5, .5]) * s), s, R)

    def axe(self, tag, id, grip, head, blade, s=0.85, g=(.36, -.38)):
        """An axe held at `grip`; head = the way from the hand to the axe's head, blade = the way its edge looks."""
        a = np.array(head, float); a /= np.linalg.norm(a)
        b = np.array(blade, float); b = b - a * (b @ a); b /= np.linalg.norm(b)
        q = math.sqrt(.5)
        A, B = np.array([-q, q, 0]), np.array([q, q, 0])
        R = np.column_stack([a, b, np.cross(a, b)]) @ np.column_stack([A, B, np.cross(A, B)]).T
        self.item(tag, id, np.array(grip) - R @ (np.array([g[0], g[1], 0]) * s), s, R)

    # ---- things made of several boxes
    def tiles(self, tag, block, mid, size, R=I, cell=1.0, parts=None):
        """A big box from several blocks, so that the grain is not stretched."""
        s = np.array(size, float)
        n = parts or [max(1, round(v / cell)) for v in s]
        for i in range(n[0]):
            for j in range(n[1]):
                for l in range(n[2]):
                    o = np.array([(i + .5) / n[0] - .5, (j + .5) / n[1] - .5, (l + .5) / n[2] - .5]) * s
                    self.box(f"{tag}.{i}{j}{l}", block, np.array(mid) + R @ o, s / n, R)

    def man(self, tag, pos, yaw=0, lean=0, roll=0, crouch=0, head=(0, 0), aL=(0, 4), aR=(0, 4), lL=(0, 0), lR=(0, 0),
            slab="smooth_stone_slab", body="white_concrete", limb="light_gray_concrete", size=1.0, tip=0, shadow=0.45):
        """The figure. pos = under its feet. Angles in degrees, forward = plus. aL/aR = (forward, out). tip = the whole falls
        over forwards round its feet. Returns the two hands: {"L": (place, R), "R": ...}; R's -y runs along the arm."""
        p = PX * size
        W = yawR(yaw) @ Rz(roll) @ Rx(tip)
        o = np.array(pos, float)
        c = crouch
        hip = np.array([0, (12 - 1.5 * c) * p, -3.5 * c * p])
        T = Rx(lean + 24 * c)
        def put(n, block, hinge, R, mid, sz):
            self.box(f"{tag}.{n}", block, o + W @ (hinge + R @ (np.array(mid) * p)), np.array(sz) * p, W @ R)
        for n, sx, (f, out) in (("lL", 1, lL), ("lR", -1, lR)):
            put(n, limb, hip + np.array([sx * 2 * p, 0, 0]), Rz(sx * out) @ Rx(-f - 6 * c), (0, -6 + .75 * c, 0), (3.96, 12 - 1.5 * c, 3.96))
        put("b", body, hip, T, (0, 6, 0), (8, 12, 4))
        neck = hip + T @ np.array([0, 12 * p, 0])
        H = Ry(-head[0]) @ Rx(head[1])
        put("h", slab + "[type=bottom]", neck, H, (0, 4.6, 0), (9, 9, 9))
        hands = {}
        for n, sx, a in (("L", 1, aL), ("R", -1, aR)):
            f, out = a[0], a[1]
            R = T @ Rz(sx * out) @ Rx(-f)
            h = hip + T @ np.array([sx * 6 * p, 10.5 * p, 0])
            put("a" + n, limb, h, R, (0, -4.5, 0), (3.9, 11.9, 3.9))
            hands[n] = (o + W @ (h + R @ np.array([0, -10 * p, 0])), W @ R)
        if shadow:
            self.shadow(tag + ".s", o[0], o[1] + .05, o[2], shadow)
        return hands

    def boat(self, tag, pos, yaw=0, scale=1.0, tilt=0, roll=0, wood="oak_planks", oars=0):
        """The game's boat box by box (28 x 16 floor, walls 6 high), pos = the middle of its underside. Returns its turn."""
        q = scale / 16
        W = yawR(yaw) @ Rx(-tilt) @ Rz(roll)
        P = lambda *v: np.array(pos) + W @ (np.array(v, float) * q)
        self.tiles(tag + ".f", wood, P(0, 1.5, 0), np.array([16, 3, 28]) * q, W, parts=[2, 1, 4])
        for i, sx in enumerate((-1, 1)):
            self.tiles(f"{tag}.w{i}", "stripped_oak_wood", P(sx * 9, 6, 0), np.array([2, 6, 28]) * q, W, parts=[1, 1, 3])
            self.tiles(f"{tag}.e{i}", "stripped_oak_wood", P(0, 6.02, sx * 15), np.array([18 if sx < 0 else 16, 6, 2]) * q, W, parts=[2, 1, 1])
            R = W @ Rz(-sx * 62) @ Rx(oars * 25)
            c = P(sx * 9, 10, 2)
            self.box(f"{tag}.o{i}", "oak_planks", c + R @ (np.array([0, -5, 0]) * q), np.array([1.4, 18, 1.4]) * q, R)
            self.box(f"{tag}.p{i}", "oak_planks", c + R @ (np.array([0, -15, 0]) * q), np.array([1, 7, 5]) * q, R)
        return W

    def measure(self, tag, a, b, words, t=1.0, size=1.0, off=(0, .28, 0), color="white", bar=0.035):
        """A line from a to b with two ends, growing from its middle (t 0..1), and the number over it."""
        if t <= 0: return
        a, b = np.array(a, float), np.array(b, float)
        m, d = (a + b) / 2, b - a
        L = np.linalg.norm(d); u = d / L
        x = u; h = np.array([0, 1, 0]) if abs(u[1]) < .9 else np.array([1, 0, 0])
        z = np.cross(x, h); z /= np.linalg.norm(z); y = np.cross(z, x)
        R = np.column_stack([x, y, z]); g = pop(t)
        self.box(tag + ".l", "white_concrete", m, (L * g, bar, bar), R)
        for i, s in enumerate((-1, 1)):
            self.box(f"{tag}.e{i}", "white_concrete", m + s * u * L * g / 2, (bar, bar * 6, bar), R)
        self.text(tag + ".t", words, m + np.array(off), size * min(1, g), color)

    def burst(self, tag, block, at, k, k0, n=14, power=.13, size=.13, seed=1, life=26, floor=G, up=1.0):
        """Crumbs flying from `at` on picture k0."""
        t = k - k0
        if t < 0 or t > life: return
        r = random.Random(seed)
        for i in range(n):
            v = [r.uniform(-1, 1) * power, r.uniform(.4, 1.3) * power * up, r.uniform(-1, 1) * power]
            s = size * r.uniform(.5, 1.2) * (1 - (t / life) ** 3)
            p = [at[0] + v[0] * t, max(floor + s / 2, at[1] + v[1] * t - .009 * t * t), at[2] + v[2] * t]
            self.box(f"{tag}.{i}", block, p, s, Rx(t * r.uniform(-25, 25)) @ Ry(t * r.uniform(-25, 25)))


def uuid(shot, i): return f"0f160000-0000-{shot % 65536:04x}-8000-{i:012x}"
def uints(shot, i):
    h = uuid(shot, i).replace("-", "")
    v = [int(h[q:q + 8], 16) for q in range(0, 32, 8)]
    return "[I;" + ",".join(str(x - (1 << 32) if x >> 31 else x) for x in v) + "]"


ENV = ["tick unfreeze", "tick rate 20", "gamemode spectator @a", "gamerule spawn_mobs false", "gamerule advance_time false",
       "gamerule advance_weather false", "weather clear"]
KILL = f"kill @e[type=!player,tag=rm_figure,x={CX},y={G},z={CZ},distance=..90]"
HIDE = "transformation:{translation:[0f,-30f,0f],scale:[0.0004f,0.0004f,0.0004f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}"


def job(no, f0, f1, anchor, draw, cam, time=6000, fov=50, sky=15, block=0, before=(), after=(), at={}, settle=2, only=None, move=None):
    """All frames of one shot. cam(k, n) -> (stand, look at) or with a third value, the fov. `at` = {picture: commands}."""
    n = f1 - f0 + 1
    pics = []
    for k in range(n):
        S = Scene(anchor, sky, block, move)
        draw(S, k, n)
        pics.append(S)
    want = [k for k in range(n) if only is None or k in only]
    tags = sorted({t for S in pics for t in S.now})
    num = {t: i + 1 for i, t in enumerate(tags)}
    summ, last, where = [], {}, {}
    x, y, z = (f'{q:.3f}' for q in (move or Move()).p(anchor))        # a whole number would be moved to the block's middle (+0.5)
    for t in tags:
        kind, body, trs, extra = next(S.now[t] for S in pics if t in S.now)
        head = f'Tags:["rm_figure"],UUID:{uints(no, num[t])},view_range:20f'
        if kind == "shadow":
            summ.append(f'summon item_display {x} {y} {z} {{{head},shadow_radius:0f,shadow_strength:0.9f}}')
            last[t] = None
        else:
            lt = "brightness:{sky:15,block:15}" if kind == "text_display" else pics[0].light
            summ.append(f"summon {kind} {x} {y} {z} {{{head},{body},{HIDE},{lt}}}")
            last[t] = (body, HIDE)
    def c0(k):
        c = cam(k, n)
        mv = move or Move()
        return mc_film.look([float(q) for q in mv.p(c[0])], [float(q) for q in mv.p(c[1])]), (c[2] if len(c) > 2 else fov)
    pose, fv = c0(want[0])
    fr = [{"cam": pose, "fov": fv, "cmd": ENV + [f"time set {time}", KILL] + list(before), "settle": 30}]
    fr += [{"cmd": summ[i:i + 300], "settle": 4} for i in range(0, len(summ), 300)]
    fr[-1]["settle"] = 25
    for k in want:
        cmd = list(at.get(k, ()))
        for t in tags:
            u = uuid(no, num[t])
            v = pics[k].now.get(t)
            if v and v[0] == "shadow":
                if last[t] != v:
                    cmd.append(f"tp {u} {v[2 - 1][0]} {v[1][1]} {v[1][2]}")
                    if not last[t] or last[t][2] != v[2]: cmd.append(f"data merge entity {u} {{shadow_radius:{v[2]}f}}")
                    last[t] = v
                continue
            if v is None:
                if last[t] is None: continue
                if isinstance(last[t], tuple) and last[t][0] == "shadow":
                    cmd.append(f"data merge entity {u} {{shadow_radius:0f}}"); last[t] = None; continue
                v = (None, last[t][0], HIDE, "")
            if v[0] == "text_display" and where.get(t) != v[3]:
                cmd.append(f"tp {u} {v[3][0]} {v[3][1]} {v[3][2]}"); where[t] = v[3]
            new = (v[1], v[2])
            if last[t] != new:
                part = [q for q, o in zip(new, last[t]) if q != o]
                cmd.append(f"data merge entity {u} {{{','.join(part)}}}")
                last[t] = new
        pose, fv = c0(k)
        fr.append({"cmd": cmd, "cam": pose, "fov": fv, "settle": settle, "file": f"f{f0 + k:05d}.png"})
    fr[len(fr) - len(want)]["settle"] = 12
    fr.append({"cmd": [KILL, "tick unfreeze", "tick rate 20", "time set noon"] + list(after), "settle": 2})
    return fr


SKIP = ("Modified entity", "Summoned new", "Teleported", "Killed", "Successfully", "were filled", "Set the", "already", "running normally",
        "Changed the block", "Could not set the block", "Marked", "Placed", "No entity", "Set minecraft", "Render thread", "No chunks")


def send(name, frames, out=OUT):
    at = os.path.getsize(LOG)
    word = mc_film.run(frames, out, size=(720, 1280), name="figure")
    if os.path.getsize(LOG) < at: at = 0
    with open(LOG, encoding="utf-8", errors="replace") as f:
        f.seek(at); lines = f.read().splitlines()
    bad = {}
    for l in lines:
        if "Server thread" in l and not any(s in l for s in SKIP):
            m = l.split("(Minecraft) ")[-1][:170]; bad[m] = bad.get(m, 0) + 1
    print(name, word, "| commands:", sum(len(f.get("cmd", ())) for f in frames), "| log:", list(bad.items())[-4:], flush=True)
    return word


def grid(files, png, cols=6, w=300):
    from PIL import Image
    h = round(w * 16 / 9)
    s = Image.new("RGB", (w * cols, h * math.ceil(len(files) / cols)))
    for i, f in enumerate(files):
        s.paste(Image.open(f).convert("RGB").resize((w, h)), (i % cols * w, i // cols * h))
    os.makedirs(LOOK, exist_ok=True)
    s.save(os.path.join(LOOK, png))
