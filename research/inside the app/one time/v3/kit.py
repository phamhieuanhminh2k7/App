"""Copied from remake/camera/kit.py, with the skinned figure's twin, bursts and words of the time table."""
import json, math, os, re, sys, time, random
import numpy as np
D = "research/inside the app/one time/v3/"
for p in ("tools", "research/minecraft film/tests/skin", "research/minecraft film/tests/sets"): sys.path.insert(0, p)
import mc_film
mc_film.FILM = os.path.join(mc_film.HOME, "mod4", "run", "film")
from figure import Twin, _q
OUT = "C:/Users/Quan/mc-film/out/ot/v3"; LOG = os.path.join(mc_film.HOME, "mod4", "run", "logs", "latest.log")
TAG, G = "ot3", -60
def clamp(t, a=0.0, b=1.0): return max(a, min(b, t))
def lin(f, a, b): return clamp((f - a) / (b - a)) if b != a else float(f >= a)
def smooth(t): t = clamp(t); return t * t * (3 - 2 * t)
def ss(f, a, b): return smooth(lin(f, a, b))
def in2(f, a, b): return lin(f, a, b) ** 2
def out3(f, a, b): return 1 - (1 - lin(f, a, b)) ** 3
def pop(f, a, n=8, over=1.9):
    if f < a: return 0.0
    t = lin(f, a, a + n) - 1; return 1 + (over + 1) * t ** 3 + over * t ** 2
def keys(f, *kv):
    if f <= kv[0][0]: return kv[0][1]
    for (a, u), (b, v) in zip(kv, kv[1:]):
        if f <= b: return u + (v - u) * ss(f, a, b)
    return kv[-1][1]
def mix(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
def shake(f, at, power=.12, n=14):
    if f < at or f > at + n: return (0, 0)
    k = power * (1 - (f - at) / n) ** 2
    return (k * math.sin(f * 2.3), k * math.cos(f * 2.9))
def rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]], float)
def ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]], float)
def rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]], float)
I3 = np.eye(3)
def nbt(v): return "[" + ",".join(f"{q:.4f}f" for q in v) + "]"
def tr(t, s, R): return f"transformation:{{translation:{nbt(t)},scale:{nbt(s)},left_rotation:{nbt(_q(R))},right_rotation:[0f,0f,0f,1f]}}"

