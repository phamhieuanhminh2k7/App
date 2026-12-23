"""A shot = a function draw(s, i, t): called for every picture, it says what stands where. The kit turns that into commands.
Every moving thing is a display; it is placed by a 4x4 matrix, so the picture is exact and the same each time."""
import sys, os, math, json, glob, re, time
sys.path.insert(0, "tools"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mc_film
HERE = "research/minecraft film/remake/sets/"
OUT = r"C:\Users\Quan\mc-film\out\remake sets"
LOG = r"C:\Users\Quan\mc-film\mod5\run\logs\latest.log"
X, Z, G = 5000, 500, -60
ALL = "@e[tag=rm_sets,x=5000,y=-60,z=500,distance=..90]"

# ---------- numbers
def clamp(t): return max(0.0, min(1.0, t))
def ease(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)
def out(t): return 1 - (1 - clamp(t)) ** 3
def inn(t): return clamp(t) ** 3
def pop(t): t = clamp(t) - 1; return 1 + 2.7 * t ** 3 + 1.7 * t ** 2
def lerp(a, b, t):
    if isinstance(a, (tuple, list)): return tuple(p + (q - p) * t for p, q in zip(a, b))
    return a + (b - a) * t
def ramp(i, a, b): return clamp((i - a) / (b - a))
def rnd(k, n=1):                                      # the same "chance" every time
    r = np.random.RandomState(int(k) * 7919 % (2 ** 31)); return r.rand(n) if n > 1 else float(r.rand())

# ---------- matrices
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None): y = x if y is None else y; z = x if z is None else z; return np.diag([x, y, z, 1.0])
def R(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[ax]
    m[i, i] = c; m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def quat(r):
    w = math.sqrt(max(0, 1 + r[0, 0] + r[1, 1] + r[2, 2])) / 2
    if w > 1e-3:
        return [(r[2, 1] - r[1, 2]) / (4 * w), (r[0, 2] - r[2, 0]) / (4 * w), (r[1, 0] - r[0, 1]) / (4 * w), w]
    x = math.sqrt(max(0, 1 + r[0, 0] - r[1, 1] - r[2, 2])) / 2; y = math.sqrt(max(0, 1 - r[0, 0] + r[1, 1] - r[2, 2])) / 2
    z = math.sqrt(max(0, 1 - r[0, 0] - r[1, 1] + r[2, 2])) / 2
    k = max((x, 0), (y, 1), (z, 2))[1]
    if k == 0: y, z = math.copysign(y, r[0, 1] + r[1, 0]), math.copysign(z, r[0, 2] + r[2, 0])
    if k == 1: x, z = math.copysign(x, r[0, 1] + r[1, 0]), math.copysign(z, r[1, 2] + r[2, 1])
    if k == 2: x, y = math.copysign(x, r[0, 2] + r[2, 0]), math.copysign(y, r[1, 2] + r[2, 1])
    return [x, y, z, w]
def trs(m):
    s = np.linalg.norm(m[:3, :3], axis=0); s = np.maximum(s, 1e-5)
    f = lambda v: "[" + ",".join(f"{q:.4f}f" for q in v) + "]"
    return f"transformation:{{translation:{f(m[:3, 3])},scale:{f(s)},left_rotation:{f(quat(m[:3, :3] / s))},right_rotation:[0f,0f,0f,1f]}}"

def state(b):
    if "[" not in b: return f'{{id:"minecraft:{b}"}}'
    n, p = b[:-1].split("["); p = ",".join(f'{k}:"{v}"' for k, v in (q.split("=") for q in p.split(",")))
    return f'{{id:"minecraft:{n}",properties:{{{p}}}}}'

# ---------- the camera
def cam(eye, at, up=0.44, fov=60, shake=0.0, k=0):
    """Stand at eye; `at` lies `up` of the picture's height from the top (the words are at 0.56 to 0.65)."""
    e = list(eye)
    if shake:
        r = rnd(1000 + k, 3); e = [q + (p - .5) * 2 * shake for q, p in zip(e, r)]
    c = mc_film.look(tuple(e), at)
    c[4] = round(max(-89.5, min(89.5, c[4] - 0 + math.degrees(math.atan((0.5 - up) * 2 * math.tan(math.radians(fov / 2)))))), 4)
    return c

# ---------- one shot
class Shot:
    all = []
    def __init__(self, a, b, anchor, draw, time=6000, pre=(), settle=3, name="", weather="clear"):
        self.a, self.b, self.anchor, self.draw, self.time, self.pre, self.settle, self.weather = a, b, anchor, draw, time, list(pre), settle, weather
        self.name = name or draw.__name__; Shot.all.append(self)

    # called by draw()
    def block(self, name, b, m, light=None): self.now[name] = ("block", b, np.asarray(m), light)
    def item(self, name, it, m, light=None, ctx="none"): self.now[name] = ("item", it + "|" + ctx, np.asarray(m), light)
    def text(self, name, words, pos, size, color="white", bg=None):
        self.now[name] = ("text", (words, color, bg), (tuple(pos), size), 15)
    def shadow(self, name, pos, r): self.now[name] = ("shadow", "", (tuple(pos), r), None)
    def cam(self, eye, at, up=0.44, fov=60, shake=0.0): self.c = (cam(eye, at, up, fov, shake, self.i), fov); self.eye = eye
    def cmd(self, *c): self.cmds += c

    def cube(self, name, b, mid, size=1.0, rot=None, light=None):
        """A block standing with its middle at mid."""
        s = size if isinstance(size, (tuple, list)) else (size,) * 3
        self.block(name, b, T(*mid) @ (np.eye(4) if rot is None else rot) @ S(*s) @ T(-.5, -.5, -.5), light)

    def measure(self, name, p, q, words, dist=None, off=(0, 0, 0), size=1.0, show=1.0, side=(0, 1, 0)):
        """A white line from p to q with end ticks and its number, always in front."""
        if show <= 0: return
        p, q = np.array(p, float), np.array(q, float); mid = (p + q) / 2; q2 = mid + (q - mid) * show; p2 = mid + (p - mid) * show
        d = np.linalg.norm(np.array(self.eye) - mid); th = 0.0075 * d
        v = q2 - p2; L = np.linalg.norm(v); z = v / L; up = np.array(side, float); x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
        r = np.eye(4); r[:3, 0], r[:3, 1], r[:3, 2] = x, y, z
        for n, c, s in ((name + "l", mid, (th, th, L)), (name + "a", p2, (th, th * 6, th)), (name + "b", q2, (th, th * 6, th))):
            self.cube(n, "white_concrete", c, s, r, 15)
        self.text(name + "t", words, mid + np.array(off, float), 0.30 * d * size)

    def compile(self, picks=None):
        """Runs the shot on paper and returns the job's frames. picks = only these pictures (for a trial)."""
        n = self.b - self.a + 1; frames = []; states = []
        for i in range(n):
            self.i, self.now, self.cmds = i, {}, []
            self.draw(self, i, i / max(1, n - 1)); states.append((self.now, self.c, self.cmds))
        names, kind = {}, {}
        for now, _, _ in states:
            for k, v in now.items():
                names.setdefault(k, len(names)); kind.setdefault(k, v)
        ax, ay, az = self.anchor
        def nbt(k, v):
            """What this thing's data must be; hidden things have size nought."""
            t = v[0] if v else kind[k][0]
            if t in ("block", "item"):
                m = (T(-ax, -ay, -az) @ v[2]) if v else S(1e-5)
                w = v or kind[k]
                x = f"block_state:{state(w[1])}" if t == "block" else 'item:{id:"minecraft:%s",count:1},item_display:"%s"' % tuple(w[1].split("|"))
                return (x, trs(m), None)
            if t == "text":
                w = v or kind[k]; (words, color, bg), (pos, size) = w[1], w[2]
                b = f'text:{{text:"{words}",color:"{color}",bold:true}},background:{0 if bg is None else bg}'
                return (b, trs(T(0, -0.12 * size, 0) @ S(size if v else 1e-5)), pos)
            pos, r = (v or kind[k])[2]; return (f"shadow_radius:{r if v else 0:.3f}f", "", pos)
        def tag(k): return f"rm_sets_{names[k]}"
        first = states[picks[0] if picks else 0]
        summons, last = [], {}
        for k in names:
            t = kind[k][0]; d = nbt(k, first[0].get(k)); p = d[2] or self.anchor; li = kind[k][3]
            e = {"block": "block_display", "item": "item_display", "text": "text_display", "shadow": "item_display"}[t]
            x = [f'Tags:["rm_sets","{tag(k)}"]', "view_range:6f"] + [q for q in d[:2] if q]
            if li is not None: x.append(f"brightness:{{sky:{li},block:{li}}}")
            if t == "text": x += ['billboard:"center"', "shadow:1b", "see_through:0b"]
            if t == "shadow": x.append("shadow_strength:0.75f")
            summons.append(f"summon {e} {p[0]:.4f} {p[1]:.4f} {p[2]:.4f} {{{','.join(x)}}}"); last[k] = d
        c0 = first[1]
        frames.append({"cmd": ["say SETS-BEGIN " + self.name, "tick unfreeze", "tick rate 20", "gamemode spectator @a", "gamerule advance_time false", "gamerule advance_weather false",
                               "gamerule spawn_mobs false", f"time set {self.time}", f"weather {self.weather}", f"kill {ALL}"] + self.pre,
                       "cam": c0[0], "fov": c0[1], "settle": 55})
        for j in range(0, len(summons), 300): frames.append({"cmd": summons[j:j + 300], "settle": 4})
        frames.append({"cmd": [], "settle": 16}); frames.append({"cmd": ["tick freeze"], "settle": 6})
        fov = c0[1]
        for i, (now, c, cmds) in enumerate(states):
            if picks and i not in picks: continue
            o = list(cmds)
            for k in names:
                d = nbt(k, now.get(k)); w = last[k]
                if now.get(k) is None: d = (w[0], d[1], w[2])
                ch = [q for q, r in zip(d[:2], w[:2]) if q and q != r]
                if ch: o.append(f"data merge entity @e[tag={tag(k)},limit=1] {{{','.join(ch)}}}")
                if d[2] and d[2] != w[2]: o.append(f"tp @e[tag={tag(k)},limit=1] {d[2][0]:.4f} {d[2][1]:.4f} {d[2][2]:.4f}")
                last[k] = d
            f = {"cmd": o, "cam": c[0], "settle": 1}          # first the changes, THEN the clock's step: in one go they race (t_lag.py)
            if c[1] != fov: f["fov"] = fov = c[1]
            frames += [f, {"cmd": ["tick step 1"], "settle": 2, "file": f"f{self.a + i:05d}.png"}]
        frames.append({"cmd": ["tick unfreeze", "tick rate 20", f"kill {ALL}", "time set noon", "weather clear", "say SETS-END " + self.name], "settle": 2})
        return frames


def mistakes(names):
    time.sleep(3); text = open(LOG, encoding="utf-8", errors="replace").read(); bad = {}
    for n in names:
        a, b = text.rfind("SETS-BEGIN " + n), text.rfind("SETS-END " + n)
        for l in text[a:b].splitlines():
            if "System chat" in l and not re.search(r"Modified entity|Summoned|Teleported|Successfully|Set |Killed|already|No entity|Displaying|Changed the block|Froz|frozen|unfr|normally|Stepp|Placed|Loaded temp|target tick|No blocks", l):
                m = l.split("System chat: ")[1][:150]; bad[m] = bad.get(m, 0) + 1
    for m, c in list(bad.items())[:12]: print("  ", c, m)


def trial(shots, sheet, k=4):
    """A few pictures of each shot in one job, laid out in rows, before the real filming."""
    from PIL import Image, ImageDraw
    out = OUT + " trial"; os.makedirs(out, exist_ok=True); rows = []
    for j in range(0, len(shots), 40):                # all in one job: the line is long, and a job takes one place in it
        fr = []
        for s in shots[j:j + 40]:
            n = s.b - s.a; p = sorted({round(n * q / (k - 1)) for q in range(k)}); rows.append([s.a + q for q in p]); fr += s.compile(p)
        print(mc_film.run(fr, out, size=(720, 1280), name="sets"))
    mistakes([s.name for s in shots]); w, h = 180, 320; per = 3
    im = Image.new("RGB", (per * (k * w + 10), ((len(rows) + per - 1) // per) * h)); d = ImageDraw.Draw(im)
    for r, row in enumerate(rows):
        for c, f in enumerate(row):
            x, y = (r % per) * (k * w + 10) + c * w, r // per * h
            im.paste(Image.open(f"{out}\\f{f:05d}.png").convert("RGB").resize((w, h)), (x, y)); d.text((x + 4, y + 4), str(f), fill="red")
    im.save(sheet)


def film(shots):
    from concurrent.futures import ThreadPoolExecutor
    def one(s): w = mc_film.run(s.compile(), OUT, size=(720, 1280), name=f"sets-{s.a:04d}", wait=14400); print(s.name, s.a, s.b, w, flush=True)
    with ThreadPoolExecutor(40) as ex:
        for s in shots: ex.submit(one, s); time.sleep(.3)
    mistakes([s.name for s in shots])
