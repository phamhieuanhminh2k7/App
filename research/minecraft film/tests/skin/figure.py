"""The Half Slab figure: a real player body (a mannequin) with our own skin and a slab for a head that follows every nod.
Needs the pack of make_pack.py switched on in the game. Every method gives COMMANDS (a list); nothing is sent by itself.

    from figure import Fig, shoot, walk, cam
    a = Fig("skin_a", (7000.5, -60, .5), yaw=180, hold="iron_pickaxe")
    shoot("t_walk", a.summon(), [{"cmd": a.at(7000.5 + .144 * i, -60, .5, -90), "cam": c, "fov": 50} for i in range(150)])
"""
import glob, math, os, re, shutil, sys
import numpy as np
sys.path.insert(0, "tools")
import mc_film

HERE = "research/minecraft film/tests/skin/"
OUT = os.path.join(mc_film.HOME, "out", "skin")
GAME = "mod2"
X, G, Z = 7000, -60, 0


def item(name, model=None):
    """An item for a hand or the head; model = another look from a resource pack."""
    return name + (f'[item_model="{model}"]' if model else "")


class Fig:
    """tag: your own name first. head: "slab" (our slab with a face), any item name, or None. skin: a file of the pack."""
    def __init__(self, tag, pos, yaw=0, pitch=0, face="normal", hold=None, off=None, scale=1, skin="film:entity/half_slab", head="slab"):
        self.tag, self.pos, self.yaw, self.pitch, self.k = tag, tuple(pos), yaw, pitch, scale
        self.first, self.held, self.off, self.skin, self.head = face, hold, off, skin, head
        self.me = f"@e[tag={tag},limit=1]"
        self.start = (self.pos, yaw, pitch, scale)       # summon() uses these, also when it is asked for after the pictures were worked out

    def summon(self):
        (x, y, z), yaw, pitch, k = self.start
        c = [f"summon mannequin {x:.3f} {y:.3f} {z:.3f} {{Tags:[\"{self.tag}\"],Rotation:[{yaw:.1f}f,{pitch:.1f}f],hide_description:1b,"
             f"immovable:1b,Invulnerable:1b,profile:{{texture:\"{self.skin}\",model:\"wide\"}}}}"]
        if self.head == "slab": c += self.face(self.first)
        elif self.head: c += [f"item replace entity {self.me} armor.head with {self.head}"]
        if self.held: c += self.hold(self.held)
        if self.off: c += self.hold(self.off, "offhand")
        if k != 1: c += [f"attribute {self.me} minecraft:scale base set {k:.4f}"]
        return c

    def at(self, x, y, z, yaw=None, pitch=None):
        """Where he stands in this picture, and where he looks (yaw 0 south, 90 west, 180 north, -90 east; pitch + down)."""
        self.pos = (x, y, z)
        if yaw is not None: self.yaw = yaw
        if pitch is not None: self.pitch = pitch
        return [f"tp {self.me} {x:.4f} {y:.4f} {z:.4f} {self.yaw:.2f} {self.pitch:.2f}"]

    def face(self, name):                               # normal, blink, wide, angry
        return [f"item replace entity {self.me} armor.head with " + item("stick", f"film:slab_head_{name}")]

    def hold(self, what="air", hand="mainhand"):
        return [f"item replace entity {self.me} weapon.{hand} with {what}"]

    def swing(self, ticks=9, hand="mainhand"):
        return [f"swing {self.me} {hand} whack {ticks}t"]

    def pose(self, name):                               # standing, crouching, swimming, sleeping
        return [f"data merge entity {self.me} {{pose:\"{name}\"}}"]

    def scale(self, k):
        self.k = k
        return [f"attribute {self.me} minecraft:scale base set {k:.4f}"]

    def arms_out(self, seen=False):
        """Both arms held forward, as if carrying: a loaded crossbow that is not drawn (seen=True draws it)."""
        c = "crossbow[charged_projectiles=[{id:\"minecraft:arrow\"}]" + ("" if seen else ',item_model="film:nothing"') + "]"
        return [f"item replace entity {self.me} weapon.mainhand with {c}"]

    def ride(self, seat):                               # seat: the tag of a boat, a minecart ...; ride(None) = get up
        return [f"ride {self.me} mount @e[tag={seat},limit=1]"] if seat else [f"ride {self.me} dismount"]


# ------------------------------------------------------------------ the twin, for stunts
def _r(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis], float)


