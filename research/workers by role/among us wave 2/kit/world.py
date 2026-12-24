# The world: what the models' files mean, how code walks and aims, and what code can check. No model here.
# plan = {"map","cast","story","moves","camera","words"}; compile(plan, tidy) -> data for the player, faults [(owner, text)], forced [text]
import math, json, copy
W, H, PX, PY = 520, 400, 670, 550
SPEED = 430.0
COLOURS = {"red": "#e53e3e", "blue": "#3b6fe0", "green": "#2fae5a", "yellow": "#f2cc2c", "purple": "#9355d6", "orange": "#f08326",
           "pink": "#ee6cb4", "cyan": "#2fc7d8", "white": "#e8ecf2", "lime": "#97d63a", "brown": "#9a6638"}
PROPS = ["table", "console", "engine", "crate", "bed", "reactor", "screen", "tank", "plant", "wires"]
SEATS = [(-180, -20), (-60, -20), (60, -20), (180, -20), (-180, 80), (-60, 80), (60, 80), (180, 80), (-120, -110), (120, -110)]
PLACES = [(30, 30), (160, 60), (-40, 90), (90, 100), (-170, 90), (190, -20), (-100, -10), (60, -40)]       # in any other room: clear of the spot by the first prop and of the name
def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

# ---------------- map and cast
def check_map(m, F):
    try:
        rooms = m["rooms"]; names = [r["name"] for r in rooms]
        cells = [(r["col"], r["row"]) for r in rooms]; links = [tuple(l) for l in m["links"]]; mt = m["meeting"]
    except Exception: F.append(("map", "map.json does not have rooms[name,col,row,props], links, meeting")); return False
    if not 8 <= len(rooms) <= 11: F.append(("map", f"{len(rooms)} rooms; needs 8 to 11"))
    if len(set(names)) != len(names) or any(not isinstance(n, str) or not n or len(n) > 11 for n in names): F.append(("map", "room names must be different and at most 11 letters"))
    if len(set(cells)) != len(cells): F.append(("map", "two rooms stand in the same cell"))
    bad = [r["name"] for r in rooms if r["col"] not in (0, 1, 2) or r["row"] not in (0, 1, 2, 3)]
    if bad: F.append(("map", f"rooms {bad} are outside the grid (col 0-2, row 0-3)"))
    if mt not in names: F.append(("map", f"meeting room {mt} is not a room"))
    at = {r["name"]: (r["col"], r["row"]) for r in rooms}; good = []
    for a, b in links:
        if a not in at or b not in at: F.append(("map", f"link {a}-{b} names a room that does not exist")); continue
        if abs(at[a][0] - at[b][0]) + abs(at[a][1] - at[b][1]) != 1: F.append(("map", f"link {a}-{b}: the two cells are not side by side or one above the other")); continue
        good.append((a, b))
    seen = {names[0]}
    for _ in names:
        for a, b in good:
            if a in seen or b in seen: seen |= {a, b}
    lost = [n for n in names if n not in seen]
    if lost: F.append(("map", f"rooms {lost} cannot be reached by the links"))
    return not any(o == "map" for o, _ in F)

