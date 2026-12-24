"""Test job: a map route with labels (upright). The mail van of a small island."""
import json, math, copy
import xml.sax.saxutils as sx

ID = "fresh_map"
TITLE = "a map route with labels for 17 seconds of talk"
PROPERTIES = {"new": "chosen", "shared": True, "check": "all", "reading": "short"}
PREDICT = {"design": "form", "why": "Nothing is drawn new, everything shares one map, and code can check all of it: the worker only has to choose sides, bends and words; code can work out every pixel and second."}

PLACES = {"Harnvik": (215, 705), "Saltmoor": (385, 640), "Eddaskar": (440, 470), "Twinfell": (250, 225),
          "Grey Hollow": (178, 375), "Brannock": (120, 540), "Little Orm": (300, 610)}
ROUTE = [("leg1", "Harnvik", "Saltmoor", 48), ("leg2", "Saltmoor", "Eddaskar", 37), ("leg3", "Eddaskar", "Twinfell", 64),
         ("leg4", "Twinfell", "Brannock", 71), ("leg5", "Brannock", "Harnvik", 39)]
TOTAL = 259
NAMED = ["Harnvik", "Saltmoor", "Eddaskar", "Twinfell", "Grey Hollow", "Brannock"]
COAST = [(270, 165), (370, 185), (440, 260), (485, 360), (500, 470), (475, 590), (450, 690), (360, 745), (270, 775), (170, 755),
         (110, 680), (70, 580), (60, 460), (90, 350), (110, 250), (180, 185)]
LAKE = (325, 385, 62, 72)
SCRIPT = ("Every morning the mail leaves Harnvik. First along the coast to Saltmoor, then up to Eddaskar. Around the lake it climbs to "
          "Twinfell, passes Grey Hollow without stopping, and drops to Brannock. One last road brings it home to Harnvik. "
          "Five roads, all together, before lunch.")
def _words():
    t, out = 0.3, []
    for w in SCRIPT.split():
        n = len(w.strip(".,")); d = 0.13 + 0.035 * n
        out.append((w, round(t, 2), round(t + d, 2)))
        t += d + (0.45 if w.endswith(".") else 0.25 if w.endswith(",") else 0.03)
    return out
WORDS = _words()
END = round(WORDS[-1][2] + 0.9, 1)
def _at(word, nth=0): return [s for w, s, e in WORDS if w.strip(".,") == word][nth]
SAID = {"Harnvik": _at("Harnvik"), "Saltmoor": _at("Saltmoor"), "Eddaskar": _at("Eddaskar"), "Twinfell": _at("Twinfell"),
        "Grey Hollow": _at("Grey"), "Brannock": _at("Brannock")}
ARRIVE = {"leg1": SAID["Saltmoor"], "leg2": SAID["Eddaskar"], "leg3": SAID["Twinfell"], "leg4": SAID["Brannock"], "leg5": _at("Harnvik", 1)}
SUM_AT = _at("together")
LAND, SEA, INK = "#efe3c8", "#7fb4c4", "#24323a"
SHAPES = ["van", "letter", "walker", "dot"]

INPUT = f"""The picture: one map of the small island Veyra, upright, 540 x 960 px, x to the right, y DOWN. The map itself (sea, land, lake, the seven dots) is already drawn by code.
Land colour {LAND}, sea and lake colour {SEA}. The video lasts {END} s. The strip below y = 800 belongs to the subtitles.

Places (centre of the dot, px; every dot has a radius of 9 px):
""" + "\n".join(f"- {n}: x {x}, y {y}" for n, (x, y) in PLACES.items()) + f"""

The coast, corner by corner (x, y): {', '.join(f'({x}, {y})' for x, y in COAST)}
The lake: an ellipse, centre (325, 385), 62 px to each side, 72 px up and down.

The mail van's round, five legs, in this order (road lengths from the post office):
""" + "\n".join(f"- {i}: {a} to {b}, {k} km" for i, a, b, k in ROUTE) + """
Also known: the side road into Grey Hollow is 12 km (the van does not take it); the island is 88 km long.

The narrator, word by word with the second at which each word begins:
""" + " ".join(f"{w}[{s:g}]" for w, s, e in WORDS)

GOAL = ("Make the route appear on the map in step with the narrator, for somebody who has never heard of this island and watches on a phone. "
        "Each road grows towards a place and arrives exactly when its name is spoken; the name stands beside its dot, easy to read, never on the line or on another name; "
        "at the end one number says how long the whole round is. Good means: at every second the eye knows where to look, the names sit close to their dots in a tidy way, and the roads look like roads, softly bent, not like a zigzag.")
