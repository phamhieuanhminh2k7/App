# The animation kit: made-up moments of an Among Us game that look like the game itself - the real Skeld map, the game's own
# crewmates walking, dying, shapeshifting, venting, ejected. An agent names a piece and a few plain slots; this code lays every part.
#   {"do": "animate", "piece": "walk", "id": "to_elec", "start": 12.0, "who": "rose", "from": "Cafeteria", "to": "Electrical"}
# The pieces: walk, room, kill, report, shapeshift, vent, ejected, map, go_back (PIECES below: their slots in plain words).
# Places are names (crew/skeld_places.json: rooms, halls, vents); colours are the game's 18. Nothing here is heard.
import os, json, math, heapq, difflib, re
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
from check import Refused

PLACES = json.load(open(os.path.join(APP, "crew", "skeld_places.json"), encoding="utf-8"))
COLORS = {   # the game's own colours: main, shade
    "red": [[197, 17, 17], [122, 8, 56]], "blue": [[19, 46, 209], [9, 21, 142]], "green": [[17, 127, 45], [10, 77, 46]], "pink": [[237, 84, 186], [171, 43, 173]],
    "orange": [[239, 125, 13], [179, 62, 21]], "yellow": [[246, 246, 88], [195, 136, 34]], "black": [[63, 71, 78], [30, 31, 38]], "white": [[214, 224, 240], [131, 148, 191]],
    "purple": [[107, 47, 187], [59, 23, 124]], "brown": [[113, 73, 30], [94, 38, 21]], "cyan": [[56, 254, 219], [36, 168, 190]], "lime": [[80, 239, 57], [21, 167, 66]],
    "maroon": [[95, 29, 46], [65, 15, 26]], "rose": [[236, 192, 211], [222, 146, 179]], "banana": [[240, 231, 168], [210, 188, 137]], "gray": [[117, 133, 147], [70, 86, 100]],
    "tan": [[145, 136, 119], [81, 65, 62]], "coral": [[215, 100, 100], [180, 67, 78]]}
ALSO = {"grey": "gray", "salami": "rose", "light pink": "rose", "dark red": "maroon", "light green": "lime", "beige": "tan"}
MAP_W, MAP_H = 8565, 4794
SCALE = 1.25                  # band pixels per map pixel in a room: about what the game shows in a Short
SPEED = 380                   # a crewmate walks about 380 map pixels a second
CREW = PLACES["crewmate_px"]  # a crewmate's height on the map
KIT = {   # resource id in a video -> (tag of the file in the skill's resources, what the project needs to know about it)
    "kit_map": ("animkit_skeld", {"type": "image"}),
    "kit_stars": ("animkit_stars", {"type": "image"}),
    "kit_crew": ("animkit_sheet", {"type": "image", "piece_at": [80, 100], "anchor": [89.7, 192.1], "tall": 170, "recolor": COLORS, "recipe": "the standing crewmate of the game's sheet"}),
    "kit_body": ("animkit_sheet", {"type": "image", "piece_at": [535, 860], "anchor": [536, 888.5], "tall": 170, "same_colors_as": "kit_crew", "recipe": "the dead body of the game's sheet"}),
    "kit_walk": ("animkit_walk", {"type": "animation", "loop": True, "anchor": [40, 95], "tall": 90, "same_colors_as": "kit_crew", "recipe": "the game's 12 walk frames, 24 a second"}),
    "kit_ejected": ("animkit_ejected", {"type": "image", "anchor": "center", "tall": 88, "same_colors_as": "kit_crew"}),
    "kit_egg": ("animkit_egg", {"type": "animation", "anchor": [222, 387], "tall": 249, "same_colors_as": "kit_crew", "recipe": "the Shapeshifter's egg, 1.46 s"}),
}
STYLES = {   # the looks of the kit's words, made in the video once
    "kit_name": {"font": "Arial Bold", "size": 30, "color": [255, 255, 255], "outline": True, "note": "a player's name over a crewmate, as in the game"},
    "kit_said": {"font": "Arial", "size": 54, "color": [255, 255, 255], "note": "the ejection line, as in the game"},
    "kit_what": {"font": "Arial Bold", "size": 120, "color": [255, 255, 255], "outline": True, "note": "the question mark over a missing crewmate"},
    "kit_sign": {"font": "Segoe UI Symbol", "size": 110, "color": [255, 255, 255], "outline": True, "note": "the rewind sign, the same every video"}}

# ---------------------------------------------------------------- places, colours, routes
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", str(s).lower().replace("-", " "))).strip()
def _names():
    out = {}
    for kind in ("rooms", "halls"):
        for n, r in PLACES[kind].items():
            for a in [n] + r.get("aliases", []): out[norm(a)] = (kind, n)
    return out
