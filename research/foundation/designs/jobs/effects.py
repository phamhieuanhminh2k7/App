"""EFFECTS placed on moments of footage: which moments of a 40 s cooking clip get one, which effect, where, how long."""
import json, math
from xml.sax.saxutils import escape
ID = "effects"; TITLE = "effects placed on moments of a cooking clip"
PROPERTIES = {"new": "chosen", "shared": False, "check": "part", "reading": "short"}
PREDICT = {"design": "form", "why": "Nothing new is drawn and the pieces stand apart in time, but every row needs exact seconds and boxes; a worker that only picks moment, effect and side, with code writing the numbers, should be right most often and cheapest."}
W, H = 540, 960
LOW = 770   # below lie the subtitles
SHOTS = [  # name, from, to, colour that disappears in it, what is seen, keep free [(what, x, y, w, h)]
    ("shot 1", 0, 8, "white", "she stands behind the counter, a bowl before her, a bright kitchen", [("her face", 200, 150, 140, 170), ("the recipe card", 400, 420, 110, 140)]),
    ("shot 2", 8, 16, "yellow", "the pan from above, butter and batter; her face in a small round window", [("her face", 380, 70, 130, 150), ("the kitchen timer", 30, 640, 120, 80)]),
    ("shot 3", 16, 26, "orange", "she stands at the stove, the pan in her hand, warm light", [("her face", 60, 180, 170, 200), ("her hand on the handle", 420, 600, 100, 90)]),
    ("shot 4", 26, 34, "green", "the dog sits beside her before the garden door", [("her face", 330, 260, 150, 180)]),
    ("shot 5", 34, 40, "blue", "the table with the plate, she sits behind it, a blue wall", [("her face", 190, 200, 160, 190), ("the syrup jug", 400, 520, 90, 150)])]
EV = [  # id, second, sort, strength, box, what
    ("e01", 1.0, "hit", 3, (230, 570, 90, 70), "the first egg cracks on the edge of the bowl"),
    ("e02", 2.8, "hit", 2, (220, 570, 90, 70), "the second egg cracks"),
    ("e03", 4.6, "fail", 3, (250, 600, 60, 40), "a piece of shell falls into the batter"),
    ("e04", 6.6, "quiet", 1, (190, 560, 180, 110), "she stirs slowly"),
    ("e05", 8.9, "heat", 3, (200, 430, 140, 80), "the butter hisses in the pan"),
    ("e06", 10.4, "flow", 4, (170, 470, 200, 140), "the batter runs into the pan and spreads"),
    ("e07", 12.3, "quiet", 1, (150, 420, 240, 220), "she waits, nothing moves"),
    ("e08", 13.9, "heat", 2, (180, 450, 120, 60), "thin steam at the edge of the pan"),
    ("e09", 15.3, "heat", 3, (230, 500, 80, 60), "one large bubble bursts"),
    ("e10", 17.2, "talk", 2, (110, 330, 70, 40), "she says: now or never"),
    ("e11", 18.8, "heat", 4, (240, 540, 190, 90), "the pan smokes, it is much too hot"),
    ("e12", 20.0, "move", 3, (240, 480, 180, 120), "she pulls the pan back for the throw"),
    ("e13", 21.6, "hit", 4, (250, 500, 150, 90), "the pancake slaps down half on the edge of the pan"),
    ("e14", 23.6, "quiet", 1, (60, 180, 170, 200), "she stands frozen"),
    ("e15", 24.9, "fail", 3, (170, 640, 110, 70), "the pancake slides off the pan"),
    ("e16", 27.4, "hit", 5, (150, 520, 120, 110), "the dog snaps the pancake out of the air"),
    ("e17", 29.2, "quiet", 1, (60, 540, 200, 180), "the dog chews"),
    ("e18", 30.0, "talk", 3, (370, 390, 70, 40), "she laughs out loud"),
    ("e19", 32.3, "count", 4, (60, 540, 200, 180), "she counts: dog 1, cook 0"),
    ("e20", 35.0, "success", 4, (170, 600, 200, 110), "the second pancake lies golden on the plate"),
    ("e21", 36.8, "quiet", 1, (380, 520, 110, 150), "syrup runs slowly from the jug"),
    ("e22", 38.2, "success", 3, (240, 330, 60, 40), "the first bite, she nods")]
FX = [  # id, meaning, sorts, power, length, size, sits
    ("impact-star", "lines that burst out where something hits", ("hit",), 5, (0.4, 0.7), (240, 320), "on"),
    ("freeze-and-circle", "a rough circle is drawn round it while the picture stands", ("hit", "fail", "heat"), 4, (0.9, 1.3), (170, 230), "on"),
    ("glow", "a soft light with rays round a thing", ("success",), 4, (1.0, 1.6), (220, 300), "on"),
    ("counting-number", "a big number that counts and stops", ("count",), 4, (0.8, 1.4), (120, 180), "beside"),
    ("sparks", "small sparks that fly out", ("hit", "success"), 3, (0.4, 0.7), (110, 170), "on"),
    ("ring-on-footage", "a thin ring round a spot", ("fail", "move"), 3, (0.8, 1.4), (100, 170), "on"),
    ("cross-red", "a red felt-pen cross: wrong", ("fail",), 3, (0.6, 1.0), (100, 150), "beside"),
    ("tick-green", "a green felt-pen tick: right", ("success",), 3, (0.6, 1.0), (100, 150), "beside"),
    ("heat-waves", "heat that rises as wavy lines", ("heat",), 3, (0.9, 1.5), (130, 200), "beside"),
    ("arrow-bent", "a bent arrow that draws itself", ("flow", "move", "fail"), 3, (0.7, 1.2), (110, 170), "beside"),
    ("stream-of-dots", "drops that travel along a way", ("flow",), 3, (0.8, 1.4), (110, 160), "beside"),
    ("number-sticker", "one number as a cut-out sticker", ("count",), 3, (0.8, 1.4), (100, 150), "beside"),
    ("steam-puffs", "puffs of steam that drift up", ("heat",), 2, (1.0, 1.6), (120, 180), "beside"),
    ("sound-bows", "bows that spread from a sound", ("hit", "talk", "heat"), 2, (0.5, 0.9), (90, 140), "beside"),
    ("speech-bubble", "a small bubble with ha!", ("talk",), 2, (0.9, 1.5), (120, 170), "beside")]