RULES = [
    "legs: exactly the five legs leg1 to leg5 in the given order, with the given from and to.",
    "A leg ENDS (the line reaches the place) when the narrator begins the name of the place it goes to, at most 0.3 s earlier or later. For leg5 this is the second 'Harnvik'.",
    "A leg takes at least 0.8 s to draw, starts at 0 s or later, and starts only when the leg before it has ended (same second is allowed).",
    "bend: -60 to 60. The whole line stays on land, at least 6 px inside the coast, and at least 6 px outside the lake. It keeps 24 px or more from the centre of every dot that is not its own start or end.",
    "labels: one label for each place the narrator NAMES, and none for a place he does not name. A label appears when its name is first spoken, at most 0.2 s earlier or later.",
    "label size 22 to 32 px; gap 14 to 40 px; shift -40 to 40 px. Box of a label: width = 0.58 x size x number of letters (spaces count), height = 1.1 x size.",
    "A label box stays between x = 16 and x = 524 and between y = 30 and y = 800. It covers no other label, no dot (radius 9 px plus 3 px of air) and no part of the route (half the route's width plus 3 px of air).",
    "number: exactly one row, id 'distance'. It shows the length of the WHOLE round, all five legs added, written like '123 km'. It appears when 'together' begins, at most 0.3 s earlier or later, and stays to the end of the video.",
    "The number is 56 to 110 px high (size). Its box (width = 0.6 x size x letters, height = 1.1 x size, x and y are its CENTRE) keeps the same limits as a label: inside x 16 to 524 and y 30 to 800, not on a label, a dot or the route.",
    "Colours are written like #a1b2c3. Contrast (WCAG ratio) of the route colour with the land colour at least 3; of the label colour and the number colour with both land and sea at least 3. The marker's colour is not the route's colour.",
    "route_width 5 to 10 px. marker: exactly one row, id 'marker', shape van, letter, walker or dot, size 26 to 46 px. It rides at the tip of the growing line by itself.",
    "(eyes) Labels are close to their dots, sit on calm ground, and have one common size or two at most; the bends follow the shape of the island.",
]
FORM = """{"legs": [{"id": "leg1", "from": "place", "to": "place", "start": seconds, "end": seconds, "bend": px}, ...],
 "labels": [{"id": "place name", "side": "left|right|above|below", "gap": px, "shift": px, "size": px, "at": seconds}, ...],
 "style": [{"id": "style", "route_color": "#rrggbb", "route_width": px, "label_color": "#rrggbb"}],
 "marker": [{"id": "marker", "shape": "van|letter|walker|dot", "size": px, "color": "#rrggbb"}],
 "number": [{"id": "distance", "text": "123 km", "at": seconds, "x": px, "y": px, "size": px, "color": "#rrggbb"}]}
bend = how many px the MIDDLE of the leg is pushed sideways from the straight line: plus = to the right-hand side of somebody travelling along the leg, minus = to his left; 0 = straight. The line is one soft curve (quadratic) through that point.
side = where the label stands seen from the dot. gap = px from the dot's centre to the nearest edge of the label's box. For left and right the box is centred on the dot's height and shift moves it down (plus) or up (minus); for above and below it is centred on the dot's x and shift moves it right (plus) or left (minus)."""
EXAMPLE = json.dumps({"legs": [{"id": "leg1", "from": "Porto", "to": "Coimbra", "start": 0.9, "end": 2.4, "bend": 18}, {"id": "leg2", "from": "Coimbra", "to": "Lisbon", "start": 2.6, "end": 4.1, "bend": -22}],
    "labels": [{"id": "Porto", "side": "right", "gap": 16, "shift": -6, "size": 26, "at": 0.6}, {"id": "Coimbra", "side": "left", "gap": 18, "shift": 0, "size": 26, "at": 2.4}, {"id": "Lisbon", "side": "below", "gap": 16, "shift": 10, "size": 26, "at": 4.1}],
    "style": [{"id": "style", "route_color": "#8a2f1d", "route_width": 6, "label_color": "#1f2a30"}], "marker": [{"id": "marker", "shape": "dot", "size": 30, "color": "#1d4e89"}],
    "number": [{"id": "distance", "text": "313 km", "at": 5.2, "x": 270, "y": 90, "size": 76, "color": "#1f2a30"}]})
LAYERS = [{"name": "route", "keys": ["legs"], "order": "the five legs: when each one draws itself and how it bends"},
          {"name": "labels", "keys": ["labels", "style"], "order": "which places get a label, when, side, gap, shift and size; the colours and width of the route and labels"},
          {"name": "extras", "keys": ["marker", "number"], "order": "the travelling marker and the one number: what it says, when, where, how big"}]
STRONG = "labels"
PIECES = [{"name": "first half", "order": "make only the rows for leg1, leg2, leg3, the labels Harnvik, Saltmoor and Eddaskar, and the rows of style and marker; leave number empty"},
          {"name": "second half", "order": "make only the rows for leg4 and leg5, every other label that is needed, and the row of number; leave style and marker empty"}]
_P1 = {"leg1", "leg2", "leg3", "Harnvik", "Saltmoor", "Eddaskar", "style", "marker"}
def join(parts):
    out = {k: [] for k in ("legs", "labels", "style", "marker", "number")}
    for p in PIECES:
        d = parts.get(p["name"]) if isinstance(parts, dict) else None
        for k in out:
            v = d.get(k) if isinstance(d, dict) else None
            if isinstance(v, list): out[k] += [r for r in v if not (k in ("style", "marker", "number") and out[k])]
    return out

