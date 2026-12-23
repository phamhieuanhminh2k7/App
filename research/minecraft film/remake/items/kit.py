"""The kit of this remake: a grey figure with a half-slab head built from boxes, things of any size, labels, dust, shots.
Every place is counted from the plot's middle: (0, 0, 0) = the first free layer over the grass at x 2000, z 500.
Everything is set anew for every picture from the picture's number; the game moves nothing by itself."""
import glob, math, os, sys
sys.path.insert(0, "tools")
import mc_film

OX, OY, OZ = 2000, -60, 500
OUT = r"C:\Users\Quan\mc-film\out\remake items"
PREV = r"C:\Users\Quan\mc-film\out\remake items look"
LOG = r"C:\Users\Quan\mc-film\mod\run\logs\latest.log"
ME = f"x={OX},y={OY},z={OZ},distance=..90"
U = .05625                                       # one pixel of a player's body, in blocks

# ---- small sums
def clamp(t): return max(0.0, min(1.0, t))
def seg(f, a, b): return clamp((f - a) / (b - a))
def ez(f, a, b): t = seg(f, a, b); return t * t * (3 - 2 * t)
def fast(f, a, b): t = seg(f, a, b); return 1 - (1 - t) ** 3           # quick start, soft end
def slow(f, a, b): return seg(f, a, b) ** 2                            # falls
def pop(f, a, b):                                                      # 0 -> 1 with a small swing over
    t = seg(f, a, b) - 1
    return 1 + 2.7 * t ** 3 + 1.7 * t ** 2
