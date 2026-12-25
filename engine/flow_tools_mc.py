# The code tools of "a video filmed in Minecraft, with nobody playing" (picture only): mc_places, mc_draft, mc_shoot, mc_finish, and the
# checks mc_plan and mc_sets. Loaded by the last line of engine/flow_tools.py. First used on 23 December 2026 (research/minecraft film/app run).
# The agents of that workflow cannot run code and cannot see a picture by themselves. So:
#   an agent writes small functions ("def place_yard(p)", "def shot_07(f, s)") in the words of the kit below; this file runs them, in a process
#   of its own that knows nothing but the kit (guard), sends the job to the game through tools/mc_film.py and lays sheets of the pictures;
#   a crew with one subagent per picture looks at the sheets (engine/flow_work.py gives a crew's files to its eyes).
#   mc_places  the places' code -> built in the game, one sheet a place
#   mc_draft   the shots' code -> six stills of every shot that changed, on one sheet with the plan's words under it, or the error of its code
#   mc_shoot   the shots' code -> every picture of the video (only the shots that changed), sheets of one picture a second, and what was measured
#   mc_finish  the pictures -> the silent video with subtitles
# Coordinates of the kit ("stage"): x to the RIGHT of the picture, y up from the ground, z AWAY from the camera; 0,0,0 = the middle of the place.
import ast, glob, hashlib, json, math, os, random, re, shutil, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); MF = os.path.join(APP, "research", "minecraft film")
for p in (os.path.join(APP, "tools"), os.path.join(MF, "tests", "sets")): p in sys.path or sys.path.append(p)
RUNS_CODE = True                                                              # guard() below is no wall: whoever writes the code of a shot can do on this PC what its user can
GAME, PLOT_X, PLOT_Z, STEP, G, TAG = os.environ.get("MC_GAME") or "mod", 6000, 0, 150, -60, "app_mc"      # the game that films, the plot, blocks between two places
HOME = os.path.join(os.path.expanduser("~"), "mc-film"); LOG = os.path.join(HOME, GAME, "run", "logs", "latest.log"); RAW = os.path.join(HOME, "out", "app run stills")
W, H, BAND, KIT = 720, 1280, (720, 830), "7"
SKIN = os.environ.get("MC_SKIN", "1") != "0"                                    # the figure in its own skin (tests/skin/make_pack.py puts it into the game); 0: the grey boxes of before
LAST, QUICK = int(os.environ.get("MC_LAST") or 0), bool(os.environ.get("MC_QUICK"))      # a run with little time: only the shots up to this picture; filmed at the size of the video instead of larger                                   # the picture, where the subtitles lie, the number of this kit (another one films anew)
TIMES = {"morning": 1000, "noon": 6000, "afternoon": 10500, "sunset": 12600, "dusk": 13200, "night": 18000}

# ---------- time ----------
def clamp(t, a=0.0, b=1.0): return max(a, min(b, t))
def lin(f, a, b): return clamp((f - a) / (b - a)) if b != a else float(f >= a)
def ss(f, a, b): t = lin(f, a, b); return t * t * (3 - 2 * t)
def ease_out(f, a, b): return 1 - (1 - lin(f, a, b)) ** 3
def pop(f, a, b, over=1.9): t = lin(f, a, b) - 1; return 0.0 if f < a else 1 + (over + 1) * t ** 3 + over * t ** 2
def keys(f, *kv):
    if f <= kv[0][0]: return kv[0][1]
    for (a, u), (b, v) in zip(kv, kv[1:]):
        if f <= b: return u + (v - u) * ss(f, a, b)
    return kv[-1][1]
def mix(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * t
def fall(f, hit, height=8, n=9):
    if f < hit: return height * (1 - (1 - clamp((hit - f) / n)) ** 2) if f > hit - n else height
    t = (f - hit) / 7; return 0.16 * min(height, 1.4) * max(0, 4 * t * (1 - t)) if t < 1 else 0.0
def shake(f, at, power=.12, n=14):
    if f < at or f > at + n: return (0, 0)
    k = power * (1 - (f - at) / n) ** 2; return (k * math.sin(f * 2.3), k * math.cos(f * 2.9))
def walk(f, speed=.72, size=32): a = math.sin(f * speed / 2) * size; return dict(leg_l=a, leg_r=-a, arm_l=-a * .9, arm_r=a * .9)

# ---------- turning ----------
def rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)
def ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)
def rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
def turned(turn=0, tip=0, roll=0): return ry(turn) @ rx(tip) @ rz(roll)
def quat(m):
    t = np.trace(m)
    if t > 0: s = math.sqrt(t + 1) * 2; return [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-9, 1 + m[i, i] - m[j, j] - m[k, k])) * 2
    q = [0] * 4; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s; return q
def nbt(v): return "[" + ",".join(f"{q:.4f}f" for q in v) + "]"
px = 1 / 16; TINY = .0005; SPOT = "<spot>"                                      # SPOT: where a thing is put down; known when the camera is
SHAPE = {"cake": ((1/16, 0, 1/16), (15/16, .5, 15/16)), "slab": ((0, 0, 0), (1, .5, 1)), "oak_button": ((5/16, 0, 6/16), (11/16, 2/16, 10/16))}      # what part of its cell a block fills
def middle(i): row, i = divmod(i, 100); return PLOT_X + (i - 2) * STEP, PLOT_Z + row * STEP + max(0, row - 3) * 400      # row: the video's own strip of land (slot_of); from the fourth on far apart: the snow of video 2 stood on the hills of video 1
LIQUID = {"water": "blue_stained_glass", "flowing_water": "blue_stained_glass", "lava": "magma_block", "fire": "shroomlight"}      # a loose block of these shows NOTHING in the game, without a word: whole water towers were missing in the work of the cheap workers
CORNERS = np.array([[a, b, c] for a in (-.5, .5) for b in (-.5, .5) for c in (-.5, .5)]); MOBS = {"cow": (.9, 1.4, 1.5), "pig": (.9, .9, 1.4), "chicken": (.5, .8, .6), "villager": (.6, 1.95, .6), "zombie": (.8, 1.95, .6), "creeper": (.6, 1.7, .6), "spider": (1.8, .9, 1.8), "bee": (.7, .6, .7), "iron_golem": (1.6, 2.7, 1.2), "enderman": (.7, 2.9, .7), "sheep": (.9, 1.3, 1.4), "horse": (1.4, 1.9, 2.2), "warden": (1.6, 2.9, 1.2), "slime": (1, 1, 1), "wolf": (.6, .85, 1.1), "cat": (.6, .7, 1.1), "fox": (.6, .7, 1.2)}
def about_itself(kind):
    """what a method of the kit draws belongs to the name the agent gave it: for the log of what is where on the picture"""
    def f(fn):
        def g(self, name, *a, **k):
            was = self.grp; self.grp = was or (str(name).split("/")[0], kind)
            try: return fn(self, name, *a, **k)
            finally: self.grp = was
        return g
    return f
def plain_id(b):
    b = str(b).strip().replace("minecraft:", ""); m = re.fullmatch(r"([a-z0-9_]+)(?:\[([a-z0-9_=,]*)\])?", b)
    if not m: raise ValueError(f"'{b}' is not the name of a block")
    return m[1], m[2] or ""
def three(v, what):
    try: v = [float(x) for x in v]
    except TypeError: raise ValueError(f"{what} needs three numbers (x, y, z), it got {v!r}")
    if len(v) != 3: raise ValueError(f"{what} needs three numbers (x, y, z), it got {len(v)}")
    return np.array(v)