# ---------- geometry
def _smooth(pts, n=8):
    out = []; m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    return out
SHORE = _smooth(COAST)
def _inside(p, poly):
    c = False; x, y = p
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def _curve(a, b, bend, n=48):
    (x1, y1), (x2, y2) = PLACES[a], PLACES[b]; L = math.hypot(x2 - x1, y2 - y1) or 1
    cx = (x1 + x2) / 2 - (y2 - y1) / L * 2 * bend; cy = (y1 + y2) / 2 + (x2 - x1) / L * 2 * bend
    return [((1 - t) ** 2 * x1 + 2 * t * (1 - t) * cx + t * t * x2, (1 - t) ** 2 * y1 + 2 * t * (1 - t) * cy + t * t * y2) for t in (i / n for i in range(n + 1))]
def _box(name, side, gap, shift, size):
    x, y = PLACES[name]; w, h = 0.58 * size * len(name), 1.1 * size
    if side == "left": return (x - gap - w, y + shift - h / 2, x - gap, y + shift + h / 2)
    if side == "right": return (x + gap, y + shift - h / 2, x + gap + w, y + shift + h / 2)
    if side == "above": return (x + shift - w / 2, y - gap - h, x + shift + w / 2, y - gap)
    return (x + shift - w / 2, y + gap, x + shift + w / 2, y + gap + h)
def _pdist(p, b): return math.hypot(max(b[0] - p[0], 0, p[0] - b[2]), max(b[1] - p[1], 0, p[1] - b[3]))
def _overlap(a, b): return min(a[2], b[2]) - max(a[0], b[0]) > 0.5 and min(a[3], b[3]) - max(a[1], b[1]) > 0.5
def _lum(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [u / 12.92 if u <= .03928 else ((u + .055) / 1.055) ** 2.4 for u in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
def _contrast(a, b):
    x, y = sorted((_lum(a), _lum(b))); return (y + .05) / (x + .05)
def _hex(c): return isinstance(c, str) and len(c) == 7 and c[0] == "#" and all(k in "0123456789abcdefABCDEF" for k in c[1:])
def _num(v):
    if isinstance(v, bool): return None
    try: v = float(v)
    except (TypeError, ValueError): return None
    return v if math.isfinite(v) else None
def _rows(r, k): 
    v = r.get(k) if isinstance(r, dict) else None
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []

def _leg_faults(a, b, bend):
    pts = _curve(a, b, bend); out = []
    sea = [p for p in pts if not _inside(p, SHORE) or min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in SHORE) < 5]
    if sea: out.append(f"runs into the sea or closer than 6 px to the coast near x {sea[0][0]:.0f}, y {sea[0][1]:.0f}")
    wet = [p for p in pts if ((p[0] - LAKE[0]) / (LAKE[2] + 5.5)) ** 2 + ((p[1] - LAKE[1]) / (LAKE[3] + 5.5)) ** 2 < 1]
    if wet: out.append(f"goes through the lake or closer than 6 px to it near x {wet[len(wet)//2][0]:.0f}, y {wet[len(wet)//2][1]:.0f}")
    for n, q in PLACES.items():
        if n not in (a, b):
            d = min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in pts)
            if d < 23.5: out.append(f"passes {d:.0f} px from the dot of {n}, allowed is 24 px or more")
    return out