E = {e[0]: e for e in EV}; F = {f[0]: f for f in FX}
COL = {"white": "#ffffff", "yellow": "#ffd91a", "red": "#f0322c", "green": "#2fc75a", "orange": "#ff8a1f", "blue": "#2f8dff"}
INS = ("pop", "draw", "fade")
def shot(t): return next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1])
MUST = [e[0] for e in EV if e[3] >= 4]
INPUT = ("THE CLIP: 40 seconds, upright, 540 wide and 960 high (x to the right, y downwards, 0,0 is the top left corner). A woman bakes pancakes; the throw goes wrong and her dog catches the pancake. "
 "The point of the video is the dog's catch (e16).\nBoxes are x, y, width, height; x, y is the top left corner.\n\nSHOTS (a hard cut between them)\n"
 + "\n".join(f"{n}: {a} to {b} s | {d} | colour that disappears in it: {c} | must stay visible the whole shot: " + "; ".join(f"{k} ({x}, {y}, {w}, {h})" for k, x, y, w, h in ks) for n, a, b, c, d, ks in SHOTS)
 + "\n\nLOG OF MOMENTS: id | second | sort | strength 1 to 5 | box | what happens\n" + "\n".join(f"{i} | {t} | {k} | {s} | {', '.join(map(str, b))} | {w}" for i, t, k, s, b, w in EV)
 + "\n\nSHELF OF EFFECTS: name | what it is | for moments of the sort | power 1 to 5 | length in s | size (side of its square, px) | sits\n"
 + "\n".join(f"{n} | {m} | {', '.join(k)} | {p} | {l[0]} to {l[1]} | {z[0]} to {z[1]} | {s}" for n, m, k, p, l, z, s in FX))
GOAL = ("Choose which moments of this clip deserve an effect, and which effect, where, how large, how long and in which colour. The viewer scrolls on a phone. Good means: the effects make the joke land (the dog's catch is the loudest thing "
 "of the video), each one says what happens at that very moment, the quiet moments stay quiet, and nobody misses a face because of an effect.")
RULES = ["8 or 9 effects in the whole clip, each on another moment of the log. The row is named by the moment's id, and the same names stand in all four tables.",
 "Every moment of strength 4 or 5 gets an effect, and the moment e01 too (the first 2 seconds need one). Moments of the sort quiet get none.",
 "The sort of the moment is one the effect is for, by the shelf.",
 "The power of the effect is at most the strength of the moment and at least that strength minus 1. The dog's catch e16 gets the one effect of power 5, impact-star.",
 "The same effect never comes twice in a row, and at most 2 times in the clip.",
 "start is the second of the moment, at most 0.15 s away. The length is inside the effect's range from the shelf.",
 "Between the end of one effect (start + length) and the start of the next lie at least 1.2 s. An effect ends before or at the cut that ends its shot.",
 "x, y is the CENTRE of the effect's square, size its side, inside the effect's range. The square stays inside the picture: x from 20 to 520, y from 40 to 770 (below 770 are the subtitles).",
 "The square never touches the boxes that must stay visible in that shot.",
 "Effects that sit 'on': the centre x, y lies inside the moment's box. Effects that sit 'beside': the square does not overlap the moment's box, and the gap between the two (the larger one of the sideways and the up-down gap) is at most 40 px.",
 "The colour is not the one that disappears in the shot. cross-red is always red, tick-green always green.",
 "(eyes) Of several allowed effects the one that tells best what happens is taken, and the clip feels varied, not like the same trick again."]
FORM = """{"picks": [{"name": moment id such as "e01", "effect": name from the shelf, "why": up to 10 words}],
 "places": [{"name": same id, "x": centre in px, "y": centre in px, "size": side of the square in px}],
 "times": [{"name": same id, "start": second in the clip, "length": seconds}],
 "looks": [{"name": same id, "color": "white" | "yellow" | "red" | "green" | "orange" | "blue", "in": "pop" | "draw" | "fade"}]}
Every table has one row for each chosen moment, in the order of time."""
EXAMPLE = json.dumps({"picks": [{"name": "m02", "effect": "sparks", "why": "the hammer meets the nail"}, {"name": "m05", "effect": "cross-red", "why": "the board splits"}],
 "places": [{"name": "m02", "x": 300, "y": 500, "size": 130}, {"name": "m05", "x": 150, "y": 420, "size": 110}],
 "times": [{"name": "m02", "start": 3.2, "length": 0.5}, {"name": "m05", "start": 9.7, "length": 0.8}],
 "looks": [{"name": "m02", "color": "yellow", "in": "pop"}, {"name": "m05", "color": "red", "in": "draw"}]})
LAYERS = [{"name": "choice", "keys": ["picks"], "order": "decide which moments get an effect and which effect from the shelf"},
 {"name": "place", "keys": ["places"], "order": "give every chosen effect its centre and size"},
 {"name": "timing", "keys": ["times", "looks"], "order": "give every chosen effect its start, length, colour and way of coming in"}]
STRONG = "choice"
PIECES = [{"name": "shots 1 and 2", "order": "make only the rows for moments e01 to e09: exactly 3 effects"},
 {"name": "shot 3", "order": "make only the rows for moments e10 to e15: 2 effects"},
 {"name": "shots 4 and 5", "order": "make only the rows for moments e16 to e22: 3 or 4 effects"}]