# ---------- the kit of a shot ----------
class Shot:
    """s: things by name, asked for anew in every picture. What is not asked for in a picture is not in it"""
    def __init__(self, place):
        self.X, self.Z = middle(place); self.o = np.array([self.X + .5, G + 2.0, self.Z + .5]); self.made, self.sent, self.cmds, self.touched, self.labels, self.notes, self.hands = {}, {}, [], set(), [], [], {}; self.tod, self.view = 6000, None; self.grp, self.ext, self.aim, self.k = None, {}, None, 0; self.shown, self.spot, self.force = [], {}, None
    def w(self, p): p = three(p, "a place"); return np.array([self.X + .5 - p[0], G + p[1], self.Z + .5 + p[2]])
    def begin(self, k=0): self.touched, self.labels, self.view, self.ext, self.aim, self.k, self.shown = set(), [], None, {}, None, k, []
    def _ext(self, mid, size, R=None, part=""):
        if self.grp and max(size) > .01: self.ext.setdefault((*self.grp, part), []).append(np.array(mid, float) + (CORNERS * np.array(size, float)) @ (R if R is not None else np.eye(3)).T)
    def seen(self):
        """what is where on the picture that was just drawn -> {name: [kind, x0, y0, x1, y1]} in % of the picture, from the left and from the top"""
        out = {}; pose, fov = self.view
        for (name, kind, part), L in self.ext.items():
            P = [project(pose, fov, p) for p in np.concatenate(L)]; P = [(x, y) for x, y, k in P if k > 0]
            if not P: continue
            x0, x1, y0, y1 = min(p[0] for p in P) / W * 100, max(p[0] for p in P) / W * 100, min(p[1] for p in P) / H * 100, max(p[1] for p in P) / H * 100
            if x1 > 1 and x0 < 99 and y1 > 1 and y0 < 99: out[name + part] = [kind, *(round(max(0, min(100, v))) for v in (x0, y0, x1, y1)), round((x1 - x0) * (y1 - y0) / 100)]
        G = {}                                                                 # steak0 ... steak24 are together one thing, "steak"
        for n, v in out.items():
            if v[0] == "thing" and (m := re.fullmatch(r"([a-z_]+?)_?\d+", n)): G.setdefault(m[1], []).append(v)
        for n, L in G.items():
            if len(L) > 2 and n not in out: b = [min(v[1] for v in L), min(v[2] for v in L), max(v[3] for v in L), max(v[4] for v in L)]; out[n] = ["thing", *b, round((b[2] - b[0]) * (b[3] - b[1]) / 100)]
        for name, words, box in self.said: out[name] = [f"label \"{words}\"", *box, round((box[2] - box[0]) * (box[3] - box[1]) / 100)]
        return out
    def light(self, name): self.tod = TIMES[name] if name in TIMES else int(name)
    # what is sent
    def _tag(self, name):
        n = re.sub(r"[^a-z0-9_]", "_", str(name).lower())[:40]; return f"{TAG}_{n}"
    def _new(self, name, kind, extra):
        t = self._tag(name)
        if t not in self.made: self.made[t] = f"summon {kind} {SPOT} {{Tags:[\"{TAG}\",\"{t}\"],{extra}}}"
        if t in self.touched: raise ValueError(f"the name '{name}' is used twice in one picture: every thing needs its own name")
        self.touched.add(t); return t
    def _send(self, t, *cmds):
        for n, c in enumerate(cmds):
            if self.sent.get((t, n)) != c: self.sent[(t, n)] = c; self.cmds.append(c)
    def _tr(self, move, size, R): return f"transformation:{{translation:{nbt(move)},scale:{nbt(size)},left_rotation:{nbt(quat(R))},right_rotation:[0f,0f,0f,1f]}}"
    def _hidden(self): return self._tr([0, 0, 0], [TINY] * 3, np.eye(3))
    def _show(self, name, kind, extra, mid, size, R):
        """mid: where in the world its corner or middle has to be. It is sent at the end of the picture, when the camera is known"""
        t = self._new(name, kind, f"view_range:6f,brightness:{{sky:15,block:{0 if 0 <= self.tod <= 11500 else 13}}},{extra},{self._hidden()}"); self.shown.append((t, mid, size, R))
    def _stand(self):
        """THE OWN SPOT of the things: the game draws a thing only when the spot it was put on is in the picture, wherever its drawing reaches (video 5: every shot from 40 blocks up was empty). So all things
        stand near what the camera aims at, and their drawing starts from there; the spot moves only when the camera has left it"""
        pose, fov = self.view; eye = np.array([pose[0], pose[1] + 1.62, pose[2]]); y, q = math.radians(pose[3]), math.radians(pose[4]); fw = np.array([-math.sin(y) * math.cos(q), -math.sin(q), math.cos(y) * math.cos(q)]); far = min(48.0, max(2.0, float(np.linalg.norm(self.aim - eye))))
        a = np.array(self.aim, float) if in_view(pose, fov, self.aim, .1) and far < 48 else eye + fw * far; a[1] = max(a[1], G + .5) if in_view(pose, fov, (a[0], max(a[1], G + .5), a[2]), .1) else a[1]
        if not in_view(pose, fov, self.o, .04) or abs(self.o[1] - a[1]) > 8: self.o = np.round(a, 2)
        for t, mid, size, R in self.shown:
            if self.spot.get(t, SPOT) not in (SPOT, tuple(self.o)): self.cmds.append(f"tp @e[tag={t},limit=1] {self._at()}")
            self.spot[t] = tuple(self.o); self._send(t, f"data merge entity @e[tag={t},limit=1] {{{self._tr(mid - self.o, size, R)}}}")
    def _at(self): return f"{self.o[0]:.3f} {self.o[1]:.3f} {self.o[2]:.3f}"
    def end(self):
        """the things that were there and are not any more go; the labels get their size from the camera"""
        if self.view is None: raise ValueError("the shot has no camera in this picture: call s.shoot(...) or s.cam(...) once in every picture")
        if self.force: self.view, self.aim = self.force
        self._stand(); pose, fov = self.view; self.said, laid = [], []
        for name, words, at, height, on, color in self.labels:
            p = self.w(at); x, y, k = project(pose, fov, p); tall = max(20, min(height, 660 / max(1, len(words) * .96)))
            if k > 0 and -.3 * W < x < 1.3 * W and -.2 * H < y < 1.2 * H:      # a label is never cut and never lies on the subtitles' row: code moves it, nobody has to be asked again (19 of 118 remarks to the Animator of three videos were about this)
                q = tall * .47 * len(words) + 14; nx = max(q, min(W - q, x)) if 2 * q < W else W / 2; ny = max(tall * 1.4 + 24, min(H - 40, y))
                if BAND[0] - tall * .35 < ny < BAND[1] + tall * 1.4: ny = BAND[0] - tall * .35 if ROW[0] or ny < (BAND[0] + BAND[1]) / 2 + tall * .6 else BAND[1] + tall * 1.4
                for _ in range(4):                                             # two labels never lie on each other: which one was meant higher stays the higher one
                    o = next((b for b in laid if abs(b[0] - nx) < b[2] + q - 24 and abs(b[1] - ny) < (b[3] + tall) * .8), None)
                    if not o: break
                    up_y = o[1] - (o[3] + tall) * .82; ny = up_y if up_y > tall * 1.4 + 24 and y <= o[4] + 2 else o[1] + (o[3] + tall) * .82
                laid.append((nx, ny, q, tall, y))
                if (nx, ny) != (x, y): a_, b_ = math.radians(pose[3]), math.radians(pose[4]); rt = np.array([-math.cos(a_), 0, -math.sin(a_)]); up_ = np.cross(rt, np.array([-math.sin(a_) * math.cos(b_), -math.sin(b_), math.cos(a_) * math.cos(b_)])); p = p + rt * (nx - x) / k - up_ * (ny - y) / k; x, y, k = project(pose, fov, p)
            size = max(TINY, tall / k / .175 * on) if k > 0 else TINY
            t = self._new(name, "text_display", f"view_range:6f,brightness:{{sky:15,block:15}},billboard:\"center\",background:-1442840576,see_through:1b,shadow:1b,text:{{text:\"\"}},{self._hidden()}")
            self._send(t, f"data merge entity @e[tag={t},limit=1] {{{self._tr([0, 0, 0], [size] * 3, np.eye(3))},text:{{text:\"{words}\",color:\"{color}\",bold:true}}}}", f"tp @e[tag={t},limit=1] {p[0]:.3f} {p[1]:.3f} {p[2]:.3f}")
            if on > .3 and k > 0: q = tall * .42 * len(words); self.said.append((name, words, [round(max(0, min(100, v))) for v in ((x - q) / W * 100, (y - tall * 1.3) / H * 100, (x + q) / W * 100, (y + tall * .2) / H * 100)]))
            if on > .9:
                wide = tall * .39 * len(words)
                if not (wide * .8 < x < W - wide * .8 and 40 < y < H - 40): self.notes.append(f"the label \"{words}\" is cut by the edge of the picture or outside it")
                elif BAND[0] - tall * .3 < y < BAND[1] + tall: self.notes.append(f"the label \"{words}\" lies where the subtitles are")
        for t in list(self.made):
            if t in self.touched or not any(k[0] == t for k in self.sent): continue
            kind = self.made[t].split()[1]; self._send(t, f"data merge entity @e[tag={t},limit=1] {{{self._hidden()}}}" if kind.endswith("_display") and "shadow_radius" not in self.made[t] else f"tp @e[tag={t},limit=1] {self.o[0]:.1f} {G - 40} {self.o[2]:.1f}")
            for k in [k for k in self.sent if k[0] == t and k[1]]: del self.sent[k]
        for t, x in self.made.items():
            if SPOT in x: self.made[t] = x.replace(SPOT, self._at(), 1)
        c, self.cmds = self.cmds, []; return c
    # boxes and things
    def _box(self, name, block, mid, size, R, shape=None, props=None):
        b, st = plain_id(block); b = LIQUID.get(b, b); st = props if props is not None else st; key = shape or ("slab" if b.endswith("_slab") else b); a, e = (np.array(q) for q in SHAPE.get(key, ((0, 0, 0), (1, 1, 1)))); size = np.maximum(np.array(size, float), TINY)
        self._ext(mid, size, R); sc = size / (e - a); st = f",properties:{{{','.join(k + ':' + chr(34) + v + chr(34) for k, v in (x.split('=') for x in st.split(',') if '=' in x))}}}" if st else ""
        self._show(name, "block_display", f"block_state:{{id:\"minecraft:{b}\"{st}}}", mid - R @ (sc * (a + e) / 2), sc, R)
    @about_itself("thing")
    def block(self, name, block, at, size=1, turn=0, tip=0, roll=0):
        size = np.array([size] * 3 if isinstance(size, (int, float)) else three(size, "size"), float); self._box(name, block, self.w(at) + np.array([0, size[1] / 2, 0]), size, turned(turn, tip, roll))
    @about_itself("thing")
    def button(self, name, at, k=1, on="wall", turn=0, tip=0, roll=0):
        size = np.array([6, 2, 4]) * px * k; R = turned(turn, tip, roll) @ (rx(90) @ ry(180) if on == "wall" else np.eye(3)); self._box(name, "oak_button", self.w(at) + (R @ np.array([0, size[1] / 2, 0]) if on != "wall" else turned(turn, tip, roll) @ np.array([0, 0, -size[1] / 2])), size, R, props="face=floor,facing=north")
    @about_itself("thing")
    def cake(self, name, at, k=1, squash=1.0, turn=0, tip=0, roll=0):
        R = turned(turn, tip, roll); size = np.array([14, 8, 14]) * px * np.array([k / math.sqrt(squash), k * squash, k / math.sqrt(squash)]); self._box(name, "cake", self.w(at) + R @ np.array([0, size[1] / 2, 0]), size, R)
    @about_itself("thing")
    def item(self, name, item, mid, size=1, turn=0, tip=0, roll=0): self._item(name, item, self.w(mid), size, turned(turn, tip, roll))
    def _model(self, name, model, mid, k, R, part=""): self._ext(mid, [k * (.8 if "head" in model else .25 if "arm" in model or "leg" in model else .5), k * (.32 if "head" in model else .75), k * (.6 if "head" in model else .25)], R, part); self._show(name, "item_display", f"item:{{id:\"minecraft:stick\",count:1,components:{{\"minecraft:item_model\":\"film:{model}\"}}}},item_display:\"none\"", mid, [max(k, TINY)] * 3, R)
    def _item(self, name, item, mid, k, R):
        self._ext(mid, [k * .9, k * .9, k * .1], R)
        i, _ = plain_id(item); self._show(name, "item_display", f"item:{{id:\"minecraft:{i}\",count:1}},item_display:\"none\"", mid, [max(k, TINY)] * 3, R)
    @about_itself("thing")
    def shield(self, name, mid, k=1, turn=0, tip=0, roll=0): self._shield(name, self.w(mid), k, turned(turn, tip, roll))
    def _shield(self, name, mid, k, R): self._item(name, "shield", mid - R @ (np.array([.5, -.5, .406]) * k), k, R)
    @about_itself("thing")
    def tool(self, name, item, grip, k=1, turn=0, tip=0, roll=0): self._tool(name, item, self.w(grip), k, turned(turn, tip, roll))
    def _tool(self, name, item, grip, k, R):
        a, e = (-34, (5.3 * px, -6.3 * px, 0)) if re.search(r"(?<!pick)axe$", item) else (-45, (6 * px, -6 * px, 0)); T = R @ rz(a); self._item(name, item, grip - T @ (np.array(e) * k), k, T)      # an item's picture has its handle aslant: stood up here
    @about_itself("thing")
    def boat(self, name, at, k=1, turn=0, tip=0, roll=0, row=0, oars=True, wood="oak"):
        W_ = turned(turn, tip, roll); u = px * k; o = self.w(at)
        def b(n, block, mid, size, R=np.eye(3)): self._box(f"{name}_{n}", block, o + W_ @ (np.array(mid) * u), np.array(size) * u, W_ @ R)
        for i, z in ((0, -7), (1, 7)): b(f"b{i}", f"{wood}_planks", (0, 1.5, z), (16, 3, 14))
        for q in (-1, 1):
            for i, z in ((0, -7), (1, 7)): b(f"s{'l' if q > 0 else 'r'}{i}", f"{wood}_slab", (q * 9, 5, z), (2, 6, 14))
        b("e0", "spruce_slab", (0, 5, -15), (18, 6, 2)); b("e1", "spruce_slab", (0, 5, 15), (18, 6, 2)); b("t0", f"stripped_{wood}_log", (0, 5.6, -6), (16, .9, 3.4))
        for q in (-1, 1) if oars else ():
            R = ry(q * (90 + 22 * math.sin(row))) @ rx(24 + 9 * math.cos(row)); c = np.array([q * 9.5, 8.6, 2.5]); n = "l" if q > 0 else "r"
            b(f"o{n}", "stripped_spruce_log", c + R @ np.array([0, 0, 3.5]), (1.3, 1.3, 17), R); b(f"p{n}", "spruce_planks", c + R @ np.array([0, 0, 14]), (1, 4.4, 6), R)
    def label(self, name, words, at, px=64, on=1.0, color="white"):
        words = re.sub(r'["\\]', "", str(words)); three(at, "at")
        if on > .02 and words: self.labels.append((name, words, tuple(at), px, clamp(on, 0, 1.4), re.sub(r"[^a-z_#0-9]", "", str(color)) or "white"))
    @about_itself("line")
    def measure(self, name, a, b, words, on=1.0, px=64, thick=.05, words_at=None, block="white_concrete"):
        if on <= .02: return
        A, B = self.w(a), self.w(b); v = B - A; L = float(np.linalg.norm(v)); n = int(np.argmax(np.abs(v))); m = (A + B) / 2; size = np.full(3, float(thick)); size[n] = max(L * min(1, on), thick); self._box(name + "_line", block, m, size, np.eye(3), "whole")
        t = np.full(3, float(thick)); t[0 if n == 1 else 1] = thick * 6; d = np.zeros(3); d[n] = L * min(1, on) / 2
        self._box(name + "_a", block, m - d, t, np.eye(3), "whole"); self._box(name + "_b", block, m + d, t, np.eye(3), "whole"); self.label(name + "_t", words, words_at or tuple((np.array(a, float) + np.array(b, float)) / 2 + np.array([0, .12, -.15])), px, on)
    @about_itself("animal")
    def mob(self, name, kind, at, face=0, baby=False, k=1):
        i, _ = plain_id(kind); t = self._new(name, i, "NoAI:1b,Silent:1b,NoGravity:1b,Invulnerable:1b,PersistenceRequired:1b,DeathLootTable:\"minecraft:empty\"" + (",Age:-99999" if baby else "")); p = self.w(at); s_ = np.array(MOBS.get(i, (.9, 1.4, .9))) * (.5 if baby else 1) * k; self._ext(p + np.array([0, s_[1] / 2, 0]), s_, ry(face - 180)); self._send(t, f"tp @e[tag={t},limit=1] {p[0]:.3f} {p[1]:.3f} {p[2]:.3f} {180 - face:.1f} 0", *([f"attribute @e[tag={t},limit=1] minecraft:scale base set {max(.0625, min(16, k)):.3f}"] if k != 1 or (t, 1) in self.sent else []))
    @about_itself("dust")
    def burst(self, name, f, at, pos, blocks, n=18, speed=.16, size=.13, life=22, up=1.0, seed=1):
        r = random.Random(seed); t = f - at; blocks = [blocks] if isinstance(blocks, str) else list(blocks); p0 = self.w(pos)
        for i in range(min(int(n), 40)):
            a, v, u, z, sp = r.uniform(0, 6.283), r.uniform(.35, 1) * speed, r.uniform(.4, 1.2) * speed * up, r.uniform(.5, 1.2) * size, r.uniform(-25, 25)
            if not 0 <= t <= life: continue
            k = z * (1 - (t / life) ** 3); q = p0 + np.array([math.cos(a) * v * t, u * t - .011 * t * t, math.sin(a) * v * t]); q[1] = max(q[1], G + k / 2); self._box(f"{name}{i}", blocks[i % len(blocks)], q, (k, k, k), ry(sp * t) @ rx(sp * t * .7))
    @about_itself("dust")
    def ring(self, name, f, at, pos, block="coarse_dirt", n=16, wide=2.2, size=.18, life=16):
        t = (f - at) / life; p0 = self.w(pos)
        for i in range(min(int(n), 40)) if 0 <= t <= 1 else ():
            a = i * 6.283 / n + .3 * (i % 3); d = wide * (1 - (1 - t) ** 2) * (.8 + .25 * (i % 2)); k = size * (1 - t ** 2) * (.7 + .25 * (i % 3)); self._box(f"{name}{i}", block, p0 + np.array([math.cos(a) * d, k / 2 + .25 * t, math.sin(a) * d]), (k, k, k), ry(40 * i))
    # the figure: a player's body with half a slab for a head, 1.8 blocks tall, and a face
    @about_itself("figure")
    def man(self, name, at, face=0, arm_l=0, arm_r=0, out_l=6, out_r=6, leg_l=0, leg_r=0, lean=0, nod=0, look=0, fall=0, side=0, sit=False, k=1.0, mood="plain", holds_r=None, holds_l=None, red=0, body="white_concrete", legs="clay", head="smooth_stone_slab"):
        P = 1.8 / 29 * k; W_ = ry(face - 180) @ rx(fall) @ rz(side); root = self.w(at)
        if sit: leg_l, leg_r = leg_l or 84, leg_r or 80; root = root - np.array([0, 10 * P, 0])
        own = SKIN and body == "white_concrete" and head == "smooth_stone_slab"; rd = "_red" if red else ""
        if red: body, legs, head = "red_concrete", "red_concrete", "red_nether_brick_slab"
        PART = {"ll": "part_left_leg", "rl": "part_right_leg", "la": "part_left_arm", "ra": "part_right_arm", "body": "part_body"}
        put = lambda part, block, mid, size, R: self._model(f"{name}_{part}", PART[part] + rd, root + W_ @ np.array(mid), 16 * P, W_ @ R) if own else self._box(f"{name}_{part}", block, root + W_ @ np.array(mid), np.array(size) * P, W_ @ R)
        for q, a, part in ((1, leg_l, "ll"), (-1, leg_r, "rl")): R = rx(-a); put(part, legs, np.array([q * 2.02 * P, 12 * P, 0]) + R @ np.array([0, -6 * P, 0]), (3.95, 12, 4), R)
        B = rx(lean); up = lambda v: np.array([0, 12 * P, 0]) + B @ (np.array(v) * P); put("body", body, up([0, 6, 0]), (8, 12, 4), B)
        for q, a, o, part, h in ((1, arm_l, out_l, "la", holds_l), (-1, arm_r, out_r, "ra", holds_r)):
            R = B @ rx(-a) @ rz(q * o); sh = up([q * 6.02, 11, 0]); put(part, body, sh + R @ np.array([0, -5 * P, 0]), (4, 12, 4), R)
            hand, HR = root + W_ @ (sh + R @ np.array([0, -10.5 * P, 0])), W_ @ R; self.hands[(name, "left" if q > 0 else "right")] = tuple(float(x) for x in (self.X + .5 - hand[0], hand[1] - G, hand[2] - self.Z - .5))
            if h: self._held(f"{name}_{part}_h", h, hand, HR, W_ @ B, k)
        Hd = B @ ry(-look) @ rx(nod); neck = up([0, 12, 0])
        if own:
            f_ = "hurt" if red else {"happy": "happy", "shock": "wide", "sad": "sad", "angry": "angry"}.get(mood, "normal")
            if f_ == "normal" and (self.k + sum(map(ord, name)) * 7) % 97 < 4: f_ = "blink"
            self._face(name, f_, root + W_ @ (neck + Hd @ np.array([0, 4 * P, 0])), 10 * P, W_ @ Hd)
        else: self._boxhead(name, put, neck, Hd, P, mood, head)
        t = self._new(f"{name}_sh", "item_display", "view_range:6f,shadow_radius:0.45f,shadow_strength:0.55f"); p = self.w((at[0], max(0.02, at[1] + .02), at[2])); self._send(t, f"tp @e[tag={t},limit=1] {p[0]:.3f} {p[1]:.3f} {p[2]:.3f}", f"data merge entity @e[tag={t},limit=1] {{shadow_radius:{.45 * k:.2f}f}}")
    def _face(self, name, f_, mid, size, R):
        self._model(f"{name}_head", "slab_head_normal", mid, size, R, "'s face"); t = self._tag(f"{name}_head"); c = f"item replace entity @e[tag={t},limit=1] contents with minecraft:stick[minecraft:item_model=\"film:slab_head_{f_}\"]"
        if self.sent.get((t, 1)) != c: self.sent[(t, 1)] = c; self.cmds.append(c)
    def _boxhead(self, name, put, neck, Hd, P, mood, head):
        put("head", head, neck + Hd @ np.array([0, 2.5 * P, 0]), (10, 5, 10), Hd)
        ew, eh, ey, mw, mh = {"happy": (1.7, 1.5, 3.3, 3.4, .6), "shock": (2.3, 2.3, 3.1, 1.6, 1.4), "sad": (1.7, .8, 2.9, 2.2, .5), "angry": (2.1, .9, 3.0, 3.0, .5)}.get(mood, (1.7, 1.7, 3.0, 0, 0))
        for q, n in ((1, "el"), (-1, "er")): put(n, "black_concrete", neck + Hd @ (np.array([q * 2.4, ey, 5.02]) * P), (ew, eh, .25), Hd @ (rz(q * (18 if mood == "angry" else -14 if mood == "sad" else 0))))
        if mw: put("mo", "black_concrete", neck + Hd @ (np.array([0, .95, 5.02]) * P), (mw, mh, .25), Hd)
    def _held(self, name, h, hand, R, B, k):
        what, size = (h, 1) if isinstance(h, str) else (h[0], h[1] if len(h) > 1 else 1); size *= k; base = re.sub(r"^(block|item):", "", what)
        if base == "shield": S = B @ ry(194); self._shield(name, hand + S @ (np.array([.02, .04, -.2]) * k), size, S)
        elif re.search(r"_(axe|pickaxe|sword|shovel|hoe)$", base): self._tool(name, base, hand - R @ rx(90) @ np.array([0, .16 * k, 0]), size, R @ rx(90) @ ry(-90))
        elif what.startswith("item:"): self._item(name, base, hand + B @ np.array([0, .12, .2 * k]), size, B @ ry(180))
        elif base in ("oak_button", "button"): self._box(name, "oak_button", hand + B @ np.array([0, .1, .1 * k]), np.array([6, 2, 4]) * px * size, B @ rx(55), props="face=floor,facing=north")
        else: self._box(name, base, hand + B @ np.array([0, size / 2 + .05, size * .35]), (size,) * 3, B)
    def hand(self, name, which="right"):
        if (name, which) not in self.hands: raise ValueError(f"s.hand('{name}'): draw s.man('{name}', ...) before it")
        return self.hands[(name, which)]
    # the camera
    def cam(self, eye, look, fov=45, shake=(0, 0)):
        e, a = self.w(eye), self.w(look); d = a - e; self.aim = a; self._pose(e, math.degrees(math.atan2(-d[0], d[2])), -math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))), fov, shake)
    def _pose(self, e, yaw, pitch, fov, shake):
        self.aim = self.aim if self.aim is not None else np.array(e) + 5 * np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))])
        if self.view is not None: raise ValueError("two cameras in one picture: call s.shoot or s.cam once")
        fov = int(round(clamp(fov, 30, 100))); y = math.radians(yaw); e = np.array(e) + np.array([-math.cos(y), 0, -math.sin(y)]) * shake[0] + np.array([0, shake[1], 0]); e = e + (self.aim - e) * getattr(self, "creep", 0); self.view = ([round(float(e[0]), 4), round(float(e[1]) - 1.62, 4), round(float(e[2]), 4), round(yaw, 3), round(pitch, 3)], fov)
        if e[1] < G + .1: self.notes.append("the camera stands under the ground")
    def shoot(self, fit, side=0, up=8, fov=45, zoom=1.0, top=110, bottom=1215, shake=(0, 0)):
        """the camera that shows all points of fit as large as the picture allows, between the lines top and bottom (pixels of 1280)"""
        if ROW[0]: bottom = min(bottom, round((ROW[0] - 5) / 100 * H)); top = min(top, bottom - 300)      # the owner, 25 December: the subtitles changed their row and crossed the figure's body
        P = [self.w(p) for p in fit]; self.aim = sum(P) / max(1, len(P))
        if len(P) < 2: raise ValueError("fit needs at least two points: the corners of what has to be in the picture")
        fov = int(round(clamp(fov, 30, 100))); K = H / 2 / math.tan(math.radians(fov * 1.1 / 2)); z = clamp(zoom, .2, 6); cy = (top + bottom) / 2; x0, x1 = -310 * z / K, 310 * z / K; y1, y0 = (H / 2 - cy + (bottom - top) / 2 * z) / K, (H / 2 - cy - (bottom - top) / 2 * z) / K
        def at(up):
            yaw, pitch = math.degrees(math.atan2(math.sin(math.radians(side)), math.cos(math.radians(side)))), up; y, q = math.radians(yaw), math.radians(pitch)
            fw = np.array([-math.sin(-y) * math.cos(q), -math.sin(q), math.cos(y) * math.cos(q)]); rt = np.array([-math.cos(y), 0, -math.sin(-y)]); u = np.cross(rt, fw); R, U, F = (np.array([p @ v for p in P]) for v in (rt, u, fw))
            ok = lambda e: (F.min() - e > .3 and (R - x1 * (F - e)).max() <= (R - x0 * (F - e)).min() and (U - y1 * (F - e)).max() <= (U - y0 * (F - e)).min()); lo, hi = F.min() - 400, F.min() - .3
            for _ in range(50):
                m = (lo + hi) / 2
                if ok(m): lo = m
                else: hi = m
            e = lo; r = ((R - x1 * (F - e)).max() + (R - x0 * (F - e)).min()) / 2; v = ((U - y1 * (F - e)).max() + (U - y0 * (F - e)).min()) / 2; return rt * r + u * v + fw * e, -yaw, pitch
        e, yaw, pitch = at(up)
        if e[1] < G + .35:
            lo, hi = up, 60.0
            for _ in range(30):
                m = (lo + hi) / 2
                if at(m)[0][1] < G + .35: lo = m
                else: hi = m
            e, yaw, pitch = at(hi)
        self._pose(e, yaw, pitch, fov, shake)