def _q(m):
    """A turning as the four numbers the game wants."""
    k = np.array([[m[0,0]-m[1,1]-m[2,2], 0, 0, 0], [m[1,0]+m[0,1], m[1,1]-m[0,0]-m[2,2], 0, 0],
                  [m[2,0]+m[0,2], m[2,1]+m[1,2], m[2,2]-m[0,0]-m[1,1], 0], [m[2,1]-m[1,2], m[0,2]-m[2,0], m[1,0]-m[0,1], m[0,0]+m[1,1]+m[2,2]]])
    return np.linalg.eigh(k)[1][:, -1]


class Twin:
    """The same figure in six item displays, same skin, same size: any angle of any limb. Feet at `pos`, turned round `mid` (blocks
    above the feet). Angles in degrees: la ra ll rl = left/right arm/leg forward, lo ro = arms outward, lean = body forward from the
    hip, hy hp = head turn / nod, tilt = the whole figure forward, side = sideways."""
    def __init__(self, tag, at, face="normal", hold=None, scale=1):
        self.tag, self.o, self.k, self.hold = tag, np.array(at, float), scale, hold
        self.items = {p: f"film:part_{p}" for p in ("body", "right_arm", "left_arm", "right_leg", "left_leg")}
        self.items["head"] = f"film:slab_head_{face}"

    def _parts(self, pos, yaw=0, la=0, ra=0, lo=0, ro=0, ll=0, rl=0, lean=0, hy=0, hp=0, tilt=0, side=0, mid=.9):
        P = .9375 / 16 * self.k; W = _r("y", -yaw) @ _r("x", tilt) @ _r("z", side); v = lambda *a: np.array(a, float) * P
        m = np.array([0, mid * self.k, 0]); root = np.array(pos, float) + m; put = {}
        def add(n, at, R, size=.9375 * self.k): put[n] = (root + W @ (at - m), W @ R, size)
        B = _r("x", lean); hip = v(0, 12, 0)
        add("body", hip + B @ v(0, 6, 0), B)
        for s, n, a, out in ((1, "left_arm", la, lo), (-1, "right_arm", ra, ro)):
            R = B @ _r("x", -a) @ _r("z", s * out); sh = hip + B @ v(5 * s, 10, 0)
            add(n, sh + R @ v(s, -4, 0), R)
            if s < 0 and self.hold: add("hold", sh + R @ (np.array([-1 / 16, -.625, .125]) * .9375 * self.k), R @ _r("x", 90))
        for s, n, a in ((1, "left_leg", ll), (-1, "right_leg", rl)):
            R = _r("x", -a); add(n, v(1.9 * s, 12, 0) + R @ v(0, -6, 0), R)
        H = B @ _r("y", -hy) @ _r("x", hp)
        add("head", hip + B @ v(0, 12, 0) + H @ v(0, 4, 0), H, .625 * .9375 * self.k)
        return put

    def _tr(self, at, R, size):
        f = lambda a: "[" + ",".join(f"{q:.4f}f" for q in a) + "]"
        return f"transformation:{{translation:{f(at - self.o)},scale:{f([size] * 3)},left_rotation:{f(_q(R))},right_rotation:[0f,0f,0f,1f]}}"

    def summon(self, pos, **pose):
        c = []
        for n, p in self._parts(pos, **pose).items():
            it, ctx = (f"id:\"minecraft:{self.hold}\"", "thirdperson_righthand") if n == "hold" else (f"id:\"minecraft:stick\",components:{{\"minecraft:item_model\":\"{self.items[n]}\"}}", "none")
            c.append(f"summon item_display {self.o[0]:.3f} {self.o[1]:.3f} {self.o[2]:.3f} {{Tags:[\"{self.tag}\",\"{self.tag}_{n}\"],view_range:4f,item:{{{it},count:1}},item_display:\"{ctx}\",{self._tr(*p)}}}")
        return c

    def at(self, pos, **pose):
        return [f"data merge entity @e[tag={self.tag}_{n},limit=1] {{{self._tr(*p)}}}" for n, p in self._parts(pos, **pose).items()]

    def face(self, name):
        return [f"item replace entity @e[tag={self.tag}_head,limit=1] contents with " + item("stick", f"film:slab_head_{name}")]

    def kill(self): return [f"kill @e[tag={self.tag}]"]


def smooth(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)