def check(result):
    F = []
    def f(key, text, row=None):
        d = {"key": key, "text": text}
        if row: d["piece"] = "first half" if row in _P1 else "second half"
        F.append(d)
    if not isinstance(result, dict): return [{"key": "legs", "text": "the result is no JSON object"}]
    for k in ("legs", "labels", "style", "marker", "number"):
        if not isinstance(result.get(k), list): f(k, f"the table {k} is missing or is no list")
    legs = {}; width = 7
    st = [r for r in _rows(result, "style") if r.get("id") == "style"]
    if len(st) != 1 or len(_rows(result, "style")) != 1: f("style", f"style must have exactly one row with id 'style', found {len(st)}", "style")
    else:
        s = st[0]; w = _num(s.get("route_width"))
        if w is None or not 5 <= w <= 10: f("style", f"style: route_width is {s.get('route_width')}, allowed is 5 to 10", "style")
        else: width = w
        for c, over in (("route_color", (("land", LAND),)), ("label_color", (("land", LAND), ("sea", SEA)))):
            if not _hex(s.get(c)): f("style", f"style: {c} is no colour like #a1b2c3", "style"); continue
            for n, g in over:
                q = _contrast(s[c], g)
                if q < 2.95: f("style", f"style: {c} {s[c]} has a contrast of {q:.1f} with the {n}, needed is 3", "style")
    prev = 0.0; order = []
    for r in _rows(result, "legs"): order.append(str(r.get("id")))
    if order != [x[0] for x in ROUTE]: f("legs", f"legs must be leg1 to leg5 in this order, once each; found {', '.join(order)[:80] or 'none'}")
    for i, a, b, km in ROUTE:
        rs = [r for r in _rows(result, "legs") if r.get("id") == i]
        if not rs: continue
        r = rs[0]
        if (r.get("from"), r.get("to")) != (a, b): f("legs", f"{i} goes from {r.get('from')} to {r.get('to')}, it must go from {a} to {b}", i)
        s, e, bd = _num(r.get("start")), _num(r.get("end")), _num(r.get("bend"))
        if s is None or e is None or bd is None: f("legs", f"{i}: start, end and bend must be numbers", i); continue
        if abs(e - ARRIVE[i]) > 0.35: f("legs", f"{i} ends at {e:g} s, but the narrator says {b} at {ARRIVE[i]:g} s (0.3 s allowed)", i)
        if e - s < 0.75: f("legs", f"{i} takes {e - s:.2f} s to draw, at least 0.8 s is needed", i)
        if s < prev - 0.03: f("legs", f"{i} starts at {s:g} s, before the leg before it has ended ({prev:g} s)", i)
        prev = max(prev, e)
        if abs(bd) > 60: f("legs", f"{i}: bend is {bd:g}, allowed is -60 to 60", i); bd = max(-60, min(60, bd))
        legs[i] = _curve(a, b, bd)
        for x in _leg_faults(a, b, bd): f("legs", f"{i} (bend {bd:g}) {x}", i)
    boxes = {}; seen = []
    def fits(key, name, b, row, own=None):
        if b[0] < 15.5 or b[2] > 524.5: f(key, f"{name} reaches from x {b[0]:.0f} to {b[2]:.0f}, allowed is 16 to 524", row)
        if b[1] < 29.5 or b[3] > 800.5: f(key, f"{name} reaches from y {b[1]:.0f} to {b[3]:.0f}, allowed is 30 to 800", row)
        for n, p in PLACES.items():
            if _pdist(p, b) < 11.5: f(key, f"{name} covers the dot of {n}, or stands closer than 3 px to it", row)
        for i, pts in legs.items():
            d = min(_pdist(p, b) for p in pts)
            if d < width / 2 + 2.5: f(key, f"{name} touches the route at {i}: {d:.0f} px from the middle of the line, needed is {width / 2 + 3:.1f} px", row)
        for n, o in boxes.items():
            if _overlap(b, o): f(key, f"{name} and the label {n} cover each other", row)
    for r in _rows(result, "labels"):
        n = r.get("id")
        if n not in PLACES: f("labels", f"the label {str(n)[:30]} is no place of the map"); continue
        if n in seen: f("labels", f"the label {n} is there twice", n); continue
        seen.append(n)
        if n not in NAMED: f("labels", f"{n} has a label, but the narrator never names it", n); continue
        v = {k: _num(r.get(k)) for k in ("gap", "shift", "size", "at")}
        if None in v.values() or r.get("side") not in ("left", "right", "above", "below"): f("labels", f"label {n}: side must be left, right, above or below, and gap, shift, size, at must be numbers", n); continue
        for k, lo, hi in (("gap", 14, 40), ("shift", -40, 40), ("size", 22, 32)):
            if not lo <= v[k] <= hi: f("labels", f"label {n}: {k} is {v[k]:g}, allowed is {lo} to {hi}", n)
        if abs(v["at"] - SAID[n]) > 0.25: f("labels", f"label {n} appears at {v['at']:g} s, but the name is first spoken at {SAID[n]:g} s (0.2 s allowed)", n)
        b = _box(n, r["side"], v["gap"], v["shift"], v["size"]); fits("labels", f"label {n}", b, n); boxes[n] = b
    for n in NAMED:
        if n not in seen: f("labels", f"the narrator names {n}, but it has no label", n)
    m = _rows(result, "marker")
    if len(m) != 1 or m[0].get("id") != "marker": f("marker", f"marker must have exactly one row with id 'marker', found {len(m)} rows", "marker")
    else:
        m = m[0]; z = _num(m.get("size"))
        if m.get("shape") not in SHAPES: f("marker", f"marker: shape is {str(m.get('shape'))[:20]}, allowed are {', '.join(SHAPES)}", "marker")
        if z is None or not 26 <= z <= 46: f("marker", f"marker: size is {m.get('size')}, allowed is 26 to 46", "marker")
        if not _hex(m.get("color")): f("marker", "marker: color is no colour like #a1b2c3", "marker")
        elif st and str(st[0].get("route_color")).lower() == m["color"].lower(): f("marker", "the marker has the same colour as the route", "marker")
    q = _rows(result, "number")
    if len(q) != 1 or q[0].get("id") != "distance": f("number", f"number must have exactly one row with id 'distance', found {len(q)} rows", "distance")
    else:
        q = q[0]; t = str(q.get("text", ""))
        if t.lower().replace(" ", "") != f"{TOTAL}km": f("number", f"the number says '{t[:30]}', but the five legs added are not that; write the length of the whole round like '123 km'", "distance")
        v = {k: _num(q.get(k)) for k in ("at", "x", "y", "size")}
        if None in v.values(): f("number", "number: at, x, y and size must be numbers", "distance")
        else:
            if abs(v["at"] - SUM_AT) > 0.35: f("number", f"the number appears at {v['at']:g} s, but 'together' begins at {SUM_AT:g} s (0.3 s allowed)", "distance")
            if not 56 <= v["size"] <= 110: f("number", f"the number's size is {v['size']:g}, allowed is 56 to 110", "distance")
            fits("number", "the number", _nbox(t, v), "distance")
        if not _hex(q.get("color")): f("number", "number: color is no colour like #a1b2c3", "distance")
        else:
            for n, g in (("land", LAND), ("sea", SEA)):
                c = _contrast(q["color"], g)
                if c < 2.95: f("number", f"the number's colour {q['color']} has a contrast of {c:.1f} with the {n}, needed is 3", "distance")
    return F[:12]
