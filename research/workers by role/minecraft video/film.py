"""stage.json + lines.json -> the film. Code works out every place, second and camera.
    python "research/workers by role/minecraft video/film.py" plan        seconds and shots, no game
    ... build      make the place and the figures        ... lineup    stills of the four skins
    ... draft      one still per shot -> draft.png       ... test A B  film frames A..B -> test.mp4
    ... all        film everything -> picture.mp4, stills.png (only shots given after "all": all 3 7)
The seconds: timing.json if it is there ([{"t0":..,"t1":..} per line]: the real voice), else estimated (2.6 words a second)."""
import json, math, os, random, re, subprocess, sys, time
sys.path.insert(0, "tools")
import mc_film

D = "research/workers by role/minecraft video/"
FR = os.path.join(mc_film.HOME, "out", "truce")
X, G, Z, FPS, SIZE = 9000, -60, 0, 30, (1080, 1920)
IDS = ["tom", "sarge", "karl", "otto"]
SPOT = {"brit_a": (-8.2, .5), "brit_b": (-8.2, -1.5), "ger_a": (8.2, .5), "ger_b": (8.2, -1.5),
        "mid_w1": (-.75, .5), "mid_e1": (.75, .5), "mid_w2": (-.75, -2.5), "mid_e2": (.75, -2.5),
        "grave_w": (-.8, -5.5), "grave_e": (.8, -5.5), "ball_w": (-2, 2.5), "ball_e": (2, 2.5)}
PARAPETS = (X - 7, X + 6)
LINES = [l["text"] for l in json.load(open(D + "lines.json", encoding="utf-8"))["lines"]]
STAGE = json.load(open(D + "stage.json", encoding="utf-8"))["lines"]


def spot(n): return (X + SPOT[n][0], Z + SPOT[n][1])
def smooth(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)


def times():
    if os.path.exists(D + "timing.json"):
        return [(l["t0"], l["t1"]) for l in json.load(open(D + "timing.json"))]
    t, out = .15, []
    for s in LINES:
        d = len(re.findall(r"[A-Za-z0-9']+", s)) / 2.6
        out.append((round(t, 2), round(t + d, 2))); t += d + .35
    return out


T = times()
END = T[-1][1] + 1.2
N = int(round(END * FPS))
START_F = [0] + [int(round((T[i][0] - .15) * FPS)) for i in range(1, len(T))] + [N]      # the frame each line's picture begins
MORNING = next(i for i, s in enumerate(LINES) if "morning" in s.lower())
EVENING = next(i for i, s in enumerate(LINES) if "war went on" in s.lower())


def event_line(name, default=10 ** 6): return next((i for i, l in enumerate(STAGE) if name in (l.get("event") or [])), default)


SNOW, TREES, CROSSES, BALL = map(event_line, ("snow", "trees_light", "crosses", "ball"))


def daytime(i): return 12500 if i < MORNING or i >= EVENING else 1500


# ---------------------------------------------------------------- what every figure does, picture by picture
def yaw_to(a, b): return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))
def lerp_yaw(a, b, u): return a + ((b - a + 180) % 360 - 180) * u


def rest_yaw(where, i, me, pos):
    """where he looks when he stands: across no man's land, or at his partner; turned a little to the south"""
    if where.startswith("brit"): return -90 + 0 if me == "tom" else -82
    if where.startswith("ger"): return 90 if me == "karl" else 98
    if where.startswith("ball"): return -90 if where.endswith("w") else 90
    return -80 if where.endswith("w1") or where.endswith("w2") or where == "grave_w" else 80


def height(x):
    """up and over a parapet"""
    for p in PARAPETS:
        d = abs(x - (p + .5))
        if d < 1.3: return G + min(1.0, (1.3 - d) / .5)
    return G