class Scene:
    def __init__(self, origin, light=(15, 0)):
        self.o, self.light, self.made, self.cmds, self.sent, self.did = np.array(origin, float), light, {}, [], {}, set()
    def _set(self, name, kind, data, extra=""):
        o = self.o; s, b = self.light
        if name not in self.made:
            self.made[name] = (f"summon {kind} {o[0]:.3f} {o[1]:.3f} {o[2]:.3f} {{Tags:[\"{TAG}\",\"{TAG}_{name}\"],view_range:6f,"
                               f"brightness:{{sky:{s},block:{b}}},{extra}{data}}}")
        if self.sent.get(name) != data:
            self.sent[name] = data; self.cmds.append(f"data merge entity @e[tag={TAG}_{name},limit=1] {{{data}}}")
    def box(self, name, block, mid, size, R=I3, props=""):
        s = np.maximum(np.array(size, float), .0005); t = np.array(mid, float) - self.o - R @ (s / 2)
        p = f",Properties:{{{props}}}".replace("Properties", "properties") if props else ""
        self._set(name, "block_display", tr(t, s, R) + f",block_state:{{id:\"minecraft:{block}\"{p}}}")
    def item(self, name, item, mid, size, R=I3, model=None):
        s = np.maximum(np.ones(3) * size, .0005)
        c = f"id:\"minecraft:stick\",components:{{\"minecraft:item_model\":\"{model}\"}}" if model else f"id:\"minecraft:{item}\""
        self._set(name, "item_display", tr(np.array(mid, float) - self.o, s, R) + f",item:{{{c},count:1}}", "item_display:\"none\",")
    def shadow(self, name, pos, r, k=.6):
        if name not in self.made:
            self.made[name] = (f"summon item_display {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f} {{Tags:[\"{TAG}\",\"{TAG}_{name}\"],view_range:6f,shadow_radius:{r:.2f}f,shadow_strength:{k:.2f}f}}")
        c = f"tp @e[tag={TAG}_{name},limit=1] {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f}"
        d = f"data merge entity @e[tag={TAG}_{name},limit=1] {{shadow_radius:{r:.2f}f,shadow_strength:{k:.2f}f}}"
        if self.sent.get(name) != c + d: self.sent[name] = c + d; self.cmds += [c, d]
    def mob(self, name, kind, pos, yaw=0, pitch=0, extra=""):
        if name not in self.made:
            self.made[name] = (f"summon {kind} {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f} {{Tags:[\"{TAG}\",\"{TAG}_{name}\"],NoAI:1b,Silent:1b,NoGravity:1b,"
                               f"Invulnerable:1b,PersistenceRequired:1b,Rotation:[{yaw:.1f}f,{pitch:.1f}f],DeathLootTable:\"minecraft:empty\"{extra}}}")
        c = f"tp @e[tag={TAG}_{name},limit=1] {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f} {yaw:.1f} {pitch:.1f}"
        if self.sent.get(name) != c: self.sent[name] = c; self.cmds.append(c)
    def once(self, key, now, cmds):
        if now and key not in self.did: self.did.add(key); self.cmds += cmds
    def take(self): c, self.cmds = self.cmds, []; return c
    def man(self, name, pos, yaw=180, face="normal", red=False, k=1.0, fat=0.0, shadow=True, only=None, **pose):
        """fat 0..1.. swells the belly. Gives the places of the hands, the head's middle and the turns."""
        P = .9375 / 16 * k; put = Twin("x", (0, 0, 0), scale=k)._parts(pos, yaw=yaw, **pose); res = {}
        for n, (at, R, size) in put.items():
            sz = np.ones(3) * size
            if fat and n == "body": sz = sz * np.array([1 + fat, 1 + fat * .12, 1 + fat * 2.0])
            if fat and "arm" in n: at = at + ry(-yaw) @ np.array([(1 if n[0] == "l" else -1) * 4 * P * fat, 0, 0])
            if fat and "leg" in n: at = at + ry(-yaw) @ np.array([(1 if n[0] == "l" else -1) * 1.2 * P * fat, 0, 0])
            m = (f"film:slab_head_{'hurt' if red else face}" if n == "head" else f"film:part_{n}" + ("_red" if red else ""))
            if only is None or n in only: self.item(f"{name}_{n}", None, at, sz, R, model=m)
            res[n] = at; res[n + "R"] = R
            if "arm" in n: res["L" if n[0] == "l" else "R"] = at + R @ np.array([0, -5.5 * P, 0])
        if shadow: self.shadow(f"{name}_sh", (pos[0], pos[1] + .02, pos[2]), .5 * k * (1 + fat * .5))
        return res
    def burst(self, name, f, at, mid, block, n=14, speed=.16, size=.14, up=.2, life=22, seed=1):
        """Bits that fly out at picture `at` and fall."""
        r = random.Random(seed)
        for i in range(n):
            a = r.uniform(0, 2 * math.pi); v = r.uniform(.4, 1) * speed; u = r.uniform(.4, 1) * up; s = size * r.uniform(.5, 1.2); t = max(0, f - at); w = r.uniform(-20, 20)
            on = 0 if f < at or t > life else 1 - (t / life) ** 3
            p = (mid[0] + math.cos(a) * v * t, max(mid[1] + u * t - .011 * t * t, G - .9), mid[2] + math.sin(a) * v * t)
            b = block if isinstance(block, str) else block[i % len(block)]
            self.box(f"{name}{i}", b, p, [s * on] * 3, ry(w * t) @ rx(w * t))
def run_pose(f, speed=.75, size=48):
    a = math.sin(f * speed) * size; return dict(ll=a, rl=-a)

FOVK = 1.1
def cam(eye, at, sy=560, fov=45, sh=(0, 0)):
    e = np.array(eye, float) + np.array([sh[0], sh[1], 0]); p = mc_film.look(tuple(e), tuple(at))
    p[4] = round(p[4] + math.degrees(math.atan((640 - sy) / 640 * math.tan(math.radians(fov * FOVK / 2)))), 3); return p, fov