def project(c, fov, p):
    """where a point of the world stands in the picture, and how many pixels a block has there"""
    v = np.array(p, float) - np.array([c[0], c[1] + 1.62, c[2]]); y, q = math.radians(c[3]), math.radians(c[4]); f = np.array([-math.sin(y) * math.cos(q), -math.sin(q), math.cos(y) * math.cos(q)]); r = np.array([-math.cos(y), 0, -math.sin(y)]); u = np.cross(r, f); d = v @ f
    if d < .05: return 0, 0, 0
    k = H / 2 / math.tan(math.radians(fov * 1.1 / 2)) / d; return W / 2 + (v @ r) * k, H / 2 - (v @ u) * k, k

def in_view(c, fov, p, edge=0.0):
    """does this point of the world lie in the picture? edge: so much of the picture (0 to 1) it has to be away from its edge"""
    x, y, k = project(c, fov, p); return k > 0 and edge * W <= x <= (1 - edge) * W and edge * H <= y <= (1 - edge) * H
SUMMON, MOVED, DRAWN = re.compile(r"summon (\w+_display) (\S+) (\S+) (\S+) \{Tags:\[\"[^\"]*\",\"(\w+)\"\]"), re.compile(r"tp @e\[tag=(\w+),limit=1\] (\S+) (\S+) (\S+)"), re.compile(r"data merge entity @e\[tag=(\w+),limit=1\] \{transformation:\{translation:\[(\S+?)f,(\S+?)f,(\S+?)f\],scale:\[(\S+?)f,(\S+?)f,(\S+?)f\]")
def unseen(made, frames):
    """the job as the game gets it, gone through picture by picture -> [(picture, thing)]: things that belong in the picture and would not be drawn, because their own spot lies outside it"""
    at = {m[5]: tuple(float(v) for v in m.group(2, 3, 4)) for x in made if (m := SUMMON.match(x))}; on, out, told = {}, [], set()
    for x in frames:
        for c in x["cmds"]:
            if (m := MOVED.match(c)) and m[1] in at: at[m[1]] = tuple(float(v) for v in m.group(2, 3, 4))
            elif m := DRAWN.match(c): v = [float(q) for q in m.groups()[1:]]; on[m[1]] = (v[:3], max(v[3:]))
        seen = {}
        for t, (v, k) in on.items():
            p = at.get(t)
            if p is None or k <= 2 * TINY or t in told: continue
            if p not in seen: seen[p] = in_view(x["cam"], x["fov"], p)
            if not seen[p] and in_view(x["cam"], x["fov"], [a + b for a, b in zip(p, v)]): told.add(t); out.append((x["f"], t[len(TAG) + 1:]))
    return out