def _nbox(t, v):
    w, h = 0.6 * v["size"] * len(t), 1.1 * v["size"]
    return (v["x"] - w / 2, v["y"] - h / 2, v["x"] + w / 2, v["y"] + h / 2)

# ---------- the small form
PALETTES = {"red road": ("#b3301f", "#1f5673"), "blue road": ("#1c4f7c", "#c2452d"), "green road": ("#2c6140", "#b5432a"), "dark road": ("#2b2f3a", "#c2452d"), "plum road": ("#7a2c5e", "#1f5673")}
BENDS = {"straight": 0, "a little left": -14, "a little right": 14, "left": -30, "right": 30, "far left": -48, "far right": 48}
SPOTS = {"top left": 0, "top middle": 1, "top right": 2}
SIZES = {"small": 22, "normal": 25, "big": 28}
NSIZE = {"normal": 66, "big": 80, "huge": 94}
CHOICE_FORM = f"""{{"legs": [{{"id": "leg1", "bend": one of {list(BENDS)}, "pace": "slow|quick"}}, ... all five],
 "labels": [{{"id": "place name", "side": "left|right|above|below"}}, ... one for each place the narrator names, no other],
 "label_size": "small|normal|big", "colours": one of {list(PALETTES)}, "route": "thin|normal|thick", "marker": "van|letter|walker|dot",
 "number": {{"adds": ["the ids of the legs whose km are added"], "word": "the word of the narrator at which it appears", "spot": "top left|top middle|top right", "size": "normal|big|huge"}}}}
You only decide; code works out seconds, px, widths and the sum. left and right of a bend are seen by somebody travelling along the leg. slow = the road grows during the whole time since the last arrival, quick = only just before the name. If a wish does not fit (sea, lake, another name), code takes the nearest that does."""
CHOICE_EXAMPLE = json.dumps({"legs": [{"id": "leg1", "bend": "a little right", "pace": "slow"}, {"id": "leg2", "bend": "left", "pace": "quick"}],
    "labels": [{"id": "Porto", "side": "right"}, {"id": "Coimbra", "side": "left"}, {"id": "Lisbon", "side": "below"}],
    "label_size": "normal", "colours": "dark road", "route": "normal", "marker": "dot",
    "number": {"adds": ["leg1", "leg2"], "word": "total", "spot": "top middle", "size": "big"}})