def geo(m):
    rooms = {}; 
    for r in m["rooms"]:
        x, y = r["col"] * PX, r["row"] * PY
        kinds = [p for p in r.get("props", []) if p in PROPS][:3] or ["crate", "console"]
        xs = [x + 110, x + 260, x + 410]
        rooms[r["name"]] = {"id": r["name"], "name": r["name"], "x": x, "y": y, "w": W, "h": H, "cx": x + W / 2, "cy": y + H / 2,
                            "props": [{"kind": k, "x": xs[(i if len(kinds) > 2 else (0 if i == 0 else 2))], "y": y + 120} for i, k in enumerate(kinds)]}
    cor = []; doors = {}
    for a, b in m["links"]:
        A, B = rooms.get(a), rooms.get(b)
        if not A or not B or abs(A["x"] - B["x"]) + abs(A["y"] - B["y"]) not in (PX, PY): continue
        if A["y"] == B["y"]:
            L, R = (A, B) if A["x"] < B["x"] else (B, A); c = {"x": L["x"] + W - 4, "y": L["y"] + 200, "w": PX - W + 8, "h": 140}
            pl, pr = (L["x"] + W - 50, c["y"] + 70), (R["x"] + 50, c["y"] + 70)
            doors[(L["name"], R["name"])] = [pl, pr]; doors[(R["name"], L["name"])] = [pr, pl]
        else:
            T, D = (A, B) if A["y"] < B["y"] else (B, A); c = {"x": T["x"] + 190, "y": T["y"] + H - 4, "w": 140, "h": PY - H + 8}
            pt, pd = (c["x"] + 70, T["y"] + H - 50), (c["x"] + 70, D["y"] + 50)
            doors[(T["name"], D["name"])] = [pt, pd]; doors[(D["name"], T["name"])] = [pd, pt]
        cor.append(c)
    return rooms, cor, doors

def route(doors, a, b, avoid=()):
    for av in (set(avoid), set()):
        prev = {a: None}; q = [a]
        for n in q:
            for (u, v) in doors:
                if u == n and v not in prev and (v == b or v not in av): prev[v] = n; q.append(v)
        if b in prev:
            p = [b]
            while prev[p[-1]]: p.append(prev[p[-1]])
            return p[::-1]
    return [a, b]

def check_cast(c, F):
    try: crew = c["crew"]; names = [p["name"] for p in crew]; cols = [p["colour"] for p in crew]; imp = c["impostor"]
    except Exception: F.append(("cast", "cast.json does not have crew[name,colour] and impostor")); return False
    if len(crew) != 8: F.append(("cast", f"{len(crew)} crew; needs exactly 8"))
    if len(set(names)) != len(names) or any(not isinstance(n, str) or not n or len(n) > 8 for n in names): F.append(("cast", "names must be different and at most 8 letters"))
    if len(set(cols)) != len(cols): F.append(("cast", "two crew have the same colour"))
    if any(x not in COLOURS for x in cols): F.append(("cast", f"colour not in the list: {[x for x in cols if x not in COLOURS]}"))
    if imp not in names: F.append(("cast", "impostor is not one of the names"))
    elif crew[names.index(imp)]["colour"] != c.get("_wanted", "red"): F.append(("cast", f"the impostor {imp} must be {c.get('_wanted','red')}"))
    return not any(o == "cast" for o, _ in F)

