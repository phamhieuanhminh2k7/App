"""story data -> film job (tools/mc_film.py form) and the code checks. No model, no picture."""
import json, math, re, sys, colorsys
sys.path.insert(0, "tools")
import mc_film

FPS, DUR = 30, 20.0
N = int(FPS * DUR)
IDS = ["pip", "mara", "jonas", "hale"]
BLOCKS = set("""air stone cobblestone mossy_cobblestone stone_bricks bricks smooth_stone andesite polished_andesite diorite polished_diorite granite polished_granite
oak_planks spruce_planks birch_planks dark_oak_planks jungle_planks acacia_planks oak_log spruce_log dark_oak_log stripped_oak_log stripped_spruce_log glass glass_pane white_stained_glass
black_stained_glass white_wool red_wool black_wool gray_wool light_gray_wool blue_wool green_wool brown_wool yellow_wool white_concrete gray_concrete light_gray_concrete black_concrete red_concrete brown_concrete
green_concrete blue_concrete yellow_concrete white_terracotta terracotta brown_terracotta red_terracotta gray_terracotta orange_terracotta sandstone smooth_sandstone cut_sandstone quartz_block smooth_quartz quartz_pillar
dirt coarse_dirt dirt_path grass_block gravel sand iron_bars iron_block gold_block oak_fence spruce_fence dark_oak_fence lantern torch barrel crafting_table bookshelf chest hay_block
oak_slab spruce_slab dark_oak_slab stone_slab smooth_stone_slab stone_brick_slab brick_slab oak_stairs spruce_stairs dark_oak_stairs brick_stairs stone_brick_stairs cobblestone_stairs oak_door dark_oak_door iron_door
deepslate_bricks polished_deepslate mud_bricks packed_mud calcite tuff_bricks nether_bricks copper_block flower_pot""".split())
NOT_FULL = ("lantern", "torch", "flower_pot", "air")


def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool)


class Faults(list):
    def add(self, topic, code, subject, detail):
        if not any(f[:3] == (topic, code, subject) for f in self): self.append((topic, code, subject, detail))


def parse_json(text):
    """the first {...} of an answer"""
    t = re.sub(r"^```\w*|```$", "", text.strip(), flags=re.M)
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < 0: raise ValueError("no JSON in the answer")
    body = re.sub(r"^\s*//.*$", "", t[a:b + 1], flags=re.M)
    return json.loads(body)


def colour_name(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hu, s, v = colorsys.rgb_to_hsv(r, g, b); hu *= 360
    if v < .22: return {"black"}
    if s < .15: return {"white"} if v > .8 else {"grey", "gray"}
    if hu < 15 or hu >= 345: return {"red"} if v > .35 else {"red", "brown"}
    if hu < 45: return {"brown"} if v < .7 else {"orange", "brown", "tan"}
    if hu < 70: return {"yellow"} if v > .6 else {"brown", "olive"}
    if hu < 170: return {"green"}
    if hu < 260: return {"blue", "navy"}
    return {"purple", "pink"}


COLOURS = ["red", "green", "blue", "navy", "black", "white", "grey", "gray", "brown", "yellow", "purple", "orange"]


class World:
    def __init__(self): self.c = {}
    def solid(self, x, y, z):
        if (x, y, z) in self.c: return self.c[(x, y, z)] not in NOT_FULL
        return y <= -61
    def do(self, cmd, faults=None, who="set"):
        def bad(code, d):
            if faults is not None: faults.add(who, code, cmd[:60], d)
        p = cmd.split()
        if not p: return
        if p[0] in ("fill", "setblock"):
            n = 6 if p[0] == "fill" else 3
            try: v = [int(a) for a in p[1:1 + n]]; block = p[1 + n]
            except Exception: return bad("command", "cannot read it (whole numbers, then one block id): " + cmd)
            name = block.split("[")[0].split("{")[0].replace("minecraft:", "")
            if name not in BLOCKS: return bad("block-unknown", "unknown block id " + block)
            x1, y1, z1 = v[:3]; x2, y2, z2 = v[3:] if n == 6 else v[:3]
            xs, ys, zs = (range(min(a, b), max(a, b) + 1) for a, b in ((x1, x2), (y1, y2), (z1, z2)))
            if len(xs) * len(ys) * len(zs) > 32768: return bad("fill-too-big", cmd)
            if min(xs) < 2980 or max(xs) > 3020 or min(zs) < -20 or max(zs) > 25 or min(ys) < -61 or max(ys) > -40: return bad("outside-plot", cmd)
            for x in xs:
                for y in ys:
                    for z in zs: self.c[(x, y, z)] = name
        elif cmd.startswith("summon text_display ") or cmd.startswith("summon block_display "):
            if cmd.count("{") != cmd.count("}"): bad("command", "brackets do not close: " + cmd)
            try: [float(a) for a in p[2:5]]
            except Exception: bad("command", "no position: " + cmd)
        else:
            bad("command-kind", "command not of an allowed kind: " + cmd[:80])


def yaw_to(a, b): return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))
def adiff(a, b): return abs((a - b + 180) % 360 - 180)