def project(c, fov, p):
    v = np.array(p, float) - np.array([c[0], c[1] + 1.62, c[2]]); y, q = math.radians(c[3]), math.radians(c[4])
    f = np.array([-math.sin(y)*math.cos(q), -math.sin(q), math.cos(y)*math.cos(q)]); r = np.array([-math.cos(y), 0, -math.sin(y)]); u = np.cross(r, f)
    k = 640 / math.tan(math.radians(fov * FOVK / 2)) / (v @ f); return 360 + (v @ r) * k, 640 - (v @ u) * k

# ---------------------------------------------------------------- words
SECONDS = "research/inside the app/user/topics/3 seconds.txt"
SCRIPT = [l.strip() for l in open("research/inside the app/user/topics/3.md", encoding="utf-8").read().split("(as the Writer gave it, no note)")[1].split("##")[0].strip().splitlines() if l.strip()]
def table():
    """[[ (word, picture), ...] for each line], end picture."""
    if os.path.exists(SECONDS):
        t = open(SECONDS, encoding="utf-8").read(); out = []
        for m in re.finditer(r"Line \d+, pictures (\d+)-(\d+): (.*)", t):
            out.append([(w, int(n)) for w, n in re.findall(r"(\S+)@(\d+)", m[3])]); last = int(m[2])
        n = re.search(r"has (\d+) pictures", t); return out, int(n[1]) if n else last + 8
    f, out = 4, []
    for l in SCRIPT:
        out.append([])
        for w in l.split(): out[-1].append((w, round(f))); f += 9.4 * (.5 + len(w) / 9)
        f += 9
    return out, round(f)
T, END = table()
def W(line, k): return T[line - 1][k - 1][1]              # picture of the k-th word of a line, both from 1

WORLD = ["gamemode spectator @a", "tick unfreeze", "tick rate 20", "gamerule advance_time false", "gamerule advance_weather false", "gamerule spawn_mobs false", "weather clear", "difficulty easy"]
def gone(x): return [f"tp @e[tag={TAG}] {x} -100 0", f"kill @e[tag={TAG}]"]
def errors(mark):
    time.sleep(1.2); t = open(LOG, encoding="utf-8", errors="replace").read(); i, j = t.rfind(mark + "-A"), t.rfind(mark + "-B")
    bad = [re.sub(r"-?\d+(\.\d+)?", "#", l[11:230]) for l in t[i:j].splitlines() if re.search(r"unknown|invalid|incorrect|unable|cannot|expected|missing|no entity|not loaded|HERE|failed", l, re.I)]
    return list(dict.fromkeys(bad))[:6]
def film(shot, only=None):
    """shot: a class with a, b (first, last picture), o, light, time, prep, draw(f, sc) -> cam(...)"""
    out = OUT + ("/full" if only is None else "/try"); nums = only or list(range(shot.a, shot.b + 1)); sc = Scene(shot.o, shot.light); got = []
    for f in nums:
        c, fov = shot.draw(f, sc); got.append((f, sc.take(), c, fov))
    mark = f"ot3-{shot.__name__}-{int(time.time())}"
    fr = [{"cmd": [f"say {mark}-A"] + WORLD + [f"time set {shot.time}"] + gone(int(shot.o[0])) + shot.prep, "cam": got[0][2], "fov": got[0][3], "settle": 14},
          {"cmd": list(sc.made.values()), "settle": 4}, {"cmd": got[0][1], "settle": 26}]
    for f, cmds, c, fov in got: fr.append({"cmd": cmds, "cam": c, "fov": fov, "settle": 2 if only is None else 6, "file": f"f{f:05d}.png"})
    fr.append({"cmd": gone(int(shot.o[0])) + ["time set noon", "difficulty peaceful", f"say {mark}-B"], "settle": 2})
    t = time.time(); w = mc_film.run(fr, out, size=(720, 1280), name="ot3", game="mod4")
    print(shot.__name__, shot.a, shot.b, w, len(sc.made), "things", round(time.time() - t), "s", errors(mark) or "", flush=True)
