"""The little engine of this remake. Everything that acts is made of displays, and every place, turn and size is worked out
here for every picture. The game's clock is frozen and stepped once a picture, after the places were sent."""
import sys, os, math, re, time
sys.path.insert(0, "tools"); sys.path.insert(0, "research/minecraft film/remake/clock")
import mc_film
import numpy as np
G = -60
OUT = r"C:\Users\Quan\mc-film\out\remake clock"
DRAFT = r"C:\Users\Quan\mc-film\out\remake clock draft"
LOG = r"C:\Users\Quan\mc-film\mod4\run\logs\latest.log"
HERE = "research/minecraft film/remake/clock/"

# ---------- numbers
def v(*a): return np.array(a, float)
def clamp(t): return max(0., min(1., t))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def quick(t): return 1 - (1 - clamp(t)) ** 3                     # fast start, soft landing
def slow(t): return clamp(t) ** 3
def pop(t): t = clamp(t) - 1; return 1 + 2.7 * t ** 3 + 1.7 * t ** 2  # goes a little over, comes back
def part(i, a, b): return clamp((i - a) / (b - a)) if b > a else float(i >= b)   # where picture i is between a and b
def mix(a, b, t): return a + (b - a) * t
def bump(i, a, b): t = part(i, a, b); return math.sin(math.pi * t) if 0 < t < 1 else 0.
def shake(i, a, n, size):                                          # a jolt from picture a that dies in n pictures
    if i < a or i > a + n: return v(0, 0, 0)
    k = size * (1 - (i - a) / n) ** 2
    return v(math.sin(i * 2.9), math.cos(i * 3.7), math.sin(i * 2.3 + 1)) * k

# ---------- turns: quaternions x y z w
def Q(axis, deg):
    a = math.radians(deg) / 2; ax = np.array(axis, float); ax /= np.linalg.norm(ax)
    return np.append(ax * math.sin(a), math.cos(a))