# ---------- the kit of a place ----------
class Place:
    """p: a place of blocks. A block at x, y, z has its middle there and stands on y (y = 0 stands on the ground, y = -1 is the ground itself)"""
    def __init__(self, i): import stage; self.S = stage; self.X, self.Z = middle(i); self.c = []
    def _n(self, *v): return [int(round(float(x))) for x in v]
    def _in(self, *v):
        if any(abs(x) > 58 for x in v): raise ValueError(f"{max(v, key=abs)} is outside the place: x and z go from -58 to 58")
    def ground(self, block="grass_block", hills=12, trees=("oak", "birch"), flat=24, biome="plains"):
        S, X, Z = self.S, self.X, self.Z; h = S.hill_ring(X, Z, inner=max(14, min(40, flat)), high=max(0, min(24, hills))); trees = [trees] if isinstance(trees, str) else list(trees or [])
        if block != "grass_block": self.c += S.box(X - 58, G - 1, Z - 58, X + 58, G - 1, Z + 58, self._b(block))
        if biome != "plains": self.c += S.biome(X, Z, 58, re.sub(r"[^a-z_]", "", biome))
        if hills: self.c += S.terrain(X - 58, Z - 58, X + 58, Z + 58, h, top=self._b(block))
        if trees: self.c += S.woods(X, Z, h, [plain_id(t)[0] for t in trees], near=max(26, flat + 3))
    def _b(self, b): i, st = plain_id(b); return i + (f"[{st}]" if st else "")
    def fill(self, x1, y1, z1, x2, y2, z2, block, hollow=False):
        x1, y1, z1, x2, y2, z2 = self._n(x1, y1, z1, x2, y2, z2); self._in(x1, x2, z1, z2)
        if min(y1, y2) < -4: raise ValueError("deeper than y = -4 there is nothing")
        self.c += self.S.box(self.X - x1, G + y1, self.Z + z1, self.X - x2, G + y2, self.Z + z2, self._b(block), "hollow" if hollow else "")
    def block(self, x, y, z, block): x, y, z = self._n(x, y, z); self._in(x, z); self.c.append(f"setblock {self.X - x} {G + y} {self.Z + z} {self._b(block)}")
    def tree(self, kind, x, z): x, z = self._n(x, z); self._in(x, z); self.c += self.S.tree(plain_id(kind)[0], self.X - x, self.Z + z)
    def lamp(self, x, z): x, z = self._n(x, z); self.c += self.S.lamp(self.X - x, self.Z + z)
    def path(self, points, width=3, block="dirt_path"): self.c += self.S.path([(self.X - round(x), self.Z + round(z)) for x, z in points], width, self._b(block))
    def house(self, x, z, width=9, deep=6): x, z = self._n(x, z); self._in(x, z); self.c += self.S.house(self.X - x, self.Z + z, int(width), int(deep))
    def ready_house(self, name, x, z, face="north"):
        from houses import HOUSES
        if name not in HOUSES: raise ValueError(f"there is no house '{name}'; there are: {', '.join(HOUSES)}")
        x, z = self._n(x, z); self._in(x, z); self.c += self.S.ready_house(name, self.X - x, self.Z + z, face)
    def room(self, z=-1, width=11, deep=8, high=5): self.c += self.S.room(self.X, self.Z + int(z), int(width) | 1, int(deep), int(high))
    def water(self, x, z, rx, rz, deep=2):
        self._in(x - rx - 1, x + rx + 1, z - rz - 1, z + rz + 1); x, z = self._n(x, z)
        for d in range(-int(rz) - 1, int(rz) + 2):
            for r1, r2, block, y in ((rx + 1.3, rz + 1.3, "sand", (-1, -1)), (rx, rz, "water", (-int(deep), -1))):
                q = 1 - (d / r2) ** 2
                if q > 0: w = int(r1 * math.sqrt(q)); self.c.append(f"fill {self.X - x - w} {G + y[0]} {self.Z + z + d} {self.X - x + w} {G + y[1]} {self.Z + z + d} {block}"); block == "sand" and self.c.append(f"fill {self.X - x - w} {G} {self.Z + z + d} {self.X - x + w} {G + 4} {self.Z + z + d} air")
    def nether(self): self.c += self.S.nether(self.X, self.Z)
    def village(self): self.c += self.S.village(self.X, self.Z)
    def free(self, x1, z1, x2, z2): self.fill(x1, 0, z1, x2, 12, z2, "air")