NAMES = _names()
def place(name):
    """a room or hall by any of its names -> (kind, its name, its entry)"""
    k = norm(name); k = re.sub(r"^(the|in|at|to|into) ", "", k); k = re.sub(r"^(the) ", "", k)
    hit = NAMES.get(k) or NAMES.get(k.replace("hallway", "hall").replace("corridor", "hall"))
    if not hit:
        close = difflib.get_close_matches(k, list(NAMES), 1, 0.75)
        if close: hit = NAMES[close[0]]
    if not hit: raise Refused(f"there is no place '{name}' on the Skeld. Rooms: {', '.join(PLACES['rooms'])}. Halls: {', '.join(PLACES['halls'])}")
    return hit[0], hit[1], PLACES[hit[0]][hit[1]]
def color(c):
    k = norm(c); k = ALSO.get(k, k)
    if k not in COLORS: raise Refused(f"there is no colour '{c}'. The game's colours: {', '.join(COLORS)}")
    return k
def vent(name):
    """a vent by its name or its room's name -> (name, entry)"""
    V = PLACES["vents"]
    for n, v in V.items():
        if norm(n) == norm(name): return n, v
    try: _, pn, _ = place(name)
    except Refused: pn = None
    for n, v in V.items():
        if v["room"] == pn: return n, v
    raise Refused(f"there is no vent '{name}'. Vents: {', '.join(V)}")
def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def route(a, b):
    """the walkable way between two places (or nodes) -> the points, along halls and through doors"""
    N = PLACES["nodes"]; A = a if a in N else place(a)[2]["floor"]; B = b if b in N else place(b)[2]["floor"]
    G = {}
    for x, y in PLACES["links"]: G.setdefault(x, []).append(y); G.setdefault(y, []).append(x)
    best, prev, todo = {A: 0}, {}, [(0, A)]
    while todo:
        d, n = heapq.heappop(todo)
        if n == B: break
        if d > best[n]: continue
        for m in G.get(n, []):
            e = d + dist(N[n], N[m])
            if e < best.get(m, 9e9): best[m] = e; prev[m] = n; heapq.heappush(todo, (e, m))
    if B not in best: raise Refused(f"no way found from {a} to {b}")
    out = [B]
    while out[-1] != A: out.append(prev[out[-1]])
    return [list(N[n]) for n in reversed(out)]
def length(P): return sum(dist(p, q) for p, q in zip(P, P[1:]))
def at(P, s):
    """the point s pixels along the way (before its start: back along the first step)"""
    if s <= 0 and len(P) > 1:
        d = dist(P[0], P[1]) or 1; return [P[0][0] + (P[0][0] - P[1][0]) * -s / d, P[0][1] + (P[0][1] - P[1][1]) * -s / d]
    for p, q in zip(P, P[1:]):
        d = dist(p, q)
        if s <= d: k = s / (d or 1); return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k]
        s -= d
    return list(P[-1])