def lerp(a, b, t): return a + (b - a) * t
def mix(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
def add(*v): return tuple(sum(c) for c in zip(*v))
def mul(v, k): return tuple(c * k for c in v)
def rnd(*k):                                                           # the same number for the same words, always
    import zlib
    return zlib.crc32(repr(k).encode()) / 0xffffffff

def quat(ax, deg):
    a = math.radians(deg) / 2; s = math.sin(a)
    return (ax[0] * s, ax[1] * s, ax[2] * s, math.cos(a))
I = (0, 0, 0, 1)
def qm(*qs):
    r = I
    for b in qs:
        x, y, z, w = r; X, Y, Z, W = b
        r = (w*X + x*W + y*Z - z*Y, w*Y - x*Z + y*W + z*X, w*Z + x*Y - y*X + z*W, w*W - x*X - y*Y - z*Z)
    return r
def rot(q, v):
    x, y, z, w = q
    t = (2*(y*v[2] - z*v[1]), 2*(z*v[0] - x*v[2]), 2*(x*v[1] - y*v[0]))
    return (v[0] + w*t[0] + y*t[2] - z*t[1], v[1] + w*t[1] + z*t[0] - x*t[2], v[2] + w*t[2] + x*t[1] - y*t[0])
def rx(d): return quat((1, 0, 0), d)
def ry(d): return quat((0, 1, 0), d)
def rz(d): return quat((0, 0, 1), d)
def facing(yaw): return ry(-yaw)                 # Minecraft's yaw: 0 south, 90 west, 180 north, -90 east


class Shot:
    """Declare the things (block, item, text, fig...), give `draw(f)` and `cam(f)`, then film."""
    def __init__(s, name, a, b, at, fov=50, time="noon", setup=(), draw=None, cam=None, glow=0, spin=0):
        s.S = ry(spin)                                   # the whole shot (things, camera) turned round `at`: another background
        s.name, s.a, s.b, s.at, s.fov, s.time, s.setup = name, a, b, at, fov, time, list(setup)
        s.kind, s.now, s.was, s.pos, s.waspos, s.nbt, s.wasnbt = {}, {}, {}, {}, {}, {}, {}
        s.cmds, s.end, s.glow = [], [], glow              # glow: own light of all things (0..15), for the evening
    # -- things
    def _new(s, kind, tag, body):
        s.kind[tag] = kind
        p = add(s.at, (OX, OY, OZ))
        s.cmds.append(f'summon {kind}_display {p[0]:.3f} {p[1]:.3f} {p[2]:.3f} {{Tags:["rm_items","rm_items_{tag}"],{body},'
                      'transformation:{translation:[0f,0f,0f],scale:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}')
    def block(s, tag, id, props="", bright=15):
        pr = ",properties:{" + props + "}" if props else ""
        s._new("block", tag, f'block_state:{{id:"minecraft:{id}"{pr}}}' + (f",brightness:{{sky:{bright},block:{bright if bright < 15 else s.glow}}}"))
        s.now[tag] = None
    def item(s, tag, id, ctx="none"):
        s._new("item", tag, f'item:{{id:"minecraft:{id}",count:1}},item_display:"{ctx}",brightness:{{sky:15,block:{s.glow}}}')
    def text(s, tag, color="white"):
        s.color = color
        s._new("text", tag, 'text:{text:"",bold:true},background:0,shadow:' + ("0b" if color == "#26201a" else "1b") + ',billboard:"center",line_width:900,see_through:1b,brightness:{sky:15,block:15}')
        s.kind[tag] = ("text", color)
    def shade(s, tag):
        s._new("text", tag, 'text:{text:""},shadow_radius:0f,shadow_strength:0.8f')
    # -- placing
    def _tr(s, tag, trans, q, sc):
        if s.kind[tag] in ("block", "item"): trans, q = rot(s.S, trans), qm(s.S, q)
        f = lambda v: "[" + ",".join(f"{c:.4f}f" for c in v) + "]"
        s.now[tag] = f"transformation:{{translation:{f(trans)},scale:{f(sc)},left_rotation:{f(q)},right_rotation:[0f,0f,0f,1f]}}"
    def put(s, tag, pos, sc=1.0, q=I, pivot=(.5, .5, .5)):
        """A block with its own shape: `pivot` (inside the block, 0..1) comes to `pos`."""
        sc = sc if isinstance(sc, tuple) else (sc,) * 3
        o = rot(q, tuple(p * k for p, k in zip(pivot, sc)))
        s._tr(tag, tuple(pos[i] - s.at[i] - o[i] for i in range(3)), q, sc)
    def spr(s, tag, pos, sc=1.0, q=I, grip=(0, 0, 0)):
        """A flat item: its front looks to +z before `q`; `grip` (-.5...5) is the point of it that comes to `pos`."""
        o = rot(q, mul(grip, sc))
        s._tr(tag, tuple(pos[i] - s.at[i] - o[i] for i in range(3)), qm(q, ry(180)), (sc,) * 3)
    def hide(s, tag): s._tr(tag, (0, 0, 0), I, (0, 0, 0))
    def words(s, tag, text, pos, sc):
        k = s.kind[tag]
        n, _, u = text.partition(" ")                    # the number bold, its unit not (a bold m closes up)
        s.nbt[tag] = f'text:{{text:"{n}",bold:true,color:"{k[1]}",extra:[{{text:" {u}",bold:false}}]}}'
        s.pos[tag] = pos
        s._tr(tag, (0, 0, 0), I, (sc,) * 3)
    def dark(s, tag, pos, r):
        s.pos[tag] = pos; s.nbt[tag] = f"shadow_radius:{r:.2f}f"
    def set(s, tag, id): s.nbt[tag] = f'block_state:{{id:"minecraft:{id}"}}'
    # -- a measure: a line with two ends and a number over it, turned to the camera by yaw
    def measure(s, tag, dark=False):
        for k in "lab": s.block(f"{tag}{k}", "black_concrete" if dark else "white_concrete")
        s.text(tag + "t", "#26201a" if dark else "white")
    def show_measure(s, tag, a, b, text, k=1.0, size=1.6, th=.035, up=(0, 1, 0), off=.12):
        """From a to b (blocks); k 0..1 lets it grow out of its middle."""
        m = mix(a, b, .5); d = add(b, mul(a, -1)); L = math.sqrt(sum(c * c for c in d))
        if k <= 0:
            for x in "lab": s.hide(tag + x)
            s.words(tag + "t", "", m, 0); return
        if abs(d[1]) > .9 * L: q = rz(90)
        else: q = ry(-math.degrees(math.atan2(d[2], d[0])))
        L *= k
        s.put(tag + "l", m, (L, th, th), q)
        for x, e in (("a", -.5), ("b", .5)):
            s.put(tag + x, add(m, rot(q, (e * L, 0, 0))), (th, th * 5, th), q)
        s.words(tag + "t", text, add(m, mul(up, off)), size * min(1, k * 1.2))
    # -- the figure
    def fig(s, n, body="white_concrete", shade=True):
        for p in ("bo", "la", "ra", "ll", "rl"): s.block(n + p, body)
        s.block(n + "he", "smooth_stone_slab", 'type:"bottom"')
        for p in ("e1", "e2"): s.block(n + p, "black_concrete")
        if shade: s.shade(n + "sh")
        s.has = getattr(s, "has", {}); s.has[n] = shade; s.body = getattr(s, "body", {}); s.body[n] = body
    def pose(s, n, at, yaw=0, lean=0, tip=0, head=(0, 0), la=(0, 6), ra=(0, 6), ll=0, rl=0, crouch=0, sit=0, k=1.0, red=False, ground=None):
        """at = between the feet. lean + = forward, tip = to its right side. head = (turn right, look down).
        arms = (raised forward 0..180, out to the side); legs = forward. Gives back where the hands are and how they are turned."""
        u = U * k
        B = qm(facing(yaw), rz(tip), rx(lean))
        hip = 12 - 3 * crouch - 9.5 * sit
        T = qm(B, rx(25 * crouch))
        base = lambda v: add(at, mul(rot(B, v), u))
        top = lambda v: add(base((0, hip, -2.5 * crouch)), mul(rot(T, v), u))
        if sit: ll = rl = 88 * sit
        for t, x, a in (("ll", 2, ll), ("rl", -2, rl)):            # facing south the figure's left is +x
            q = qm(B, rx(-a))
            h = base((x, hip, -2.5 * crouch))
            s.put(n + t, add(h, mul(rot(q, (0, -hip / 2 if crouch else -6, 0)), u)), (3.96 * u, (hip if crouch else 12) * u, 3.96 * u), q)
        s.put(n + "bo", top((0, 6, 0)), (8 * u, 12 * u, 4 * u), T)
        out = {}
        for t, x, (fw, side) in (("la", 1, la), ("ra", -1, ra)):
            q = qm(T, rx(-fw), rz(side * x))
            h = top((6 * x, 10, 0))
            s.put(n + t, add(h, mul(rot(q, (0, -4, 0)), u)), (3.94 * u, 11.94 * u, 3.94 * u), q)
            out[t] = (add(h, mul(rot(q, (0, -9.5, 0)), u)), q)
        Hq = qm(B, rx(12 * crouch), ry(-head[0]), rx(head[1]))
        neck = top((0, 12, 0))
        s.put(n + "he", neck, 8 * u * 1.04, Hq, (.5, 0, .5))
        for t, x in (("e1", 1.9), ("e2", -1.9)):
            s.put(n + t, add(neck, mul(rot(Hq, (x, 2, 4.12)), u)), (1.3 * u, 2 * u, .3 * u), Hq)
        for p in ("bo", "la", "ra", "ll", "rl"): s.set(n + p, "red_concrete" if red else s.body[n])
        if s.has[n]: s.dark(n + "sh", (at[0], (at[1] if ground is None else ground) + .02, at[2]), .45 * k)
        out["head"] = add(neck, mul(rot(Hq, (0, 2, 0)), u)); out["B"] = B
        return out
    def nofig(s, n):
        for p in ("bo", "la", "ra", "ll", "rl", "he", "e1", "e2"): s.hide(n + p)
        if s.has[n]: s.dark(n + "sh", add(s.at, (0, 0, 0)), 0)
    # -- bits that fly: own boxes, own fall
    def bits(s, tag, n, id, bright=15):
        ids = id if isinstance(id, (list, tuple)) else [id]
        for i in range(n): s.block(f"{tag}{i}", ids[i % len(ids)])
        s.nb = getattr(s, "nb", {}); s.nb[tag] = n
    def burst(s, tag, f, f0, pos, speed=.16, size=.14, life=26, spread=1.0, up=1.0, floor=None, g=.012, shrink=True):
        """From picture f0 the bits fly out of `pos` and fall."""
        t = f - f0
        for i in range(s.nb[tag]):
            if t < 0 or t > life: s.hide(f"{tag}{i}"); continue
            a = 2 * math.pi * rnd(tag, i, 1); v = speed * (.4 + .6 * rnd(tag, i, 2))
            p = [pos[0] + math.cos(a) * v * t * spread + (rnd(tag, i, 7) - .5) * .3, pos[1] + up * v * 1.3 * rnd(tag, i, 3) * t - g * t * t / 2 * 1.6,
                 pos[2] + math.sin(a) * v * t * spread + (rnd(tag, i, 8) - .5) * .3]
            if floor is not None: p[1] = max(p[1], floor + size * .3)
            z = size * (.5 + rnd(tag, i, 4)) * ((1 - t / life) if shrink else 1)
            s.put(f"{tag}{i}", tuple(p), z, qm(ry(t * 14 * rnd(tag, i, 5)), rx(t * 17 * rnd(tag, i, 6))))
    def puff(s, tag, f, f0, pos, r=1.0, size=.35, life=12):
        """White smoke: boxes that swell, go out and vanish."""
        t = (f - f0) / life
        for i in range(s.nb[tag]):
            if t < 0 or t > 1: s.hide(f"{tag}{i}"); continue
            a = 2 * math.pi * rnd(tag, i, 1); b = math.asin(2 * rnd(tag, i, 2) - 1); d = r * (1 - (1 - t) ** 3) * (.6 + .5 * rnd(tag, i, 3))
            s.put(f"{tag}{i}", add(pos, (math.cos(a) * math.cos(b) * d, math.sin(b) * d, math.sin(a) * math.cos(b) * d)),
                  size * math.sin(math.pi * min(1, t * .8 + .2)) * (.6 + .7 * rnd(tag, i, 4)), qm(ry(90 * rnd(tag, i, 5)), rx(90 * rnd(tag, i, 6))))
    # -- filming
    def film(s, look=0, picks=None):
        """look = 0: every picture into the video's folder; look = n: every n-th only, into the trial folder."""
        c0 = add(s.at, (OX, OY, OZ))
        def world(i):
            e, at = (add(s.at, rot(s.S, add(v, mul(s.at, -1)))) for v in s.cam(i))
            return mc_film.look(add(e, (OX, OY, OZ)), add(at, (OX, OY, OZ)))
        fr = [{"cam": world(s.a), "fov": s.fovat(s.a), "settle": 30,
               "cmd": [f"say rm-items-begin {s.name}.", "tick unfreeze", "tick rate 20", "gamerule advance_time false", "gamerule spawn_mobs false", "weather clear",
                       f"time set {s.time}", f"kill @e[tag=rm_items,{ME}]"]},
              {"cmd": s.cmds + s.setup, "settle": 12}]
        near = [add(s.at, rot(s.S, add(s.cam(i)[0], mul(s.at, -1))), (OX, OY, OZ)) for i in (s.a, (s.a + s.b) // 2, s.b)]     # no grass blades in front of the lens
        fr[1]["cmd"] = [f"fill {round(p[0])-2} {OY} {round(p[2])-2} {round(p[0])+2} {OY+1} {round(p[2])+2} air replace {b}" for p in near
                        for b in ("short_grass", "poppy", "dandelion", "oxeye_daisy", "azure_bluet")] + fr[1]["cmd"]
        # land seen for the first time fades in: look along the whole way of the camera before filming
        fr += [{"cam": world(i), "settle": 14} for i in ((s.a + s.b) // 2, s.b)] + [{"cam": world(s.a), "settle": 20}]
        run = range(s.a, s.b + 1)
        nums = [f for f in run if not look or (f - s.a) % look == 0 or f == s.b]
        for f in nums:
            s.draw(f)
            c = []
            for tag in s.kind:
                n = []
                if s.now.get(tag) and s.now[tag] != s.was.get(tag): n.append(s.now[tag]); s.was[tag] = s.now[tag]
                if tag in s.nbt and s.nbt[tag] != s.wasnbt.get(tag): n.append(s.nbt[tag]); s.wasnbt[tag] = s.nbt[tag]
                if n: c.append(f"data merge entity @e[tag=rm_items_{tag},limit=1,{ME}] {{{','.join(n)}}}")
                if tag in s.pos and s.pos[tag] != s.waspos.get(tag):
                    p = add(s.at, rot(s.S, add(s.pos[tag], mul(s.at, -1))), (OX, OY, OZ)); s.waspos[tag] = s.pos[tag]
                    c.append(f"tp @e[tag=rm_items_{tag},limit=1,{ME}] {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}")
            c += s.extra(f)
            fr.append({"cmd": c, "cam": world(f), "fov": s.fovat(f), "settle": 2 if f != s.a else 8, "file": f"f{f:05d}.png"})
        fr.append({"cmd": [f"kill @e[tag=rm_items,{ME}]"] + s.end + ["time set noon", f"say rm-items-end {s.name}."], "settle": 2})
        out = PREV if look else OUT
        at = os.path.getsize(LOG)
        word = mc_film.run(fr, out, size=(720, 1280), name=f"items-{s.name}")
        bad = {}
        with open(LOG, encoding="utf-8", errors="replace") as h:
            h.seek(at); ls = h.read().split(f"rm-items-begin {s.name}.")[-1].split(f"rm-items-end {s.name}.")[0].splitlines()[1:]
        for l in ls:
            if "Server thread" in l and not any(w in l for w in ("Modified entity", "Summoned new", "Teleported", "Killed", "Set the", "Set minecraft", "[Server] ", "Could not set", "already", "Changed", "filled", "No entity was", "running normally", "[Render", "rm-items", "Nothing changed", "Rotated", "Swung")):
                m = l.split("System chat: ")[-1][:200]; bad[m] = bad.get(m, 0) + 1
        print(s.name, word, bad or "", flush=True)
        from PIL import Image
        n = len(nums); pk = [nums[round(i * (n - 1) / 7)] for i in range(8)] if n > 8 else nums
        pk = picks or sorted(set(pk))
        ims = [Image.open(os.path.join(out, f"f{f:05d}.png")).resize((324, 576)) for f in pk]
        sh = Image.new("RGB", (324 * len(ims), 576))
        for i, im in enumerate(ims): sh.paste(im, (324 * i, 0))
        os.makedirs(PREV + r"\sheets", exist_ok=True)
        sh.save(PREV + rf"\sheets\{s.name}.png")
        return word
    def fovat(s, f): return int(s.fov(f) if callable(s.fov) else s.fov)
    def extra(s, f): return []


def orbit(at, r, h, deg):
    """Where the camera stands: `deg` 0 = south of the thing, 90 = east, 180 = north, -90 = west."""
    a = math.radians(deg)
    return (at[0] + r * math.sin(a), at[1] + h, at[2] + r * math.cos(a))
def shake(f, f0, amp=.12, life=12):
    t = f - f0
    if t < 0 or t > life: return (0, 0, 0)
    k = amp * (1 - t / life) ** 2
    return (k * math.sin(t * 2.4), k * math.cos(t * 3.1), k * math.sin(t * 1.9 + 1))