# ---------------- story
def check_story(s, m, c, F):
    try:
        names = [p["name"] for p in c["crew"]]; imp = c["impostor"]; rooms = [r["name"] for r in m["rooms"]]
        T = s["tasks"]; lo, on = s["lights"]["off"], s["lights"]["on"]; k1, fo, me, vs, ej, k2, end = s["kill1"], s["found"], s["meeting"], s["votes"], s["eject"], s["kill2"], s["end"]
        assert all(num(v) for v in (lo, on, k1["t"], fo["t"], me["t"], ej["t"], k2["t"], end["t"])) and all(num(v["t"]) for v in vs) and all(num(x["t0"]) and num(x["t1"]) for x in T)
    except Exception: F.append(("story", "story.json lacks a field or a number (tasks[who,room,t0,t1], lights{off,on}, kill1{t,victim,room}, found{t,by}, meeting{t}, votes[t,who,for], eject{t,who}, kill2{t,victim,room}, end{t})")); return False
    E = lambda t: F.append(("story", t))
    for x in T:
        if x["who"] not in names or x["room"] not in rooms: E(f"task {x}: unknown name or room"); continue
        if x["who"] == imp: E("the impostor does no task")
        if not 2 <= x["t1"] - x["t0"] <= 8 or x["t0"] < 3: E(f"task of {x['who']} must start at 3 s or later and last 2 to 8 s")
    early = [x for x in T if x["t1"] <= k1["t"]]
    if len(early) < 4: E(f"only {len(early)} tasks end before the first kill at {k1['t']}; needs 4 or more")
    if len({x["who"] for x in T}) != len(T): E("one person has two tasks; give each task to another person")
    if not 10 <= lo <= 18: E(f"lights off at {lo}; must be 10 to 18")
    if not lo + 1.5 <= k1["t"] <= lo + 5: E(f"first kill at {k1['t']}; must be 1.5 to 5 s after the lights go off ({lo})")
    if not k1["t"] + 1 <= on <= k1["t"] + 4: E(f"lights on at {on}; must be 1 to 4 s after the first kill")
    for kk, k in (("kill1", k1), ("kill2", k2)):
        if k.get("victim") not in names or k.get("room") not in rooms: E(f"{kk}: unknown victim or room")
        if k.get("victim") == imp: E(f"{kk}: the victim cannot be the impostor")
        if k.get("room") == m["meeting"]: E(f"{kk}: not in the meeting room")
    if k1.get("victim") == k2.get("victim"): E("the two victims are the same person")
    if not on + 0.5 <= fo["t"] <= on + 7: E(f"body found at {fo['t']}; must be 0.5 to 7 s after the lights are on ({on})")
    if fo.get("by") not in names or fo.get("by") in (imp, k1.get("victim")): E("found.by must be a living crew member, not the impostor")
    if not fo["t"] + 1 <= me["t"] <= fo["t"] + 3: E(f"meeting at {me['t']}; must be 1 to 3 s after the body is found ({fo['t']})")
    living = [n for n in names if n != k1.get("victim")]
    if sorted(v.get("who") for v in vs) != sorted(living): E(f"each living one votes exactly once: {living}")
    if any(v.get("for") not in living or v.get("for") == v.get("who") for v in vs): E("a vote is for a living one, not for oneself")
    if vs and not (me["t"] + 4 <= min(v["t"] for v in vs) and max(v["t"] for v in vs) <= ej["t"] - 1.2): E(f"votes start at least 4 s after the meeting ({me['t']}) and the last ends 1.2 s before the ejection ({ej['t']})")
    n = {p: sum(v.get("for") == p for v in vs) for p in living}
    w = ej.get("who")
    if w not in living or w == imp: E("eject.who must be a living one who is NOT the impostor")
    elif any(n[p] >= n[w] for p in living if p != w): E(f"{w} must get strictly more votes than everybody else (counts: {n})")
    if not ej["t"] + 6 <= k2["t"] <= ej["t"] + 12: E(f"second kill at {k2['t']}; must be 6 to 12 s after the ejection ({ej['t']})")
    if k2.get("victim") in (w, k1.get("victim")): E("the second victim is already dead or thrown out")
    if not k2["t"] + 2.5 <= end["t"] <= 56: E(f"end at {end['t']}; must be at least 2.5 s after the second kill and at most 56")
    return not any(o == "story" for o, _ in F)

# ---------------- walking
def pos(keys, t):
    if t <= keys[0]["t"]: return keys[0]["x"], keys[0]["y"]
    lo, hi = 0, len(keys) - 1
    if t >= keys[hi]["t"]: return keys[hi]["x"], keys[hi]["y"]
    while hi - lo > 1:
        md = (lo + hi) // 2
        if keys[md]["t"] <= t: lo = md
        else: hi = md
    a, b = keys[lo], keys[hi]
    if b.get("jump"): return a["x"], a["y"]
    f = (t - a["t"]) / ((b["t"] - a["t"]) or 1)
    return a["x"] + (b["x"] - a["x"]) * f, a["y"] + (b["y"] - a["y"]) * f
def roomat(rooms, p):
    for n, r in rooms.items():
        if r["x"] - 1 <= p[0] <= r["x"] + W + 1 and r["y"] - 1 <= p[1] <= r["y"] + H + 1: return n