def build(c):
    def bad(t): raise ValueError(t)
    def pick(v, table, what):
        if not isinstance(v, str) or v not in table: bad(f"{what} is {str(v)[:40]!r}, allowed are: {', '.join(table)}")
        return v
    if not isinstance(c, dict): bad("the choice is no JSON object")
    rows = {r.get("id"): r for r in _rows(c, "legs") if isinstance(r.get("id"), str)}
    ids = [x[0] for x in ROUTE]
    if set(rows) != set(ids): bad("legs must have one row for each of leg1 to leg5")
    legs, prev = [], 0.5
    for i, a, b, km in ROUTE:
        w = BENDS[pick(rows[i].get("bend"), BENDS, f"bend of {i}")]; pick(rows[i].get("pace"), ("slow", "quick"), f"pace of {i}")
        ok = [x for x in range(-58, 59, 2) if not _leg_faults(a, b, x)]
        bd = min(ok, key=lambda x: (abs(x - w), abs(x))); e = ARRIVE[i]
        s = prev + 0.1 if rows[i]["pace"] == "slow" else max(prev + 0.1, e - 1.1)
        legs.append({"id": i, "from": a, "to": b, "start": round(min(s, e - 0.82), 2), "end": e, "bend": bd}); prev = e
        if i == "leg1": legs[0]["start"] = round(max(SAID["Harnvik"] + 0.3, legs[0]["start"]), 2)
    size = SIZES[pick(c.get("label_size"), SIZES, "label_size")]; route, mark = PALETTES[pick(c.get("colours"), PALETTES, "colours")]
    wd = {"thin": 5, "normal": 7, "thick": 9}[pick(c.get("route"), ("thin", "normal", "thick"), "route")]
    shape = pick(c.get("marker"), SHAPES, "marker"); pts = [p for l in legs for p in _curve(l["from"], l["to"], l["bend"])]
    want = {}
    for r in _rows(c, "labels"):
        n = pick(r.get("id"), NAMED, "a label's id (a place the narrator names)"); want[n] = pick(r.get("side"), ("left", "right", "above", "below"), f"side of {n}")
    miss = [n for n in NAMED if n not in want]
    if miss: bad(f"a label is missing for {', '.join(miss)}, the narrator names it")
    def place(size):
        boxes, out = [], []
        for n in sorted(NAMED, key=lambda n: -len(n)):
            best = None
            for sd in ("left", "right", "above", "below"):
                for g in (16, 20, 26, 34):
                    for sh in range(-40, 41, 4):
                        b = _box(n, sd, g, sh, size)
                        if b[0] < 17 or b[2] > 523 or b[1] < 160 or b[3] > 798 or any(_overlap((b[0] - 5, b[1] - 3, b[2] + 5, b[3] + 3), o) for o in boxes): continue
                        if any(_pdist(p, b) < 14 for p in PLACES.values()) or min(_pdist(p, b) for p in pts) < wd / 2 + 5: continue
                        cost = (sd != want[n]) * 100 + g - 16 + abs(sh) * 0.8
                        if best is None or cost < best[0]: best = (cost, sd, g, sh, b)
            if not best: return None
            boxes.append(best[4]); out.append({"id": n, "side": best[1], "gap": best[2], "shift": best[3], "size": size, "at": SAID[n]})
        return sorted(out, key=lambda r: NAMED.index(r["id"]))
    labels = next((l for l in (place(s) for s in range(size, 21, -1)) if l), None)
    if not labels: bad("the labels do not fit beside each other with these sides and bends; choose other sides")
    q = c.get("number") if isinstance(c.get("number"), dict) else bad("number is missing")
    adds = q.get("adds")
    if not isinstance(adds, list) or not adds or any(a not in ids for a in adds if isinstance(a, str)) or any(not isinstance(a, str) for a in adds): bad("number: adds must be a list of leg ids, leg1 to leg5")
    word = str(q.get("word", "")).strip(".,'\" ").lower(); at = [s for w, s, e in WORDS if w.strip(".,").lower() == word]
    if not at: bad(f"number: the narrator never says '{word[:30]}'")
    txt = f"{sum(k for i, a, b, k in ROUTE if i in adds)} km"; ns = NSIZE[pick(q.get("size"), NSIZE, "size of the number")]; w = 0.6 * ns * len(txt)
    x = (24 + w / 2, 270, 516 - w / 2)[SPOTS[pick(q.get("spot"), SPOTS, "spot of the number")]]
    return {"legs": legs, "labels": labels, "style": [{"id": "style", "route_color": route, "route_width": wd, "label_color": INK}],
            "marker": [{"id": "marker", "shape": shape, "size": 38, "color": mark}],
            "number": [{"id": "distance", "text": txt, "at": at[-1], "x": round(x), "y": round(36 + ns * 0.55), "size": ns, "color": INK}]}

def _cell(r, k, c): 
    x = _rows(r, k); return x[0].get(c) if x else None
NOTES = [
    {"text": "The number with the kilometres could be a good bit bigger.", "may": ["number[distance].size", "number[distance].x", "number[distance].y"],
     "done": lambda b, a: (_num(_cell(a, "number", "size")) or 0) >= (_num(_cell(b, "number", "size")) or 0) + 5},
    {"text": "I don't like the colour of the road line. Give it another colour, please, one that is clearly different.", "may": ["style[style].route_color", "marker[marker].color"],
     "done": lambda b, a: _hex(_cell(a, "style", "route_color")) and _hex(_cell(b, "style", "route_color")) and
        sum(abs(int(_cell(a, "style", "route_color")[i:i+2], 16) - int(_cell(b, "style", "route_color")[i:i+2], 16)) for i in (1, 3, 5)) >= 60},
    {"text": "Take something else for the little thing that travels along the road, not this one.", "may": ["marker[marker]"],
     "done": lambda b, a: _cell(a, "marker", "shape") in SHAPES and _cell(a, "marker", "shape") != _cell(b, "marker", "shape")},
]
W, H = 540, 960
STILLS = [round(SAID["Saltmoor"] - 0.4, 2), round(SAID["Eddaskar"] + 0.3, 2), round(SAID["Twinfell"] - 0.5, 2), round(SAID["Grey Hollow"] + 0.6, 2), round(ARRIVE["leg5"] - 0.4, 2), round(END - 0.3, 2)]

def _ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def _pop(t, at, d=0.3):
    u = max(0, min(1, (t - at) / d)); return u, 1 - (1 - u) ** 3