def walk(a, b, n, slow=8, y=G):
    """n places from a to b (x, z): even steps, the first and last `slow` steps shorter. Gives (x, y, z, yaw)."""
    w = [min(1, (i + 1) / slow, (n - i) / slow) if slow else 1 for i in range(n - 1)]
    s, at, out = sum(w), 0, []
    yaw = math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))
    for i in range(n):
        t = at / s
        out.append((a[0] + (b[0] - a[0]) * t, y, a[1] + (b[1] - a[1]) * t, yaw))
        if i < n - 1: at += w[i]
    return out


def turn(fig, yaw, n=14, step=.06):
    """n pictures in which he turns to `yaw` WITH his body: he shuffles forward `step` a picture (about .8 blocks in all).
    Turned on the spot, only the head goes; the body stays up to 50 degrees behind."""
    out, a = [], fig.yaw; d = (yaw - a + 180) % 360 - 180; r = math.radians(yaw)
    for i in range(n):
        x, y, z = fig.pos
        out.append(fig.at(x - math.sin(r) * step, y, z + math.cos(r) * step, a + d * smooth((i + 1) / n)))
    return out


def cam(eye, at): return mc_film.look(eye, at)


START = ["tick unfreeze", "tick rate 20", "gamemode spectator @a", "time set 6000", "weather clear", "gamerule spawn_mobs false",
         "gamerule advance_time false", "gamerule advance_weather false"]
KILL = [f"execute positioned {X} {G} {Z} run kill @e[type=!player,distance=..120]"]


def stage(floor="grass_block", wall="spruce_planks"):
    c = KILL + [f"fill {X-24} {G} {Z-20} {X+24} {G+14} {Z+20} air", f"fill {X-24} {G-1} {Z-20} {X+24} {G-1} {Z+20} {floor}"]
    if wall: c += [f"fill {X-24} {G} {Z+6} {X+24} {G+5} {Z+6} {wall}", f"fill {X-24} {G} {Z+6} {X+24} {G} {Z+6} cobblestone"]
    return c


def shoot(name, build, pics, picks=None, clip=True, floor="grass_block", wall="spruce_planks", fps=30, wait=40):
    """build: commands before filming. pics: one dict a picture (cmd, cam, fov). One game tick a picture (see the walk recipe)."""
    out = os.path.join(OUT, name); shutil.rmtree(out, ignore_errors=True)
    log = os.path.join(mc_film.HOME, GAME, "run", "logs", "latest.log"); at = os.path.getsize(log)
    fr = [{"cmd": START, "cam": pics[0]["cam"], "fov": pics[0].get("fov", 60), "settle": 60}, {"cmd": stage(floor, wall), "settle": 30},
          {"cmd": build, "settle": wait}, {"cmd": ["tick freeze"], "settle": 6}]
    # eight steps without a picture on the first place, so that everything stands still and in place at picture 1
    fr += [{"cmd": pics[0].get("cmd", []) + ["tick step 1"], "settle": 4}] * 8
    for i, p in enumerate(pics):
        f = {"cmd": p.get("cmd", []) + ["tick step 1"], "settle": 4, "file": f"f{i + 1:05d}.png"}
        for k in ("cam", "fov"):
            if k in p: f[k] = p[k]
        fr.append(f)
    fr.append({"cmd": ["tick unfreeze", "tick rate 20", "time set noon"] + KILL, "settle": 5})
    print(name, mc_film.run(fr, out, size=(720, 1280), name="skin", game=GAME), flush=True)
    seen = {}
    with open(log, encoding="utf-8", errors="replace") as f:
        f.seek(at)
        for l in f:
            if re.search(r"error|unknown|invalid|incorrect|unable|cannot|can't|expected|missing|no entity|not loaded|HERE|failed|WARN", l, re.I):
                l = re.sub(r"-?\d+(\.\d+)?", "#", l[11:]).strip(); seen[l] = seen.get(l, 0) + 1
    for l, n in list(seen.items())[:12]: print(f"  {n:4d} {l[:300]}")
    n = len(glob.glob(os.path.join(out, "f*.png")))
    if clip: mc_film.video(out, HERE + name + ".mp4", fps)
    picks = picks or [1 + round(i * (n - 1) / 6) for i in range(7)]
    mc_film.sheet(out, HERE + name + " sheet.png", picks)
    os.makedirs(OUT + "/sheets", exist_ok=True)
    shutil.copy(HERE + name + " sheet.png", OUT + "/sheets/" + name + ".png")
    return out