class Story:
    def __init__(self, d, faults):
        f = self.f = faults
        self.d = d
        for k, topic in (("characters", "skin"), ("door", "set"), ("sets", "set"), ("lines", "words"), ("actors", "move"), ("shots", "camera")):
            if not d.get(k): f.add(topic, "missing", k, f'the key "{k}" is missing or empty')
        self.world = World()
        for c in d.get("sets") or []:
            if isinstance(c, str): self.world.do(c, f)
            else: f.add("set", "command", str(c)[:40], "a set command must be a text")
        self.events = []
        for e in d.get("events") or []:
            if isinstance(e, dict) and num(e.get("t")) and isinstance(e.get("cmd"), str) and 0 <= e["t"] < DUR: self.events.append((e["t"], e["cmd"]))
            else: f.add("set", "event", str(e)[:40], "an event needs t (0..20) and cmd")
        self.actors = {}
        for a in d.get("actors") or []:
            try:
                i = a["id"]
                if i not in IDS: f.add("move", "unknown-id", str(i), f"actor {i} is not one of {IDS}"); continue
                at = [float(a["at"][0]), float(a["at"][1])]
                moves = sorted(((float(m["t0"]), float(m["t1"]), [float(m["to"][0]), float(m["to"][1])]) for m in a.get("moves") or []), key=lambda m: m[0])
                self.actors[i] = {"at": at, "yaw": float(a.get("yaw", 0)), "moves": moves, "looks": a.get("looks") or [], "acts": a.get("acts") or []}
            except Exception as ex:
                f.add("move", "bad-actor", str(a.get("id") if isinstance(a, dict) else a)[:20], f"cannot read this actor: {ex!r}")
        for i in IDS:
            if d.get("actors") and i not in self.actors: f.add("move", "actor-missing", i, f"{i} has no entry in actors")
        prev = None
        for i, a in self.actors.items():
            p, end = a["at"], 0
            for t0, t1, to in a["moves"]:
                if not (0 <= t0 < t1 <= DUR): f.add("move", "move-time", i, f"{i}: a move from {t0} to {t1} is not inside 0..20")
                if t0 < end - 1e-6: f.add("move", "moves-overlap", i, f"{i}: two moves overlap at second {t0}")
                sp = math.dist(p, to) / max(t1 - t0, 1e-3)
                if sp > 4.35: f.add("move", "too-fast", i, f"{i}: {math.dist(p, to):.1f} blocks in {t1 - t0:.1f} s = {sp:.1f} blocks a second (at most 4.3)")
                if math.dist(p, to) > .3 and sp < .9: f.add("move", "too-slow", i, f"{i}: slides at {sp:.1f} blocks a second (at least 1)")
                p, end = to, t1
        # per frame
        self.pos = {i: [] for i in self.actors}; self.yaw = {i: [] for i in self.actors}; self.moving = {i: [] for i in self.actors}
        for i, a in self.actors.items():
            p, m = list(a["at"]), 0
            for k in range(N):
                t = k / FPS; q = list(p); mv = False
                start = a["at"]
                for t0, t1, to in a["moves"]:
                    if t >= t1: q = to; start = to
                    elif t >= t0:
                        u = (t - t0) / max(t1 - t0, 1e-3); q = [start[0] + (to[0] - start[0]) * u, start[1] + (to[1] - start[1]) * u]; mv = math.dist(start, to) > .05; break
                    else: break
                self.pos[i].append(q); self.moving[i].append(mv)
        for i, a in self.actors.items():
            yaw = a["yaw"]; looks = [x for x in a["looks"] if isinstance(x, dict) and num(x.get("t"))]
            done = set()
            for k in range(N):
                t = k / FPS
                if self.moving[i][k] and k + 1 < N and math.dist(self.pos[i][k], self.pos[i][k + 1]) > 1e-4: yaw = yaw_to(self.pos[i][k], self.pos[i][k + 1])
                for n, lk in enumerate(looks):
                    if n not in done and t >= lk["t"]:
                        done.add(n)
                        if "yaw" in lk and num(lk["yaw"]): yaw = lk["yaw"]
                        elif lk.get("at") in self.actors: yaw = yaw_to(self.pos[i][k], self.pos[lk["at"]][k])
                        elif isinstance(lk.get("at"), list): yaw = yaw_to(self.pos[i][k], [lk["at"][0], lk["at"][-1]])
                        else: f.add("move", "look", i, f"{i}: a look needs at (a character id) or yaw")
                self.yaw[i].append(yaw)
        # shots
        self.shots = []
        for n, s in enumerate(d.get("shots") or []):
            try:
                sh = {"t0": float(s["t0"]), "t1": float(s["t1"]), "from": [float(v) for v in s["from"][:3]], "to": [float(v) for v in s["to"][:3]] if s.get("to") else None,
                      "look": s["look"], "fov": int(round(float(s.get("fov", 60))))}
                if len(sh["from"]) != 3: raise ValueError("from needs x, y, z")
                if not (sh["look"] in IDS or (isinstance(sh["look"], list) and len(sh["look"]) == 3)): raise ValueError("look is a character id or [x,y,z]")
                self.shots.append(sh)
            except Exception as ex: f.add("camera", "bad-shot", str(n + 1), f"shot {n + 1} cannot be read: {ex}")
        self.shots.sort(key=lambda s: s["t0"])

    def world_at(self):
        w = World(); w.c = dict(self.world.c); ev = sorted(self.events)
        j = 0
        for k in range(N):
            while j < len(ev) and ev[j][0] <= k / FPS: w.do(ev[j][1], self.f); j += 1
            yield k, w

    def cam(self, k):
        t = k / FPS
        for s in self.shots:
            if s["t0"] - 1e-6 <= t < s["t1"] - 1e-6: break
        else: return None
        u = (t - s["t0"]) / max(s["t1"] - s["t0"], 1e-3); u = u * u * (3 - 2 * u)
        eye = s["from"] if not s["to"] else [a + (b - a) * u for a, b in zip(s["from"], s["to"])]
        lk = s["look"]
        if isinstance(lk, str):
            if lk not in self.pos: return None
            p = self.pos[lk][k]; lk = [p[0], -60 + 1.2, p[1]]
        return eye, [float(v) for v in lk], s["fov"], self.shots.index(s)