def acting():
    where = dict(zip(("tom", "sarge", "karl", "otto"), ("brit_a", "brit_b", "ger_a", "ger_b")))
    at = {w: spot(where[w]) for w in IDS}
    yaw = {w: rest_yaw(where[w], 0, w, at) for w in IDS}
    frames = {w: [None] * N for w in IDS}       # (x, y, z, yaw, pitch)
    holds = {w: ["air"] * N for w in IDS}
    crouch = {w: [False] * N for w in IDS}
    swings = [[] for _ in range(N)]
    ball = [None] * N
    ballpos = (X + 0, G, Z + 2.5)
    held = {w: "air" for w in IDS}
    for i, line in enumerate(STAGE):
        a, b = START_F[i], START_F[i + 1]
        dur = b - a
        acts = line.get("do") or []
        walk = {c["who"]: c["to"] for c in acts if c["act"] == "walk"}
        for c in acts:
            if c["act"] in ("hold", "give"): held[c["who"]] = "air" if c.get("item") == "none" else c["item"]
        if i in (MORNING, EVENING): held = {w: "air" for w in IDS}       # going home, hands empty
        swap = a + int(dur * .55)
        gives = [c for c in acts if c["act"] == "give"]
        after = dict(held)
        for c in gives: after[c["who"]] = "air"
        for c in gives: after[c["to"]] = c["item"]
        for c in gives:
            swings[max(a, swap - 6)].append(c["who"])
        shaking = {}
        for c in acts:
            if c["act"] == "shake": shaking[c["who"]] = c["to"]; shaking[c["to"]] = c["who"]
        for c in acts:
            if c["act"] == "wave":
                for k in range(a + 10, b - 6, 16): swings[k].append(c["who"])
        moving = {}
        for w, dest in walk.items():
            p, q = at[w], spot(dest)
            need = max(20, int(math.dist(p, q) / 3.0 * FPS))
            moving[w] = (p, q, a + 3, a + 3 + min(need, max(20, dur - 8)))
            where[w] = dest; at[w] = q
        faces = {c["who"]: c["to"] for c in acts if c["act"] == "face"}
        for w in IDS:
            goal = rest_yaw(where[w], i, w, at)
            if w in faces and faces[w] != "camera": goal = lerp_yaw(goal, yaw_to(at[w], at[faces[w]]), .7)
            if faces.get(w) == "camera": goal = lerp_yaw(goal, 0, .8)
            if w in shaking:
                goal = lerp_yaw(yaw_to(at[w], at[shaking[w]]), 0, .3)
            start = yaw[w]
            for k in range(a, b):
                pitch = 4
                if w in moving and moving[w][2] <= k < moving[w][3]:
                    p, q, s, e = moving[w]; u = (k - s) / (e - s)
                    u = .5 * u + .5 * smooth(u)
                    x, z = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u
                    cur = lerp_yaw(start, yaw_to(p, q), smooth((k - s) / 8))
                    yw = cur
                else:
                    if w in moving and k < moving[w][2]: x, z = moving[w][0]
                    else: x, z = at[w]
                    base = yaw_to(moving[w][0], moving[w][1]) if w in moving and k >= moving[w][3] else start
                    k0 = moving[w][3] if w in moving and k >= moving[w][3] else a
                    yw = lerp_yaw(base, goal, smooth((k - k0) / 14))
                if w in shaking:                               # step a little closer so the hands meet
                    o = at[shaking[w]]; m = .28 * smooth((k - a) / 12)
                    l = math.dist(at[w], o) or 1; x += (o[0] - x) / l * m; z += (o[1] - z) / l * m
                frames[w][k] = (x, height(x), z, yw, pitch)
                holds[w][k] = held[w] if (not gives or k < swap) else after[w]
                if w in shaking and k > a + 4: holds[w][k] = "reach"
                if any(c["who"] == w and c["act"] == "crouch" for c in acts) and k > a + 12: crouch[w][k] = True
            yaw[w] = frames[w][b - 1][3]
        held = {w: "air" for w in IDS} if gives else after                  # gifts are pocketed: flat in a hand they read as sticks
        # the ball
        kicks = [c for c in acts if c["act"] == "kick"]
        if i >= BALL:
            if kicks:
                n = max(2, min(5, int(dur / FPS / .8)))
                each = dur / n
                for j in range(n):
                    c = kicks[j % len(kicks)]
                    p0, p1 = at[c["who"]], at[c["to"]]
                    l = math.dist(p0, p1) or 1
                    s0 = (p0[0] + (p1[0] - p0[0]) / l * .5, p0[1] + (p1[1] - p0[1]) / l * .5)
                    s1 = (p1[0] - (p1[0] - p0[0]) / l * .5, p1[1] - (p1[1] - p0[1]) / l * .5)
                    k0 = a + int(j * each); swings[k0].append(c["who"])
                    for k in range(k0, min(b, a + int((j + 1) * each))):
                        u = min(1, (k - k0) / (each * .85))
                        ball[k] = (s0[0] + (s1[0] - s0[0]) * u, G + 4 * u * (1 - u) * 1.3, s0[1] + (s1[1] - s0[1]) * u)
                    ballpos = (s1[0], G, s1[1])
            for k in range(a, b):
                if ball[k] is None: ball[k] = ballpos
    return frames, holds, crouch, swings, ball