def walk(rooms, doors, names, meeting, moves, story, imp, pins):
    """moves [{who,t,room}] + pins {name:[(t_there, room, spot or None)]} -> keys per name, info"""
    me, ej = story["meeting"]["t"], story["eject"]["t"]; back = ej + 4.0
    dead = {story["kill1"]["victim"]: story["kill1"]["t"], story["kill2"]["victim"]: story["kill2"]["t"]}
    keys = {}; where = {}; slot = {}
    seat = lambda room, i: (lambda L: (rooms[room]["cx"] + L[i % len(L)][0], rooms[room]["cy"] + L[i % len(L)][1]))(SEATS if room == meeting else PLACES)
    def free(room, who):
        used = {v for k, (r, v) in slot.items() if r == room and k != who}
        i = next(i for i in range(20) if i not in used); slot[who] = (room, i); return seat(room, i)
    for i, n in enumerate(names):
        slot[n] = (meeting, i); p = seat(meeting, i); keys[n] = [{"t": 0, "x": p[0], "y": p[1]}]; where[n] = meeting
    items = []
    for mv in moves:
        if mv.get("who") in names and mv.get("room") in rooms and num(mv.get("t")): items.append((float(mv["t"]), mv["who"], mv["room"], None))
    for n, lst in pins.items():
        for (leave, room, spot) in lst: items.append((leave, n, room, spot))
    body = lambda t: [(story[k]["room"], story[k]["t"], me if k == "kill1" else 99) for k in ("kill1", "kill2") if story[k]["t"] - 2.5 < t < (me if k == "kill1" else 99)]
    jumped = set()
    def jump(n, at, room):
        k = keys[n]
        x, y = pos(k, at); k[:] = [a for a in k if a["t"] < at] + [{"t": at - 0.001, "x": x, "y": y}]
        p = free(room, n); k.append({"t": at, "x": p[0], "y": p[1], "jump": True}); where[n] = room
    items.sort(key=lambda a: a[0])
    stamps = items + [(me, None, "M", None), (back, None, "B", None)]
    stamps.sort(key=lambda a: a[0])
    for t, n, room, spot in stamps:
        if n is None:
            living = [p for p in names if p not in dead or dead[p] >= t]
            for p in living:
                if p != ej and p != story["eject"]["who"] or room == "M": jump(p, t, meeting)
            continue
        if n in dead and t >= dead[n]: continue
        if n == story["eject"]["who"] and t >= me: continue
        if me - 0.001 <= t < back: t = back
        x, y = pos(keys[n], t); k = keys[n]
        k[:] = [a for a in k if a["t"] < t] + [{"t": t, "x": x, "y": y}]
        here = roomat(rooms, (x, y)) or where[n]
        avoid = [r for r, a, b in body(t) if room != r]
        path = route(doors, here, room, avoid)
        pts = []
        for a, b in zip(path, path[1:]): pts += doors.get((a, b), [])
        if spot is None: spot = free(room, n)
        else: slot[n] = (room, -1)
        pts.append(spot)
        now, cur = t, (x, y)
        for p in pts:
            now += math.dist(cur, p) / SPEED; cur = p; k.append({"t": round(now, 3), "x": round(p[0], 1), "y": round(p[1], 1)})
        where[n] = room
    return keys

def walktime(rooms, doors, keys, t, room, spot, avoid=()):
    x, y = pos(keys, t); here = roomat(rooms, (x, y))
    if here is None: here = min(rooms, key=lambda r: math.dist((x, y), (rooms[r]["cx"], rooms[r]["cy"])))
    d = 0; cur = (x, y)
    path = route(doors, here, room, avoid)
    for a, b in zip(path, path[1:]):
        for p in doors.get((a, b), []): d += math.dist(cur, p); cur = p
    return (d + math.dist(cur, spot)) / SPEED

def killspot(rooms, room):
    r = rooms[room]; return (r["cx"] - 60, r["cy"] + 50), (r["cx"] + 60, r["cy"] + 50)   # victim, killer