def project(eye, at, fov, pt):
    """-> (sx, sy) as parts of the picture (0..1, 0..1), or None behind the camera"""
    dx, dy, dz = (at[i] - eye[i] for i in range(3))
    yaw = math.atan2(-dx, dz); pitch = -math.atan2(dy, math.hypot(dx, dz))
    fwd = (-math.sin(yaw) * math.cos(pitch), -math.sin(pitch), math.cos(yaw) * math.cos(pitch))
    right = (-math.cos(yaw), 0, -math.sin(yaw))
    up = (right[1] * fwd[2] - right[2] * fwd[1], right[2] * fwd[0] - right[0] * fwd[2], right[0] * fwd[1] - right[1] * fwd[0])
    r = [pt[i] - eye[i] for i in range(3)]
    z = sum(a * b for a, b in zip(r, fwd))
    if z < .3: return None
    tv = math.tan(math.radians(min(fov * 1.1, 150)) / 2); th = tv * 720 / 1280
    return .5 + sum(a * b for a, b in zip(r, right)) / z / th / 2, .5 - sum(a * b for a, b in zip(r, up)) / z / tv / 2


def hidden(w, eye, pt):
    n = int(math.dist(eye, pt) / .2) + 1
    for i in range(1, n):
        u = i / n
        c = tuple(math.floor(eye[j] + (pt[j] - eye[j]) * u) for j in range(3))
        if w.solid(*c) and w.c.get(c, "") not in ("glass", "glass_pane", "iron_bars", "oak_fence", "dark_oak_fence", "spruce_fence"): return True
    return False


def check(d):
    """-> Faults [(topic, code, subject, detail)]"""
    f = Faults()
    if not isinstance(d, dict): f.add("format", "not-json", "", "not a JSON object"); return f
    try: _check(d, f)
    except Exception as ex:
        f.add("format", "crash", type(ex).__name__, f"the timeline could not be stepped through: {ex!r}")
    return f