ACT = acting()


# ---------------------------------------------------------------- the place
def fill(x1, y1, z1, x2, y2, z2, block): return f"fill {x1} {y1} {z1} {x2} {y2} {z2} {block}"


def place():
    """-> (commands, the solid cells the camera must see past)"""
    c, solid = [], set()
    r = random.Random(7)
    def put(x, y, z, b):
        c.append(f"setblock {x} {y} {z} {b}")
        if b.split("[")[0] not in ("air", "light", "snow", "iron_bars", "lantern"): solid.add((x, y, z))
    for x1 in range(X - 64, X + 64, 32):
        for z1 in range(Z - 64, Z + 64, 32):
            c.append(fill(x1, G - 1, z1, x1 + 31, G - 1, z1 + 31, "snow_block"))
            c.append(fill(x1, G, z1, x1 + 31, G + 11, z1 + 31, "air"))
    for _ in range(20):                                                     # patches of mud in no man's land, not single squares
        cx, cz = X + r.uniform(-4.5, 4.5), Z + r.uniform(-13, 9)
        rx, rz = r.uniform(.6, 1.8), r.uniform(.6, 2.2)
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                if ((x + .5 - cx) / rx) ** 2 + ((z + .5 - cz) / rz) ** 2 < 1 + r.uniform(-.3, .3): c.append(f"setblock {x} {G - 1} {z} coarse_dirt")
    for p in PARAPETS:
        for z in range(Z - 11, Z + 9):
            put(p, G, z, r.choice(["mud_bricks", "packed_mud", "mud_bricks", "smooth_sandstone"]))
            solid.add((p, G, z))
    for p in (X - 4, X + 3):                                                # wire, away from where they walk
        for z in (Z - 10, Z - 9, Z - 8, Z + 5, Z + 6, Z + 7):
            put(p, G, z, "spruce_fence" if z % 3 == 0 else "iron_bars[north=true,south=true]")
    for x, z, h in ((-5, -12, 3), (4, -14, 4), (-11, -16, 2), (10, -11, 3), (2, -22, 4), (-3, 12, 2), (13, -18, 3), (-17, -9, 3)):
        for y in range(h): put(X + x, G + y, Z + z, "spruce_log")
        if h > 2: put(X + x + 1, G + h - 2, Z + z, "spruce_fence")
    def house(x, z, w, d, h, wall, roof, ruin):
        for i in range(w):
            for j in range(d):
                if i in (0, w - 1) or j in (0, d - 1):
                    hh = h - (r.randrange(0, 3) if ruin else 0)
                    for y in range(hh): put(X + x + i, G + y, Z + z + j, "black_stained_glass" if y == 1 and (i + j) % 3 == 1 and not ruin else wall)
        if not ruin:
            for k in range(w // 2 + 1):
                c.append(fill(X + x + k, G + h + k, Z + z - 1, X + x + w - 1 - k, G + h + k, Z + z + d, roof))
                for j in range(-1, d + 1):
                    for i in range(k, w - k): solid.add((X + x + i, G + h + k, Z + z + j))
    house(-16, -24, 8, 6, 4, "bricks", "dark_oak_planks", True)
    house(9, -28, 7, 6, 4, "stone_bricks", "deepslate_tiles", False)
    house(-4, -36, 6, 5, 3, "oak_planks", "spruce_planks", False)
    for x, z in ((12, -26), (-10, -21), (7, -20)): put(X + x, G, Z + z, "lantern")
    for _ in range(240):                                                    # a line of dark firs far off
        a = r.uniform(0, math.tau); d = r.uniform(38, 58)
        x, z = X + round(math.sin(a) * d), Z + round(math.cos(a) * d)
        h = r.randrange(5, 9)
        c.append(fill(x, G, z, x, G + 1, z, "spruce_log"))
        for y, w in ((2, 2), (3, 1), (4, 2), (5, 1), (6, 1), (7, 0), (8, 0)):
            if y <= h: c.append(fill(x - w, G + y, z - w, x + w, G + y, z + w, "spruce_leaves[persistent=true]"))
    for x in range(X - 12, X + 13, 3):                                      # light that is not seen, so faces read at dusk
        for z in range(Z - 11, Z + 9, 3): c.append(f"setblock {x} {G + 2} {z} light[level=14]")
    for x1 in range(X - 64, X + 64, 64):
        for z1 in range(Z - 64, Z + 64, 64):
            for y1 in (-64, -56, -48): c.append(f"fillbiome {x1} {y1} {z1} {x1 + 63} {y1 + 7} {z1 + 63} snowy_plains")
    return c, solid


TREE_Z = (Z - .5, Z + 2.4, Z - 3.4)


def disp(tag, pos, size, block, bright=True, extra=""):
    x, y, z = pos; sx, sy, sz = size
    return (f"summon block_display {x:.3f} {y:.3f} {z:.3f} {{Tags:[\"{tag}\",\"prop\"],view_range:5f,{extra}block_state:{{id:\"minecraft:{block}\"}},"
            + ("brightness:{sky:15,block:15}," if bright else "") +
            f"transformation:{{translation:[{-sx / 2:.3f}f,0f,{-sz / 2:.3f}f],scale:[{sx:.3f}f,{sy:.3f}f,{sz:.3f}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}")


def props(i):
    c = ["kill @e[tag=prop]"]
    if i >= TREES:
        for z in TREE_Z:
            x, y = PARAPETS[1] + .5, G + 1
            c.append(disp("tree", (x, y, z), (.12, .16, .12), "spruce_log", False))
            for dy, w in ((.14, .7), (.4, .52), (.66, .34), (.9, .16)): c.append(disp("tree", (x, y + dy, z), (w, .24, w), "green_concrete", False))
            for dx, dy, dz in ((-.36, .34, 0), (0, .34, .36), (.28, .6, .1), (-.15, .62, -.24), (-.2, .86, .1), (0, 1.14, 0), (-.3, .36, -.3)):
                c.append(disp("candle", (x + dx, y + dy, z + dz), (.07, .13, .07), "shroomlight"))
    if i >= CROSSES:
        for x in (X - .8, X + .8):
            z = Z - 6.6
            c.append(disp("cross", (x, G, z), (.14, 1.15, .14), "dark_oak_planks", False))
            c.append(disp("cross", (x, G + .72, z), (.66, .14, .15), "dark_oak_planks", False))
    if i >= BALL: c.append(disp("ball", (X, G, Z + 2.5), (.38, .38, .38), "brown_terracotta", False, "teleport_duration:0,"))
    return c


START = ["tick unfreeze", "tick rate 20", "gamemode spectator @a", "gamerule spawn_mobs false", "gamerule advance_time false",
         "gamerule advance_weather false", "gamerule send_command_feedback false"]


def summon(w, st):
    x, y, z, yw, p = st
    return (f"summon mannequin {x:.3f} {y:.3f} {z:.3f} {{Tags:[\"truce\",\"truce_{w}\"],Rotation:[{yw:.1f}f,{p:.1f}f],hide_description:1b,"
            f"immovable:1b,Invulnerable:1b,profile:{{texture:\"film:entity/story_{w}\",model:\"wide\"}}}}")


def build():
    c, _ = place()
    cam = mc_film.look((X, G + 30, Z + 25), (X, G, Z - 5))
    fr = [{"cmd": START + [f"forceload add {X - 64} {Z - 64} {X + 63} {Z + 63}"], "cam": cam, "fov": 60, "settle": 100},
          {"cmd": ["kill @e[type=!player]"] + c, "settle": 80},
          {"cmd": [summon(w, ACT[0][w][0]) for w in IDS], "settle": 40},
          {"cmd": ["tick freeze"], "settle": 10}]
    print("build", mc_film.run(fr, os.path.join(FR, "setup"), size=SIZE, name="truce-build"))


def item(name):
    if name == "reach": return 'crossbow[charged_projectiles=[{id:"minecraft:arrow"}],item_model="film:nothing"]'
    return "leather" if name == "paper" else name      # tobacco in a pouch: paper held sideways reads as a blade


def state(k, i):
    """everything that must be so at picture k (so that any shot can be filmed again by itself)"""
    frames, holds, crouch, swings, ball = ACT
    c = [f"time set {daytime(i)}", "weather rain" if i >= SNOW else "weather clear"] + props(i)
    for w in IDS:
        me = f"@e[tag=truce_{w},limit=1]"
        x, y, z, yw, p = frames[w][k]
        c += [f"tp {me} {x:.4f} {y:.4f} {z:.4f} {yw:.2f} {p:.2f}", f"item replace entity {me} weapon.mainhand with {item(holds[w][k])}",
              f"data merge entity {me} {{pose:\"{'crouching' if crouch[w][k] else 'standing'}\"}}"]
    if ball[k]: c.append(f"tp @e[tag=ball,limit=1] {ball[k][0]:.3f} {ball[k][1]:.3f} {ball[k][2]:.3f}")
    return c


def changes(k):
    frames, holds, crouch, swings, ball = ACT
    c = []
    for w in IDS:
        me = f"@e[tag=truce_{w},limit=1]"
        x, y, z, yw, p = frames[w][k]
        c.append(f"tp {me} {x:.4f} {y:.4f} {z:.4f} {yw:.2f} {p:.2f}")
        if holds[w][k] != holds[w][k - 1]: c.append(f"item replace entity {me} weapon.mainhand with {item(holds[w][k])}")
        if crouch[w][k] != crouch[w][k - 1]: c.append(f"data merge entity {me} {{pose:\"{'crouching' if crouch[w][k] else 'standing'}\"}}")
    for w in swings[k]: c.append(f"swing @e[tag=truce_{w},limit=1] mainhand whack 9t")
    if ball[k] and ball[k] != ball[k - 1]: c.append(f"tp @e[tag=ball,limit=1] {ball[k][0]:.3f} {ball[k][1]:.3f} {ball[k][2]:.3f}")
    return c


# ---------------------------------------------------------------- the camera, worked out
SOLID = place()[1]
TREE_CELLS = {(PARAPETS[1], y, math.floor(z)) for z in (Z - .5, Z + 2.4, Z - 3.4) for y in (G + 1,)}
H = {"close": 2.05, "medium": 3.0, "wide": 6.0}


def clear(eye, p, more=()):
    d = math.dist(eye, p); n = int(d / .25) + 1
    for k in range(1, n):
        u = k / n
        if (math.floor(eye[0] + (p[0] - eye[0]) * u), math.floor(eye[1] + (p[1] - eye[1]) * u), math.floor(eye[2] + (p[2] - eye[2]) * u)) in SOLID or (more and (math.floor(eye[0] + (p[0] - eye[0]) * u), math.floor(eye[1] + (p[1] - eye[1]) * u), math.floor(eye[2] + (p[2] - eye[2]) * u)) in more): return False
    return True


def where_home(acts): return all(c["to"].startswith(("brit", "ger")) for c in acts if c["act"] == "walk")


def shots():
    """(first frame, end, line, who is seen, size)"""
    out = []
    for i, line in enumerate(STAGE):
        a, b = START_F[i], START_F[i + 1]
        on = [o for o in line["on"] if o in IDS]
        size = line["size"]
        acts = line.get("do") or []
        if "middle" in line["on"]: on = list(IDS) if size == "wide" or any(c["act"] == "walk" for c in acts) else []
        if size == "medium" and len(on) == 1: size = "close"
        walkers = [c["who"] for c in acts if c["act"] == "walk"]
        if size == "wide" and len(on) == 4 and (not walkers or where_home(acts)):
            out.append((a, b, i, on, "over"))
            continue
        if size == "wide" and len(walkers) >= 3:
            m = a + (b - a) // 2
            out += [(a, m, i, ["tom", "sarge"], "medium"), (m, b, i, ["karl", "otto"], "medium")]
            continue
        far = len(on) > 1 and size != "wide" and math.dist(ACT[0][on[0]][(a + b) // 2][:3:2], ACT[0][on[1]][(a + b) // 2][:3:2]) > 5
        if far:                                        # two who stand far apart: one picture each, not both as small dots
            m = a + (b - a) // 2
            out += [(a, m, i, on[:1], size), (m, b, i, on[1:2], size)]
        elif (b - a) / FPS > 4.4 and i != 0:
            m = a + int((b - a) * .55)
            closer = {"wide": "medium", "medium": "close", "close": "close"}[size]
            walkers = [c["who"] for c in acts if c["act"] in ("walk", "give", "kick", "shake", "hold", "wave")]
            first, second = (on, size), ((walkers or on)[:2 if closer != "close" else 1], closer)
            out += [(a, m, i, first[0], first[1]), (m, b, i, second[0], second[1])]
        else: out.append((a, b, i, on, size))
    return out


def camera():
    frames = ACT[0]
    out, last_az = [], None
    later = next(n for n, l in enumerate(STAGE) if any(c["act"] == "shake" for c in l.get("do") or []))
    for a, b, i, on, size in shots():
        shift = 0
        if i == 0:                                     # the hook: the handshake, seen before the story begins
            i, on, size, shift = later, ["tom", "karl"], "close", START_F[later] + 6
        ks = list(range(a - a + shift, b - a + shift)) if shift else list(range(a, b))
        def centre(k):
            if not on: return (X, G, Z - 1.5)
            p = [frames[w][k] for w in on]
            return tuple((min(v[j] for v in p) + max(v[j] for v in p)) / 2 for j in range(3))
        if size == "over":
            eye = (X - 16.5, G + 6.0, Z - .5)
            look = (X + 1, G + .6, Z - .5)
            poses = [mc_film.look(tuple(look[j] + (eye[j] - look[j]) * (1.06 - .12 * smooth(n / len(ks))) for j in range(3)), look) for n in range(len(ks))]
            out.append({"a": a, "b": b, "shift": 0, "line": i, "on": on, "size": size, "az": -90, "dist": round(math.dist(eye, look), 1), "dy": 6, "fov": 45, "seen": 1, "cam": poses})
            last_az = -90
            continue
        raw = [centre(k) for k in ks]
        cen = [tuple(sum(raw[m][j] for m in range(max(0, n - 12), min(len(raw), n + 13))) / len(range(max(0, n - 12), min(len(raw), n + 13))) for j in range(3)) for n in range(len(raw))]
        sample = list(range(0, len(ks), 10))
        size_h = H[size] * (1.6 if not on else 1)
        near = .18 if size == "close" else .2
        best = None
        fov = 45; tan = math.tan(math.radians(fov * 1.1) / 2)
        for az in range(-180, 180, 15):
            ra = math.radians(az); back = (math.sin(ra), math.cos(ra)); right = (math.cos(ra), -math.sin(ra))
            spread = max([max([abs((frames[w][ks[n]][0] - cen[n][0]) * right[0] + (frames[w][ks[n]][2] - cen[n][2]) * right[1]) for w in on] or [0]) for n in sample])
            depth = max([max([(frames[w][ks[n]][0] - cen[n][0]) * back[0] + (frames[w][ks[n]][2] - cen[n][2]) * back[1] for w in on] or [0]) for n in sample])
            hh = max(size_h, (2 * spread + .9) * 16 / 9)
            dist = hh / (2 * tan) + max(0, depth) * .9
            for dy in (.15, .7, 1.4, 2.2):
                ly = 1.85 - (.5 - near) * min(hh, 3.4)
                if not on: ly = .8
                vis, facing, count, blocked = 0., 0., 0, 0.
                for n in sample:
                    k = ks[n]
                    look = (cen[n][0], cen[n][1] + ly, cen[n][2])
                    eye = (look[0] + back[0] * dist, look[1] + dy, look[2] + back[1] * dist)
                    if (math.floor(eye[0]), math.floor(eye[1]), math.floor(eye[2])) in SOLID: blocked += 3
                    for w in on:
                        x, y, z, yw, _ = frames[w][k]
                        count += 1
                        more = TREE_CELLS if i >= TREES else ()
                        vis += .45 * clear(eye, (x, y + 1.65, z), more) + .3 * clear(eye, (x, y + 1.15, z), more) + .25 * clear(eye, (x, y + .7, z), more)
                        fx, fz = -math.sin(math.radians(yw)), math.cos(math.radians(yw))
                        ex, ez = eye[0] - x, eye[2] - z; l = math.hypot(ex, ez) or 1
                        facing += (fx * ex + fz * ez) / l
                        for o in IDS:                                     # somebody in the way
                            if o == w: continue
                            ox, _, oz = frames[o][k][:3]
                            vx, vz = x - eye[0], z - eye[2]; u = ((ox - eye[0]) * vx + (oz - eye[2]) * vz) / (vx * vx + vz * vz or 1)
                            if .05 < u < .92 and math.hypot(eye[0] + vx * u - ox, eye[2] + vz * u - oz) < .55: blocked += .5 if o in on else 1.5
                    if not on: vis += clear(eye, (cen[n][0], G + .1, cen[n][2])); count += 1
                if not count: count = 1
                score = 11 * vis / count + 2.6 * min(facing / count, .75) - blocked / len(sample) - dist * .06 - dy * .25 - .6 * abs(math.sin(ra / 2)) * (1 if not on else .3)
                if not on: score -= abs(az) * .02
                if last_az is not None and abs((az - last_az + 180) % 360 - 180) < 20: score -= .5
                if best is None or score > best[0]: best = (score, az, dist, dy, ly, fov, vis / count)
        _, az, dist, dy, ly, fov, vis = best
        last_az = az
        ra = math.radians(az)
        poses = []
        for n, k in enumerate(ks):
            u = smooth(n / max(1, len(ks) - 1)) * .7 + .3 * n / max(1, len(ks) - 1)
            d = dist * (1.07 - .13 * u)
            look = (cen[n][0], cen[n][1] + ly, cen[n][2])
            eye = (look[0] + math.sin(ra) * d, look[1] + dy, look[2] + math.cos(ra) * d)
            poses.append(mc_film.look(eye, look))
        out.append({"a": a, "b": b, "shift": shift - a if shift else 0, "line": i, "on": on, "size": size, "az": az, "dist": round(dist, 1), "dy": dy, "fov": fov, "seen": round(vis, 2), "cam": poses})
    return out


def job(shot, ks, outdir, name, video=True):
    """pictures ks (frame numbers, 0-based) of one shot, numbered as in the whole video"""
    a, sh = shot["a"], shot["shift"]
    fr = [{"cmd": START + ["tick freeze"] + state(ks[0] + sh, shot["line"]), "cam": shot["cam"][ks[0] - a], "fov": shot["fov"], "settle": 20}]
    fr += [{"cmd": ["tick step 1"], "settle": 4}] * 6
    prev = None
    for k in ks:
        cmd = (changes(k + sh) if prev == k - 1 else (state(k + sh, shot["line"]) if prev is not None else [])) + ["tick step 1"]
        fr.append({"cmd": cmd, "cam": shot["cam"][k - a], "settle": 4, "file": f"f{k + 1:05d}.png"})
        prev = k
    return mc_film.run(fr, outdir, size=SIZE, name=name)


def lineup():
    out = os.path.join(FR, "lineup")
    fr = [{"cmd": START + ["time set 1500", "weather clear", "kill @e[tag=prop]"], "cam": mc_film.look((X, G + 2, Z + 20), (X, G + 1, Z + 14)), "fov": 45, "settle": 40}]
    pos = {w: (X - 2.4 + 1.6 * n, G, Z + 14.5, 0, 0) for n, w in enumerate(IDS)}
    fr.append({"cmd": [f"tp @e[tag=truce_{w},limit=1] {p[0]} {p[1]} {p[2]} 0 0" for w, p in pos.items()] + ["tick step 10"], "settle": 40,
               "cam": mc_film.look((X, G + 1.7, Z + 24.5), (X, G + 1.0, Z + 14.5)), "file": "all.png"})
    for w, p in pos.items():
        fr.append({"cam": mc_film.look((p[0] + .9, G + 1.75, p[2] + 2.6), (p[0], G + 1.35, p[2])), "cmd": ["tick step 2"], "settle": 12, "file": f"{w}.png"})
    print(mc_film.run(fr, out, size=SIZE, name="truce-lineup"))


def sheet(files, png, cols=6, width=270):
    from PIL import Image, ImageDraw
    ims = [Image.open(f) for f, _ in files]
    h = round(width * ims[0].height / ims[0].width)
    s = Image.new("RGB", (width * cols, h * ((len(ims) + cols - 1) // cols)))
    for n, (im, (_, label)) in enumerate(zip(ims, files)):
        t = im.convert("RGB").resize((width, h), Image.LANCZOS)
        ImageDraw.Draw(t).text((6, 6), label, fill=(255, 255, 0))
        s.paste(t, (width * (n % cols), h * (n // cols)))
    s.save(png)


def main():
    what = sys.argv[1]
    if what == "plan":
        print("video", round(END, 1), "s,", N, "pictures")
        for n, s in enumerate(camera()):
            print(n, f"line {s['line'] + 1}", f"{s['a'] / FPS:.1f}-{s['b'] / FPS:.1f}", s["size"], s["on"], "az", s["az"], "dist", s["dist"], "dy", s["dy"], "seen", s["seen"])
    elif what == "build": build()
    elif what == "lineup": lineup()
    elif what == "draft":
        out = os.path.join(FR, "draft")
        S = camera(); files = []
        only = [int(v) for v in sys.argv[2:]] or range(len(S))
        t0 = time.time()
        for n in only:
            s = S[n]; k = s["a"] + int((s["b"] - s["a"]) * .7)
            w = job(s, [k], out, f"truce-draft{n}")
            if not w.startswith("done"): print(n, w)
        for n, s in enumerate(S):
            f = os.path.join(out, f"f{s['a'] + int((s['b'] - s['a']) * .7) + 1:05d}.png")
            if os.path.exists(f): files.append((f, f"shot {n} line {s['line'] + 1}"))
        sheet(files, D + "draft.png")
        print("draft", round(time.time() - t0), "s")
    elif what == "test":
        lo, hi = int(sys.argv[2]), int(sys.argv[3])
        out = os.path.join(FR, "test"); t0 = time.time()
        for n, s in enumerate(camera()):
            ks = [k for k in range(s["a"], s["b"]) if lo <= k < hi]
            if ks: print(n, job(s, ks, out, f"truce-test{n}"))
        for j, k in enumerate(range(lo, hi)):                      # numbered from 1 for ffmpeg
            os.replace(os.path.join(out, f"f{k + 1:05d}.png"), os.path.join(out, f"t{j + 1:05d}.png"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-threads", "6", "-framerate", "30", "-i", os.path.join(out, "t%05d.png"),
                        "-pix_fmt", "yuv420p", "-crf", "18", D + "test.mp4"], check=True)
        sheet([(os.path.join(out, f"t{j:05d}.png"), f"{(lo + j) / FPS:.1f} s") for j in range(1, hi - lo + 1, max(1, (hi - lo) // 6))][:6], D + "test.png")
        print("test", round(time.time() - t0), "s")
    elif what == "all":
        out = os.path.join(FR, "all"); t0 = time.time()
        S = camera()
        only = [int(v) for v in sys.argv[2:]] or range(len(S))
        for n in only:
            s = S[n]
            w = job(s, list(range(s["a"], s["b"])), out, f"truce-s{n:02d}")
            print(n, w, round(time.time() - t0), "s", flush=True)
            if not w.startswith("done"): sys.exit("stopped: " + w)
        missing = [k for k in range(N) if not os.path.exists(os.path.join(out, f"f{k + 1:05d}.png"))]
        print("missing pictures", len(missing))
        if not missing:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-threads", "6", "-framerate", "30", "-i", os.path.join(out, "f%05d.png"),
                            "-frames:v", str(N), "-pix_fmt", "yuv420p", "-crf", "18", D + "picture.mp4"], check=True)
            picks = [int((j + .5) * N / 12) + 1 for j in range(12)]
            sheet([(os.path.join(out, f"f{k:05d}.png"), f"{(k - 1) / FPS:.1f} s") for k in picks], D + "stills.png", cols=6, width=360)
        print("all", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