def _marker(sh, z, col, x, y):
    s = z / 40; g = f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})" stroke="#fffaf0" stroke-width="2.5" stroke-linejoin="round">'
    if sh == "van": g += f'<path d="M-20 -9 Q-20 -14 -15 -14 L7 -14 Q11 -14 13 -10 L18 -2 Q20 0 20 3 L20 9 L-20 9 Z" fill="{col}"/><path d="M6 -10 L10 -10 L15 -2 L6 -2 Z" fill="#dff0f5" stroke="none"/><path d="M-15 -8 h13 v9 h-13 z M-15 -8 l6.5 5 l6.5 -5" fill="none" stroke="#fffaf0" stroke-width="1.6"/><circle cx="-10" cy="10" r="5" fill="{INK}"/><circle cx="11" cy="10" r="5" fill="{INK}"/>'
    elif sh == "letter": g += f'<rect x="-20" y="-13" width="40" height="27" rx="3" fill="{col}"/><path d="M-19 -12 L0 4 L19 -12" fill="none"/>'
    elif sh == "walker": g += f'<circle cx="1" cy="-15" r="6" fill="{col}"/><path d="M-3 -8 h8 l3 10 l-4 1 l-1 -3 l0 6 l6 13 l-6 1 l-5 -11 l-5 11 l-6 -1 l6 -14 l0 -5 l-4 4 l-3 -3 z" fill="{col}" stroke-width="1.8"/>'
    else: g += f'<circle r="15" fill="{col}"/><circle r="5" fill="#fffaf0" stroke="none"/>'
    return g + "</g>"
def svg(result, t):
    esc = lambda s: sx.escape(str(s), {'"': "&quot;"}); P = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    st = (_rows(result, "style") or [{}])[0]; col = st.get("route_color") if _hex(st.get("route_color")) else "#888888"
    lc = st.get("label_color") if _hex(st.get("label_color")) else "#888888"; wd = _num(st.get("route_width")) or 6
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="{SEA}"/>']
    for k, op in ((60, .10), (38, .14), (18, .22)): o.append(f'<polygon points="{P(SHORE)}" fill="none" stroke="#ffffff" stroke-opacity="{op}" stroke-width="{k}" stroke-linejoin="round"/>')
    for x, y in ((60, 200), (480, 180), (40, 760), (478, 780), (90, 860), (380, 850), (250, 905), (450, 920)):
        o.append(f'<path d="M{x-14} {y} q7 -7 14 0 q7 7 14 0" fill="none" stroke="#ffffff" stroke-opacity=".4" stroke-width="2.5" stroke-linecap="round"/>')
    o.append(f'<polygon points="{P([(x, y + 6) for x, y in SHORE])}" fill="#4f8595" fill-opacity=".55"/><polygon points="{P(SHORE)}" fill="{LAND}" stroke="#c9b68c" stroke-width="3" stroke-linejoin="round"/>')
    for x, y, r in ((335, 225, 22), (385, 262, 16), (185, 275, 18), (215, 480, 15), (180, 620, 14), (420, 555, 13)):
        o.append(f'<path d="M{x-r} {y+r*.6:.0f} L{x} {y-r*.7:.0f} L{x+r} {y+r*.6:.0f} Z" fill="#dccda6"/><path d="M{x} {y-r*.7:.0f} L{x+r} {y+r*.6:.0f} L{x+r*.2:.0f} {y+r*.6:.0f} Z" fill="#cdbb8f"/>')
    o.append(f'<ellipse cx="{LAKE[0]}" cy="{LAKE[1]}" rx="{LAKE[2]}" ry="{LAKE[3]}" fill="{SEA}" stroke="#c9b68c" stroke-width="3"/>')
    legs = [r for r in _rows(result, "legs") if r.get("from") in PLACES and r.get("to") in PLACES and None not in (_num(r.get("start")), _num(r.get("end")), _num(r.get("bend")))]
    tip = PLACES[legs[0]["from"]] if legs else None; reached = {legs[0]["from"]} if legs else set()
    for r in legs:
        s, e = _num(r["start"]), _num(r["end"]); u = _ease((t - s) / max(e - s, .01))
        if t < s: continue
        pts = _curve(r["from"], r["to"], _num(r["bend"]), 60); k = u * 60; n = int(k); part = pts[:n + 1]
        if n < 60: a, b = pts[n], pts[n + 1]; part.append((a[0] + (b[0] - a[0]) * (k - n), a[1] + (b[1] - a[1]) * (k - n)))
        else: reached.add(r["to"])
        tip = part[-1]
        o.append(f'<polyline points="{P(part)}" fill="none" stroke="{col}" stroke-width="{wd:g}" stroke-linecap="round" stroke-linejoin="round"/>')
    for n, (x, y) in PLACES.items(): o.append(f'<circle cx="{x}" cy="{y}" r="7.5" fill="{col if n in reached else "#fffaf0"}" stroke="{INK}" stroke-width="3"/>')
    if tip: 
        m = (_rows(result, "marker") or [{}])[0]; o.append(_marker(m.get("shape"), min(_num(m.get("size")) or 30, 80), m.get("color") if _hex(m.get("color")) else "#888888", *tip))
    for r in _rows(result, "labels"):
        v = [_num(r.get(k)) for k in ("gap", "shift", "size", "at")]
        if r.get("id") not in PLACES or None in v or t < v[3]: continue
        b = _box(r["id"], r.get("side"), v[0], v[1], v[2]); a, g = _pop(t, v[3])
        o.append(f'<text x="{(b[0]+b[2])/2:.1f}" y="{b[1]+v[2]*.9+(1-g)*8:.1f}" font-size="{v[2]:g}" font-weight="700" text-anchor="middle" fill="{lc}" fill-opacity="{a:.2f}" textLength="{(b[2]-b[0])*.97:.1f}" lengthAdjust="spacingAndGlyphs">{esc(r["id"])}</text>')
    for q in _rows(result, "number"):
        v = {k: _num(q.get(k)) for k in ("at", "x", "y", "size")}
        if None in v.values() or t < v["at"]: continue
        a, g = _pop(t, v["at"], .4); o.append(f'<g transform="translate({v["x"]:g} {v["y"]:g}) scale({.7+.3*g:.3f})"><text y="{v["size"]*.36:.1f}" font-size="{v["size"]:g}" font-weight="800" text-anchor="middle" fill="{q.get("color") if _hex(q.get("color")) else "#888888"}" fill-opacity="{a:.2f}">{esc(q.get("text", ""))}</text></g>')
    return "".join(o) + "</svg>"