# ---------------------------------------------------------------- a character over time
class Actor:
    """one crewmate in a piece: what it does when, laid as parts (standing, walking, a body, gone)"""
    def __init__(self, kit, who, label=None):
        self.kit, self.who, self.label, self.bits = kit, color(who), label, []          # bits: (t0, t1, kind, data)
    def stand(self, t0, t1, p, faces=None): self.bits.append((t0, t1, "stand", {"p": list(p), "faces": faces}))
    def body(self, t0, t1, p, faces=None, gone=None): self.bits.append((t0, t1, "body", {"p": list(p), "faces": faces, "gone": gone}))
    def walk(self, t0, t1, P, s0, s1, faces=None):
        """along the way P from s0 to s1 pixels, between t0 and t1 at one speed: one leg per straight stretch"""
        if t1 - t0 < 0.02 or abs(s1 - s0) < 1: self.stand(t0, t1, at(P, s1), faces); return
        cuts = [s0]; acc = 0
        for p, q in zip(P, P[1:]):
            acc += dist(p, q)
            if min(s0, s1) < acc < max(s0, s1): cuts.append(acc)
        cuts = sorted(set(cuts), reverse=s1 < s0) + [s1]; cuts = [c for k, c in enumerate(cuts) if k == 0 or abs(c - cuts[k - 1]) > 0.5]
        v = (s1 - s0) / (t1 - t0); f = faces
        for a, b in zip(cuts, cuts[1:]):
            ta, tb = t0 + (a - s0) / v, t0 + (b - s0) / v; pa, pb = at(P, a), at(P, b)
            if abs(pb[0] - pa[0]) > 8: f = "left" if pb[0] < pa[0] else "right"
            self.bits.append((ta, tb, "walk", {"p": pa, "q": pb, "faces": f, "speed": abs(v) / SPEED}))
        self.last_faces = f
    def where(self, t):
        for t0, t1, k, d in self.bits:
            if t0 - 1e-6 <= t <= t1 + 1e-6:
                if k == "walk": u = (t - t0) / max(1e-6, t1 - t0); return [d["p"][0] + (d["q"][0] - d["p"][0]) * u, d["p"][1] + (d["q"][1] - d["p"][1]) * u]
                return d["p"]
        return self.bits[-1][3].get("q", self.bits[-1][3]["p"]) if self.bits else None
    def parts(self, sid, n):
        """-> the scene's parts for this crewmate (ids from the scene's id)"""
        K = self.kit; out = []
        for j, (t0, t1, k, d) in enumerate(sorted(self.bits, key=lambda b: b[0])):
            if t1 - t0 < 0.01: continue
            pid = f"{sid}_{self.who}{n}_{j}"; res = {"stand": "kit_crew", "walk": "kit_walk", "body": "kit_body"}[k]
            it = {"id": pid, "kind": "image", "resource": res, "recolor": self.who, "height": round(K.h * (1 if k != "body" else 1.35), 1), "start": K.at(t0), "end": K.at(t1), "place": K.spot(d["p"])}
            if d.get("faces") == "left": it["faces"] = "left"
            if k == "walk":
                it["source"] = {"from": round((j * 0.37) % 0.5, 3), "speed": round(max(0.4, d["speed"]), 3)}
                it["changes"] = [{"at": K.at(t0), "over": round(t1 - t0, 3), "set": K.move(d["q"])}]
            for c in d.get("more", []): it.setdefault("changes", []).append(c)
            if d.get("enter"): it["enter"] = d["enter"]
            if k == "body" and d.get("gone") is not None: it.setdefault("changes", []).append({"at": K.at(d["gone"]), "over": 0.5, "ease": "smooth", "set": {"opacity": 0}})
            out.append(it)
            if self.label and k != "body":
                out.append({"id": pid + "_name", "kind": "text", "text": self.label, "style": "kit_name", "size": 30, "place": {"on": pid, "dx": 0, "dy": -round(K.h * 1.12)}})
        return out

class Kit:
    """the frame of one piece: its length, its camera, how map pixels become parts"""
    def __init__(self, sid, d, scale=SCALE, on_map=True, center=None):
        self.sid, self.d, self.scale, self.on_map = sid, d, scale, on_map; self.h = round(CREW * scale, 1); self.center = center
    def at(self, t): t = min(max(0.0, t), self.d); return f"{self.sid}.start + {round(t, 3)}" if t > 0 else f"{self.sid}.start"
    def spot(self, p):
        if self.on_map: return {"on_footage": [round(p[0], 1), round(p[1], 1)]}
        x, y = self.band(p); return {"x": x, "y": y}
    def move(self, q):
        if self.on_map: return {"spot_x": round(q[0], 1), "spot_y": round(q[1], 1)}
        x, y = self.band(q); return {"x": x, "y": y}
    def band(self, p):                        # the whole map laid as a picture in the band (piece map)
        c = self.center; return [round(540 + (p[0] - MAP_W / 2) * self.scale, 1), round(c + (p[1] - MAP_H / 2) * self.scale, 1)]
    def zoom(self): return round(MAP_H * self.scale / 1137, 4)
    def view(self, points):
        """camera steps [when 0..1, x, y, zoom] through these (time, map point) pairs; kept inside the map"""
        z = self.zoom(); hw, hh = 1080 / self.scale / 2, 1137 / self.scale / 2; out = []
        for t, p in points:
            u = round(min(max(t / self.d, 0), 1), 4)
            if out and u <= out[-1][0]: continue
            out.append([u, round(min(max(p[0], hw), MAP_W - hw), 1), round(min(max(p[1], hh), MAP_H - hh), 1), z])
        if not out or out[0][0] != 0: out.insert(0, [0, *(out[0][1:] if out else [MAP_W / 2, MAP_H / 2, z])])
        return out