def _check(d, f):
    s = Story(d, f)
    # skins
    chars = {c.get("id"): c for c in d.get("characters") or [] if isinstance(c, dict)}
    for i in IDS:
        sk = (chars.get(i) or {}).get("skin") or {}
        if not sk: f.add("skin", "no-skin", i, f"{i} has no skin description"); continue
        for k in ("skin_colour", "hair_colour", "eye_colour", "top_colour", "legs_colour", "shoes_colour"):
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(sk.get(k, ""))): f.add("skin", "colour", i + " " + k, f"{i}: {k} is not a #rrggbb colour")
        for k, n in (("hair_style", 2), ("top_detail", 5), ("mark", 3)):
            if len(str(sk.get(k, "")).split()) < n: f.add("skin", "vague", i + " " + k, f"{i}: {k} is too short to paint from")
    def rgb(h): return [int(h[x:x + 2], 16) for x in (1, 3, 5)]
    ok = [(i, chars[i]["skin"]) for i in IDS if i in chars and re.fullmatch(r"#[0-9a-fA-F]{6}", str(chars[i].get("skin", {}).get("top_colour", "")))]
    for a in range(len(ok)):
        for b in range(a + 1, len(ok)):
            if math.dist(rgb(ok[a][1]["top_colour"]), rgb(ok[b][1]["top_colour"])) < 50:
                f.add("skin", "alike", ok[a][0] + "+" + ok[b][0], f"{ok[a][0]} and {ok[b][0]} wear almost the same colour {ok[a][1]['top_colour']}: not told apart")
    # sets and door
    door = d.get("door") or {}
    try: dx = [int(v) for v in door["x"]]; dz = int(door["z"])
    except Exception:
        dx = dz = None
        if door: f.add("set", "door", "format", 'door must be {"x":[a,b],"z":c}')
    if dx:
        cells = [(x, y, dz) for x in dx for y in (-60, -59)]
        if any(s.world.solid(*c) for c in cells): f.add("set", "door-shut", "", f"the doorway blocks x={dx}, y=-60..-59, z={dz} are not empty at the start")
        if not (s.world.solid(min(dx) - 1, -60, dz) and s.world.solid(max(dx) + 1, -60, dz)): f.add("set", "no-wall", "", f"there is no wall left and right of the doorway at z={dz}")
        if len(set(dx)) != 2 or max(dx) - min(dx) != 1: f.add("set", "door", "width", "the doorway must be two blocks next to each other")
    if not any("HALE" in c.upper() and "text_display" in c for c in d.get("sets") or [] if isinstance(c, str)): f.add("set", "no-sign", "", "no text_display sign with HALE BANK")
    # lines
    lines = []
    for n, l in enumerate(d.get("lines") or []):
        try: lines.append((float(l["t0"]), float(l["t1"]), str(l["text"]), [a for a in l["about"]], n + 1))
        except Exception: f.add("words", "bad-line", str(n + 1), f"line {n + 1} needs t0, t1, text, about")
    lines.sort()
    if d.get("lines") and not 5 <= len(lines) <= 7: f.add("words", "count", "", f"{len(lines)} narrator lines, the order says 5 to 7")
    end, coloured = 0, 0
    for t0, t1, text, about, n in lines:
        if not (0 <= t0 < t1 <= DUR): f.add("words", "time", str(n), f"line {n} ({t0}-{t1}) is not inside 0..20")
        if t0 < end - 1e-6: f.add("words", "overlap", str(n), f"line {n} starts at {t0} before the line before it ends")
        end = t1
        w = len(text.split())
        if w > 2.6 * (t1 - t0) + .5: f.add("words", "too-many-words", str(n), f"line {n}: {w} words in {t1 - t0:.1f} s")
        if any(a not in IDS for a in about): f.add("words", "about", str(n), f"line {n}: about has an unknown id")
        said = [c for c in COLOURS if re.search(rf"\b{c}\b", text.lower())]
        worn = set()
        for a in about:
            sk = (chars.get(a) or {}).get("skin") or {}
            for k in ("top_colour", "legs_colour", "hair_colour", "shoes_colour"):
                if re.fullmatch(r"#[0-9a-fA-F]{6}", str(sk.get(k, ""))): worn |= colour_name(sk[k])
        if said:
            coloured += 1
            for c in said:
                if worn and c not in worn: f.add("words", "colour-untrue", str(n), f'line {n} "{text}" says {c}, but {about} wear {sorted(worn)}')
        acts = []
        for a in about:
            if a not in s.actors: continue
            acts += [a for k in range(int(t0 * FPS), min(N, int((t1 + .3) * FPS))) if s.moving[a][k]][:1]
            acts += [a for x in s.actors[a]["looks"] + s.actors[a]["acts"] if isinstance(x, dict) and num(x.get("t")) and t0 - .3 <= x["t"] <= t1 + .3]
        world = any(t0 - .5 <= t <= t1 + .5 for t, _ in s.events)
        if not acts and not world: f.add("move", "nothing-happens", str(n), f'during line {n} ({t0}-{t1}) "{text}" nobody it speaks of ({about}) moves, turns or acts')
        if re.search(r"\b(walks?|runs?|hurries|hurried|rushes|rushed|comes|came|steps out|walked|ran)\b", text.lower()):
            if not any(a in s.actors and any(s.moving[a][k] for k in range(max(0, int((t0 - .5) * FPS)), min(N, int((t1 + .5) * FPS)))) for a in about):
                f.add("move", "walk-said-not-seen", str(n), f'line {n} "{text}" speaks of walking/running, but {about} stand still from {t0} to {t1}')
        if re.search(r"\b(shut|shuts|close[sd]?|closing|lock(s|ed)?|bars?|barred|slam)\b", text.lower()) and re.search(r"door|bank", text.lower()) and not any(t0 - 1.5 <= t <= t1 + 1.5 for t, _ in s.events):
            f.add("move", "shut-said-not-seen", str(n), f'line {n} says the door is shut, but no block changes near second {t0}-{t1}')
    if lines and coloured < 2: f.add("words", "no-colour", "", "fewer than two lines call somebody by the colour he wears")
    # bodies in the world
    worlds_final = None
    close = {}
    for k, w in s.world_at():
        worlds_final = w
        for i in s.actors:
            x, z = s.pos[i][k]
            if not (2985 <= x <= 3016 and -15 <= z <= 21): f.add("move", "outside", i, f"{i} is outside the plot at second {k / FPS:.1f}: ({x:.1f},{z:.1f})")
            for cx in (math.floor(x - .28), math.floor(x + .28)):
                for cz in (math.floor(z - .28), math.floor(z + .28)):
                    for y in (-60, -59):
                        if w.solid(cx, y, cz): f.add("move", "in-block", i, f"{i} is inside a block ({w.c.get((cx, y, cz))} at {cx},{y},{cz}) at second {k / FPS:.1f}, standing at ({x:.1f},{z:.1f})")
                    if not w.solid(cx, -61, cz): f.add("move", "no-floor", i, f"{i} has no floor at second {k / FPS:.1f}")
        ids = list(s.actors)
        for a in range(len(ids)):
            for b in range(a + 1, len(ids)):
                if math.dist(s.pos[ids[a]][k], s.pos[ids[b]][k]) < .8: f.add("move", "in-each-other", ids[a] + "+" + ids[b], f"{ids[a]} and {ids[b]} stand in each other at second {k / FPS:.1f}")
    # beats
    if len(s.actors) == 4 and dx:
        P, m, j, h = (s.pos[i] for i in IDS)
        mid = [min(dx) + 1, dz + .5]
        side = 1 if m[0][1] > mid[1] else -1          # which side of the wall is the street
        out = lambda p: (p[1] - mid[1]) * side
        k1 = next((k for k in range(int(6.5 * FPS)) if math.dist(P[k], m[k]) <= 1.8), None)
        if k1 is None: f.add("move", "beat1", "pip", "beat 1: Pip does not come up to Mara (within 1.8 blocks) in the first 6.5 seconds")
        else:
            if math.dist(P[0], m[0]) < 3: f.add("move", "beat1-there", "pip", "beat 1: Pip is already beside Mara at second 0, he must walk up to her")
            if not any(adiff(s.yaw["mara"][k], yaw_to(m[k], P[k])) < 50 for k in range(k1, min(N, k1 + int(2.5 * FPS)))): f.add("move", "beat1-turn", "mara", "beat 1: Mara does not turn to Pip when he reaches her")
        k2 = next((k for k in range(N) if math.dist(m[k], mid) <= 2.2 and out(m[k]) > .3), None)
        if k2 is None or math.dist(m[0], mid) < 4: f.add("move", "beat2", "mara", f"beat 2: Mara must start away from the door (4+ blocks) and walk to just outside it (door middle is x={mid[0]}, z={mid[1]})")
        kq = next((k for k in range(N) if k2 is not None and k >= k2 and not s.moving["jonas"][k] and math.dist(j[k], m[k]) <= 3 and math.dist(j[k], mid) > math.dist(m[k], mid) + .5), None)
        if kq is None or math.dist(j[0], mid) < 5: f.add("move", "beat3", "jonas", "beat 3: Jonas must start away (5+ blocks) and come to queue behind Mara: within 3 blocks of her, farther from the door than she")
        if out(h[0]) > -.3: f.add("move", "beat4-inside", "hale", f"beat 4: Hale must be inside the bank at second 0 (the other side of the wall z={dz} from the street)")
        ko = next((k for k in range(N) if out(h[k]) > .6 and not s.moving["hale"][k]), None)
        if ko is None: f.add("move", "beat4", "hale", "beat 4: Hale never comes out through the doorway and stands outside")
        else:
            if ko and kq and ko < kq - FPS: f.add("move", "beat4-early", "hale", "beat 4: Hale stands outside before Jonas is queueing")
            if not any(adiff(s.yaw["hale"][k], yaw_to(h[k], m[k])) < 60 for k in range(ko, min(N, ko + 3 * FPS))): f.add("move", "beat4-face", "hale", "beat 4: Hale outside does not face Mara and Jonas")
        if out(h[N - 1]) > -.3: f.add("move", "beat5", "hale", "beat 5: Hale is not back inside at the end")
        if not all(worlds_final.solid(x, y, dz) for x in dx for y in (-60, -59)): f.add("set", "beat5-shut", "", "beat 5: the doorway is not filled with blocks at the end (an event must fill all four doorway blocks)")
        for i in ("pip", "mara", "jonas"):
            if out(s.pos[i][N - 1]) < -.3: f.add("move", "inside", i, f"{i} ends up inside the bank")
    # camera
    if d.get("shots"):
        if len(s.shots) < 5: f.add("camera", "few-shots", "", f"{len(s.shots)} shots, at least 5")
        t = 0
        for n, sh in enumerate(s.shots):
            if abs(sh["t0"] - t) > .04: f.add("camera", "hole", str(n + 1), f"shot {n + 1} starts at {sh['t0']}, the one before ends at {t}")
            t = sh["t1"]
            if not 30 <= sh["fov"] <= 90: f.add("camera", "fov", str(n + 1), "fov outside 30..90")
        if abs(t - DUR) > .04: f.add("camera", "hole", "end", f"the shots end at {t}, not 20")
    stats = {}
    for k, w in s.world_at():
        c = s.cam(k)
        if not c: continue
        eye, at, fov, n = c
        if w.solid(*(math.floor(v) for v in eye)): f.add("camera", "in-block", str(n + 1), f"shot {n + 1}: the camera is inside a block at second {k / FPS:.1f}, at {[round(v, 1) for v in eye]}")
        line = next((l for l in lines if l[0] <= k / FPS < l[1]), None)
        if not line: continue
        for a in line[3]:
            if a not in s.pos: continue
            x, z = s.pos[a][k]
            st = stats.setdefault((line[4], a), {"n": 0, "seen": 0, "small": 0, "sub": 0, "why": {}})
            st["n"] += 1
            head, chest = (x, -60 + 1.6, z), (x, -60 + 1.0, z)
            ph, pc = project(eye, at, fov, head), project(eye, at, fov, chest)
            why = None
            if not (ph and pc and .03 < ph[0] < .97 and .02 < ph[1] < .9 and .0 < pc[0] < 1 and pc[1] < .98): why = f"out of the picture (shot {n + 1})"
            elif hidden(w, eye, head): why = f"hidden behind a block (shot {n + 1})"
            if why: st["why"][why] = st["why"].get(why, 0) + 1; continue
            st["seen"] += 1
            tv = math.tan(math.radians(fov * 1.1) / 2)
            if 1.8 / math.dist(eye, chest) / (2 * tv) < .11: st["small"] += 1
            if .555 < ph[1] < .66: st["sub"] += 1
    for (n, a), st in stats.items():
        if st["seen"] < .6 * st["n"]:
            why = max(st["why"], key=st["why"].get) if st["why"] else ""
            f.add("camera", "not-seen", f"line{n} {a}", f"line {n} speaks of {a}, who is seen only {100 * st['seen'] // st['n']}% of that line: {why}")
        elif st["small"] > .5 * st["seen"]: f.add("camera", "too-small", f"line{n} {a}", f"line {n}: {a} is too small in the picture (camera too far)")
        elif st["sub"] > .6 * st["seen"]: f.add("camera", "under-subtitle", f"line{n} {a}", f"line {n}: {a}'s face lies under the subtitles")