# ---------- the agents' code, run where it can do nothing else ----------
NAMES = {n: globals()[n] for n in ("clamp", "lin", "ss", "ease_out", "pop", "keys", "mix", "fall", "shake", "walk", "math")}
NAMES["__builtins__"] = {n: __builtins__[n] if isinstance(__builtins__, dict) else getattr(__builtins__, n) for n in ("abs", "bool", "dict", "enumerate", "float", "int", "len", "list", "max", "min", "range", "reversed", "round", "set", "sorted", "str", "sum", "tuple", "zip", "any", "all", "True", "False", "None") if n not in ("True", "False", "None")}
class Bad(Exception): pass
def guard(code):
    """only plain sums and calls of the kit: no import, no files, no names that begin with _"""
    try: t = ast.parse(code)
    except SyntaxError as e: raise Bad(f"line {e.lineno}: {e.msg}: {(e.text or '').strip()[:120]}")
    for n in ast.walk(t):
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.ClassDef, ast.With, ast.AsyncFunctionDef, ast.Global, ast.Nonlocal, ast.Try, ast.Delete)): raise Bad(f"line {n.lineno}: {type(n).__name__} is not allowed: only functions, sums and calls of the kit (math is there without an import)")
        if isinstance(n, ast.Attribute) and (n.attr.startswith("_") or n.attr in ("format", "format_map")) or isinstance(n, ast.Name) and n.id.startswith("__"): raise Bad(f"line {n.lineno}: names that begin with _ and .format are not allowed")
    return compile(t, "code", "exec")
def why(e):
    import traceback
    L = [x.lineno for x in traceback.extract_tb(e.__traceback__) if x.filename == "code"]; return (f"line {L[-1]}: " if L else "") + (str(e) if isinstance(e, (Bad, ValueError)) else f"{type(e).__name__}: {e}")
def run_place(code, name, i):
    g = dict(NAMES); exec(guard(code), g); f = g.get(f"place_{name}")
    if not callable(f): raise Bad(f"there is no function place_{name}(p)")
    p = Place(i); f(p)
    if not p.c: raise Bad(f"place_{name} builds nothing")
    if len(p.c) > 9000: raise Bad(f"place_{name} is too much: {len(p.c)} commands")
    return {"cmds": p.c}
ROW = [None]                                                                  # the row (in % from the top) that belongs to the subtitles, when the kind has a fixed one: what a camera shows as a whole ends above it
def run_shot(code, n, i, first, last, nums, row=None, creep=0, shelf="", begins=None):
    global BAND
    ROW[0] = row
    if row: BAND = (round((row - 4) / 100 * H), round((row + 4) / 100 * H))
    g = dict(NAMES)
    if shelf: exec(guard(shelf), g)
    exec(guard(code), g); f = next((g[k] for k in (f"shot_{n:02d}", f"shot_{n}") if callable(g.get(k))), None)
    if not f: raise Bad(f"there is no function shot_{n:02d}(f, s)")
    s = Shot(i); out = []; poses = []; seen = {}; pace = []; was = None
    for k in nums or range(first, last + 1):
        s.begin(k); s.creep = creep * (k - first) / max(1, last - first); s.force = begins if not out else None
        try: f(k, s); c = s.end()
        except Exception as e: raise Bad(f"picture {k}, {why(e)}")
        if any(not math.isfinite(x) for x in s.view[0]): raise Bad(f"picture {k}: the camera's numbers are not finite")
        if len(s.made) > 420: raise Bad(f"picture {k}: more than 420 things in one shot; use fewer pieces")
        out.append({"f": k, "cmds": c, "cam": s.view[0], "fov": s.view[1]}); poses.append(s.view)
        if k % 5 == 0 or k in (first, last): seen[k] = s.seen()
        if was and k == was[0] + 1:                                            # how fast the picture moves: where the point looked at goes, and how much nearer it comes, in pictures a second
            a, b = project(*was[1], was[2]), project(*s.view, was[2]); pace.append(30 * (math.hypot((a[0] - b[0]) / W, (a[1] - b[1]) / H) + abs(b[2] / a[2] - 1)) if a[2] and b[2] else 0)
        was = (k, s.view, s.aim)
        if len(out) == 2: second = (s.view, s.aim)
    if not begins and len(pace) > 5 and out[0]["f"] + 1 == out[1]["f"] and pace[0] > 3 and pace[0] > 5 * float(np.median(pace[1:6])): return run_shot(code, n, i, first, last, nums, row, creep, shelf, second)      # a first picture with a view of its own is a flash (film 4, second 22.9): it takes the view of the second
    if not creep and row and pace and float(np.median(pace)) < .03 and not nums: return {**run_shot(code, n, i, first, last, nums, row, .07, shelf), "creep": .07}      # a camera that stands still goes slowly nearer by itself: 13 of 66 faults of three videos were this, each asked and paid
    if lost := unseen(list(s.made.values()), out): raise Bad(f"picture {lost[0][0]}: " + ", ".join(repr(t) for _, t in lost[:4]) + " would not be drawn by the game: the spot it is put on lies outside what the camera sees. Aim the camera at what has to be seen")
    if len(poses) > 4 and all(p == poses[0] for p in poses): s.notes.append("the camera stands quite still through the whole shot")
    return {"made": list(s.made.values()), "frames": out, "tod": s.tod, "notes": list(dict.fromkeys(s.notes))[:6], "seen": seen, "pace": pace}
def size_of(code, i):
    """how large a thing of the shelf is, and of what blocks: it is drawn once with plain values (engine/shot_shelf.py)"""
    g = dict(NAMES); exec(guard(code), g); s = Shot(i); s.begin(9000); g["shot_01"](9000, s); P = np.concatenate([p for (n, k, part), L in s.ext.items() if k != "dust" for p in L]) if s.ext else None
    if P is None: return {"error": "it draws nothing"}
    d = P.max(0) - P.min(0); n = count(re.findall(r'block_state:\{id:"minecraft:([a-z_0-9]+)"', " ".join(s.made.values()))); return {"size": [round(float(d[0]), 1), round(float(d[1]), 1), round(float(d[2]), 1)], "blocks": sorted(n, key=n.get, reverse=True)}
THIN = re.compile(r"^(air|cave_air|void_air|water|light|.*(grass|fern|flower|dandelion|poppy|tulip|orchid|daisy|allium|bluet|cornflower|torch|rail|carpet|vine|web|lantern|sapling|bush|button|sign|chain|snow|crop|wheat|carrots|potatoes|sugar_cane|lily|kelp|lever))$")
def inside(code, name, i, P):
    """at which of these places of the camera does it stand in a block of the place (or under the ground)? -> [number]. The place's commands are gone through in their order, as the game does"""
    X = np.floor(np.array(P, float)).astype(int); solid = X[:, 1] < G; n3 = lambda v: [int(q) for q in v]
    for c in run_place(code, name, i)["cmds"]:
        m = re.match(r"fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (?:minecraft:)?([a-z0-9_]+)\S*(?: (\w+))?", c); s = None if m else re.match(r"setblock (-?\d+) (-?\d+) (-?\d+) (?:minecraft:)?([a-z0-9_]+)", c)
        if m: a, b = n3(m.group(1, 2, 3)), n3(m.group(4, 5, 6)); block, how = m[7], m[8]
        elif s: a = b = n3(s.group(1, 2, 3)); block, how = s[4], None
        else: continue
        lo, hi = np.minimum(a, b), np.maximum(a, b); hit = ((X >= lo) & (X <= hi)).all(1)
        if not hit.any(): continue
        if how in ("hollow", "outline"):
            edge = ((X == lo) | (X == hi)).any(1); solid[hit & edge] = not THIN.match(block)
            if how == "hollow": solid[hit & ~edge] = False
        elif how == "keep": solid[hit & ~solid] = not THIN.match(block)
        else: solid[hit] = not THIN.match(block)
    return {"in": [int(k) for k in np.flatnonzero(solid)]}