def text(result):
    o = []
    for r in _rows(result, "legs"): o.append(f"{r.get('id')}: {r.get('from')} to {r.get('to')}, {r.get('start')} to {r.get('end')} s, bend {r.get('bend')} px")
    for r in _rows(result, "labels"): o.append(f"label {r.get('id')}: {r.get('side')} of its dot, gap {r.get('gap')}, shift {r.get('shift')}, size {r.get('size')}, from {r.get('at')} s")
    for k in ("style", "marker", "number"): o += [f"{k}: " + ", ".join(f"{a} {b}" for a, b in r.items() if a != "id") for r in _rows(result, k)]
    return "\n".join(o)

def _leg(i, s, bend): a = next(x for x in ROUTE if x[0] == i); return {"id": i, "from": a[1], "to": a[2], "start": round(s, 2), "end": ARRIVE[i], "bend": bend}
def _lab(n, side, gap, shift, size=24): return {"id": n, "side": side, "gap": gap, "shift": shift, "size": size, "at": SAID[n]}
GOOD = {"legs": [_leg("leg1", SAID["Harnvik"] + .5, -10), _leg("leg2", ARRIVE["leg1"] + .1, 14), _leg("leg3", ARRIVE["leg2"] + .4, 42), _leg("leg4", ARRIVE["leg3"] + .4, 34), _leg("leg5", ARRIVE["leg4"] + .4, -14)],
        "labels": [_lab("Harnvik", "below", 15, 0), _lab("Saltmoor", "below", 15, 32), _lab("Eddaskar", "left", 18, 6), _lab("Twinfell", "above", 16, 0), _lab("Grey Hollow", "right", 16, 0), _lab("Brannock", "right", 18, -4)],
        "style": [{"id": "style", "route_color": "#b3301f", "route_width": 7, "label_color": INK}], "marker": [{"id": "marker", "shape": "van", "size": 40, "color": "#1f5673"}],
        "number": [{"id": "distance", "text": "259 km", "at": SUM_AT, "x": 270, "y": 86, "size": 84, "color": INK}]}
def _broken(fn): g = copy.deepcopy(GOOD); fn(g); return g
def _set(k, i, c, v): return lambda g: g[k][i].__setitem__(c, v)
BAD = [(_broken(_set("legs", 2, "bend", 0)), "lake"), (_broken(_set("legs", 3, "bend", 0)), "Grey Hollow"), (_broken(_set("legs", 1, "end", ARRIVE["leg2"] + 1)), "narrator says Eddaskar"),
       (_broken(lambda g: g["labels"].append(dict(_lab("Harnvik", "right", 16, 0), id="Little Orm"))), "never names"), (_broken(lambda g: g["labels"].pop()), "no label"),
       (_broken(_set("labels", 2, "side", "right")), "allowed is 16 to 524"), (_broken(_set("number", 0, "text", "220 km")), "whole round"), (_broken(_set("number", 0, "y", 200)), "covers the dot"), (_broken(_set("style", 0, "route_color", "#e8d8a0")), "contrast")]
GOOD_CHOICE = {"legs": [{"id": "leg1", "bend": "a little left", "pace": "slow"}, {"id": "leg2", "bend": "a little right", "pace": "slow"}, {"id": "leg3", "bend": "far right", "pace": "slow"}, {"id": "leg4", "bend": "right", "pace": "slow"}, {"id": "leg5", "bend": "a little left", "pace": "slow"}],
               "labels": [{"id": "Harnvik", "side": "below"}, {"id": "Saltmoor", "side": "below"}, {"id": "Eddaskar", "side": "left"}, {"id": "Twinfell", "side": "above"}, {"id": "Grey Hollow", "side": "right"}, {"id": "Brannock", "side": "right"}],
               "label_size": "normal", "colours": "blue road", "route": "normal", "marker": "letter", "number": {"adds": ["leg1", "leg2", "leg3", "leg4", "leg5"], "word": "together", "spot": "top middle", "size": "big"}}