KEYS = ("picks", "places", "times", "looks")
def _rows(v): return [r for r in v if isinstance(r, dict)] if isinstance(v, list) else []
def join(parts):
    return {k: [r for p in PIECES for r in _rows((parts.get(p["name"]) or {}).get(k))] for k in KEYS}
def _n(v):
    try: f = float(v) if not isinstance(v, bool) and v is not None else None
    except (TypeError, ValueError): return None
    return f if f is not None and math.isfinite(f) else None
def _over(a, b, tol=1.0):
    return min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) > tol and min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]) > tol
def _gap(a, b): return max(max(a[0], b[0]) - min(a[0] + a[2], b[0] + b[2]), max(a[1], b[1]) - min(a[1] + a[3], b[1] + b[3]), 0)
def _place_faults(fx, ev, x, y, s):
    """plain sentences about one square"""
    out = []; sq = (x - s / 2, y - s / 2, s, s); f = F[fx]; e = E[ev]
    if not f[5][0] - 1 <= s <= f[5][1] + 1: out.append(f"size {s:g} is not between {f[5][0]} and {f[5][1]} for {fx}")
    if sq[0] < 19 or sq[0] + s > 521 or sq[1] < 39 or sq[1] + s > LOW + 1: out.append(f"the square goes from x {sq[0]:g} to {sq[0]+s:g} and y {sq[1]:g} to {sq[1]+s:g}, allowed is x 20 to 520, y 40 to 770")
    for k, *b in shot(e[1])[5]:
        if _over(sq, b): out.append(f"the square (x {sq[0]:g} to {sq[0]+s:g}, y {sq[1]:g} to {sq[1]+s:g}) covers {k} (x {b[0]} to {b[0]+b[2]}, y {b[1]} to {b[1]+b[3]})")
    b = e[4]
    if f[6] == "on":
        if not (b[0] - 1 <= x <= b[0] + b[2] + 1 and b[1] - 1 <= y <= b[1] + b[3] + 1): out.append(f"the centre {x:g}, {y:g} is not inside the moment's box (x {b[0]} to {b[0]+b[2]}, y {b[1]} to {b[1]+b[3]}), {fx} sits on it")
    elif _over(sq, b): out.append(f"the square (x {sq[0]:g} to {sq[0]+s:g}, y {sq[1]:g} to {sq[1]+s:g}) lies over the moment's box (x {b[0]} to {b[0]+b[2]}, y {b[1]} to {b[1]+b[3]}), {fx} sits beside it")
    elif _gap(sq, b) > 41: out.append(f"the square is {_gap(sq, b):g} px away from the moment's box, at most 40")
    return out
def check(r):
    out = []
    def add(k, text, ev=None):
        d = {"key": k, "text": text}
        if ev in E: d["piece"] = PIECES[0 if ev < "e10" else 1 if ev < "e16" else 2]["name"]
        out.append(d)
    if not isinstance(r, dict): return [{"key": "picks", "text": "the result is not an object"}]
    T = {}
    for k in KEYS:
        v = r.get(k); T[k] = {}
        if not isinstance(v, list) or not v: add(k, f"the table {k} is missing or empty"); continue
        for q in v:
            n = str(q.get("name")).strip().lower() if isinstance(q, dict) else None
            if n not in E: add(k, f"{k}: a row has the name {n!r:.40}, that is no moment of the log")
            elif n in T[k]: add(k, f"{k}: {n} stands there twice")
            else: T[k][n] = q
    P = T["picks"]
    if r.get("picks") and not 8 <= len(P) <= 9: add("picks", f"there are {len(P)} effects, allowed are 8 or 9")
    if P:
        for n in ["e01"] + MUST:
            if n not in P: add("picks", f"{n} ({E[n][5]}) has no effect and must have one", n)
    for k in KEYS[1:]:
        if T[k]:
            for n in P:
                if n not in T[k]: add(k, f"{k}: the row for {n} is missing", n)
            for n in T[k]:
                if n not in P: add(k, f"{k}: {n} has a row but is not in picks", n)
    order = sorted(P, key=lambda n: E[n][1]); used = {}; last = None
    for n in order:
        fx = P[n].get("effect"); e = E[n]
        if not isinstance(fx, str) or fx not in F: add("picks", f"{n}: {str(fx)[:30]!r} is not on the shelf", n); last = None; continue
        f = F[fx]; used[fx] = used.get(fx, 0) + 1
        if e[2] == "quiet": add("picks", f"{n} is a quiet moment and must stay without an effect", n)
        elif e[2] not in f[2]: add("picks", f"{n}: {fx} is for {', '.join(f[2])}, the moment is of the sort {e[2]}", n)
        if n == "e16" and fx != "impact-star": add("picks", f"e16, the dog's catch, has {fx}; the point of the video needs impact-star, the strongest effect", n)
        elif e[2] != "quiet" and not e[3] - 1 <= f[3] <= e[3]: add("picks", f"{n}: {fx} has power {f[3]}, the moment of strength {e[3]} allows {e[3]-1} to {e[3]}", n)
        if fx == last: add("picks", f"{n}: {fx} comes twice in a row", n)
        last = fx
    for fx, c in used.items():
        if c > 2: add("picks", f"{fx} is used {c} times, at most 2")
    prev = None
    for n in order:
        fx = P[n].get("effect"); f = F.get(fx) if isinstance(fx, str) else None; e = E[n]
        q = T["places"].get(n)
        if q and f:
            v = [_n(q.get(c)) for c in ("x", "y", "size")]
            if None in v or v[2] <= 0: add("places", f"{n}: x, y or size is no number", n)
            else:
                for s in _place_faults(fx, n, *v): add("places", f"{n}: {s}", n)
        q = T["times"].get(n)
        if q:
            a, l = _n(q.get("start")), _n(q.get("length"))
            if a is None or l is None: add("times", f"{n}: start or length is no number", n)
            else:
                if abs(a - e[1]) > 0.155: add("times", f"{n}: starts at {a:g}, the moment is at {e[1]} (at most 0.15 s away)", n)
                if f and not f[4][0] - .011 <= l <= f[4][1] + .011: add("times", f"{n}: length {l:g} is not between {f[4][0]} and {f[4][1]} for {fx}", n)
                end = shot(e[1])[2]
                if a + l > end + .02: add("times", f"{n}: ends at {a+l:.2f}, after the cut at {end}", n)
                if prev and a - prev[1] < 1.2 - .02: add("times", f"{n}: only {a-prev[1]:.2f} s after the end of {prev[0]}, at least 1.2", n)
                prev = (n, a + l)
        q = T["looks"].get(n)
        if q:
            c = str(q.get("color")).lower()
            if c not in COL: add("looks", f"{n}: color {c[:20]!r} is not allowed", n)
            elif c == shot(e[1])[3]: add("looks", f"{n}: {c} disappears in {shot(e[1])[0]}, take another colour", n)
            if fx == "cross-red" and c != "red" or fx == "tick-green" and c != "green": add("looks", f"{n}: {fx} has the colour {c}", n)
            if q.get("in") not in INS: add("looks", f"{n}: in is {str(q.get('in'))[:20]!r}, allowed are pop, draw, fade", n)
    return out[:12]