I4 = np.array([0., 0, 0, 1])
def mul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def rot(q, p): u = q[:3]; p = np.asarray(p, float); t = 2 * np.cross(u, p); return p + q[3] * t + np.cross(u, t)
def yawq(deg): return Q((0, 1, 0), -deg)                          # the game's yaw: 0 = south, 90 = west, 180 = north
def basis(X_, Y_, Z_):
    m = np.array([X_, Y_, Z_], float).T; t = m.trace()
    if t > 0: s = math.sqrt(t + 1) * 2; q = [(m[2,1]-m[1,2])/s, (m[0,2]-m[2,0])/s, (m[1,0]-m[0,1])/s, s/4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(m[i,i]-m[j,j]-m[k,k]+1) * 2
        q = [0, 0, 0, 0]; q[i] = s/4; q[j] = (m[j,i]+m[i,j])/s; q[k] = (m[k,i]+m[i,k])/s; q[3] = (m[k,j]-m[j,k])/s
    return np.array(q)

# ---------- things
def fl(a): return "[" + ",".join(f"{x:.4f}f" for x in a) + "]"
class Thing:
    def __init__(s, shot, kind, nbt, pivot=(0, 0, 0), light=15):
        s.shot, s.kind, s.nbt, s.pivot, s.light = shot, kind, nbt, np.array(pivot, float), light
        s.tag = f"rm_clock_{shot.name}_{len(shot.things)}"; s.p = v(*shot.o); s.q = I4; s.s = v(0, 0, 0); s.sent = None; s.extra = None; s.sent_extra = None
        shot.things.append(s)
    def put(s, p, q=I4, size=1.):
        s.p = np.array(p, float); s.q = np.array(q, float); s.s = v(size, size, size) if np.isscalar(size) else np.array(size, float); return s
    def hide(s): s.s = v(0, 0, 0); return s
    def tr(s):
        t = s.p - s.shot.o - rot(s.q, s.s * s.pivot)
        return f"transformation:{{translation:{fl(t)},scale:{fl(np.maximum(s.s, 1e-4))},left_rotation:{fl(s.q)},right_rotation:[0f,0f,0f,1f]}}"
    def summon(s):
        o = s.shot.o; s.sent = s.tr()
        b = f"brightness:{{sky:{s.light},block:0}}," if s.light is not None else ""
        return f"summon {s.kind} {o[0]} {o[1]} {o[2]} {{Tags:[\"rm_clock\",\"{s.tag}\"],{b}{s.nbt},{s.sent}}}"
    def change(s):
        t = s.tr(); bits = []
        if t != s.sent: bits.append(t); s.sent = t
        if s.extra != s.sent_extra: bits.append(s.extra); s.sent_extra = s.extra
        return [f"data merge entity @e[tag={s.tag},limit=1] {{{','.join(bits)}}}"] if bits else []

class Words(Thing):                       # always faces the camera; its middle of the lower edge at p
    def __init__(s, shot, text, color="white", bold="true"):          # bold letters fill up: an m reads as an n
        s.bold = bold; super().__init__(shot, "text_display", f"billboard:\"center\",background:0,shadow:1b,see_through:0b,text:{{text:\"{text}\",color:\"{color}\",bold:{bold}}}", light=15)
        s.at = None; s.said = text; s.color = color
    def say(s, text):
        if text != s.said: s.said = text; s.extra = f"text:{{text:\"{text}\",color:\"{s.color}\",bold:{s.bold}}}"
    def tr(s): return f"transformation:{{translation:[0f,0f,0f],scale:{fl(np.maximum(s.s, 1e-4))},left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}"
    def change(s):
        a = f"{s.p[0]:.4f} {s.p[1]:.4f} {s.p[2]:.4f}"; o = super().change()
        if a != s.at: s.at = a; o.append(f"tp @e[tag={s.tag},limit=1] {a}")
        return o

class Shadow(Thing):                      # the soft round shadow under a thing
    def __init__(s, shot, r=.45):
        super().__init__(shot, "block_display", f"block_state:{{id:\"minecraft:light\"}},shadow_radius:{r}f,shadow_strength:0.8f"); s.at = None
    def tr(s): return "transformation:{translation:[0f,0f,0f],scale:[0.01f,0.01f,0.01f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}"
    def change(s):
        a = f"{s.p[0]:.4f} {s.p[1]:.4f} {s.p[2]:.4f}"
        if a == s.at: return []
        s.at = a; return [f"tp @e[tag={s.tag},limit=1] {a}"]

# the game shows an item display turned half round: with no turn its front looks north, to the camera
STONE = dict(head="smooth_stone_slab", body="smooth_stone", arm="smooth_stone", leg="smooth_stone")
class Fig:
    """1.8 blocks tall, grey, its head a half slab. Angles in degrees; arms and legs: + swings forward."""
    P = 1 / 16
    def __init__(s, shot, skin=STONE, size=1., shadow=True):
        s.k = size; s.shot = shot; s.skin = skin
        s.parts = {n: shot.block(skin[m]) for n, m in (("body", "body"), ("armR", "arm"), ("armL", "arm"), ("legR", "leg"), ("legL", "leg"))}
        s.parts["head"] = shot.block(skin["head"], pivot=(.5, .25, .5) if "slab" in skin["head"] else (.5, .5, .5))
        s.sh = Shadow(shot) if shadow else None
        s.set()
    def set(s, p=(0, -500, 0), yaw=0, armR=0, armL=0, outR=0, outL=0, legR=0, legL=0, lean=0, side=0, nod=0, look=0, q=None, sit=0, floor=None):
        """p = the feet. lean = the whole body forward. sit 0..1 brings the legs forward and the body down."""
        u, k = s.P * s.k, s.k; base = yawq(yaw) if q is None else q
        base = mul(base, mul(Q((1, 0, 0), lean), Q((0, 0, 1), side)))      # local: +z forward, +y up, right hand at -x
        legR, legL = mix(legR, 85, sit), mix(legL, 85, sit)
        p = np.array(p, float) - v(0, (10 * u) * sit, 0); s.p, s.base = p, base
        W = lambda l: p + rot(base, l)
        def limb(name, joint, size, angle, out=0):
            q_ = mul(base, mul(Q((0, 0, 1), out), Q((1, 0, 0), -angle)))
            s.parts[name].put(W(joint) + rot(q_, (0, -size[1] / 2, 0)), q_, size); return q_
        s.parts["body"].put(W((0, 18 * u, 0)), base, (8 * u, 12 * u, 4 * u))
        limb("legR", (-2.02 * u, 12 * u, 0), (3.9 * u, 12 * u, 3.9 * u), legR); limb("legL", (2.02 * u, 12 * u, 0), (3.9 * u, 12 * u, 3.9 * u), legL)
        s.hands = {}
        for n, x, a, o in (("R", -6.02, armR, -outR), ("L", 6.02, armL, outL)):
            j = (x * u, 23 * u, 0); q_ = limb("arm" + n, (j[0], j[1] + u, 0), (3.9 * u, 12 * u, 3.9 * u), a, o)
            s.hands[n] = (W(j) + rot(q_, (0, -9.5 * u, 0)), q_)
        hq = mul(base, mul(yawq(look), Q((1, 0, 0), nod)))
        # the block's full width is 1, its slab half high: 0.6 wide, 0.3 high
        s.parts["head"].put(W((0, 24 * u, 0)) + rot(hq, (0, .15 * k, 0)), hq, .6 * k)
        if s.sh: s.sh.p = v(p[0], floor if floor is not None else p[1] + (10 * u) * sit + .02, p[2])
        return s
    def walk(s, p, yaw, way, speed=1., **kw):          # way = blocks gone so far
        a = math.sin(way * 2.9) * 38 * speed
        return s.set(v(*p) + v(0, abs(math.sin(way * 2.9)) * .04, 0), yaw, armR=kw.pop("armR", -a), armL=kw.pop("armL", a), legR=a, legL=-a, **kw)

class Label:
    """A line as long as the thing with a tick at each end, and the number beside it."""
    def __init__(s, shot, text, color="white", block="white_concrete"):
        s.t = Words(shot, text, color, "false"); s.b = [shot.block(block) for _ in range(3)]
    def set(s, a, b, k=1., size=1.6, off=(0, .12, 0), thick=.035, tick=.22, tickdir=(0, 1, 0)):
        """k 0..1: the line grows out of its middle."""
        a, b = np.array(a, float), np.array(b, float); m = (a + b) / 2; k_ = pop(k) if k < 1 else 1.
        if k <= 0: [x.hide() for x in s.b]; s.t.hide(); return
        a, b = mix(m, a, k_), mix(m, b, k_); d = b - a; L = np.linalg.norm(d); y = d / L
        z = np.cross(y, v(.31, .2, .93)); z /= np.linalg.norm(z); q = basis(np.cross(y, z), y, z)
        s.b[0].put(m, q, (thick, L, thick))
        for x, e in zip(s.b[1:], (a, b)):
            td = np.array(tickdir, float); zz = np.cross(td, y); zz /= np.linalg.norm(zz); s.b[1 + (e is b)].put(e, basis(np.cross(td, zz), td, zz), (thick, tick, thick))
        s.t.put(m + np.array(off, float), I4, size * k_ * 1.2)

class Boat:
    """The boat's own measures (28 x 20 pixels, five boards and two oars), at any size. p = the middle of its floor's underside."""
    B = [((0, 1.5, 0), (28, 3, 16)), ((0, 6, 9), (28, 6, 2)), ((0, 6, -9), (28, 6, 2)), ((-15, 6, 0), (2, 6, 18)), ((15, 6, 0), (2, 6, 16))]
    def __init__(s, shot, block="oak_planks"):
        s.b = [shot.block(b) for b in (block, "stripped_oak_wood", "stripped_oak_wood", "stripped_oak_wood", "stripped_oak_wood")]
        s.o = [shot.block("oak_planks") for _ in range(4)]
    def set(s, p, yaw=0, size=1., pitch=0, roll=0, row=0.):
        u = size / 16; q = mul(yawq(yaw), mul(Q((0, 0, 1), pitch), Q((1, 0, 0), roll))); p = np.array(p, float); s.q = q
        s.at = lambda l: p + rot(q, np.array(l, float) * u)          # a place in the boat, in its pixels (x = its length)
        for t, (c, d) in zip(s.b, s.B): t.put(s.at(c), q, np.array(d) * u * (1 if size else 0))
        for k, sd in enumerate((1, -1)):
            a = mul(q, mul(Q((0, 1, 0), sd * (12 + 22 * math.cos(row))), Q((1, 0, 0), sd * (28 + 10 * math.sin(row)))))
            c = s.at((1, 9.5, sd * 9)); L = rot(a, (0, 0, sd))
            s.o[2*k].put(c + L * 3.5 * u, a, v(1.6, 1.6, 17) * u); s.o[2*k+1].put(c + L * 14 * u, a, v(1.2, 5.5, 7) * u)
        return s

def tool(t, grip, D, N, size, hold=(-.30, -.37)):
    """An item picture held at `hold` (its own measure, -0.5..0.5), its handle pointing along D, its flat side facing N."""
    D = np.array(D, float); D /= np.linalg.norm(D); N = np.array(N, float); N -= D * N.dot(D); N /= np.linalg.norm(N)
    S = np.cross(D, N); q = basis((D + S) / math.sqrt(2), (D - S) / math.sqrt(2), N)       # the sprite's corner-to-corner line is the handle
    return t.put(np.array(grip, float) - rot(q, np.array([hold[0], hold[1], 0.]) * size), mul(q, yawq(180)), size)      # the game shows an item turned half round

class Burst:
    """Bits that fly apart, fall as the game's things fall, and lie still where they land."""
    def __init__(s, shot, blocks, n, at, speed=.25, up=.35, size=(.08, .22), seed=1, floor=None, spread=.2):
        r = np.random.default_rng(seed); s.at = np.array(at, float); s.floor = floor; s.n = n
        s.b = [shot.block(blocks[k % len(blocks)]) for k in range(n)]
        a = r.random(n) * 6.283; w = speed * (.35 + r.random(n)); s.v = np.stack([np.cos(a) * w, up * (.3 + r.random(n)), np.sin(a) * w], 1)
        s.p0 = s.at + (r.random((n, 3)) - .5) * 2 * spread; s.z = size[0] + r.random(n) * (size[1] - size[0]); s.ax = r.random((n, 3)) - .5; s.w = 12 + r.random(n) * 30
    def set(s, t):                          # t = game ticks since it burst; before 0 nothing is there
        for k, b in enumerate(s.b):
            if t < 0: b.hide(); continue
            y, vy, n = s.p0[k][1], s.v[k][1], 0
            while n < t:
                vy = (vy - .04) * .98; y += vy; n += 1
                if s.floor is not None and y < s.floor + s.z[k] / 2: y = s.floor + s.z[k] / 2; break
            b.put((s.p0[k][0] + s.v[k][0] * n, y, s.p0[k][2] + s.v[k][2] * n), Q(s.ax[k], s.w[k] * n), s.z[k])

def drop(i, land, high, ticks=9):
    """Height above the ground of a thing that lands at picture `land`; then one small bounce."""
    if i < land: t = (land - i) / ticks; return high * t * t if t <= 1 else None
    t = (i - land) / 7; return .16 * max(0, 4 * t * (1 - t)) if t < 1 else 0.

# ---------- a shot
def aim(cam, at, fov, sy=.36, sx=.5):
    """Stand at cam; `at` comes to stand at sx, sy of the picture (0 = left / top). The flying camera sees 1.1 times fov."""
    p = mc_film.look(tuple(cam), tuple(at)); h = math.tan(math.radians(fov * 1.1 / 2))
    p[4] = round(max(-90, min(90, p[4] + math.degrees(math.atan((.5 - sy) * -2 * h)) * -1)), 4)
    p[3] = round(p[3] - math.degrees(math.atan((sx - .5) * 2 * h * 720 / 1280)), 4)
    return p

class Shot:
    def __init__(s, name, first, last, middle, build=(), undo=(), fov=50, time_="noon", settle=2, wait=30):
        """first, last: picture numbers of the whole video. middle: where the displays are rooted (near the shot)."""
        s.name, s.first, s.last, s.o, s.build, s.undo, s.fov, s.time, s.settle, s.wait = name, first, last, v(*middle), list(build), list(undo), fov, time_, settle, wait
        s.things, s.pics, s.do = [], [], []
    def block(s, id, pivot=(.5, .5, .5), props=None, light=15):
        pr = ",properties:{" + ",".join(f"{k}:\"{x}\"" for k, x in props.items()) + "}" if props else ""
        return Thing(s, "block_display", f"block_state:{{id:\"minecraft:{id}\"{pr}}}", pivot, light)
    def item(s, id, how="none"):
        return Thing(s, "item_display", f"item:{{id:\"minecraft:{id}\",count:1}},item_display:\"{how}\"", (.5, -.5, .5) if id == "shield" else (0, 0, 0))   # the shield hangs half a block beside its place
    def words(s, text, color="white"): return Words(s, text, color)
    def pictures(s): return range(s.first, s.last + 1)
    def snap(s, cam, fov=None):
        """Remember everything as it stands now, as the next picture."""
        for t in s.things:                                           # words come a little nearer, so nothing stands in front of them
            if isinstance(t, Words): c = np.array(cam[:3]) + v(0, 1.62, 0); t.p = c + (t.p - c) * .8; t.s = t.s * .8
        if not s.pics: s.summons = [t.summon() for t in s.things]; ch = []; [t.change() for t in s.things]; ch = [f"tp @e[tag={t.tag},limit=1] {t.at}" for t in s.things if getattr(t, "at", None)]
        else: ch = [c for t in s.things for c in t.change()]
        s.pics.append((s.do + ch, [float(x) for x in cam], fov or s.fov)); s.do = []
    def film(s, every=0, picks=None):
        """every = 0: all pictures into the film. every = 12: only each 12th, into the draft folder."""
        out = DRAFT if every or picks else OUT
        kill = "kill @e[tag=rm_clock]"
        fr = [{"cam": s.pics[0][1], "fov": s.pics[0][2], "settle": 20, "cmd": ["tick unfreeze", "tick rate 20", f"say RMCLOCK {s.name}", "weather clear", "gamerule advance_time false", "gamerule spawn_mobs false", f"time set {s.time}", kill] + s.build},
              {"cmd": s.summons, "settle": s.wait}, {"cmd": ["tick freeze"], "settle": 6}, {"cmd": ["tick step 1"], "settle": 4}]
        seen = None; looks = []
        for c, cam, f in s.pics:                                     # look once at every new view, so the land is drawn before the film
            if seen is None or math.dist(seen[:3], cam[:3]) > 2 or abs(seen[3] - cam[3]) > 20: looks.append({"cam": cam, "fov": int(f), "settle": 25})
            seen = cam
        fr[1:1] = looks + [{"cam": s.pics[0][1], "fov": s.pics[0][2], "settle": 5}]
        held = []
        for k, (c, cam, f) in enumerate(s.pics):
            n = s.first + k; held += c
            if not ((k % every == every // 2) if every else (n in picks if picks else True)): continue     # a draft jumps over the others
            if held: fr.append({"cmd": held, "settle": 2}); held = []
            fr.append({"cmd": ["tick step 1"], "cam": cam, "fov": int(f), "settle": s.settle, "file": f"f{n:05d}.png"})
        fr.append({"cmd": [kill] + s.undo + ["tick unfreeze", "tick rate 20", "time set noon", f"say RMEND {s.name}"], "settle": 3})
        w = mc_film.run(fr, out, size=(720, 1280), name="clock"); time.sleep(3)
        t = open(LOG, encoding="utf-8", errors="replace").read(); t = t[t.rfind(f"RMCLOCK {s.name}\n"):]; e = t.find(f"RMEND {s.name}\n"); t = t[:e] if e > 0 else t
        bad = [l[45:240] for l in t.splitlines() if re.search(r"nknown|rror|xpected|not loaded|nvalid|Incorrect|too many|No entity|warn", l)]
        print(s.name, w, len(s.things), "things", len(bad), "complaints", list(dict.fromkeys(bad[:4])), flush=True)
        return out

def near(cam, at, k): return np.array(at) + (np.array(cam) - np.array(at)) * k      # the same view from k times the distance
def mow(x1, z1, x2, z2): return [f"fill {x1} {G} {z1} {x2} {G} {z2} air replace {b}" for b in ("short_grass", "poppy", "dandelion", "oxeye_daisy")]

def sheet(numbers, png, folder=OUT, width=240, across=9):
    from PIL import Image, ImageDraw
    h = width * 16 // 9; rows = (len(numbers) + across - 1) // across; im = Image.new("RGB", (width * min(across, len(numbers)), h * rows))
    for k, n in enumerate(numbers):
        f = os.path.join(folder, f"f{n:05d}.png")
        if not os.path.exists(f): continue
        x = Image.open(f).convert("RGB").resize((width, h)); d = ImageDraw.Draw(x); d.text((4, 4), str(n), fill=(255, 255, 0))
        d.line((0, h * 720 // 1280, width, h * 720 // 1280), fill=(255, 0, 255)); d.line((0, h * 830 // 1280, width, h * 830 // 1280), fill=(255, 0, 255))
        im.paste(x, (width * (k % across), h * (k // across)))
    im.save(png)