# ---------------------------------------------------------------- the pieces
def spots_of(entry, n, skip=0):
    S = entry["spots"]; return [S[(k + skip) % len(S)] if k + skip < len(S) else [S[(k + skip) % len(S)][0] + 70 * ((k + skip) // len(S)), S[(k + skip) % len(S)][1] + 40] for k in range(n)]
def facing(p, toward): return "left" if toward[0] < p[0] - 5 else "right"
def crew_list(x):
    """'yellow' | ['yellow', 'lime'] | [{'who': 'yellow', ...}] -> [dict]"""
    if x is None: return []
    if isinstance(x, (str, dict)): x = [x]
    return [{"who": c} if isinstance(c, str) else dict(c) for c in x]

def p_walk(K, s):
    """who walks from a place to a place on the real map, the camera following; with: who follow one step behind; others: who stand somewhere on the way"""
    P = route(s["from"], s["to"]); L = length(P); d = K.d
    v = max(SPEED, L / d) if L / d <= SPEED * 2.2 else SPEED * 2.2
    s0 = max(0.0, L - v * d) if L / v > d else 0.0; t1 = min(d, (L - s0) / v)
    lead = Actor(K, s["who"], s.get("label")); lead.walk(0, t1, P, s0, L); lead.stand(t1, d, P[-1], getattr(lead, "last_faces", None))
    actors = [lead]; gap = 150
    for n, c in enumerate(crew_list(s.get("with")), 1):
        a = Actor(K, c["who"], c.get("label")); a.walk(0, t1, P, s0 - gap * n, L - gap * n); a.stand(t1, d, at(P, L - gap * n), getattr(a, "last_faces", None)); actors.append(a)
    for c in crew_list(s.get("others")):
        e = place(c.get("at") or s["to"])[2]; p = spots_of(e, 1, c.get("spot", 1))[0]; a = Actor(K, c["who"], c.get("label")); a.stand(0, d, p, facing(p, P[-1])); actors.append(a)
    cam = [(t, lead.where(t)) for t in sorted({0.0, t1, d} | {b[0] for b in lead.bits} | {b[1] for b in lead.bits})]
    return {"view": K.view(cam), "actors": actors}

def p_room(K, s):
    """several crewmates in one room or hall: standing, or walking about (moving: true); bodies lie on the floor (vanish: the second they fade)"""
    kind, pn, e = place(s["place"]); d = K.d; crew = crew_list(s.get("crew") or s.get("who")); bodies = crew_list(s.get("bodies")); actors = []
    S = spots_of(e, len(crew) + len(bodies)); mid = e["view"]
    for k, c in enumerate(crew):
        p = S[k]; a = Actor(K, c["who"], c.get("label"))
        if s.get("moving") or c.get("moving"):
            q = S[(k + 1) % len(S)] if len(S) > 1 else [p[0] + 200, p[1]]
            if dist(p, q) < 60: q = [p[0] + 220 * (1 if p[0] < mid[0] else -1), p[1]]
            P = [p, q]; t0 = 0.12 * d * (k % 3); t1 = min(d, t0 + max(0.6, dist(p, q) / SPEED))
            a.stand(0, t0, p, facing(p, q)); a.walk(t0, t1, P, 0, length(P)); a.stand(t1, d, q, getattr(a, "last_faces", None))
        else: a.stand(0, d, p, c.get("faces") or facing(p, mid))
        actors.append(a)
    for k, c in enumerate(bodies):
        p = S[len(crew) + k]; a = Actor(K, c["who"]); g = c.get("vanish", s.get("vanish"))
        a.body(0, d, p, c.get("faces"), None if g is None else float(g)); actors.append(a)
    drift = 18 * d                                  # the camera drifts a little: a still room never looks frozen
    return {"view": K.view([(0, [mid[0] - drift, mid[1]]), (d, [mid[0] + drift, mid[1]])]), "actors": actors}

def p_kill(K, s):
    """the impostor steps up to the victim and kills: a flash, the victim becomes a body, the impostor stands over it (then: stays | walks_away | vents)"""
    kind, pn, e = place(s["place"]); d = K.d; S = e["spots"]; vp = S[0]; side = 1 if vp[0] < e["view"][0] else -1
    kp0 = [vp[0] + side * 330, vp[1] + 40]; tk = round(d * float(s.get("kill_at", 0.5)), 3)
    killer = Actor(K, s["killer"], s.get("killer_label")); victim = Actor(K, s["victim"], s.get("victim_label"))
    t_go = max(0.0, tk - 330 / SPEED - 0.1)
    killer.stand(0, t_go, kp0, facing(kp0, vp)); P = [kp0, [vp[0] + side * 40, vp[1]]]; killer.walk(t_go, tk, P, 0, length(P))
    victim.stand(0, tk, vp, facing(vp, kp0)); body = [vp[0], vp[1] + 10]; victim.body(tk, d, body, facing(vp, kp0))
    victim.bits[-1][3]["enter"] = {"how": "pop", "length": 0.18}
    after = s.get("then", "stays")
    if after == "walks_away" and d - tk > 0.6:
        Q = [[vp[0] + side * 40, vp[1]], [vp[0] + side * 600, vp[1] + 60]]; killer.walk(tk + 0.25, d, Q, 0, length(Q))
        killer.stand(tk, tk + 0.25, Q[0], facing(Q[0], Q[1]))
    else:                                           # it steps back off the body, so the body is seen
        Q = [[vp[0] + side * 40, vp[1]], [vp[0] + side * 150, vp[1] - 10]]; killer.walk(tk + 0.15, min(d, tk + 0.45), Q, 0, length(Q)); killer.stand(tk, tk + 0.15, Q[0], facing(kp0, vp))
        killer.stand(min(d, tk + 0.45), d, Q[1], facing(Q[1], vp))
    actors = [killer, victim]
    for c in crew_list(s.get("others")):
        p = spots_of(e, 1, c.get("spot", 3))[0]; a = Actor(K, c["who"], c.get("label")); a.stand(0, d, p, facing(p, vp)); actors.append(a)
    fx = [{"type": "flash", "color": [255, 255, 255], "strength": 0.7, "start": K.at(tk), "length": 0.18}, {"type": "shake", "strength": 14, "start": K.at(tk), "length": 0.3}]
    return {"view": K.view([(0, [ (vp[0] + kp0[0]) / 2, vp[1] - 40])]), "actors": actors, "effects": fx}

def p_report(K, s):
    """who walks up to a body and reports it: the picture punches in on the body"""
    kind, pn, e = place(s["place"]); d = K.d; S = e["spots"]; bp = S[0]; side = -1 if bp[0] > e["view"][0] else 1
    rp0 = [bp[0] + side * 420, bp[1] - 60]; tr = round(d * float(s.get("report_at", 0.6)), 3); P = [rp0, [bp[0] + side * 130, bp[1] - 20]]
    rep = Actor(K, s["who"], s.get("label")); rep.walk(0, min(tr, length(P) / SPEED + 0.05), P, 0, length(P))
    rep.stand(min(tr, length(P) / SPEED + 0.05), d, P[-1], facing(P[-1], bp))
    body = Actor(K, s["body"]); body.body(0, d, bp, facing(bp, rp0)); actors = [rep, body]
    for c in crew_list(s.get("others")):
        p = spots_of(e, 1, c.get("spot", 2))[0]; a = Actor(K, c["who"], c.get("label")); a.stand(0, d, p, facing(p, bp)); actors.append(a)
    fx = [{"type": "punch", "strength": 1.35, "flash": 0.5, "start": K.at(tr), "length": 0.35}]
    return {"view": K.view([(0, [(bp[0] + rp0[0]) / 2, bp[1] - 40])]), "actors": actors, "effects": fx}

def p_shapeshift(K, s):
    """who turns into another colour with the game's own egg"""
    kind, pn, e = place(s.get("place", "Cafeteria")); d = K.d; p = e["spots"][0]; egg = 1.46
    sp = max(1.0, egg / max(0.5, d - 0.3)); t0 = max(0.0, min(0.5, d - egg / sp - 0.1)); burst = t0 + 1.0 / sp
    a = Actor(K, s["who"], s.get("label")); a.stand(0, t0, p, s.get("faces", "right"))
    b = Actor(K, s["into"], s.get("into_label")); b.stand(burst, d, p, s.get("faces", "right")); b.bits[-1][3]["enter"] = {"how": "pop", "length": 0.15}
    extra = [{"id": f"{K.sid}_egg", "kind": "image", "resource": "kit_egg", "recolor": a.who, "height": round(K.h * 1.25, 1), "start": K.at(t0), "end": K.at(min(d, t0 + egg / sp)),
              "place": K.spot([p[0], p[1] + 8]), "source": {"from": 0, "speed": round(sp, 3)}}]
    actors = [a, b]
    for c in crew_list(s.get("others")):
        q = spots_of(e, 1, c.get("spot", 1))[0]; o = Actor(K, c["who"], c.get("label")); o.stand(0, d, q, facing(q, p)); actors.append(o)
    return {"view": K.view([(0, e["view"])]), "actors": actors, "extra": extra}

def p_vent(K, s):
    """who goes into a vent (way: in), comes out (out), or both, from one vent to a linked one (through, with to)"""
    d = K.d; way = s.get("way", "in"); vn, v = vent(s.get("vent") or s.get("place")); a = Actor(K, s["who"], s.get("label")); vp = v["at"]
    def sink(t, p, f):                            # a hop, then down into the grate
        a.stand(t, t + 0.35, p, f); a.bits[-1][3]["more"] = [{"at": K.at(t), "over": 0.1, "ease": "out", "set": K.move([p[0], p[1] - 30])},
                                                             {"at": K.at(t + 0.1), "over": 0.2, "ease": "in", "set": {**K.move([p[0], p[1] + 25]), "scale": 0.35, "opacity": 0}}]
    def rise(t, p, f):
        a.stand(t, t + 0.35, p, f); a.bits[-1][3]["more"] = [{"at": K.at(t), "over": 0, "set": {**K.move([p[0], p[1] + 25]), "scale": 0.35, "opacity": 0}},
                                                             {"at": K.at(t), "over": 0.2, "ease": "out", "set": {**K.move([p[0], p[1] - 30]), "scale": 1, "opacity": 1}},
                                                             {"at": K.at(t + 0.2), "over": 0.15, "ease": "in", "set": K.move(p)}]
    cam = [(0, vp)]
    if way in ("in", "through"):
        tin = d * (0.55 if way == "in" else 0.3); p0 = [vp[0] - 260, vp[1] + 30]; P = [p0, vp]
        t0 = max(0.0, tin - length(P) / SPEED); a.stand(0, t0, p0, "right"); a.walk(t0, tin, P, 0, length(P)); sink(tin, vp, "right")
    if way == "through":
        wn, w = vent(s["to"]) if s.get("to") else next(((n, x) for n, x in PLACES["vents"].items() if x["group"] == v["group"] and n != vn), (vn, v))
        tout = d * 0.62; wp = w["at"]; rise(tout, wp, "right"); a.stand(tout + 0.35, d, wp, "right"); cam = [(0, vp), (tout - 0.01, vp), (tout, wp)]
    if way == "out":
        tout = d * 0.25; a.stand(0, tout, vp); a.bits[-1][3]["more"] = [{"at": K.at(0), "over": 0, "set": {"opacity": 0}}]
        rise(tout, vp, "right"); P = [vp, [vp[0] + 260, vp[1] + 30]]; a.walk(tout + 0.35, min(d, tout + 0.35 + length(P) / SPEED), P, 0, length(P)); a.stand(min(d, tout + 0.35 + length(P) / SPEED), d, P[-1], "right")
    actors = [a]
    for c in crew_list(s.get("others")):
        e = place(v["room"])[2]; q = spots_of(e, 1, c.get("spot", 1))[0]; o = Actor(K, c["who"], c.get("label")); o.stand(0, d, q, facing(q, vp)); actors.append(o)
    return {"view": K.view(cam), "actors": actors}

def p_ejected(K, s):
    """who drifts through space, turning, after the vote; text: the game's line typed out (e.g. 'Yellow was An Impostor.')"""
    d = K.d; who = color(s["who"]); out = [{"id": f"{K.sid}_flying", "kind": "image", "resource": "kit_ejected", "recolor": who, "height": 150, "place": {"x": -120, "y": 470},
          "changes": [{"at": K.at(0), "over": round(d, 3), "set": {"x": 1200, "y": 430, "rotation": -300 * d / 3}}]}]
    if s.get("text"):
        out.append({"id": f"{K.sid}_said", "kind": "text", "text": str(s["text"])[:60], "style": "kit_said", "size": 54, "place": {"x": 540, "y": 720},
                    "start": K.at(min(0.4, d / 4)), "reveal": {"how": "letters", "length": round(max(0.5, min(1.6, d * 0.45)), 2)}})
    return {"background": {"picture": "kit_stars", "view": [[0, 1100, 1300, 1.9], [1, 1300, 1300, 1.9]]}, "extra": out, "actors": []}

def p_map(K, s):
    """the whole Skeld from above with small crewmates: where everyone is (at), who runs where (go: from, to), who is nowhere (missing: a question mark)"""
    d = K.d; K.on_map = False; K.scale = 1080 / MAP_W; K.center = 568; K.h = float(s.get("size", 58))
    extra = [{"id": f"{K.sid}_ship", "kind": "image", "resource": "kit_map", "height": round(MAP_H * K.scale, 1), "place": {"x": 540, "y": K.center}}]
    actors = []; used = {}; stagger = min(0.25, d * 0.5 / max(1, len(crew_list(s.get("at"))) + 1))
    for k, c in enumerate(crew_list(s.get("at"))):
        pn = place(c["place"])[1]; j = used.get(pn, 0); used[pn] = j + 1; e = place(pn)[2]; p = e["spots"][(j * 2) % len(e["spots"])] if j else e["spots"][0]
        if j: p = [p[0] + 260 * j, p[1]]
        a = Actor(K, c["who"], c.get("label")); a.stand(k * stagger, d, p, c.get("faces")); a.bits[-1][3]["enter"] = {"how": "pop", "length": 0.2}; actors.append(a)
    for k, c in enumerate(crew_list(s.get("go"))):
        P = route(c["from"], c["to"]); L = length(P); v = max(SPEED * 3, L / max(0.5, d - 0.2)); t1 = min(d, L / v)
        a = Actor(K, c["who"], c.get("label")); a.walk(0, t1, P, 0, L); a.stand(t1, d, P[-1], getattr(a, "last_faces", None)); actors.append(a)
    for k, c in enumerate(crew_list(s.get("missing"))):
        x = 540 + (k - (len(crew_list(s["missing"])) - 1) / 2) * 200; t0 = min(d * 0.6, 0.3 + len(actors) * stagger)
        extra += [{"id": f"{K.sid}_lost{k}", "kind": "image", "resource": "kit_crew", "recolor": color(c["who"]), "height": 130, "place": {"x": x, "y": 1040}, "start": K.at(t0), "enter": {"how": "pop", "length": 0.25}},
                  {"id": f"{K.sid}_what{k}", "kind": "text", "text": "?", "style": "kit_what", "size": 120, "place": {"x": x + 95, "y": 900}, "start": K.at(t0 + 0.15), "enter": {"how": "pop", "length": 0.25},
                   "changes": [{"at": K.at(t0 + 0.4), "over": 0.25, "every": 0.5, "set": {"scale": 1.12}}]}]
    return {"background": {"picture": "kit_stars", "view": [[0, 1200, 1300, 2.2]]}, "extra": extra, "actors": actors}

PIECES = {   # name -> (the function, its slots in plain words, the shortest time it needs)
    "walk": (p_walk, "who, from, to (places); with: [colours following behind]; others: [{who, at: place}] standing", 1.0),
    "room": (p_room, "place; crew: [colours or {who, faces}]; moving: true = they walk about; bodies: [colours]; vanish: second the bodies fade", 0.5),
    "kill": (p_kill, "place, killer, victim; others: [colours watching]; kill_at: share of the time (0.5); then: stays | walks_away", 1.0),
    "report": (p_report, "place, who (reports), body (colour); others", 1.0),
    "shapeshift": (p_shapeshift, "place, who (before), into (after colour); others", 1.2),
    "vent": (p_vent, "who, vent (a vent or a room with one); way: in | out | through (with to: the vent it comes out of)", 1.0),
    "ejected": (p_ejected, "who; text: the line typed, e.g. 'Yellow was An Impostor.'", 1.0),
    "map": (p_map, "at: [{who, place}]; go: [{who, from, to}]; missing: [colours]", 0.8),
    "go_back": (None, "recording (its id), from, to: seconds of it played backwards fast, grey (the same every video)", 0.6),
}

# ---------------------------------------------------------------- into the video
def files():
    """the kit's own files in the skill's resources -> {tag: full path}"""
    import resources as R
    folder = R.skill_folder("among_us_short"); out = {}
    for x in R.index("skill", "among_us_short")["items"]:
        for t in x.get("tags", []):
            if t.startswith("animkit_"): out[t] = os.path.join(folder, x["file"])
    return out
def bring(ed, need):
    """brings the kit's pictures into the video once (the colours with them)"""
    for n, st in STYLES.items():
        if n not in ed.p["styles"]: ed.style(n, **st)
    F = None
    for rid in ["kit_crew"] + [n for n in need if n != "kit_crew"]:
        if rid in ed.p["resources"]: continue
        F = F or files(); tag, facts = KIT[rid]
        if tag not in F: raise Refused(f"the kit's picture '{tag}' is missing: run python tools/animkit_resources.py")
        ed.bring_in(rid, file=F[tag], **facts)

def animate(ed, piece, id=None, start=None, end=None, length=None, **slots):
    """the edit function: lays one piece of the kit as a shot of its own (it takes the place of todo_<id> if there is one).
    slots: the piece's own (from, to, who...); track: another track than the picture (an overlay) - then it needs end or length"""
    ed.need(); to = slots.pop("track", "picture")
    if piece not in PIECES: raise Refused(f"there is no piece '{piece}'. Pieces: " + "; ".join(f"{n} ({v[1]})" for n, v in PIECES.items()))
    if not id or not re.fullmatch(r"[a-z][a-z0-9_]*", str(id)): raise Refused("animate needs id: a name in small letters (the slot's name)")
    pr = ed.project(); todo = f"todo_{id}"
    if id in pr.items and pr.items[id].get("made_up") or (id in pr.items and piece == "go_back" and pr.items[id]["kind"] == "clip"):   # sent again: the new one takes its place
        if start is None: start = round(pr.span(id)[0], 3)
        ed.remove(items=id, then="stop"); pr = ed.project()
    if start is None and todo in pr.items: start = round(pr.span(todo)[0], 3)
    if start is None: raise Refused("animate needs start: the second it begins (or a slot todo_<id> to fill)")
    if todo in pr.items: ed.remove(items=todo, then="stop")
    fn, _, least = PIECES[piece]
    if piece == "go_back": return go_back(ed, id, start, end, length, **slots)
    bring(ed, ["kit_crew", "kit_walk", "kit_body", "kit_map", "kit_stars", "kit_egg", "kit_ejected"])
    tr = next(t for t in ed.p["tracks"] if t["id"] == to); shots = tr["kind"] == "shots"
    it = {"id": id, "kind": "scene", "made_up": True, "start": start, "background": {"color": [0, 0, 0]}, "parts": [{"id": f"{id}_x", "kind": "text", "text": " ", "style": "kit_name", "size": 10, "place": {"x": 0, "y": 0}}]}
    if not shots: it["end" if end is not None else "length"] = end if end is not None else (length or 2.0)
    ed.add(to=to, kind="scene", **{k: v for k, v in it.items() if k != "kind"})
    pr = ed.project()
    if shots: tr["items"].sort(key=lambda x: pr.when(("start", x["id"]))); pr = ed.project()     # a shot lasts until the next one: in the order of their starts
    a, b = pr.span(id); d = round(b - a, 3)
    if shots and (end is not None or length is not None):
        want = (end - a) if end is not None else length
        if abs(want - d) > 0.05: ed.warn.append((id, f"a shot lasts until the next one: it is {d:.2f} s, not {want:.2f} s"))
    if d < least: raise Refused(f"'{piece}' needs at least {least} s; this slot has {d:.2f} s")
    K = Kit(id, d)
    try: got = fn(K, slots)
    except KeyError as e: raise Refused(f"{piece} needs {e.args[0]}. Its slots: {PIECES[piece][1]}")
    except (TypeError, ValueError) as e: raise Refused(f"{piece}: {e}. Its slots: {PIECES[piece][1]}")
    parts = list(got.get("extra", []))[:1] if piece == "map" else []
    rest = list(got.get("extra", []))[1:] if piece == "map" else list(got.get("extra", []))
    for n, ac in enumerate(got["actors"]): parts += ac.parts(id, n)
    parts += rest
    node = next(x for x in tr["items"] if x["id"] == id)
    node["background"] = got.get("background") or {"picture": "kit_map", "view": got["view"]}
    node["parts"] = parts
    if got.get("effects"): node["effects"] = got["effects"]
    ed.did.append(f"{id}: {piece} ({len(parts)} parts, {d:.2f} s)")

def go_back(ed, id, start, end=None, length=None, recording=None, **slots):
    """'we have to go back to the beginning': the recording played backwards fast in grey, the same every video"""
    fr, to = slots.get("from"), slots.get("to")
    if not recording or fr is None or to is None: raise Refused("go_back needs recording (its id), from and to: the seconds played backwards (from the later one to the earlier one)")
    if recording not in ed.p["resources"] or ed.p["resources"][recording]["type"] != "footage": raise Refused(f"there is no recording '{recording}'")
    a, b = max(float(fr), float(to)), min(float(fr), float(to))
    it = {"id": id, "start": start, "source": {"from": a, "to": b}, "effects": [{"type": "rewind", "strength": 1}, {"type": "grey", "strength": 1}],
          "parts": [{"id": f"{id}_sign", "kind": "text", "text": "\u25c0\u25c0", "style": "kit_sign", "size": 110, "place": {"x": 150, "y": 140},
                     "changes": [{"at": f"{id}.start", "over": 0, "every": 0.5, "set": {"opacity": 0.15}}]}]}
    bring(ed, [])
    tr = next(t for t in ed.p["tracks"] if t["id"] == "picture")
    if end is not None or length is not None:
        nxt = sorted(ed.project().span(x["id"])[0] for x in tr["items"])
        if not any(abs(s - (end if end is not None else start + length)) < 0.05 for s in nxt): ed.warn.append((id, "a shot lasts until the next one starts"))
    ed.add(to="picture", kind="clip", resource=recording, **{k: v for k, v in it.items()})