def child():
    q = json.load(open(sys.argv[2], encoding="utf-8")); out = []
    for j in q:
        try: out.append(inside(j["code"], j["name"], j["i"], j["points"]) if j["do"] == "inside" else size_of(j["code"], j["i"]) if j["do"] == "size" else run_place(j["code"], j["name"], j["i"]) if j["do"] == "place" else run_shot(j["code"], j["n"], j["i"], j["first"], j["last"], j.get("nums"), j.get("row"), j.get("creep") or 0, j.get("shelf") or ""))
        except RecursionError: out.append({"error": "it calls itself without end"})
        except Exception as e: out.append({"error": why(e)[:600]})
    json.dump(out, open(sys.argv[3], "w", encoding="utf-8"))
def count(L): out = {}; [out.__setitem__(x, out.get(x, 0) + 1) for x in L]; return out
if __name__ == "__main__": child(); sys.exit()

# ======================================== from here on: the tools of the engine ========================================
import threading, safe, programs
from concurrent.futures import ThreadPoolExecutor
from flow import Broke, content
from flow_tools import tool, made, CHECKS
FILMING = threading.RLock()                                                   # one job at a time in our game; not the PC's one lock for heavy work: a game films beside other work
def compiled(jobs, seconds=240):
    """the agents' code in a process of its own -> one answer for each job"""
    d = safe.tmpdir("mc_"); a, b = os.path.join(d, "in.json"), os.path.join(d, "out.json"); json.dump(jobs, open(a, "w", encoding="utf-8"))
    try:
        r = programs.run([programs.PY, os.path.abspath(__file__), "run", a, b], seconds, "the code of the shots", cwd=d)
        if r.returncode: raise Broke("the code of the shots could not be run: " + (r.stderr or "")[-300:])
        return json.load(open(b, encoding="utf-8"))
    except programs.TooLong:
        if len(jobs) == 1: return [{"error": "it did not come to an end (a loop without an end?)"}]
        return [compiled([j], 40)[0] for j in jobs]
    finally: shutil.rmtree(d, ignore_errors=True)
def hashed(*x): return hashlib.sha1("\n".join(map(str, x)).encode("utf-8")).hexdigest()[:8]
def fenced(t):
    """the code between the fences. The engine may have taken the first fence away already: then the first piece is code too"""
    P = re.split(r"^[ \t]*```.*$", t, flags=re.M)
    if len(P) == 1: return t
    return "\n\n".join(p for k, p in enumerate(P) if k % 2 == (0 if len(P) % 2 == 0 else 1))

# ---------- the plan and the seconds ----------
SHOT = re.compile(r"^## Shot (\d+) *\| *(?:pictures? *)?f?(\d+) *(?:-|–|to) *f?(\d+) *\| *(?:place: *)?([a-z][a-z0-9_]*)[^\n]*$", re.M | re.I)
def shots_of(plan):
    """the plan's rows -> [{n, first, last, place, text}]"""
    M = list(SHOT.finditer(plan)); ends = [m.start() for m in re.finditer(r"^## ", plan, re.M)] + [len(plan)]
    return [{"n": int(m[1]), "first": int(m[2]), "last": int(m[3]), "place": m[4].lower(), "text": plan[m.start():next(e for e in ends if e > m.start())].strip()} for m in M]
def places_of(plan):
    m = re.search(r"^## Places[^\n]*\n(.*?)(?=^## |\Z)", plan, re.M | re.S | re.I); return [x.lower() for x in re.findall(r"^[ \t]*[-*] *\**([a-z][a-z0-9_]*)\**[ \t]*:", m[1], re.M | re.I)] if m else []
def read_of(job, mark):
    """the newest text among what this step reads that carries the mark"""
    for x in job.used:
        t = job.read(x)["text"]
        if re.search(mark, t, re.M): return t
    return ""