def where(s, i, t):
    k = min(N - 1, int(t * FPS)); p = s.pos[i][k]; return f"({p[0]:.1f},{p[1]:.1f}) yaw {s.yaw[i][k]:.0f}"


def job(d):
    """the film job: frames as tools/mc_film.py takes them"""
    f = Faults(); s = Story(d, f)
    tags = {i: "hb_" + i for i in s.actors}
    start = ["tick unfreeze", "tick rate 20", "gamemode spectator @a", "gamerule spawn_mobs false", "gamerule advance_time false", "gamerule advance_weather false",
             "weather clear", "time set 6000", "kill @e[tag=hb]", "fill 2980 -60 -20 3020 -48 25 minecraft:air"]
    build = list(d.get("sets") or [])
    build += [c.replace("{", '{Tags:["hb"],', 1) for c in build if c.startswith("summon")]
    build = [c for c in build if not (c.startswith("summon") and 'Tags:["hb"]' not in c)]
    summon = []
    for i in s.actors:
        x, z = s.pos[i][0]
        summon.append(f'summon mannequin {x:.3f} -60.000 {z:.3f} {{Tags:["hb","{tags[i]}"],Rotation:[{s.yaw[i][0]:.1f}f,0f],hide_description:1b,immovable:1b,Invulnerable:1b,profile:{{texture:"film:entity/{i}",model:"wide"}}}}')
    frames, last, ev = [], None, sorted(s.events)
    j = 0
    for k in range(N):
        t = k / FPS; c = s.cam(k)
        cmds = []
        while j < len(ev) and ev[j][0] <= t: cmds.append(ev[j][1]); j += 1
        for i in s.actors:
            if k == 0 or s.pos[i][k] != s.pos[i][k - 1] or s.yaw[i][k] != s.yaw[i][k - 1]:
                x, z = s.pos[i][k]; cmds.append(f"tp @e[tag={tags[i]},limit=1] {x:.3f} -60.000 {z:.3f} {s.yaw[i][k]:.1f} 0")
            for a in s.actors[i]["acts"]:
                if isinstance(a, dict) and num(a.get("t")) and int(a["t"] * FPS) == k:
                    if a.get("do") == "swing": cmds.append(f"swing @e[tag={tags[i]},limit=1] mainhand whack 9t")
                    else: cmds.append(f'data merge entity @e[tag={tags[i]},limit=1] {{pose:"{"crouching" if a.get("do") == "crouch" else "standing"}"}}')
        if c: last = c
        eye, at, fov, _ = last or ([3000, -57, -12], [3000, -59, 8], 60, 0)
        frames.append({"cmd": cmds + ["tick step 1"], "cam": mc_film.look(eye, at), "fov": fov, "settle": 4, "file": f"f{k + 1:05d}.png"})
    pre = [{"cmd": start, "cam": frames[0]["cam"], "fov": frames[0]["fov"], "settle": 60}, {"cmd": build, "settle": 30}, {"cmd": summon, "settle": 40}, {"cmd": ["tick freeze"], "settle": 6}]
    pre += [{"cmd": ["tick step 1"], "settle": 4}] * 8
    return pre + frames + [{"cmd": ["tick unfreeze", "tick rate 20", "kill @e[tag=hb]", "time set noon"], "settle": 5}]


def check_job(frames):
    """the finished job read on its own: figures exist before they are moved, pictures add up"""
    bad, made = [], set()
    for f in frames:
        for c in f.get("cmd", []):
            if c.startswith("summon mannequin"): made.add(re.search(r'"(hb_\w+)"', c).group(1))
            m = re.match(r"(?:tp|swing|data merge entity) @e\[tag=(hb_\w+)", c)
            if m and m.group(1) not in made: bad.append(m.group(1) + " moved before he exists")
    n = sum(1 for f in frames if f.get("file"))
    if n != N: bad.append(f"{n} pictures, not {N}")
    return bad