CHOICE_FORM = """{"picks": [{"moment": id from the log, "effect": name from the shelf, "side": "left" | "right" | "above" | "below" (where a 'beside' effect should sit; "on" for the others),
 "size": "small" | "medium" | "large", "length": "short" | "medium" | "long", "color": "white" | "yellow" | "red" | "green" | "orange" | "blue", "in": "pop" | "draw" | "fade"}]}
8 or 9 rows. Code finds the exact place, size and seconds and keeps the visible boxes, the picture's edge and the cuts free; it takes another side or a smaller size when yours has no room."""
CHOICE_EXAMPLE = json.dumps({"picks": [{"moment": "m02", "effect": "sparks", "side": "on", "size": "medium", "length": "short", "color": "yellow", "in": "pop"}, {"moment": "m05", "effect": "cross-red", "side": "left", "size": "small", "length": "medium", "color": "red", "in": "draw"}]})
def build(c):
    rows = c.get("picks") if isinstance(c, dict) else None
    if not isinstance(rows, list) or not rows: raise ValueError("picks is missing or empty")
    R = {k: [] for k in KEYS}; seen = {}
    for q in rows:
        if not isinstance(q, dict): raise ValueError("a row of picks is no object")
        m, fx = str(q.get("moment")).strip().lower(), q.get("effect")
        if m not in E: raise ValueError(f"{m[:20]} is no moment of the log")
        if m in seen: raise ValueError(f"{m} is chosen twice")
        if not isinstance(fx, str) or fx not in F: raise ValueError(f"{m}: {str(fx)[:30]} is not on the shelf")
        if q.get("color") not in COL: raise ValueError(f"{m}: the colour {str(q.get('color'))[:20]} is not allowed")
        if q.get("in") not in INS: raise ValueError(f"{m}: in must be pop, draw or fade")
        seen[m] = q
    names = sorted(seen, key=lambda n: E[n][1])
    for i, m in enumerate(names):
        q = seen[m]; fx = q["effect"]; f = F[fx]; t = E[m][1]; bx, by, bw, bh = E[m][4]
        room = min(shot(t)[2] - t, (E[names[i + 1]][1] - 1.2 - t) if i + 1 < len(names) else 9)
        if room < f[4][0] - .001: raise ValueError(f"{m}: {fx} needs {f[4][0]} s, but only {max(room, 0):.1f} s are free before the cut or the next effect; choose a shorter effect or another moment")
        l = min(room, f[4][0] + (f[4][1] - f[4][0]) * {"short": 0, "long": 1}.get(q.get("length"), .5))
        want = f[5][0] + (f[5][1] - f[5][0]) * {"small": 0, "large": 1}.get(q.get("size"), .5); got = None
        sizes = [s for s in range(int(want), f[5][0] - 1, -5)] + [f[5][0]]
        sides = ["on"] if f[6] == "on" else sorted(["above", "right", "left", "below"], key=lambda s: s != q.get("side"))
        for sd in sides:
            for s in sizes:
                h = s / 2; best = []
                if sd == "on": cand = [(bx + bw * a / 10, by + bh * b / 10) for a in range(11) for b in range(11)]
                elif sd in ("left", "right"): cand = [(bx - g - h if sd == "left" else bx + bw + g + h, by + bh * a / 10) for g in (12, 5, 20, 30, 40) for a in range(-3, 14)]
                else: cand = [(bx + bw * a / 10, by - g - h if sd == "above" else by + bh + g + h) for g in (12, 5, 20, 30, 40) for a in range(-3, 14)]
                for x, y in cand:
                    if not _place_faults(fx, m, x, y, s): best.append((abs(x - bx - bw / 2) + abs(y - by - bh / 2), x, y))
                if best: got = (*min(best)[1:], s); break
            if got: break
        if not got: raise ValueError(f"{m}: there is no free room for {fx}; choose another effect")
        R["picks"].append({"name": m, "effect": fx, "why": E[m][5]}); R["places"].append({"name": m, "x": round(got[0]), "y": round(got[1]), "size": got[2]})
        R["times"].append({"name": m, "start": t, "length": round(l, 2)}); R["looks"].append({"name": m, "color": q["color"], "in": q["in"]})
    return R
def _get(r, k, n): return next((q for q in _rows(r.get(k)) if q.get("name") == n), {})
def _moved(b, a, n, d):
    p, q = _get(b, "places", n), _get(a, "places", n); v = [_n(z.get(c)) for z in (p, q) for c in ("x", "y")]
    return None not in v and math.hypot(v[0] - v[2], v[1] - v[3]) >= d