WORD = re.compile(r"(\S+)@(\d+)")
def words_of(job): t = read_of(job, r"\S+@\d+"); m = re.search(r"(\d+) pictures", t); return [(w, int(n)) for w, n in WORD.findall(t)], int(m[1]) if m else 0
def mc_plan(job, out):
    """the shot plan against the seconds: no hole, cuts on words, places that exist"""
    t = next((x for x in out.values() if "## Shot" in x), None)
    if t is None: return ["no line of the form \"## Shot 1 | 1-34 | place: yard\" was found"] if out and not job.mode else []
    S, P, bad = shots_of(t), places_of(t), []; Wd, whole = words_of(job); starts = [n for _, n in Wd]; heads = len(re.findall(r"^## Shot", t, re.M))
    if len(S) != heads: bad.append(f"{heads - len(S)} shot headings cannot be read; the form is exactly: ## Shot 7 | 213-245 | place: yard")
    if not P: bad.append("the part \"## Places\" with one line \"- name: ...\" for each place is missing")
    if len(P) > 5: bad.append(f"{len(P)} places are too many: at most 5")
    at = 1
    for k, s in enumerate(S, 1):
        if s["n"] != k: bad.append(f"Shot {s['n']} stands where Shot {k} should be: number them without a hole")
        if s["first"] != at: bad.append(f"Shot {s['n']} begins at {s['first']}, but the one before ends at {at - 1}: it has to begin at {at}")
        if s["last"] - s["first"] + 1 < 15 or s["last"] - s["first"] + 1 > 80: bad.append(f"Shot {s['n']} has {s['last'] - s['first'] + 1} pictures; between 15 and 80 is right")
        if s["place"] not in P: bad.append(f"Shot {s['n']}: the place '{s['place']}' is not in the list of places")
        if starts and k > 1 and (d := min(starts, key=lambda x: abs(x - s["first"]))) and abs(d - s["first"]) > 2: bad.append(f"Shot {s['n']} begins at {s['first']}, in the middle of a word; the nearest word begins at {d}")
        at = s["last"] + 1
    if whole and at - 1 != whole: bad.append(f"the shots end at picture {at - 1}; the video has {whole}")
    lo, hi = (round(whole / 30 / 1.9), round(whole / 30 / 1.25)) if whole else (24, 36)
    if len(S) < lo or len(S) > hi: bad.append(f"{len(S)} shots; between {lo} and {hi} is right")
    if S and not re.search(r"through (his|the figure's|its) eyes", t, re.I): bad.append("no shot is seen \"through his eyes\"")
    if len(S) > 9 and (a := sum(s["last"] - s["first"] + 1 for s in S[:len(S) // 3]) / (len(S) // 3)) <= (b := sum(s["last"] - s["first"] + 1 for s in S[-(len(S) // 3):]) / (len(S) // 3)): bad.append(f"the last third of the shots is not shorter than the first ({b:.0f} pictures a shot against {a:.0f}); the video speeds up")
    return bad
CHECKS["mc_plan"] = mc_plan
def mc_sets(job, out):
    t = next(iter(out.values()), ""); P = places_of(read_of(job, r"^## Shot")); code = fenced(t); R = compiled([{"do": "place", "code": code, "name": n, "i": i} for i, n in enumerate(P)]) if P else []
    return [f"place {n}: {r['error']}" for n, r in zip(P, R) if "error" in r]
CHECKS["mc_sets"] = mc_sets

# ---------- the game ----------
def awake():
    import mc_film
    f = os.path.join(HOME, GAME, "run", "film", "status.txt"); s = open(f, encoding="utf-8").read().strip() if os.path.isfile(f) else ""
    if not s: raise Broke(f"the game '{GAME}' that films is not running: start it (see the skill minecraft-film)", True)
    return mc_film
SILENT = ("Modified entity", "Summoned", "Teleported", "Killed", "Successfully", "Set the", "Changed the", "Placed", "ame rule", "amerule", "game mode", "weather", "Nothing changed", "No entity was found", "Rotated", "Changing", "is already", "tick rate", "is running", "is not frozen", "Could not set the block", "No blocks were filled", "Marked", "Unmarked", "biome", "app_mc-", "No chunks", "difficulty", "Can't keep up", "Saving", "Removed", "force load", "Failed to place feature", "Replaced 1 slot", "The base value for attribute", "were removed", "[Server]", "to time marker")
def complaints(mark):
    """what the game did not like between the two marks of a job"""
    time.sleep(1.2)
    try: t = open(LOG, encoding="utf-8", errors="replace").read()[-6_000_000:]
    except OSError: return []
    i, j = t.rfind(mark + "-A"), t.rfind(mark + "-B")
    if i < 0 or j < i: return []
    L = [re.sub(r"^\[[^\]]*\] \[[^\]]*\] (\([^)]*\) )?(System chat: |\[System\] \[CHAT\] )?", "", l) for l in t[i:j].splitlines()[1:]]; L = [l for l in L if l.strip() and not any(o in l for o in SILENT)]; return list(dict.fromkeys(l[:160] for l in L))[:6]
RULES = ["gamemode spectator @a", "tick unfreeze", "tick rate 20", "gamerule advance_time false", "gamerule advance_weather false", "gamerule spawn_mobs false", "difficulty easy", "weather clear"]
def filmed(mc, r, i, out, size, name, still=False, wait=900):
    """one shot, compiled already -> the game's last word, what it complained of"""
    X, Z = middle(i); mark = f"app_mc-{name}-{int(time.time() * 10)}"; F = r["frames"]; off = [f"tp @e[tag={TAG}] {X} {G - 40} {Z}", f"kill @e[tag={TAG}]"]; os.makedirs(out, exist_ok=True)
    fr = [{"cmd": [f"say {mark}-A", *RULES, "tick rate 40", *off, f"execute positioned {X} {G} {Z} run kill @e[type=item,distance=..75]", f"time set {r['tod']}"], "cam": F[0]["cam"], "fov": F[0]["fov"], "settle": 20}, {"cmd": r["made"], "settle": 5}, {"cmd": F[0]["cmds"], "settle": 30}]      # the game's clock twice as fast: everything in it is placed by hand, nothing waits for the game's clock
    fr += [{"cmd": x["cmds"], "cam": x["cam"], "fov": x["fov"], "settle": 6 if still else 2, "file": f"f{x['f']:05d}.png"} for x in F] + [{"cmd": off + ["tick rate 20", "time set noon", f"say {mark}-B"], "settle": 3}]
    word = mc.run(fr, out, size=size, wait=wait, name=name, game=GAME)
    if not word.startswith("done"): raise Broke(f"the game did not film {name}: {word[:200]}")
    return complaints(mark)

# ---------- sheets ----------
def font(n, bold=True):
    from PIL import ImageFont
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", n)
def wrapped(dr, text, f, wide):
    out = []
    for l in text.splitlines():
        cur = ""
        for w in l.split():
            if cur and dr.textlength(cur + " " + w, font=f) > wide: out.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        out.append(cur)
    return out
def said_at(Wd, f): L = [w for w, n in Wd if n <= f]; return L[-1] if L else ""
def panel(pictures, cols, w, foot, png, Wd=()):
    """pictures: [(file, number)]. Under each other: the pictures with their number and the word that is spoken where the subtitles lie, then the words of foot"""
    from PIL import Image, ImageDraw
    h = w * H // W; rows = -(-len(pictures) // cols); wide = w * cols; probe = ImageDraw.Draw(Image.new("RGB", (8, 8))); f = font(max(17, wide // 62), False); L = wrapped(probe, foot, f, wide - 24) if foot else []; fh = int(f.size * 1.28)
    s = Image.new("RGB", (wide, rows * h + (len(L) * fh + 20 if L else 0)), (245, 245, 240)); d = ImageDraw.Draw(s)
    for k, (p, n) in enumerate(pictures):
        x, y = k % cols * w, k // cols * h
        s.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, y)); d.rectangle([x, y, x + w - 1, y + h - 1], outline=(20, 20, 20)); d.text((x + 6, y + 4), str(n), font=font(max(15, w // 17)), fill=(255, 230, 0), stroke_width=3, stroke_fill=(0, 0, 0))
        if (t := said_at(Wd, n)): d.text((x + w / 2, y + h * sum(BAND) / 2 / H), t, font=font(w // 12), anchor="mm", fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    for k, l in enumerate(L): d.text((12, rows * h + 10 + k * fh), l, font=f, fill=(170, 0, 0) if l.startswith(("ERROR", "CODE", "GAME")) else (15, 15, 15))
    s.save(png)
def card(png, title, text, size=(1180, 700)):
    from PIL import Image, ImageDraw
    s = Image.new("RGB", size, (60, 10, 10)); d = ImageDraw.Draw(s); d.text((30, 24), title, font=font(size[0] // 26), fill=(255, 220, 0)); y = 40 + size[0] // 18
    for l in wrapped(d, text, font(size[0] // 40, False), size[0] - 60): d.text((30, y), l, font=font(size[0] // 40, False), fill="white"); y += size[0] // 30
    s.save(png)
def slot_of(job):
    """the strip of land of this video in the game's world: two videos never build on the same ground, also when they are filmed at the same time by two copies of the app"""
    f = os.path.join(HOME, "out", "plots.json"); me = os.path.normcase(os.path.abspath(job.run.folder))
    with safe.Lock(f + ".lock", "the plots of the film game", stale=20):
        d = safe.read_json(f, {}) or {}
        if me not in d: d[me] = max(d.values(), default=0) + 1; os.makedirs(os.path.dirname(f), exist_ok=True); safe.write_json(f, d)
        return d[me]
def session():
    """which start of the game this is: what was built is gone when the game was killed"""
    try:
        with open(LOG, encoding="utf-8", errors="replace") as h: return hashed(h.read(400), GAME)
    except OSError: return ""
def raw_of(job, name): return os.path.join(RAW, f"{slot_of(job):03d} {name}")
def folder(job): d = os.path.join(job.run.folder, "flow", "mc"); os.makedirs(d, exist_ok=True); return d
def quick(job): return QUICK or any('"film": "quick"' in (x.get("text") or "") for a in job.run.skill["agents"] for x in a["fixed"])      # the numbers of the kind say it: filmed at the video's own size (twice as fast) while it may still change; "film": "fine" films it large and shrinks it
def fixed_row(job): m = next((m for a in job.run.skill["agents"] for x in a["fixed"] if (m := re.search(r'"sub_fixed": *(\d+)', x.get("text") or ""))), None); return int(m[1]) if m else None
def frames_of(job): return os.path.join(HOME, "out", "app run", f"{slot_of(job):03d} {os.path.basename(job.run.folder)}")

# ---------- the tools ----------
@tool("mc_places", "Builds the places of a Minecraft film in the game and takes three pictures of each")
def mc_places(job, maker):
    code = fenced(read_of(job, r"^def place_")); P = places_of(read_of(job, r"^## Shot")); mc = awake(); d = os.path.join(folder(job), "places"); os.makedirs(d, exist_ok=True); note = os.path.join(d, "built.json"); built = safe.read_json(note, {}) or {}; files, rows, sig = [], [], {}; want = {m[1].lower(): m[2].strip() for m in re.finditer(r"^[ \t]*[-*] *\**([a-zA-Z][a-zA-Z0-9_]*)\**[ \t]*: *(.+)$", (re.search(r"^## Places[^\n]*\n(.*?)(?=^## |\Z)", read_of(job, r"^## Shot"), re.M | re.S | re.I) or [0, ""])[1], re.M)}
    if not code.strip() or not P: raise Broke("there are no places to build")
    base = slot_of(job) * 100
    for i, (n, r) in enumerate(zip(P, compiled([{"do": "place", "code": code, "name": n, "i": base + i} for i, n in enumerate(P)])), base):
        job.tell(f"Builds {n}", (i - base) / len(P)); h = hashed(KIT, i, json.dumps(r), session()); png = os.path.join(d, f"place {n} {h}.png"); files.append(png); sig[n] = h; X, Z = middle(i)
        if "error" in r: card(png, f"PLACE {n}", "ERROR in the code: " + r["error"]); rows.append(f"- {n}: ERROR {r['error']}"); continue
        if built.get(str(i)) == h and os.path.isfile(png): rows.append(f"- {n}: as it was"); continue
        built.pop(str(i), None); safe.write_json(note, built, None)
        with FILMING:
            import stage
            mark = f"app_mc-place-{int(time.time() * 10)}"; cam = [X + .5, G + 20, Z - 20, 0, 40]; cmds = stage.clear(X, Z, r=62) + r["cmds"]
            fr = [{"cmd": [*RULES, "time set 6000", f"forceload add {X - 62} {Z - 62} {X + 62} {Z + 62}"], "cam": cam, "fov": 70, "settle": 120}, {"cmd": [f"say {mark}-A"], "settle": 2}] + stage.build(cmds, 300, 4) + [{"cmd": [f"execute positioned {X} {G} {Z} run kill @e[type=item,distance=..90]", f"say {mark}-B"], "settle": 60}]
            word = mc.run(fr, RAW, size=(W, H), wait=900, name="app-place", game=GAME)
            if not word.startswith("done"): raise Broke(f"the game did not build {n}: {word[:200]}")
            bad = complaints(mark); look = "def shot_01(f, s):\n s.man('r', (0, 0, 0), face=20)\n s.cam([(0, 5, -17), (0, 1.7, -7.5), (0, 24, -26)][f - 1], [(0, 2, 6), (0, 1.6, 3), (0, 0, 4)][f - 1], [70, 60, 70][f - 1])"
            v = compiled([{"do": "shot", "code": look, "n": 1, "i": i, "first": 1, "last": 3}])[0]; raw = os.path.join(RAW, "place " + n); filmed(mc, v, i, raw, (W, H), "app-place-look", True)
        panel([(os.path.join(raw, f"f{k:05d}.png"), k) for k in (1, 2, 3)], 3, 440, f"PLACE {n}. 1: from the front, far; 2: from the front, near, at the height of his eyes; 3: from above. The figure stands at 0, 0, 0 and is 1.8 blocks tall." + (f"\nTHE PLAN SAYS: {want[n]}" if want.get(n) else "") + "".join(f"\nGAME: {b}" for b in bad), png)
        built[str(i)] = h; safe.write_json(note, built, None); rows.append(f"- {n}: built with {len(r['cmds'])} commands" + (f"; the game complained: {'; '.join(bad)}" if bad else ""))
    return {**made(job, {}, "\n".join(rows), files), **{g: content("\n".join(rows), files, {"places": sig}) for g in job.gives}, "said": f"{len(P)} places"}
def apart(c):
    """code that holds several shots -> {number: the code of that shot alone, with the helpers they share}: a change of one shot films only that one again"""
    try: t = ast.parse(c)
    except SyntaxError: return {}
    L = c.splitlines(); cut = lambda n: "\n".join(L[n.lineno - 1:n.end_lineno]); num = lambda n: re.fullmatch(r"shot_0*(\d+)", n.name) if isinstance(n, ast.FunctionDef) else None
    made = lambda n: {n.name} if isinstance(n, ast.FunctionDef) else {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}; used = lambda n: {x.id for x in ast.walk(n) if isinstance(x, ast.Name)}; H = [n for n in t.body if not num(n)]; out = {}
    for n in t.body:
        if not num(n): continue
        want, mine = used(n), []                                               # only the helpers this shot uses, over any road: a helper that changed films only the shots that call it (video 1 was filmed whole again for one)
        while (more := [h for h in H if h not in mine and made(h) & want]): mine += more; want |= set().union(*map(used, more))
        out[int(num(n)[1])] = "\n".join([cut(h) for h in H if h in mine] + [cut(n)])
    return out
def rows_of(job, code=None):
    """the plan's shots with the code of each -> [{n, first, last, i, place, text, code, h}]"""
    plan = read_of(job, r"^## Shot \d+"); P = places_of(plan); S = shots_of(plan); t = code if code is not None else read_of(job, r"^def shot_\d+"); by = {}; built = next(((job.read(x).get("data") or {}).get("places") for x in job.used if isinstance(job.read(x).get("data"), dict) and (job.read(x).get("data") or {}).get("places")), {}) or {}
    for part in re.split(r"^## part \d+[^\n]*\n", t, flags=re.M):
        c = fenced(part); D = apart(c)
        if len(D) > 1: by.update(D); continue
        for m in re.finditer(r"^def shot_0*(\d+)\(", c, re.M): by.setdefault(int(m[1]), c)
    if LAST: S = [s for s in S if s["last"] <= LAST]
    row = fixed_row(job); import shot_shelf; kept = shot_shelf.read((getattr(job.run, "d", None) or {}).get("skill") or "")
    if not S: raise Broke("there is no shot plan to work from", True)
    for s in S: s["i"] = slot_of(job) * 100 + (P.index(s["place"]) if s["place"] in P else 0); s["row"] = row; s["code"] = by.get(s["n"], ""); s["shelf"] = "\n".join(x["code"] for k, x in kept.items() if re.search(rf"\b{re.escape(k)}\(", s["code"])); s["h"] = hashed(KIT + (f"r{row}" if row else "") + (hashed(s["shelf"]) if s["shelf"] else "") + "b" * bool(re.search(r"sunset|dusk|night", s["code"])), s["i"],      # b: in the evening things carry light of their own, else gold is brown
                                                                                                     built.get(s["place"]), s["first"], s["last"], s["code"])
    return S
def run_all(S, stills=0):
    J = [{"do": "shot", "code": s["code"], "n": s["n"], "i": s["i"], "first": s["first"], "last": s["last"], "row": s.get("row"), "shelf": s.get("shelf")} for s in S]; R = compiled(J) if J else []
    if stills:                                                                 # every picture is worked out first, so an error anywhere is found; then only the stills
        K = [k for k, r in enumerate(R) if "error" not in r]
        for k in K: a, b = S[k]["first"], S[k]["last"]; J[k]["nums"] = sorted({round(a + (b - a) * q / (stills - 1)) for q in range(stills)})
        for k in K: J[k]["creep"] = R[k].get("creep")
        for k, r in zip(K, compiled([J[k] for k in K]) if K else []): R[k] = {**r, "notes": R[k]["notes"]}
    return R
@tool("mc_draft", "Films six stills of every shot that changed and lays them on a sheet with the plan's words, or the error of its code")
def mc_draft(job, maker):
    mc = awake(); d = os.path.join(folder(job), "drafts"); os.makedirs(d, exist_ok=True); S = rows_of(job); Wd, _ = words_of(job); files, rows = [], []
    for s in S: s["png"] = os.path.join(d, f"Shot {s['n']} {hashed(s['h'], s['text'])}.png"); files.append(s["png"])
    todo = [s for s in S if not os.path.isfile(s["png"])]; new = 0
    for k, (s, r) in enumerate(zip(todo, run_all(todo, 6))):
        job.tell(f"Stills of shot {s['n']}, {k + 1} of {len(todo)}", k / len(todo)); foot = "THE PLAN: " + s["text"].lstrip("# ")
        if "error" in r: card(s["png"], f"Shot {s['n']}: THE CODE DOES NOT RUN", "ERROR: " + r["error"] + "\n\n" + foot); s["bad"] = r["error"]; continue
        raw = os.path.join(RAW, f"{s['n']:02d}")
        with FILMING: bad = filmed(mc, r, s["i"], raw, (W, H), "app-still", True)
        panel([(os.path.join(raw, f"f{x['f']:05d}.png"), x["f"]) for x in r["frames"]], 3, 400, foot + "".join(f"\nCODE: {b}" for b in r["notes"]) + "".join(f"\nGAME: {b}" for b in bad), s["png"], Wd); new += 1; s["note"] = "; ".join(r["notes"] + bad)
    for s in S: rows.append(f"- Shot {s['n']} ({s['first']}-{s['last']}, {s['place']}): " + (f"ERROR {s['bad']}" if s.get("bad") else ("new stills" if s in todo else "as it was") + (f"; {s['note']}" if s.get("note") else "")))
    n = sum(bool(s.get("bad")) for s in S); return {g: content("\n".join(rows), files, {"shots": {str(s["n"]): s["h"] for s in S}}) for g in job.gives} | {"said": f"{new} shots filmed as stills, {n} whose code does not run, {len(S) - len(todo)} as they were"}
@tool("mc_shoot", "Films every picture of the shots that changed, lays sheets of one picture a second and measures the pictures")
def mc_shoot(job, maker):
    from PIL import Image
    mc = awake(); out = frames_of(job); os.makedirs(out, exist_ok=True); d = os.path.join(folder(job), "sheets"); os.makedirs(d, exist_ok=True); S = rows_of(job); Wd, whole = words_of(job); note = os.path.join(out, "filmed.json"); had = safe.read_json(note, {}) or {}; log = []
    fast = quick(job); have = lambda s: had.get(str(s["n"])) in ([s["h"], s["h"] + " quick"] if fast else [s["h"]]) and all(os.path.isfile(os.path.join(out, f"f{k:05d}.png")) for k in range(s["first"], s["last"] + 1)); todo = [s for s in S if not have(s)]
    for k, (s, r) in enumerate(zip(todo, run_all(todo))):
        job.tell(f"Films shot {s['n']}, {k + 1} of {len(todo)}", k / len(todo)); had.pop(str(s["n"]), None); t0 = time.time()
        if "error" in r:                                                       # never hidden: the hole is seen in the film
            p = os.path.join(out, "hole.png"); card(p, f"Shot {s['n']} IS MISSING", "Its code does not run: " + r["error"], (W, H)); [shutil.copyfile(p, os.path.join(out, f"f{q:05d}.png")) for q in range(s["first"], s["last"] + 1)]; s["bad"] = r["error"]; continue
        raw = os.path.join(out, "big")
        with FILMING:
            bad = filmed(mc, r, s["i"], raw, (W, H) if fast else (1080, 1920), "app-shot")          # one and a half times the size, then shrunk: quiet edges
            def small(q):
                f = os.path.join(raw, f"f{q:05d}.png"); to = os.path.join(out, f"f{q:05d}.png")
                if fast: os.replace(f, to)
                else: Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS).save(to, compress_level=3); os.remove(f)
            with ThreadPoolExecutor(6) as pool: list(pool.map(small, range(s["first"], s["last"] + 1)))
        had[str(s["n"])] = s["h"] + " quick" * fast; safe.write_json(note, had, None); s["note"] = "; ".join(r["notes"] + bad); log.append(f"shot {s['n']}: {time.time() - t0:.0f} s")
    whole = S[-1]["last"] if LAST or not whole else whole; miss = [k for k in range(1, whole + 1) if not os.path.isfile(os.path.join(out, f"f{k:05d}.png"))]
    if miss: raise Broke(f"{len(miss)} pictures are missing, the first is {miss[0]}")
    job.tell("Measures and lays the sheets", .97); cuts = {s["first"] for s in S}; same, jumps = measured(out, whole, cuts); at = lambda k: next(s["n"] for s in S if s["first"] <= k <= s["last"]); P = [min(whole, 15 + 30 * k) for k in range(-(-whole // 30))]; files = []
    for k in range(0, len(P), 15): f = os.path.join(d, f"film part {k // 15 + 1} {hashed(*[s['h'] for s in S if s['first'] <= P[min(k + 14, len(P) - 1)] and s['last'] >= P[k]])}.png"); files.append(f); os.path.isfile(f) or panel([(os.path.join(out, f"f{q:05d}.png"), q) for q in P[k:k + 15]], 5, 280, (f"Only the shots 1 to {len(S)} (pictures 1 to {whole}) were ordered in this run: that the film ends there is no fault. " if LAST else "") + "One picture a second. The number is the picture's number; " + ", ".join(f"{q} = Shot {at(q)}" for q in P[k:k + 15]), f, Wd)
    lines = [f"{whole} pictures, {len(S)} shots, {len(todo)} filmed this time."] + [f"- Shot {s['n']}: THE CODE DOES NOT RUN: {s['bad']}" for s in S if s.get("bad")] + [f"- Shot {s['n']}: {s['note']}" for s in S if s.get("note")]
    lines += [f"Pictures that repeat the one before them, by shot: " + (", ".join(f"Shot {n}: {c}" for n, c in count(at(k) for k in same).items()) or "none"), "Sudden changes inside a shot (a wanted hit, or a jump), at picture: " + (", ".join(f"{k} (Shot {at(k)})" for k in jumps[:25]) or "none")]
    T = "\n".join(lines); data = {"frames": out.replace("\\", "/"), "shots": {str(s["n"]): s["h"] for s in S}}
    return {g: content(T, files if job.run.Q[g]["kind"] == "list" else [], data) for g in job.gives} | {"said": f"{len(todo)} shots filmed, {len(same)} repeated pictures, {len(jumps)} sudden changes"}
def measured(out, whole, cuts):
    """-> pictures equal to the one before, pictures that change much more than their neighbours (no cut)"""
    from PIL import Image
    ch, was = [], None
    for k in range(1, whole + 1): a = np.asarray(Image.open(os.path.join(out, f"f{k:05d}.png")).convert("L").resize((180, 320), Image.BOX), np.float32); ch.append(99.0 if was is None else float(np.abs(a - was).mean())); was = a
    same = [k for k in range(2, whole + 1) if k not in cuts and ch[k - 1] < .02]; jumps = []
    for k in range(2, whole + 1):
        near = [ch[q - 1] for q in range(k - 3, k + 4) if 1 < q <= whole and q != k and q not in cuts]
        if k not in cuts and near and ch[k - 1] > 4 and ch[k - 1] > 4 * float(np.median(near)): jumps.append(k)
    return same, jumps
@tool("mc_finish", "Joins the filmed pictures into the silent video and lays the subtitles over it")
def mc_finish(job, maker):
    fr = next((x["frames"] for r in job.used if isinstance(x := (job.read(r).get("data") or {}), dict) and x.get("frames")), None)
    if not fr or not os.path.isdir(fr): raise Broke("there are no filmed pictures to join", True)
    d = folder(job); v = len(glob.glob(os.path.join(glob.escape(d), "film v*.mp4"))) + 1; f = os.path.join(d, f"film v{v}.mp4"); job.tell("Joins the pictures and lays the subtitles")
    with safe.heavy("joining the film", sort="cut"): r = programs.run([programs.PY, os.path.join(MF, "remake", "timing.py"), "finish", fr, f], 900, "joining the film", job)
    if r.returncode or not os.path.isfile(f): raise Broke("the video could not be joined: " + (r.stderr or r.stdout)[-300:])
    return {g: content(f"The silent video with subtitles, version {v}", [f]) for g in job.gives} | {"said": f"version {v}"}