def taskspot(rooms, room):
    p = rooms[room]["props"][0]; return (p["x"] + 10, p["y"] + 115)

def needs(rooms, story, names, imp):
    """what the story asks of the walking: (who, time he must be there, room, spot, kind)"""
    out = []
    for x in story["tasks"]:
        if x["who"] in names and x["room"] in rooms: out.append((x["who"], x["t0"], x["room"], taskspot(rooms, x["room"]), "task", x["t1"]))
    for kk in ("kill1", "kill2"):
        k = story[kk]; v, a = killspot(rooms, k["room"])
        out.append((k["victim"], k["t"] - 0.6, k["room"], v, kk, k["t"])); out.append((imp, k["t"] - 0.3, k["room"], a, kk, k["t"]))
    k = story["kill1"]; v, a = killspot(rooms, k["room"])
    out.append((story["found"]["by"], story["found"]["t"], k["room"], (v[0] - 120, v[1] + 10), "found", story["meeting"]["t"]))
    return sorted(out, key=lambda o: o[1])

def build_walk(rooms, doors, names, meeting, moves, story, imp, tidy, forced, F):
    pins = {}
    moves = [dict(m) for m in moves if isinstance(m, dict)]
    def unmet(keys, who, at, room, kind):
        here = roomat(rooms, pos(keys[who], at)) == room
        stays = all(roomat(rooms, pos(keys[who], at + d)) == room for d in (0.4, 0.8)) if kind != "found" else True
        early = kind == "found" and any(roomat(rooms, pos(keys[who], u / 10)) == room for u in range(int((story["kill1"]["t"] - 1) * 10), int((at - 1.6) * 10)))
        return not (here and stays) or early
    asked = [n for n in needs(rooms, story, names, imp) if n[0] in names]
    if tidy:
        for who, at, room, spot, kind, until in asked:
            # leave so that he gets there just in time; drop his own moves in that window
            off = unmet(walk(rooms, doors, names, meeting, moves, story, imp, pins), who, at, room, kind); wait = at
            for _ in range(3):
                k0 = walk(rooms, doors, names, meeting, moves, story, imp, pins)[who]
                leave = max(0.3, at - walktime(rooms, doors, k0, max(0.3, wait), room, spot) - 0.15); wait = leave
            if kind.startswith("kill") and who != imp: leave = max(0.3, leave - 1.0)
            if off: forced.append(f"{who} -> {room} for {kind} at {at:.1f}")
            moves = [m for m in moves if not (m.get("who") == who and num(m.get("t")) and leave - 0.3 <= m["t"] < (until if kind != "found" else at))]
            pins.setdefault(who, []).append((leave, room, spot))
    if tidy:
        # the killer leaves; nobody else is in the room of a kill
        for kk in ("kill1", "kill2"):
            k = story[kk]; others = [r for (u, r) in doors if u == k["room"]] or [meeting]
            if kk == "kill1" and others:
                moves = [m for m in moves if not (m.get("who") == imp and num(m.get("t")) and k["t"] - 3 <= m["t"] < k["t"] + 1.0)]
                pins.setdefault(imp, []).append((k["t"] + 1.0, others[0], None))
            for _ in range(3):
                keys = walk(rooms, doors, names, meeting, moves, story, imp, pins)
                wit = witnesses(rooms, keys, names, imp, story, kk)
                if not wit: break
                for n in wit:
                    away = [r for r in others if r != meeting] or others
                    k0 = keys[n]; leave = max(0.3, k["t"] - 4.5)
                    if n == story["found"]["by"]: continue
                    moves = [m for m in moves if not (m.get("who") == n and num(m.get("t")) and leave - 0.5 <= m["t"] < k["t"] + 2)]
                    far = max(rooms, key=lambda r: math.dist((rooms[r]["cx"], rooms[r]["cy"]), (rooms[k["room"]]["cx"], rooms[k["room"]]["cy"])))
                    pins.setdefault(n, []).append((leave, far, None)); forced.append(f"{n} sent away from {k['room']} before {kk}")
    keys = walk(rooms, doors, names, meeting, moves, story, imp, pins)
    for _ in range(5 if tidy else 0):                    # still late (the way round a body is longer): leave a second earlier
        late = [(who, at, room) for who, at, room, spot, kind, until in asked if kind != "found" and unmet(keys, who, at, room, kind)]
        if not late: break
        for who, at, room in late:
            pins[who] = [(max(0.3, l - 1.0), r, sp) if r == room and at - 9 < l < at else (l, r, sp) for l, r, sp in pins.get(who, [])]
            moves = [m for m in moves if not (m.get("who") == who and num(m.get("t")) and at - 6 < m["t"] < at + 1)]
        keys = walk(rooms, doors, names, meeting, moves, story, imp, pins)
    for who, at, room, spot, kind, until in asked:
        if unmet(keys, who, at, room, kind):
            F.append(("moves", f"{who} must be in {room} at {at:.1f} s ({kind}){' and not before that' if kind == 'found' else ''}; by the moves he is in {roomat(rooms, pos(keys[who], at)) or 'a corridor'}"))
    return keys