NOTES = [{"text": "The number when she counts dog against cook sits badly, put it on another spot next to the dog.", "may": ["places[e19].x", "places[e19].y", "places[e19].size"], "done": lambda b, a: _moved(b, a, "e19", 40)},
 {"text": "When the good pancake lies on the plate, I want that effect in another colour, or if it must keep its colour, another effect there.", "may": ["looks[e20]", "picks[e20]", "places[e20]", "times[e20].length"],
  "done": lambda b, a: bool(_get(a, "looks", "e20")) and (_get(a, "looks", "e20").get("color") != _get(b, "looks", "e20").get("color") or _get(a, "picks", "e20").get("effect") != _get(b, "picks", "e20").get("effect"))},
 {"text": "The effect on the very first egg is boring. Give me another one there.", "may": ["picks[e01]", "places[e01]", "times[e01]", "looks[e01]"], "done": lambda b, a: _get(a, "picks", "e01").get("effect") in F and _get(a, "picks", "e01").get("effect") != _get(b, "picks", "e01").get("effect")}]
STILLS = [1.25, 10.95, 19.3, 22.0, 27.6, 35.45]
# ---------- the picture
def _el(cx, cy, rx, ry, f, x=""): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{f}" {x}/>'
def _re(x, y, w, h, f, r=0, z=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {z}/>'
def _pa(d, f="none", s="none", w=0, x=""): return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
def _face(x, y, w, h, mood="smile"):
    cx, cy = x + w / 2, y + h / 2; s = w / 140
    m = {"smile": _pa(f"M{cx-22*s} {cy+38*s}Q{cx} {cy+58*s} {cx+22*s} {cy+38*s}", s="#8a3b2e", w=5 * s), "oh": _el(cx, cy + 45 * s, 12 * s, 16 * s, "#7a2f28"),
         "laugh": _pa(f"M{cx-30*s} {cy+32*s}H{cx+30*s}Q{cx} {cy+78*s} {cx-30*s} {cy+32*s}Z", "#7a2f28")}[mood]
    return (_el(cx, cy - 6 * s, w * .56, h * .56, "#5b3524") + _re(cx - 20 * s, y + h * .8, 40 * s, 60 * s, "#dd9f78", 14) + _el(cx, cy + 6 * s, w * .43, h * .46, "#f2bd97") + _pa(f"M{x+w*.06} {cy-8*s}Q{x+w*.2} {y-6*s} {cx+w*.15} {y+4*s}Q{x+w*.98} {y+h*.1} {x+w*.94} {cy-4*s}Q{cx+w*.2} {cy-40*s} {cx-w*.1} {cy-48*s}Q{x+w*.2} {cy-36*s} {x+w*.06} {cy-8*s}Z", "#5b3524")
            + _el(cx - 24 * s, cy + 4 * s, 6 * s, 8 * s, "#2b1d18") + _el(cx + 24 * s, cy + 4 * s, 6 * s, 8 * s, "#2b1d18") + _el(cx - 38 * s, cy + 28 * s, 11 * s, 7 * s, "#eb9a80") + _el(cx + 38 * s, cy + 28 * s, 11 * s, 7 * s, "#eb9a80") + m)
def _body(x, y, w, h, c, mood):
    cx = x + w / 2; b = y + h
    return _pa(f"M{cx-w*.95} 820Q{cx-w*.95} {b+30} {cx-22} {b+22}H{cx+22}Q{cx+w*.95} {b+30} {cx+w*.95} 820Z", c) + _pa(f"M{cx-w*.45} 820V{b+90}Q{cx} {b+120} {cx+w*.45} {b+90}V820Z", "#fff6e6") + _face(x, y, w, h, mood)
def _pancake(x, y, w, h, a=0): return f'<g transform="rotate({a} {x} {y})">' + _el(x, y + h * .22, w / 2, h / 2, "#a9641f") + _el(x, y, w / 2, h / 2, "#e9ad4b") + _el(x - w * .08, y - h * .06, w * .34, h * .3, "#f4c66d") + "</g>"
def _pan(x, y, w): return _re(x + w - 20, y + 8, 150, 20, "#3a3f46", 10) + _pa(f"M{x} {y}H{x+w}L{x+w-24} {y+54}Q{x+w/2} {y+64} {x+24} {y+54}Z", "#2c3036") + _el(x + w / 2, y, w / 2, 13, "#454b53")
def _scene(t):
    s = shot(t)[0]; bob = math.sin(t * 2.2) * 2
    if s == "shot 1":
        g = _re(0, 0, W, H, "#f6f1e7") + "".join(_re(x, y, 82, 52, "#fffdf8", 4) for x in range(-20, 540, 90) for y in range(330, 660, 60)) + _re(0, 60, 150, 220, "#d8c3a2", 10) + _re(390, 60, 150, 220, "#d8c3a2", 10) + _re(12, 72, 126, 196, "#e6d5b8", 6) + _re(402, 72, 126, 196, "#e6d5b8", 6)
        g += _body(200, 150 + bob, 140, 170, "#4d8f8b", "smile") + _re(400, 420, 110, 140, "#fff", 6, 'stroke="#c9b48f" stroke-width="3"') + "".join(_re(414, 440 + 20 * i, 82 - 14 * (i % 3), 7, "#b9a27c", 3) for i in range(6)) + _re(0, 655, W, 305, "#b98550") + _re(0, 655, W, 16, "#d6a570")
        g += _pa("M185 590H375Q370 690 280 692Q190 690 185 590Z", "#5c89b8") + _el(280, 590, 95, 20, "#7ba6d0") + _el(280, 593, 80, 14, "#f6dc83")
        if t < 4: q = max(0, min(1, (t - (1 if t < 2 else 2.8)) / .5)); g += _pa(f"M{252-q*10} {570-q*4}q-4 -40 23 -46v46z", "#f3dcc0") + _pa(f"M{298+q*10} {570-q*4}q4 -40 -23 -46v46z", "#ead0b0") + _el(275, 575 + 14 * q, 12 * q + .1, 14 * q + .1, "#ffb82e")
        return g
    if s == "shot 2":
        g = _re(0, 0, W, H, "#5f666e") + _re(20, 250, 500, 540, "#3d434a", 30) + _el(270, 520, 215, 215, "#23272c") + _el(270, 520, 188, 188, "#343a41") + _re(250, 730, 44, 260, "#1d2024", 20)
        if t >= 10.4: k = min(1, (t - 10.4) / 1.1) ** .5; g += _el(270, 540, 40 + 78 * k, 30 + 66 * k, "#e3b554") + _el(265, 536, 34 + 70 * k, 24 + 58 * k, "#f3d27e") + (_pa(f"M300 300Q286 420 {272} 530", s="#f3d27e", w=24) + _re(280, 262, 70, 58, "#e8eef2", 12) if t < 11.7 else "".join(_el(230 + 37 * (i % 3), 500 + 30 * (i // 3), 7, 6, "#d9a743") for i in range(9)))
        else: g += _pa("M205 470q30 -44 80 -30q60 6 46 46q-30 30 -70 18q-60 8 -56 -34z", "#ffe08a")
        return g + _re(30, 640, 120, 80, "#eef1f3", 14) + _re(42, 654, 96, 52, "#20342b", 6) + f'<text x="90" y="692" font-family="Arial" font-weight="700" font-size="32" text-anchor="middle" fill="#7df0a4">0:{int(40-t):02d}</text>' + _el(445, 145, 73, 83, "#fff") + _el(445, 145, 67, 77, "#4d8f8b") + _face(388, 82, 114, 128)
    if s == "shot 3":
        g = _re(0, 0, W, H, "#e9a468") + _re(300, 0, 170, 230, "#c9834a") + _re(280, 215, 210, 30, "#a9683a") + _re(0, 430, W, 260, "#dd9355") + _body(60, 180 + bob, 170, 200, "#4d8f8b", "oh" if t > 18.5 else "smile") + _re(0, 690, W, 270, "#7d8288") + _re(0, 690, W, 14, "#a9afb5") + _re(230, 672, 210, 18, "#30343a", 6)
        g += _re(190, 640, 240, 1, "#30343a") + _pa("M150 470Q300 690 440 640", s="#dd9f78", w=34) + _pan(235, 600, 200) + _el(465, 640, 44, 36, "#f2bd97")
        if t < 21: g += "".join(_el(280 + 40 * i + 6 * math.sin(t * 3 + i), 575 - 9 * i, 22, 15, "#fff", 'opacity=".35"') for i in range(4)) if t > 18.5 else ""
        g += _pancake(335, 588, 150, 28) if t < 21.2 else _pancake(330 - max(0, t - 24.6) * 150, 560 + max(0, t - 24.6) ** 2 * 130, 150, 34, 24 if t < 24.6 else 40)
        return g
    if s == "shot 4":
        g = _re(0, 0, W, H, "#cfe3c4") + _re(30, 90, 260, 600, "#eef7ee", 6) + _re(46, 106, 228, 570, "#a9d58f") + _el(120, 330, 90, 100, "#6fb35c") + _el(230, 380, 80, 110, "#5da04c") + _re(152, 90, 14, 600, "#eef7ee") + _body(330, 260 + bob, 150, 180, "#4d8f8b", "oh" if t < 29 else "laugh") + _re(0, 700, W, 260, "#a5744b") + "".join(_re(0, 740 + 50 * i, W, 4, "#8f6340") for i in range(4))
        g += _pa("M50 770Q40 640 110 620H190Q225 680 215 770Z", "#c98f55") + _pa("M52 740q-40 -20 -30 -70", s="#c98f55", w=18) + _re(170, 700, 26, 72, "#b97f47", 12) + _re(120, 700, 26, 72, "#b97f47", 12) + _el(140, 590, 62, 56, "#d9a066") + _pa("M92 560q-34 10 -26 74q30 0 36 -44z", "#8e5a30") + _pa("M160 575L232 560Q240 590 226 602L170 625Z", "#e8bb8a") + _el(230, 566, 12, 9, "#2b1d18") + _el(158, 572, 8, 9, "#2b1d18") + _re(96, 628, 80, 14, "#d23c3c", 7)
        return g + (_pancake(236, 598, 92, 26, 20) if t < 31 else "")
    g = _re(0, 0, W, H, "#9cc3e0") + _re(0, 480, W, 6, "#86b1d1") + _body(190, 200 + bob, 160, 190, "#4d8f8b", "smile") + _re(0, 640, W, 320, "#c08a58") + _re(0, 640, W, 14, "#dcab7b")
    return g + _pa("M408 548Q400 670 415 670H475Q490 670 482 548Z", "#a8541c") + _re(412, 520, 66, 32, "#7b3a10", 8) + _pa("M482 566q34 26 0 66", s="#a8541c", w=10) + _el(270, 684, 125, 28, "#e8eef2") + _el(270, 678, 100, 20, "#fff") + _pancake(270, 650, 160, 44) + _re(256, 618, 30, 18, "#fff2a8", 4)
def _ease(p): p = max(0, min(1, p)); return 1 - (1 - p) ** 3
def _fx(n, c, s, p, t, stop):
    """drawn round 0,0 in a square of side s; p 0..1 over its life"""
    h = s / 2; e = _ease(p * 2.2); k = "#1c1c1c"; w = max(4, s * .045)
    line = lambda d, ww=w: _pa(d, s=k, w=ww + 6, x='opacity=".55"') + _pa(d, s=c, w=ww)
    if n == "impact-star":
        pts = lambda a, b: "M" + "L".join(f"{math.cos(i*math.pi/14)*h*(a if i%2 else (b if i%4 else b*.86)):.1f} {math.sin(i*math.pi/14)*h*(a if i%2 else (b if i%4 else b*.86)):.1f}" for i in range(28)) + "Z"
        return f'<path d="{pts(.56*e, .99*e)}{pts(.42*e, .52*e)}" fill="{c}" stroke="{k}" stroke-width="5" stroke-linejoin="round" fill-rule="evenodd"/>'
    if n == "sparks": return "".join(line(f"M{math.cos(a)*h*(.35+.3*e):.1f} {math.sin(a)*h*(.35+.3*e):.1f}L{math.cos(a)*h*(.5+.45*e):.1f} {math.sin(a)*h*(.5+.45*e):.1f}") for a in [i * math.pi / 5 + .2 for i in range(10)])
    if n == "freeze-and-circle": L = 7 * h; return "".join(f'<path d="M{h*.5:.1f} {-h*.78:.1f}C{-h*.4:.1f} {-h*1.08:.1f} {-h:.1f} {-h*.5:.1f} {-h*.9:.1f} {h*.15:.1f}C{-h*.75:.1f} {h*1.02:.1f} {h*.7:.1f} {h*1.05:.1f} {h*.9:.1f} {h*.1:.1f}C{h*1.02:.1f} {-h*.65:.1f} {h*.2:.1f} {-h*1.0:.1f} {-h*.3:.1f} {-h*.82:.1f}" fill="none" stroke="{q}" stroke-width="{z}" stroke-linecap="round" stroke-dasharray="{L:.0f}" stroke-dashoffset="{L*(1-e):.0f}"/>' for q, z in ((k, w * 1.3 + 6), (c, w * 1.3)))
    if n == "ring-on-footage": return f'<circle r="{h*.92*(1.25-.25*e):.1f}" fill="none" stroke="{k}" stroke-width="{w+5:.1f}" opacity=".5"/><circle r="{h*.92*(1.25-.25*e):.1f}" fill="none" stroke="{c}" stroke-width="{w:.1f}"/>'
    if n == "glow": return f'<radialGradient id="gl"><stop offset="0" stop-color="{c}" stop-opacity=".75"/><stop offset=".55" stop-color="{c}" stop-opacity=".38"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient><circle r="{h*e:.1f}" fill="url(#gl)"/>' + "".join(f'<path d="M{math.cos(a-.05)*h*.62:.1f} {math.sin(a-.05)*h*.62:.1f}L{math.cos(a)*h*.98*e:.1f} {math.sin(a)*h*.98*e:.1f}L{math.cos(a+.05)*h*.62:.1f} {math.sin(a+.05)*h*.62:.1f}Z" fill="{c}" opacity=".9"/>' for a in [i * math.pi / 6 + p * .35 for i in range(12)])
    if n == "cross-red": return line(f"M{-h*.75} {-h*.75}L{h*.75} {h*.75}", s * .13) + line(f"M{h*.7} {-h*.8}L{-h*.75} {h*.7}", s * .13)
    if n == "tick-green": return line(f"M{-h*.75} {h*.05}L{-h*.2} {h*.62}L{h*.75} {-h*.68}", s * .14)
    if n == "heat-waves": return "".join(line(f"M{x*h:.1f} {h*.85:.1f}c{-h*.3:.1f} {-h*.3:.1f} {h*.3:.1f} {-h*.5:.1f} 0 {-h*.8:.1f}s{h*.25:.1f} {-h*.45:.1f} 0 {-h*.8*e:.1f}", s * .06) for x in (-.6, 0, .6))
    if n == "arrow-bent": return line(f"M{-h*.8} {-h*.6}Q{h*.55} {-h*.8} {h*.5} {h*.6}", s * .09) + line(f"M{h*.12} {h*.3}L{h*.52} {h*.78}L{h*.86} {h*.22}", s * .09)
    if n == "stream-of-dots": return "".join(_el(round((-.8 + 1.6 * q) * h, 1), round((-.55 + 1.1 * q * q + .1 * math.sin(q * 9)) * h, 1), s * .06, s * .06, c, f'stroke="{k}" stroke-width="3"') for q in [((i / 7) + p * .9) % 1 for i in range(7)])
    if n == "steam-puffs": return "".join(_el(round(x * h, 1), round((y - .2 * p) * h, 1), z * h, z * h * .8, c, f'opacity="{.85-.25*i}" stroke="{k}" stroke-opacity=".3" stroke-width="3"') for i, (x, y, z) in enumerate([(-.25, .55, .38), (.25, .1, .33), (-.1, -.35, .27)]))
    if n == "sound-bows": return "".join(line(f"M{-h*.7+r*h*.45:.1f} {-r*h*.8:.1f}A{r*h:.1f} {r*h:.1f} 0 0 1 {-h*.7+r*h*.45:.1f} {r*h*.8:.1f}", s * .08) for i, r in enumerate((.35, .68, 1.0)) if p * 3.5 >= i * .5)
    if n == "speech-bubble": return _pa(f"M{-h*.9} {-h*.7}H{h*.9}V{h*.35}H{-h*.1}L{-h*.45} {h*.85}L{-h*.5} {h*.35}H{-h*.9}Z", c, k, 5) + f'<text y="{h*.12:.0f}" font-family="Arial" font-weight="900" font-size="{s*.36:.0f}" text-anchor="middle" fill="{k}">ha!</text>'
    if n == "number-sticker": return f'<g transform="rotate(-7)"><rect x="{-h*.85:.1f}" y="{-h*.62:.1f}" width="{h*1.7:.1f}" height="{h*1.24:.1f}" rx="{h*.25:.1f}" fill="{c}" stroke="#fff" stroke-width="8"/><text y="{s*.15:.0f}" font-family="Arial" font-weight="900" font-size="{s*.42:.0f}" text-anchor="middle" fill="{k if c in ("#ffffff", "#ffd91a") else "#fff"}">1:0</text></g>'
    return f'<text y="{s*.2:.0f}" font-family="Arial" font-weight="900" font-size="{s*.58:.0f}" text-anchor="middle" fill="{c}" stroke="{k}" stroke-width="9" paint-order="stroke" stroke-linejoin="round">{"1:0" if p > .3 else "0:0"}</text>'
def svg(r, t):
    g = _scene(t)
    for q in _rows(r.get("picks")):
        n, fx = q.get("name"), q.get("effect"); T, P, L = (_get(r, k, n) for k in ("times", "places", "looks"))
        v = [_n(T.get("start")), _n(T.get("length")), _n(P.get("x")), _n(P.get("y")), _n(P.get("size"))]
        if None in v or not isinstance(fx, str) or fx not in F or v[1] <= 0 or v[4] <= 0 or not v[0] <= t <= v[0] + v[1]: continue
        a, l, x, y, s = v; p = (t - a) / l; c = COL.get(str(L.get("color")).lower(), "#ffffff"); how = L.get("in"); i = min(1, (t - a) / .2); sc = 1; op = min(1, (1 - p) * l / .12); clip = ""
        if how == "pop": sc = 1 + 2.2 * (i - 1) ** 3 + 1.2 * (i - 1) ** 2
        elif how == "fade": op *= i
        elif how == "draw": clip = f'<clipPath id="c{E[n][0] if n in E else "x"}"><rect x="{-s}" y="{-s}" width="{2*s*min(1,(t-a)/.3):.1f}" height="{2*s}"/></clipPath>'
        g += f'<g transform="translate({x:.1f} {y:.1f}) scale({max(.01, sc):.3f})" opacity="{max(0, op):.2f}">{clip}<g {("clip-path=" + chr(34) + "url(#c" + (n if n in E else "x") + ")" + chr(34)) if clip else ""}>{_fx(fx, c, s, p, t, n)}</g></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{g}</svg>'
def text(r):
    out = []
    for q in _rows(r.get("picks")):
        n = str(q.get("name")); T, P, L = (_get(r, k, q.get("name")) for k in ("times", "places", "looks")); e = E.get(n)
        out.append(f"{n} ({e[5] if e else 'no such moment'}, strength {e[3] if e else '?'}): {q.get('effect')} in {L.get('color')}, comes by {L.get('in')}, from {T.get('start')} s for {T.get('length')} s, centre {P.get('x')}, {P.get('y')}, size {P.get('size')}")
    return "\n".join(out) or "no effects"
def _full(rows):
    return {"picks": [{"name": n, "effect": f, "why": y} for n, f, y, *_ in rows], "places": [{"name": q[0], "x": q[3], "y": q[4], "size": q[5]} for q in rows],
            "times": [{"name": q[0], "start": q[6], "length": q[7]} for q in rows], "looks": [{"name": q[0], "color": q[8], "in": q[9]} for q in rows]}
GOOD = _full([("e01", "sparks", "the first crack", 275, 590, 150, 1.0, 0.5, "orange", "pop"), ("e03", "cross-red", "shell in the batter", 165, 540, 110, 4.6, 0.8, "red", "draw"),
 ("e06", "arrow-bent", "the batter runs in", 95, 470, 130, 10.4, 1.0, "white", "draw"), ("e11", "heat-waves", "much too hot", 335, 450, 150, 18.8, 1.3, "red", "fade"),
 ("e13", "freeze-and-circle", "half on the edge", 322, 560, 190, 21.6, 1.1, "yellow", "draw"), ("e16", "impact-star", "the dog's catch, the point", 200, 575, 260, 27.4, 0.6, "yellow", "pop"),
 ("e19", "counting-number", "the score of the joke", 350, 580, 160, 32.3, 1.3, "red", "pop"), ("e20", "glow", "golden at last", 270, 635, 250, 35.0, 1.5, "yellow", "fade"), ("e22", "tick-green", "it tastes", 270, 460, 110, 38.2, 0.9, "green", "draw")])
def _bad(k, n, **ch):
    b = json.loads(json.dumps(GOOD)); _get(b, k, n).update(ch); return b
def _without(n): return {k: [q for q in v if q["name"] != n] for k, v in GOOD.items()}
BAD = [(_bad("places", "e13", size=228), "covers her hand"), (_bad("times", "e06", start=11.0), "the moment is at"), (_bad("picks", "e16", effect="sparks"), "impact-star"), (_without("e19"), "must have one"),
 (_bad("looks", "e03", color="white"), "disappears"), (_bad("places", "e06", x=200), "lies over the moment"), (_bad("places", "e19", x=440), "px away"), (_bad("times", "e13", length=2.5), "not between"),
 (_full([("e04", "sparks", "", 280, 600, 120, 6.6, .5, "red", "pop")]), "quiet"), (_bad("places", "e20", y=690), "allowed is x 20")]
GOOD_CHOICE = {"picks": [{"moment": m, "effect": f, "side": s, "size": z, "length": l, "color": c, "in": i} for m, f, s, z, l, c, i in [
 ("e01", "sound-bows", "right", "large", "medium", "red", "pop"), ("e06", "stream-of-dots", "left", "large", "long", "blue", "fade"), ("e11", "heat-waves", "above", "large", "long", "red", "draw"), ("e13", "sparks", "on", "large", "medium", "yellow", "pop"),
 ("e16", "impact-star", "on", "large", "long", "yellow", "pop"), ("e18", "speech-bubble", "below", "medium", "short", "white", "pop"), ("e19", "number-sticker", "right", "large", "long", "red", "pop"), ("e20", "glow", "on", "large", "long", "yellow", "fade")]]}
