"""F: the roles say WHAT (walk behind mara; camera on pip and mara, close), code works out WHERE. -> the same data format."""
import math, sys, copy
sys.path[:0] = ["research/workers by role/minecraft story", "tools"]
import lib

INTENT = """# Intents (these REPLACE what FORMAT says about "to" and about shots: you write WHAT, code works out the coordinates and the camera)
"actors": "moves" give "to" as ONE of: [x,z] | {"near":"mara"} (walk up to her) | {"door":"outside"} (just outside the doorway) |
   {"door":"inside"} (inside the bank) | {"behind":"mara"} (queue behind her, away from the door). "at" (second 0) is [x,z] or {"door":"inside"}.
"shots": [ {"t0":0,"t1":3.5,"on":["pip","mara"],"size":"close"} ]  who must be seen in it and how close: close, medium or wide. No camera positions.
"""


def resolve(d):
    d = copy.deepcopy(d)
    try: dx = [int(v) for v in d["door"]["x"]]; dz = int(d["door"]["z"])
    except Exception: return d
    mid = (min(dx) + 1, dz + .5)
    actors = {a.get("id"): a for a in d.get("actors") or [] if isinstance(a, dict)}
    free = [a.get("at") for i, a in actors.items() if i != "hale" and isinstance(a.get("at"), list)]
    side = (1 if free[0][1] > mid[1] else -1) if free else -1
    inside, outside = [mid[0] - .5, dz + .5 - side * 3], [mid[0] - .5, dz + .5 + side * 1.6]
    now = {}
    for i, a in actors.items():
        at = a.get("at")
        if isinstance(at, dict): a["at"] = list(inside if at.get("door") == "inside" else outside)
        if isinstance(a.get("at"), list): now[i] = list(a["at"])
    moves = sorted(((float(m.get("t0", 0)), i, m) for i, a in actors.items() for m in a.get("moves") or [] if isinstance(m, dict)), key=lambda x: x[0])
    for _, i, m in moves:
        to = m.get("to")
        if isinstance(to, dict) and i in now:
            if "door" in to: q = list(inside if to["door"] == "inside" else outside)
            elif to.get("near") in now:
                o = now[to["near"]]; p = now[i]; l = math.dist(o, p) or 1
                q = [o[0] + (p[0] - o[0]) / l * 1.3, o[1] + (p[1] - o[1]) / l * 1.3]
            elif to.get("behind") in now:
                o = now[to["behind"]]; q = [o[0], o[1] + side * 1.6]
            else: continue
            m["to"] = [round(q[0], 2), round(q[1], 2)]
        if isinstance(m.get("to"), list): now[i] = list(m["to"])
    shots = d.get("shots")
    if shots and any("on" in s for s in shots if isinstance(s, dict)):
        d["shots"] = place(d, shots, side)
    return d


def from_lines(d):
    """one shot per narrator line (a shot lasts to the next line), showing everybody the line speaks of: no camera role"""
    L = []
    for l in d.get("lines") or []:
        try: L.append((float(l["t0"]), [a for a in l["about"] if a in lib.IDS]))
        except Exception: pass
    L.sort()
    while len(L) < 5 and L: L.append(((L[-1][0] + lib.DUR) / 2, L[-1][1])); L.sort()
    out = []
    for n, (t0, on) in enumerate(L):
        t1 = L[n + 1][0] if n + 1 < len(L) else lib.DUR
        out.append({"t0": 0 if n == 0 else t0, "t1": t1, "on": on, "size": "close" if len(on) < 2 else "medium"})
    return out


def place(d, shots, side):
    f = lib.Faults(); s = lib.Story({**d, "shots": []}, f)
    worlds = {}
    for k, w in s.world_at():
        if k % 6 == 0: worlds[k] = dict(w.c)
    out = []
    for sh in shots:
        try: t0, t1 = float(sh["t0"]), float(sh["t1"]); on = [a for a in sh["on"] if a in s.pos]
        except Exception: continue
        if not on: on = [i for i in s.pos][:1]
        ks = [k for k in range(int(t0 * 30), min(lib.N, int(t1 * 30))) if k % 6 == 0] or [min(lib.N - 1, int(t0 * 30))]
        pts = [s.pos[a][k] for k in ks for a in on]
        cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
        base = {"close": 4.5, "medium": 7, "wide": 10}.get(sh.get("size"), 7)
        best = None
        for dist in (base, base * 1.3, base * 1.7, base * .8, base * 2.2):
            for ang in (0, 25, -25, 45, -45, 65, -65):
                for h in (1.9, 3.0):
                    for fov in (50, 70, 85):
                        a = math.radians(ang)
                        eye = [cx + math.sin(a) * dist, -60 + h, cz + side * math.cos(a) * dist]
                        look = [cx, -59.2, cz]
                        score = 0.0
                        for k in ks:
                            w = lib.World(); w.c = worlds[k - k % 6]
                            if w.solid(*(math.floor(v) for v in eye)): score -= 50
                            for who in on:
                                x, z = s.pos[who][k]
                                p = lib.project(eye, look, fov, (x, -58.4, z)); q = lib.project(eye, look, fov, (x, -59, z))
                                if p and q and .08 < p[0] < .92 and .05 < p[1] < .55 and q[1] < .95 and not lib.hidden(w, eye, (x, -58.4, z)):
                                    size = 1.8 / math.dist(eye, (x, -59, z)) / (2 * math.tan(math.radians(fov * 1.1) / 2))
                                    score += (1 if size >= .12 else .4) + min(size, .45)
                        score = score / (len(ks) * len(on)) - abs(dist - base) * .004 - abs(ang) * .0005
                        if best is None or score > best[0]: best = (score, eye, look, fov)
        out.append({"t0": t0, "t1": t1, "from": [round(v, 2) for v in best[1]], "to": None, "look": [round(v, 2) for v in best[2]], "fov": best[3]})
    return out