def witnesses(rooms, keys, names, imp, story, kk):
    k = story[kk]; gone = {story["kill1"]["victim"]} if kk == "kill2" else set()
    if kk == "kill2": gone.add(story["eject"]["who"])
    out = []
    for n in names:
        if n in (imp, k["victim"]) or n in gone: continue
        if any(roomat(rooms, pos(keys[n], k["t"] + d / 4)) == k["room"] for d in range(-4, 7)): out.append(n)
    return out

# ---------------- camera and words
def frame_of(data, look, zoom, t):
    R = data["map"]["byname"]; wide = data["wide"]
    looks = look if isinstance(look, list) else [look]
    pts = []
    for l in looks:
        if l in data["paths"]: pts.append(pos(data["paths"][l], min(t, data["gone"].get(l, 999))))
        elif l in R: pts.append((R[l]["cx"], R[l]["cy"]))
    if not pts: return wide["x"], wide["y"], wide["z"]
    z = {"wide": wide["z"], "mid": 1.05, "close": 1.6}.get(zoom, 1.05)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    z = max(wide["z"], min(z, 900 / (max(xs) - min(xs) + 260), 1300 / (max(ys) - min(ys) + 300)))
    return (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, z

def compile(plan, tidy=True):
    F, forced = [], []; tidy = tidy or bool(plan.get('_coded'))
    m, c, s = plan.get("map") or {}, plan.get("cast") or {}, plan.get("story") or {}
    okm = check_map(m, F); okc = check_cast(c, F)
    if not (okm and okc) and not (isinstance(m.get("rooms"), list) and isinstance(c.get("crew"), list)): return None, F, forced
    oks = check_story(s, m, c, F)
    try:
        rooms, cor, doors = geo(m); names = [p["name"] for p in c["crew"]]; imp = c["impostor"]; meeting = m["meeting"] if m["meeting"] in rooms else list(rooms)[0]
        assert imp in names
        moves = (plan.get("moves") or {}).get("moves")
        if not isinstance(moves, list): F.append(("moves", "moves.json does not have moves[who,t,room]")); moves = []
        for mv in moves:
            if not isinstance(mv, dict) or mv.get("who") not in names or mv.get("room") not in rooms or not num(mv.get("t")): F.append(("moves", f"bad move {mv}: unknown name or room, or no number")); break
        paths = build_walk(rooms, doors, names, meeting, moves, s, imp, tidy, forced, F)
        for kk in ("kill1", "kill2"):
            w = witnesses(rooms, paths, names, imp, s, kk)
            if w: F.append(("moves", f"{', '.join(w)} is in {s[kk]['room']} at the time of {kk} ({s[kk]['t']} s); nobody else may be there from 1 s before to 1.5 s after"))
        kills = []
        for kk in ("kill1", "kill2"):
            k = s[kk]; p = pos(paths[k["victim"]], k["t"]); kills.append({"t": k["t"], "victim": k["victim"], "x": p[0], "y": p[1], "until": s["meeting"]["t"] if kk == "kill1" else 99, "room": k["room"]})
        gone = {s["kill1"]["victim"]: s["kill1"]["t"], s["kill2"]["victim"]: s["kill2"]["t"], s["eject"]["who"]: s["meeting"]["t"]}
        maxx = max(r["x"] for r in rooms.values()) + W; minx = min(r["x"] for r in rooms.values()); maxy = max(r["y"] for r in rooms.values()) + H; miny = min(r["y"] for r in rooms.values())
        wide = {"x": (minx + maxx) / 2, "y": (miny + maxy) / 2 - 20, "z": min(1040 / (maxx - minx), 1420 / (maxy - miny))}
        data = {"map": {"rooms": list(rooms.values()), "corridors": cor, "byname": rooms, "meeting": meeting}, "cast": [{"name": p["name"], "colour": COLOURS.get(p["colour"], "#888888"), "cname": p["colour"]} for p in c["crew"]],
                "impostor": imp, "paths": paths, "story": s, "kills": kills, "gone": gone, "wide": wide, "len": 60}
    except Exception as e:
        F.append(("story", f"code could not build the world from the files: {e!r}")); return None, F, forced
    # camera
    shots = (plan.get("camera") or {}).get("shots"); good = []
    if not isinstance(shots, list) or not shots: F.append(("camera", "camera.json does not have shots[t,look,zoom]")); shots = []
    for x in shots:
        ls = x.get("look") if isinstance(x, dict) else None; ls = ls if isinstance(ls, list) else [ls]
        if not isinstance(x, dict) or not num(x.get("t")) or any(l != "map" and l not in rooms and l not in names for l in ls): F.append(("camera", f"bad shot {x}: look must be \"map\", a room name, a crew name or a list of them")); continue
        good.append(x)
    good.sort(key=lambda x: x["t"]); data["shots"] = good or [{"t": 0, "look": "map", "zoom": "wide"}]
    def cam(t):
        cur = [x for x in data["shots"] if x["t"] <= t] or data["shots"][:1]
        return frame_of(data, cur[-1]["look"], cur[-1].get("zoom"), t)
    def seen(n, t):
        x, y, z = cam(t); p = pos(paths[n], min(t, gone.get(n, 999))); return abs((p[0] - x) * z) < 500 and abs((p[1] - y) * z) < 850 and z >= 0.9
    k1, k2, fo, me, ej, end = s["kill1"], s["kill2"], s["found"], s["meeting"], s["eject"], s["end"]
    if good and oks:
        if cam(0.2)[2] > data["wide"]["z"] * 1.9: F.append(("camera", "at second 0 show the meeting room or the whole map, not one person close"))
        for kk, k in (("first kill", k1), ("second kill", k2)):
            if not (seen(k["victim"], k["t"] + 0.2) and seen(imp, k["t"] + 0.2)): F.append(("camera", f"at the {kk} ({k['t']} s, {imp} and {k['victim']} in {k['room']}) the camera must be close on them"))
        if not seen(fo["by"], fo["t"] + 0.3): F.append(("camera", f"when {fo['by']} finds the body at {fo['t']} s the camera must be close on {fo['by']}"))
        if sum(seen(x["who"], (x["t0"] + x["t1"]) / 2) for x in s["tasks"] if x["who"] in names) < 2: F.append(("camera", "at least 2 tasks must be seen close while they are done (at the middle of the task)"))
        ts = [x["t"] for x in good] + [60]
        for a, b in zip(ts, ts[1:]):
            if (b - a) - max(0, min(b, ej["t"] + 4) - max(a, me["t"])) > 9 and a < end["t"] - 1: F.append(("camera", f"the camera does the same from {a} to {b} s; change the shot at least every 9 s")); break
    # words
    words = (plan.get("words") or {}).get("words"); good = []
    if not isinstance(words, list): F.append(("words", "words.json does not have words[t0,t1,text]")); words = []
    for x in words:
        if not isinstance(x, dict) or not num(x.get("t0")) or not num(x.get("t1")) or not isinstance(x.get("text"), str): F.append(("words", f"bad line {x}")); continue
        good.append(x)
    good.sort(key=lambda x: x["t0"]); data["words"] = good
    if oks and good:
        if not 8 <= len(good) <= 20: F.append(("words", f"{len(good)} lines; needs 8 to 20"))
        for x in good:
            if len(x["text"]) > 34: F.append(("words", f"\"{x['text']}\" is longer than 34 letters"))
            if x["t1"] - x["t0"] < 1.5 or x["t0"] < 0 or x["t1"] > 60: F.append(("words", f"\"{x['text']}\" must be shown 1.5 s or more, inside 0..60"))
            for col in COLOURS:
                if f" {col} " in f" {x['text'].lower().strip('.!?')} ":
                    who = [p["name"] for p in c["crew"] if p["colour"] == col]
                    if col != "red" and col != "green": continue
                    if "impostor" in x["text"].lower() and who != [imp]: F.append(("words", f"\"{x['text']}\": the impostor is not {col}"))
        for a, b in zip(good, good[1:]):
            if b["t0"] < a["t1"] - 0.05: F.append(("words", f"\"{a['text']}\" and \"{b['text']}\" are on screen at the same time")); break
        for a, b in zip([{"t1": 0}] + good, good + [{"t0": 60}]):
            if b["t0"] - a["t1"] > 7: F.append(("words", f"no words from {a['t1']} to {b['t0']} s; at most 7 s without a line")); break
        for label, t in (("the lights go out", s["lights"]["off"]), ("the first kill", k1["t"]), ("the body is found", fo["t"]), ("the ejection", ej["t"]), ("the second kill", k2["t"]), ("the ending", end["t"])):
            if not any(t - 0.3 <= x["t0"] <= t + 2 or (label == "the ejection" and t <= x["t0"] <= t + 3) for x in good): F.append(("words", f"a line must START within 2 s after {label} ({t} s)"))
        for x in good:
            low = x["text"].lower()
            if "was not the impostor" in low and ej["who"].lower() not in low: F.append(("words", f"\"{x['text']}\" names the wrong person; {ej['who']} is thrown out"))
    return data, F, forced

def summary(plan, data):
    s = plan["story"]; L = [f"rooms: {', '.join(r['name'] for r in plan['map']['rooms'])}; meeting room {plan['map']['meeting']}",
        "crew: " + ", ".join(f"{p['name']}({p['colour']})" for p in plan["cast"]["crew"]) + f"; impostor {plan['cast']['impostor']}"]
    ev = [(x["t0"], f"{x['who']} does a task in {x['room']} until {x['t1']}") for x in s["tasks"]]
    ev += [(s["lights"]["off"], "lights off"), (s["lights"]["on"], "lights on"), (s["kill1"]["t"], f"{s['kill1']['victim']} killed in {s['kill1']['room']}"), (s["found"]["t"], f"{s['found']['by']} finds the body"),
           (s["meeting"]["t"], "meeting; vote table"), (s["eject"]["t"], f"{s['eject']['who']} thrown out"), (s["kill2"]["t"], f"{s['kill2']['victim']} killed in {s['kill2']['room']}"), (s["end"]["t"], "ending card")]
    ev += [(x["t"], f"camera: {x['look']} {x.get('zoom','')}") for x in data["shots"]] + [(x["t0"], f"words until {x['t1']}: \"{x['text']}\"") for x in data["words"]]
    return "\n".join(L + [f"{t:5.1f}  {e}" for t, e in sorted(ev, key=lambda e: e[0])])
