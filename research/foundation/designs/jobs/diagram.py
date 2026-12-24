"""test job: a diagram that builds itself (how a heat pump moves heat), upright 540x960"""
import json, copy, math, re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ID = "diagram"; TITLE = "a diagram that builds itself on the narrator's words"
PROPERTIES = {"new": "drawn", "shared": True, "check": "part", "reading": "short"}
PREDICT = {"design": "strongfirst", "why": "Something new is drawn and only eyes judge the little pictures, so the stronger model should make "
           "that layer; all parts share one picture, so workers side by side would collide; the places and seconds code can check, so Haiku can do the rest."}
W, H = 540, 960
STILLS = [1.6, 4.0, 6.6, 9.2, 11.6, 14.6]
LEFT, RIGHT, TOP, BOTTOM = 24, 516, 140, 800

SAID = ("Even cold outside air holds heat. A fan pushes it over the evaporator, where a liquid boils into gas. The compressor squeezes that gas hot. "
        "The condenser hands the heat to your room. The valve cools the liquid for another round. Nothing burns. The heat is only moved.")
def _words(said, total):
    raw = []; t = 0.0
    for w in said.split():
        d = 0.10 + 0.05 * len(w.strip(".,")); raw.append([w, t, t + d]); t += d + (0.35 if w[-1] == "." else 0.18 if w[-1] == "," else 0.02)
    k = total / raw[-1][2]
    return [(i + 1, w, round(a * k, 2), round(b * k, 2)) for i, (w, a, b) in enumerate(raw)]
WORDS = _words(SAID, 14.4)
END = 15.0
def _at(word, nth=1):
    hits = [w for w in WORDS if w[1].strip(".,").lower() == word]; return hits[nth - 1][2]
PARTS = {"outside_air": "outside", "fan": "fan", "evaporator": "evaporator", "compressor": "compressor", "condenser": "condenser", "room": "room", "valve": "valve"}
SPOKEN = {p: _at(w) for p, w in PARTS.items()}
SPOKEN_AS = {p: p.replace("_", " ") for p in PARTS}
MOVED = _at("moved")
FLOW = {("outside_air", "fan"): "cold air", ("fan", "evaporator"): "cold air", ("evaporator", "compressor"): "gas", ("compressor", "condenser"): "hot gas",
        ("condenser", "room"): "heat", ("condenser", "valve"): "warm liquid", ("valve", "evaporator"): "cold liquid"}
FLOWS = ["cold air", "gas", "hot gas", "heat", "warm liquid", "cold liquid"]
WARM_FLOWS = {"hot gas", "heat", "warm liquid"}
HOT = {"compressor", "condenser", "room"}

INPUT = ("THE NARRATOR'S WORDS (number, word, second it starts - second it ends):\n" + "\n".join(f"{n} {w} {a:.2f}-{b:.2f}" for n, w, a, b in WORDS) +
"\n\nThe video ends at 15.00 s.\n\nTHE MECHANISM (facts, checked): A heat pump heats a room with heat taken from outside. It has these seven parts; use exactly these ids: "
"outside_air, fan, evaporator, compressor, condenser, room, valve.\n"
"The fan takes in the outside air and blows this cold air over the evaporator. Inside the evaporator a very cold liquid takes the heat out of the air and boils into gas. "
"The gas goes on to the compressor, which squeezes it, and it leaves as hot gas for the condenser. The condenser gives the heat to the room; while doing so the gas becomes a warm liquid. "
"The warm liquid runs to the valve, which lets the pressure fall, and a cold liquid returns to the evaporator. That closes the loop.\n"
"So there are exactly seven connections, and everything that flows is one of: cold air, gas, hot gas, heat, warm liquid, cold liquid.\n"
"The cold side is outside_air, fan, evaporator, valve. The hot side is compressor, condenser, room.")
GOAL = ("Make the diagram of one upright short (540 x 960 px, watched on a phone) that explains how a heat pump moves heat. Boxes with a small drawing and a name arrive one after another, "
        "each on the word that names it; arrows show what flows where. It is good when somebody who never heard of a heat pump can follow the loop with a finger after one viewing: "
        "a calm, well-spaced layout, arrows that do not tangle, small drawings one recognises at once, and a clear cold side and hot side.")
RULES = [
 "All seven parts are there, each once, with the ids given; the label of a box holds the part's name as it is spoken (for example 'Outside air').",
 "All seven connections are there, each once, pointing the way the thing flows; the label is what flows there, from the list of six.",
 "Every box lies inside x 24 to 516 and y 140 to 800 (the title is above, the subtitles are below). Each box is at least 130 wide and 100 high. Between any two boxes there are at least 40 px, sideways or up and down.",
 "The boxes together use the picture: from the leftmost to the rightmost edge at least 380 px, from the highest to the lowest edge at least 480 px.",
 "A box's label is one line, size 22 to 32, and fits: 0.55 x size x letters + 24 is at most the box's width.",
 "An arrow is the straight line from the middle of one box to the middle of the other; the part between the two edges is seen and is at least 40 px long. It stays 8 px away from every other box, and no two arrows cross.",
 "An arrow's label has size 18: it is 9.9 px wide per letter and 24 px high. It sits 8 px beside the middle of the seen arrow, on its `side`: left or right (for upright arrows), above or below (for lying arrows). "
 "It may not touch any box, any arrow, or another label, and stays inside x 10 to 530.",
 "Colours are #rrggbb. Cold boxes are bluish (blue at least 40 above red, of 255), hot boxes reddish (red at least 40 above blue). Arrows the same way: hot gas, heat and warm liquid reddish; cold air, gas and cold liquid bluish.",
 "Contrast: a box's ink on its colour at least 4.5 to 1; an arrow's colour on the background at least 3 to 1.",
 "Each part has one drawing in a field 100 wide and 60 high (0,0 is top left): 3 to 25 shapes from path, rect, circle, ellipse, line, polyline, polygon (g is allowed), colours as #rrggbb or none, no text, no style, "
 "nothing outside the field, at least one colour with 2 to 1 contrast on the box's colour; no two drawings are the same.",
 "A part arrives on its word: from 0.05 s before to 0.25 s after the first word of its name starts. An arrow arrives 0.1 to 0.9 s after the later one of its two boxes. Nothing arrives less than 0.15 s after the thing before it.",
 "Emphasis has exactly two rows, the place the heat comes from and the place it ends in; both pulse on the word 'moved' (start within 0.15 s of it) and last 0.4 to 1.2 s, ending by 15.0.",
 "The title has one or two lines (split with |) of at most 22 letters each and says that heat is moved, not made: it holds the word 'heat' or 'warmth'.",
 "(eyes) The small drawings show the real thing, simply: one recognises a fan, a coil, a room without reading the name."]
FORM = """{"title": text, a | splits it into two lines,
 "background": "#rrggbb" of the whole picture,
 "parts": [{"id": one of the seven ids, "shape": "box" or "round" (round corners), "label": text in the box, "size": letter size px, "x": left edge px, "y": top edge px, "w": width px, "h": height px, "colour": "#rrggbb" of the box, "ink": "#rrggbb" of the label}],
 "links": [{"id": "<from>-<to>" (for example "tank-pipe"), "from": part id, "to": part id, "label": one of the six flows, "side": "left"|"right"|"above"|"below", "colour": "#rrggbb"}],
 "drawings": [{"id": part id, "svg": SVG shapes as one string with single quotes inside, in a field 100 x 60}],
 "times": [{"id": part id or link id, "at": second it arrives}],   (one row for every part and every link: 14 rows)
 "emphasis": [{"id": part id, "at": second the pulse starts, "seconds": how long}]}
The app draws the box, puts the drawing above the label (scaled into the box) and draws the arrow and its label."""
EXAMPLE = json.dumps({"title": "Heat for|your tea", "background": "#101826",
 "parts": [{"id": "plug", "shape": "box", "label": "Plug", "size": 26, "x": 60, "y": 180, "w": 170, "h": 120, "colour": "#2456b8", "ink": "#ffffff"},
           {"id": "coil", "shape": "round", "label": "Hot coil", "size": 26, "x": 300, "y": 620, "w": 170, "h": 120, "colour": "#b8401f", "ink": "#ffffff"}],
 "links": [{"id": "plug-coil", "from": "plug", "to": "coil", "label": "current", "side": "right", "colour": "#7fb4ff"}],
 "drawings": [{"id": "plug", "svg": "<rect x='32' y='20' width='36' height='28' rx='6' fill='#ffffff'/><rect x='40' y='6' width='6' height='14' fill='#c9d8ff'/><rect x='54' y='6' width='6' height='14' fill='#c9d8ff'/>"},
              {"id": "coil", "svg": "<path d='M10 30 q8 -30 16 0 t16 0 t16 0 t16 0' fill='none' stroke='#ffd9a0' stroke-width='6'/><circle cx='10' cy='30' r='4' fill='#ffffff'/><circle cx='74' cy='30' r='4' fill='#ffffff'/>"}],
 "times": [{"id": "plug", "at": 0.5}, {"id": "coil", "at": 1.9}, {"id": "plug-coil", "at": 2.3}],
 "emphasis": [{"id": "coil", "at": 3.4, "seconds": 0.7}]})
LAYERS = [
 {"name": "layout", "keys": ["title", "background", "parts"], "order": "Decide the title, the background and where every box sits, how large it is and its colours, so that the seven arrows that come later have short, free, straight ways and room for their labels."},
 {"name": "arrows", "keys": ["links"], "order": "Decide the seven arrows: from where to where, what flows, on which side of the arrow its label sits, the colour."},
 {"name": "drawing", "keys": ["drawings"], "order": "Draw the small picture of every part in its field of 100 x 60, visible on the colour of its box, all seven in one style."},
 {"name": "timing", "keys": ["times", "emphasis"], "order": "Decide the second at which every box and every arrow arrives, from the words, and the two pulses at the end."}]
STRONG = "drawing"
COLD_PIECE = {"outside_air", "fan", "evaporator", "valve"}
PIECES = [
 {"name": "cold side", "order": "Make the title, the background and only the rows for outside_air, fan, evaporator and valve, and for the arrows that START at one of them. Your area: the band y 140 to 290 over the full width, and below it only the right half (x 290 to 516)."},
 {"name": "hot side", "order": "Make only the rows for compressor, condenser and room, and for the arrows that START at one of them. Your area: the left half (x 24 to 250), y 320 to 800. The evaporator and the valve will stand to the right of you, the evaporator higher than the valve."}]

def _list(v): return [r for r in v if isinstance(r, dict)] if isinstance(v, list) else []
def join(parts):
    out = {}
    for p in parts.values():
        if not isinstance(p, dict): continue
        for k, v in p.items():
            if isinstance(v, list): out[k] = (out[k] if isinstance(out.get(k), list) else []) + v
            elif k not in out: out[k] = v
    return out

# ---------- small helpers
def _num(v):
    try:
        if isinstance(v, bool): return None
        f = float(v); return f if math.isfinite(f) else None
    except (TypeError, ValueError): return None
def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) else None
def _lum(c):
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = [f(v / 255) for v in c]; return 0.2126 * r + 0.7152 * g + 0.0722 * b
def _contrast(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True); return (x + 0.05) / (y + 0.05)
def _s(v): return v if isinstance(v, str) else "" if v is None else str(v)
def _box(p):
    v = [_num(p.get(k)) for k in "xywh"]
    return None if None in v or v[2] <= 0 or v[3] <= 0 else (v[0], v[1], v[0] + v[2], v[1] + v[3])
def _grow(b, d): return (b[0] - d, b[1] - d, b[2] + d, b[3] + d)
def _hit(a, b): return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
def _clip(p, q, b):
    """the part (t0, t1) of the line p-q inside box b, or None"""
    t0, t1 = 0.0, 1.0; dx, dy = q[0] - p[0], q[1] - p[1]
    for d, lo, hi, o in ((dx, b[0], b[2], p[0]), (dy, b[1], b[3], p[1])):
        if abs(d) < 1e-9:
            if o <= lo or o >= hi: return None
        else:
            a, c = sorted(((lo - o) / d, (hi - o) / d)); t0, t1 = max(t0, a), min(t1, c)
    return (t0, t1) if t0 < t1 else None
def _arrow(a, b):
    """the seen part of the arrow between two boxes: (start, end) or None"""
    p, q = ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    ca, cb = _clip(p, q, a), _clip(p, q, b)
    if not ca or not cb or ca[1] >= cb[0]: return None
    at = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    return at(ca[1]), at(cb[0])
def _cross(a, b):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(*a, b[0]) * o(*a, b[1]) < 0 and o(*b, a[0]) * o(*b, a[1]) < 0
def _plate(seg, text, side):
    mx, my = (seg[0][0] + seg[1][0]) / 2, (seg[0][1] + seg[1][1]) / 2; w, h = 9.9 * len(text), 24
    x, y = {"left": (mx - 8 - w, my - h / 2), "right": (mx + 8, my - h / 2), "above": (mx - w / 2, my - 8 - h), "below": (mx - w / 2, my + 8)}.get(side, (mx - w / 2, my - h / 2))
    return (x, y, x + w, y + h)
TAGS = {"g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}
def _fragment(s):
    """-> (root or None, plain fault or None)"""
    try: root = ET.fromstring("<svg>" + s + "</svg>")
    except ET.ParseError as e: return None, f"is broken SVG ({e})"
    n = 0
    for e in root.iter():
        if e is root: continue
        if e.tag not in TAGS: return None, f"uses <{_s(e.tag)[:20]}>, only path, rect, circle, ellipse, line, polyline, polygon and g are allowed"
        n += e.tag != "g"
        for k, v in e.attrib.items():
            if k.startswith("on") or "href" in k or k == "style" or "url(" in v: return None, f"uses the attribute {k[:20]}, which is not allowed"
    if not 3 <= n <= 25: return None, f"has {n} shapes, allowed are 3 to 25"
    if (root.text or "").strip() or any((e.tail or "").strip() or (e is not root and (e.text or "").strip()) for e in root.iter()): return None, "holds loose text, a drawing has no text"
    return root, None
def _outside(root):
    """the first simple shape that leaves the 100 x 60 field (shapes under a transform and paths are left to the eyes)"""
    def walk(e):
        for c in e:
            if "transform" in c.attrib: continue
            g = lambda k, d=0.0: (lambda v: d if v is None else v)(_num(c.get(k)))
            if c.tag == "rect": b = (g("x"), g("y"), g("x") + g("width"), g("y") + g("height"))
            elif c.tag == "circle": b = (g("cx") - g("r"), g("cy") - g("r"), g("cx") + g("r"), g("cy") + g("r"))
            elif c.tag == "ellipse": b = (g("cx") - g("rx"), g("cy") - g("ry"), g("cx") + g("rx"), g("cy") + g("ry"))
            elif c.tag == "line": b = (min(g("x1"), g("x2")), min(g("y1"), g("y2")), max(g("x1"), g("x2")), max(g("y1"), g("y2")))
            elif c.tag in ("polyline", "polygon"):
                v = [float(n) for n in re.findall(r"-?\d+\.?\d*", c.get("points", ""))]; xs, ys = v[0::2], v[1::2]
                b = (min(xs), min(ys), max(xs), max(ys)) if xs and ys else (0, 0, 0, 0)
            else: b = None
            if b and (b[0] < -1 or b[1] < -1 or b[2] > 101 or b[3] > 61): return f"{c.tag} reaching x {b[0]:.0f} to {b[2]:.0f}, y {b[1]:.0f} to {b[3]:.0f}"
            r = walk(c)
            if r: return r
    return walk(root)

def check(result):
    F = []
    def bad(key, text, row=None):
        f = {"key": key, "text": text}
        if row: f["piece"] = "cold side" if _s(row).split("-")[0] in COLD_PIECE else "hot side"
        F.append(f)
    r = result if isinstance(result, dict) else {}
    # parts
    parts = {}; boxes = {}; seen = set()
    for p in _list(r.get("parts")):
        i = _s(p.get("id"))
        if i not in PARTS: bad("parts", f"parts row '{i}' is none of the seven parts: {', '.join(PARTS)}"); continue
        if i in parts: bad("parts", f"part {i} is there twice", i); continue
        parts[i] = p; b = _box(p)
        if not b: bad("parts", f"part {i} needs numbers for x, y, w, h", i); continue
        boxes[i] = b
        if p.get("shape") not in ("box", "round"): bad("parts", f"part {i} has the shape '{_s(p.get('shape'))[:20]}', allowed are box and round", i)
        if b[0] < LEFT - 1 or b[2] > RIGHT + 1 or b[1] < TOP - 1 or b[3] > BOTTOM + 1:
            bad("parts", f"part {i} leaves the area: it covers x {b[0]:.0f} to {b[2]:.0f}, y {b[1]:.0f} to {b[3]:.0f}; allowed are x 24 to 516, y 140 to 800", i)
        if b[2] - b[0] < 129.5 or b[3] - b[1] < 99.5: bad("parts", f"part {i} is {b[2]-b[0]:.0f} x {b[3]-b[1]:.0f} px, at least 130 x 100 is needed", i)
        lab, size = _s(p.get("label")), _num(p.get("size"))
        if SPOKEN_AS[i] not in re.sub(r"\s+", " ", lab.lower()): bad("parts", f"the label of {i} is '{lab[:30]}', it must hold the name '{SPOKEN_AS[i]}'", i)
        if size is None or not 21.5 <= size <= 32.5: bad("parts", f"the label size of {i} is {_s(p.get('size'))[:12]}, allowed are 22 to 32", i)
        elif 0.55 * size * len(lab) + 24 > b[2] - b[0] + 1: bad("parts", f"the label of {i} does not fit: '{lab[:30]}' at size {size:g} needs {0.55*size*len(lab)+24:.0f} px, the box is {b[2]-b[0]:.0f} wide", i)
        c, k = _hex(p.get("colour")), _hex(p.get("ink"))
        if not c or not k: bad("parts", f"part {i} needs colour and ink as #rrggbb", i)
        else:
            if _contrast(c, k) < 4.45: bad("parts", f"the label of {i} is hard to read: contrast {_contrast(c, k):.1f} to 1, at least 4.5 is needed", i)
            d = c[0] - c[2]
            if i in HOT and d < 39: bad("parts", f"part {i} is on the hot side, its colour {p['colour']} is not reddish (red at least 40 above blue; it is {d})", i)
            if i not in HOT and d > -39: bad("parts", f"part {i} is on the cold side, its colour {p['colour']} is not bluish (blue at least 40 above red; it is {-d})", i)
    for i in PARTS:
        if i not in parts: bad("parts", f"part {i} is missing", i)
    ids = list(boxes)
    for n, a in enumerate(ids):
        for b in ids[n + 1:]:
            A, B = boxes[a], boxes[b]
            gap = max(B[0] - A[2], A[0] - B[2], B[1] - A[3], A[1] - B[3])
            if gap < 0: bad("parts", f"the boxes {a} and {b} overlap", b)
            elif gap < 39: bad("parts", f"the boxes {a} and {b} are only {gap:.0f} px apart, at least 40 are needed", b)
    if len(boxes) == 7:
        wide = max(b[2] for b in boxes.values()) - min(b[0] for b in boxes.values()); high = max(b[3] for b in boxes.values()) - min(b[1] for b in boxes.values())
        if wide < 379: bad("parts", f"the boxes use only {wide:.0f} px of the width, at least 380 are needed")
        if high < 479: bad("parts", f"the boxes use only {high:.0f} px of the height, at least 480 are needed")
    # title, background
    title = _s(r.get("title")); lines = title.split("|")
    if not title.strip(): bad("title", "the title is missing")
    else:
        if len(lines) > 2 or any(len(l.strip()) > 22 for l in lines): bad("title", f"the title '{title[:60]}' needs one or two lines (split with |) of at most 22 letters each")
        if not re.search(r"\b(heat|warmth)\b", title.lower()): bad("title", "the title does not hold the word heat or warmth")
    back = _hex(r.get("background"))
    if not back: bad("background", "the background must be #rrggbb")
    # links
    segs = {}; plates = {}; links = {}; pairs = set()
    for l in _list(r.get("links")):
        a, b = _s(l.get("from")), _s(l.get("to")); i = _s(l.get("id"))
        if i != f"{a}-{b}": bad("links", f"the arrow '{i[:40]}' must have the id '{a[:20]}-{b[:20]}'", a)
        if (a, b) not in FLOW:
            bad("links", f"the arrow from {a[:20]} to {b[:20]} points the wrong way round: it flows from {b} to {a}" if (b, a) in FLOW else f"there is no connection from {a[:20]} to {b[:20]} in the mechanism", a); 
            if (b, a) in FLOW: pairs.add((b, a))
            continue
        if (a, b) in pairs: bad("links", f"the arrow {i} is there twice", a); continue
        pairs.add((a, b)); links[i] = l; lab, side = _s(l.get("label")), l.get("side")
        if lab.strip().lower() != FLOW[a, b]: bad("links", f"the label of the arrow {i} is '{lab[:24]}', but what flows there is another of the six flows (read the mechanism)", a)
        warm = FLOW[a, b] in WARM_FLOWS; c = _hex(l.get("colour"))
        if not c: bad("links", f"the arrow {i} needs a colour as #rrggbb", a)
        else:
            d = c[0] - c[2]
            if warm and d < 39: bad("links", f"the arrow {i} carries something hot, its colour {l['colour']} is not reddish (red at least 40 above blue)", a)
            if not warm and d > -39: bad("links", f"the arrow {i} carries something cold, its colour {l['colour']} is not bluish (blue at least 40 above red)", a)
            if back and _contrast(c, back) < 2.95: bad("links", f"the arrow {i} is hard to see on the background: contrast {_contrast(c, back):.1f} to 1, at least 3 is needed", a)
        if side not in ("left", "right", "above", "below"): bad("links", f"the arrow {i} has the side '{_s(side)[:16]}', allowed are left, right, above, below", a); side = None
        if a in boxes and b in boxes:
            s = _arrow(boxes[a], boxes[b]); n = math.dist(*s) if s else 0
            if n < 39: bad("links", f"the seen part of the arrow {i} is {n:.0f} px long, at least 40 are needed: {a} and {b} must stand further apart", a)
            if s:
                segs[i] = s
                if side: plates[i] = _plate(s, lab, side)
    for a, b in FLOW:
        if (a, b) not in pairs: bad("links", f"the arrow from {a} to {b} is missing", a)
    names = list(segs)
    for n, i in enumerate(names):
        for p, b in boxes.items():
            if p not in i.split("-") and _clip(*segs[i], _grow(b, 7)): bad("links", f"the arrow {i} runs through or closer than 8 px to the box {p}", i)
        for k in names[n + 1:]:
            if _cross(segs[i], segs[k]): bad("links", f"the arrows {i} and {k} cross", i)
    pn = list(plates)
    for n, i in enumerate(pn):
        q = plates[i]
        if q[0] < 9 or q[2] > 531: bad("links", f"the label of the arrow {i} leaves the picture: x {q[0]:.0f} to {q[2]:.0f}, allowed are 10 to 530", i)
        for p, b in boxes.items():
            if _hit(_grow(q, -1), b): bad("links", f"the label of the arrow {i} ({q[2]-q[0]:.0f} px wide, on its {links[i].get('side')} side) lies on the box {p}", i)
        for k in names:
            if _clip(*segs[k], _grow(q, -1)): bad("links", f"the label of the arrow {i} is run through by {'its own arrow, take another side' if k == i else 'the arrow ' + k}", i)
        for k in pn[n + 1:]:
            if _hit(q, plates[k]): bad("links", f"the labels of the arrows {i} and {k} lie on each other", i)
    # drawings
    got = {}
    for d in _list(r.get("drawings")):
        i, s = _s(d.get("id")), _s(d.get("svg"))
        if i not in PARTS: bad("drawings", f"the drawing '{i[:20]}' belongs to none of the seven parts"); continue
        if i in got: bad("drawings", f"the drawing of {i} is there twice", i); continue
        root, why = _fragment(s)
        if s in got.values(): bad("drawings", f"the drawing of {i} is the same as another one", i)
        got[i] = s
        if why: bad("drawings", f"the drawing of {i} {why}", i); continue
        o = _outside(root)
        if o: bad("drawings", f"the drawing of {i} leaves its field of 100 x 60: a {o}", i)
        raw = [e.get(k) for e in root.iter() for k in ("fill", "stroke") if e.get(k) and e.get(k) != "none"]; cols = [_hex(c) for c in raw]
        if None in cols: bad("drawings", f"the drawing of {i} has the colour '{raw[cols.index(None)][:20]}', only #rrggbb or none are allowed", i)
        c = _hex(parts.get(i, {}).get("colour"))
        if c and None not in cols and not any(_contrast(c, k) >= 1.95 for k in cols): bad("drawings", f"the drawing of {i} cannot be seen on its box: no colour in it has 2 to 1 contrast on {parts[i]['colour']}", i)
    for i in PARTS:
        if i not in got: bad("drawings", f"the drawing of {i} is missing", i)
    # times
    at = {}
    for t in _list(r.get("times")):
        i, v = _s(t.get("id")), _num(t.get("at"))
        if i not in PARTS and tuple(i.split("-")) not in FLOW: bad("times", f"times has a row '{i[:40]}' that is no part and no arrow"); continue
        if v is None: bad("times", f"the time of {i} is no number", i); continue
        if i in at: bad("times", f"the time of {i} is there twice", i); continue
        at[i] = v
    for i, w in SPOKEN.items():
        if i not in at: bad("times", f"the time of {i} is missing", i)
        elif not w - 0.09 <= at[i] <= w + 0.29: bad("times", f"{i} arrives at {at[i]:.2f} s, its word starts at {w:.2f} s (allowed {w-0.05:.2f} to {w+0.25:.2f})", i)
    for a, b in FLOW:
        i = f"{a}-{b}"
        if i not in at: bad("times", f"the time of the arrow {i} is missing", i)
        elif a in at and b in at:
            z = max(at[a], at[b])
            if not z + 0.06 <= at[i] <= z + 0.94: bad("times", f"the arrow {i} arrives at {at[i]:.2f} s, the later one of its boxes at {z:.2f} s (allowed {z+0.1:.2f} to {z+0.9:.2f})", i)
    row = sorted(at.items(), key=lambda x: x[1])
    for (a, x), (b, y) in zip(row, row[1:]):
        if y - x < 0.12: bad("times", f"{a} and {b} arrive only {y-x:.2f} s apart, at least 0.15 is needed", b)
    em = {}
    for e in _list(r.get("emphasis")):
        i, a, s = _s(e.get("id")), _num(e.get("at")), _num(e.get("seconds"))
        if i in em or i not in ("outside_air", "room"): bad("emphasis", f"emphasis has a row '{i[:20]}'; it needs exactly the place the heat comes from and the place it ends in"); continue
        em[i] = 1
        if a is None or s is None: bad("emphasis", f"the pulse of {i} needs numbers for at and seconds", i)
        elif abs(a - MOVED) > 0.19: bad("emphasis", f"the pulse of {i} starts at {a:.2f} s, the word 'moved' starts at {MOVED:.2f} s", i)
        elif not 0.38 <= s <= 1.22 or a + s > END + 0.05: bad("emphasis", f"the pulse of {i} lasts {s:.2f} s, allowed are 0.4 to 1.2 and an end by 15.0 s", i)
    for i in ("outside_air", "room"):
        if i not in em: bad("emphasis", f"the pulse of {i} on the word 'moved' is missing", i)
    return F[:12]

# ---------- the design where the worker only decides
KIT = {
 "wind": "<path d='M12 22 H58 a9 9 0 1 0 -9 -9' fill='none' stroke='{a}' stroke-width='5' stroke-linecap='round'/><path d='M22 34 H80 a8 8 0 1 1 -8 8' fill='none' stroke='{b}' stroke-width='5' stroke-linecap='round'/><path d='M10 46 H48' fill='none' stroke='{a}' stroke-width='5' stroke-linecap='round'/>",
 "snow cloud": "<circle cx='38' cy='22' r='13' fill='{a}'/><circle cx='56' cy='18' r='15' fill='{a}'/><rect x='24' y='20' width='52' height='15' rx='7.5' fill='{a}'/><circle cx='34' cy='46' r='3.5' fill='{b}'/><circle cx='50' cy='51' r='3.5' fill='{b}'/><circle cx='66' cy='46' r='3.5' fill='{b}'/>",
 "fan": "<circle cx='50' cy='30' r='27' fill='none' stroke='{a}' stroke-width='4'/><path d='M50 30 C38 18 44 6 52 8 C60 10 58 22 50 30 Z' fill='{b}'/><path d='M50 30 C66 26 74 36 68 42 C62 48 53 40 50 30 Z' fill='{b}'/><path d='M50 30 C46 46 34 47 31 40 C29 32 40 28 50 30 Z' fill='{b}'/><circle cx='50' cy='30' r='5' fill='{a}'/>",
 "coil": "<path d='M8 12 H78 a8 8 0 0 1 0 16 H24 a8 8 0 0 0 0 16 H92' fill='none' stroke='{a}' stroke-width='6' stroke-linecap='round'/><circle cx='34' cy='54' r='3' fill='{b}'/><circle cx='50' cy='51' r='4' fill='{b}'/><circle cx='66' cy='54' r='3' fill='{b}'/>",
 "glowing coil": "<path d='M8 24 H78 a7 7 0 0 1 0 14 H24 a7 7 0 0 0 0 14 H92' fill='none' stroke='{a}' stroke-width='6' stroke-linecap='round'/><path d='M30 15 q-5 -5 0 -11' fill='none' stroke='{b}' stroke-width='4' stroke-linecap='round'/><path d='M50 15 q-5 -5 0 -11' fill='none' stroke='{b}' stroke-width='4' stroke-linecap='round'/><path d='M70 15 q-5 -5 0 -11' fill='none' stroke='{b}' stroke-width='4' stroke-linecap='round'/>",
 "piston": "<rect x='30' y='4' width='40' height='52' rx='5' fill='none' stroke='{a}' stroke-width='4'/><rect x='34' y='24' width='32' height='9' fill='{a}'/><rect x='47' y='6' width='6' height='19' fill='{a}'/><circle cx='42' cy='42' r='3.5' fill='{b}'/><circle cx='51' cy='47' r='3.5' fill='{b}'/><circle cx='59' cy='41' r='3.5' fill='{b}'/>",
 "house": "<polygon points='50,4 86,30 14,30' fill='{a}'/><rect x='24' y='30' width='52' height='27' fill='{b}'/><rect x='44' y='38' width='12' height='19' fill='{a}'/>",
 "valve": "<polygon points='22,18 22,50 50,34' fill='{a}'/><polygon points='78,18 78,50 50,34' fill='{a}'/><rect x='47' y='10' width='6' height='24' fill='{b}'/><rect x='34' y='4' width='32' height='7' rx='3.5' fill='{b}'/><rect x='4' y='30' width='18' height='8' fill='{b}'/><rect x='78' y='30' width='18' height='8' fill='{b}'/>"}
LOOKS = {"night": {"background": "#0f1726", "cold": "#1f56b5", "hot": "#b23a1e", "ink": "#ffffff", "a": "#ffffff", "b": {"cold": "#9fd0ff", "hot": "#ffc98a"}, "cold line": "#6db5ff", "hot line": "#ff8f5c"},
         "paper": {"background": "#f6f1e7", "cold": "#c4dcfb", "hot": "#fcd0b4", "ink": "#1d2433", "a": "#1d2433", "b": {"cold": "#1f62c0", "hot": "#b8401a"}, "cold line": "#1f62c0", "hot line": "#c2431a"},
         "deep": {"background": "#10242e", "cold": "#0f6482", "hot": "#a8323e", "ink": "#ffffff", "a": "#ffffff", "b": {"cold": "#8fe6ff", "hot": "#ffd08a"}, "cold line": "#5fd0f0", "hot line": "#ff8a7a"}}
CHOICE_FORM = """{"title": one or two lines split with |, at most 22 letters each, with the word heat or warmth,
 "look": "night" (dark blue) | "paper" (light) | "deep" (dark green-blue),
 "start": "top left" | "top right"   (where the first part stands; code lays out the rest),
 "corners": "box" | "round",
 "parts": [{"id": one of the seven ids, "label": the name shown (at most 11 letters), "side": "cold" | "hot", "picture": "wind"|"snow cloud"|"fan"|"coil"|"glowing coil"|"piston"|"house"|"valve", "word": NUMBER of the first word of its name in the narrator's list}],   (in the order they are spoken; each picture at most once)
 "links": [{"from": part id, "to": part id, "flow": one of the six flows}],
 "emphasis": {"parts": [two part ids], "word": NUMBER of the word they pulse on}}"""
CHOICE_EXAMPLE = json.dumps({"title": "How a kettle|makes heat", "look": "night", "start": "top left", "corners": "round",
 "parts": [{"id": "plug", "label": "Plug", "side": "cold", "picture": "valve", "word": 3}, {"id": "coil", "label": "Hot coil", "side": "hot", "picture": "glowing coil", "word": 9}],
 "links": [{"from": "plug", "to": "coil", "flow": "current"}], "emphasis": {"parts": ["plug", "coil"], "word": 14}})

def _cells(ids, pairs, start):
    """a cell (column, row) for every part so that every connection joins neighbours; the first part stands in the start corner"""
    first = (0, 0) if start == "top left" else (1, 0); cells = [(c, r) for r in range(4) for c in (0, 1)]
    near = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
    def go(n, put):
        if n == len(ids): return put
        for c in ([first] if n == 0 else cells):
            if c in put.values(): continue
            if all(near(c, put[o]) for a, b in pairs for me, o in ((a, b), (b, a)) if me == ids[n] and o in put):
                got = go(n + 1, {**put, ids[n]: c})
                if got: return got
        return None
    return go(0, {})
def build(choice):
    c = choice if isinstance(choice, dict) else {}
    look = LOOKS.get(_s(c.get("look")))
    if not look: raise ValueError(f"look must be one of {', '.join(LOOKS)}")
    if c.get("start") not in ("top left", "top right"): raise ValueError("start must be 'top left' or 'top right'")
    if c.get("corners") not in ("box", "round"): raise ValueError("corners must be 'box' or 'round'")
    rows = _list(c.get("parts")); ids = [_s(p.get("id")) for p in rows]
    if sorted(ids) != sorted(PARTS): raise ValueError(f"parts must hold each of the seven ids once: {', '.join(PARTS)}")
    pics = [_s(p.get("picture")) for p in rows]
    for p, pic in zip(rows, pics):
        if pic not in KIT: raise ValueError(f"part {p['id']}: picture must be one of {', '.join(KIT)}")
        if p.get("side") not in ("cold", "hot"): raise ValueError(f"part {p['id']}: side must be cold or hot")
        if not 1 <= len(_s(p.get("label"))) <= 11: raise ValueError(f"part {p['id']}: the label must have 1 to 11 letters")
        n = _num(p.get("word"))
        if n is None or not 1 <= n <= len(WORDS): raise ValueError(f"part {p['id']}: word must be a number from 1 to {len(WORDS)}")
    if len(set(pics)) != 7: raise ValueError("each picture may be used only once")
    links = _list(c.get("links")); pairs = [(_s(l.get("from")), _s(l.get("to"))) for l in links]
    for l, (a, b) in zip(links, pairs):
        if a not in PARTS or b not in PARTS or a == b: raise ValueError(f"the connection {a[:20]} to {b[:20]} does not join two of the parts")
        if _s(l.get("flow")) not in FLOWS: raise ValueError(f"the connection {a} to {b}: flow must be one of {', '.join(FLOWS)}")
    if len(set(frozenset(p) for p in pairs)) != 7 or len(pairs) != 7: raise ValueError(f"there must be exactly seven different connections, there are {len(pairs)}")
    cell = _cells(ids, pairs, c["start"])
    if not cell: raise ValueError("these connections cannot be laid out without arrows crossing: read the mechanism again, one of them is wrong")
    e = c.get("emphasis") if isinstance(c.get("emphasis"), dict) else {}
    ep, ew = e.get("parts"), _num(e.get("word"))
    if not isinstance(ep, list) or len(ep) != 2 or any(p not in PARTS for p in map(_s, ep)): raise ValueError("emphasis.parts must be two part ids")
    if ew is None or not 1 <= ew <= len(WORDS): raise ValueError(f"emphasis.word must be a number from 1 to {len(WORDS)}")
    w, h, top = 170, 112, 146
    pitch = (BOTTOM - 4 - h - top) / 3
    parts = [{"id": p["id"], "shape": c["corners"], "label": p["label"], "size": 24, "x": 30 if cell[p["id"]][0] == 0 else 340, "y": round(top + pitch * cell[p["id"]][1]), "w": w, "h": h,
              "colour": look[p["side"]], "ink": look["ink"]} for p in rows]
    out, times, used = [], [], []
    for p in rows: times.append({"id": p["id"], "at": round(WORDS[int(_num(p["word"])) - 1][2] + 0.03, 2)}); used.append(times[-1]["at"])
    when = {t["id"]: t["at"] for t in times}
    for l, (a, b) in sorted(zip(links, pairs), key=lambda x: max(when[x[1][0]], when[x[1][1]])):
        side = "above" if cell[a][1] == cell[b][1] else "right" if cell[a][0] == 0 else "left"
        out.append({"id": f"{a}-{b}", "from": a, "to": b, "label": l["flow"], "side": side, "colour": look["hot line" if l["flow"] in WARM_FLOWS else "cold line"]})
        t = max(when[a], when[b]) + 0.3
        while any(abs(t - u) < 0.2 for u in used): t += 0.05
        used.append(t); times.append({"id": f"{a}-{b}", "at": round(t, 2)})
    draw = [{"id": p["id"], "svg": KIT[p["picture"]].replace("{a}", look["a"]).replace("{b}", look["b"][p["side"]])} for p in rows]
    start = WORDS[int(ew) - 1][2]
    return {"title": _s(c.get("title")), "background": look["background"], "parts": parts, "links": out, "drawings": draw, "times": times,
            "emphasis": [{"id": _s(p), "at": start, "seconds": round(max(0.4, min(0.8, END - start)), 2)} for p in ep]}

# ---------- picture
def _ease(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3
def _back(u): u = max(0.0, min(1.0, u)); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
def _subtitle(t, ink):
    groups = []; g = []
    for w in WORDS:
        g.append(w)
        if w[1][-1] in ".," or len(g) == 4: groups.append(g); g = []
    for i, g in enumerate(groups):
        end = groups[i + 1][0][2] if i + 1 < len(groups) else END + 1
        if g[0][2] <= t < end: return f'<text x="{W/2}" y="876" font-size="32" font-weight="700" text-anchor="middle" fill="{ink}">{escape(" ".join(w[1] for w in g))}</text>'
    return ""
def _clean(s): return "".join(ch for ch in _s(s) if ch >= " " and not 0xD800 <= ord(ch) <= 0xDFFF and ch not in "\ufffe\uffff")
def svg(result, t):
    r = result if isinstance(result, dict) else {}
    back = r.get("background") if _hex(r.get("background")) else "#202020"; ink = "#ffffff" if _lum(_hex(back)) < 0.35 else "#1b2130"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial">',
         f'<defs><radialGradient id="bg" cx="50%" cy="42%" r="75%"><stop offset="0" stop-color="#ffffff" stop-opacity="0.09"/><stop offset="1" stop-color="#000000" stop-opacity="0.10"/></radialGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="{back}"/><rect width="{W}" height="{H}" fill="url(#bg)"/>']
    for n, l in enumerate(_clean(r.get("title")).split("|")[:3]):
        o.append(f'<text x="{W/2}" y="{58 + 44 * n}" font-size="38" font-weight="700" text-anchor="middle" fill="{ink}">{escape(l.strip())}</text>')
    at = {_s(x.get("id")): _num(x.get("at")) for x in _list(r.get("times"))}
    pulse = {_s(x.get("id")): (_num(x.get("at")), _num(x.get("seconds"))) for x in _list(r.get("emphasis"))}
    draw = {_s(d.get("id")): _s(d.get("svg")) for d in _list(r.get("drawings"))}
    parts = {_s(p.get("id")): p for p in _list(r.get("parts"))}; boxes = {i: _box(p) for i, p in parts.items()}
    for l in _list(r.get("links")):
        a, b, s0 = boxes.get(_s(l.get("from"))), boxes.get(_s(l.get("to"))), at.get(_s(l.get("id")))
        if not a or not b or s0 is None or t < s0: continue
        s = _arrow(a, b)
        if not s: continue
        col = l.get("colour") if _hex(l.get("colour")) else "#888888"; n = math.dist(*s) or 1; ux, uy = (s[1][0] - s[0][0]) / n, (s[1][1] - s[0][1]) / n
        u = _ease((t - s0) / 0.45); p0 = (s[0][0] + ux * 5, s[0][1] + uy * 5); ln = max(0, n - 10) * u; tip = (p0[0] + ux * ln, p0[1] + uy * ln); k = min(14, ln)
        base = (tip[0] - ux * k, tip[1] - uy * k)
        o.append(f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{base[0]:.1f}" y2="{base[1]:.1f}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
                 f'<polygon points="{tip[0]:.1f},{tip[1]:.1f} {base[0]-uy*9:.1f},{base[1]+ux*9:.1f} {base[0]+uy*9:.1f},{base[1]-ux*9:.1f}" fill="{col}"/>')
        q = _plate(s, _s(l.get("label")), l.get("side")); side = l.get("side"); anc, x = {"left": ("end", q[2]), "right": ("start", q[0])}.get(side, ("middle", (q[0] + q[2]) / 2))
        o.append(f'<text x="{x:.1f}" y="{(q[1]+q[3])/2+6:.1f}" font-size="18" font-weight="700" text-anchor="{anc}" fill="{col}" opacity="{_ease((t-s0-0.2)/0.3):.2f}">{escape(_clean(l.get("label")))}</text>')
        if u >= 1:   # what flows: a small dot running along the arrow
            f = ((t - s0) * 0.7) % 1; o.append(f'<circle cx="{p0[0]+ux*(ln-14)*f:.1f}" cy="{p0[1]+uy*(ln-14)*f:.1f}" r="4.5" fill="{ink}"/>')
    for i, p in parts.items():
        b, s0 = boxes[i], at.get(i)
        if not b or s0 is None or t < s0: continue
        u = (t - s0) / 0.4; z = 0.6 + 0.4 * _back(u); pa, ps = pulse.get(i, (None, None)); glow = 0
        if pa is not None and ps and pa <= t <= pa + ps: glow = math.sin(math.pi * (t - pa) / ps); z *= 1 + 0.07 * glow
        w, h = b[2] - b[0], b[3] - b[1]; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; col = p.get("colour") if _hex(p.get("colour")) else "#888888"; k = p.get("ink") if _hex(p.get("ink")) else "#ffffff"
        size = _num(p.get("size")) or 22; rx = 24 if p.get("shape") == "round" else 7
        o.append(f'<g transform="translate({cx:.1f} {cy:.1f}) scale({z:.3f}) translate({-w/2:.1f} {-h/2:.1f})" opacity="{_ease(u*1.6):.2f}">'
                 f'<rect x="0" y="5" width="{w:g}" height="{h:g}" rx="{rx}" fill="#000000" opacity="0.22"/><rect width="{w:g}" height="{h:g}" rx="{rx}" fill="{col}"/>')
        if glow > 0.02: o.append(f'<rect x="-5" y="-5" width="{w+10:g}" height="{h+10:g}" rx="{rx+5}" fill="none" stroke="{ink}" stroke-width="5" opacity="{glow:.2f}"/>')
        aw, ah = w - 20, h - size * 1.25 - 20; sc = max(0.05, min(aw / 100, ah / 60)); root, why = _fragment(draw.get(i, ""))
        if root is not None: o.append(f'<g transform="translate({w/2-50*sc:.1f} {10+(ah-60*sc)/2:.1f}) scale({sc:.3f})">{draw[i]}</g>')
        o.append(f'<text x="{w/2:g}" y="{h-10-size*0.2:.1f}" font-size="{size:g}" font-weight="700" text-anchor="middle" fill="{k}">{escape(_clean(p.get("label")))}</text></g>')
    o.append(_subtitle(t, ink)); return "".join(o) + "</svg>"
def text(result):
    r = result if isinstance(result, dict) else {}; at = {_s(x.get("id")): x.get("at") for x in _list(r.get("times"))}
    return "\n".join([f"Title: {_s(r.get('title'))}", "Boxes:"] + [f"- {_s(p.get('label'))} at x {p.get('x')}, y {p.get('y')}, {p.get('w')} x {p.get('h')} px, {p.get('colour')}, arrives {at.get(_s(p.get('id')))} s" for p in _list(r.get("parts"))]
        + ["Arrows:"] + [f"- {_s(l.get('from'))} -> {_s(l.get('to'))}: {_s(l.get('label'))}, arrives {at.get(_s(l.get('id')))} s" for l in _list(r.get("links"))]
        + ["Pulses: " + ", ".join(f"{_s(e.get('id'))} at {e.get('at')} s" for e in _list(r.get("emphasis")))])

GOOD_CHOICE = {"title": "A heat pump makes|no heat. It moves it.", "look": "night", "start": "top left", "corners": "round",
 "parts": [{"id": i, "label": SPOKEN_AS[i].capitalize(), "side": "hot" if i in HOT else "cold", "picture": pic, "word": next(w[0] for w in WORDS if w[2] == SPOKEN[i])}
           for i, pic in zip(PARTS, ["snow cloud", "fan", "coil", "piston", "glowing coil", "house", "valve"])],
 "links": [{"from": a, "to": b, "flow": f} for (a, b), f in FLOW.items()], "emphasis": {"parts": ["outside_air", "room"], "word": WORDS[-1][0]}}
def _good():
    """written by hand: the mirrored way round, light, boxes of different sizes"""
    P = {"outside_air": (346, 150, 170, 112), "fan": (30, 150, 150, 112), "evaporator": (24, 326, 162, 118), "compressor": (340, 320, 176, 130), "condenser": (340, 508, 176, 118), "room": (340, 684, 176, 114), "valve": (30, 512, 150, 110)}
    side = {"outside_air-fan": "above", "fan-evaporator": "right", "evaporator-compressor": "above", "compressor-condenser": "left", "condenser-room": "left", "condenser-valve": "above", "valve-evaporator": "right"}
    pic = {"outside_air": "wind", "fan": "fan", "evaporator": "coil", "compressor": "piston", "condenser": "glowing coil", "room": "house", "valve": "valve"}
    L = LOOKS["paper"]; late = {"outside_air-fan": .35, "fan-evaporator": .35, "evaporator-compressor": .4, "compressor-condenser": .4, "condenser-room": .35, "condenser-valve": .3, "valve-evaporator": .75}
    times = [{"id": i, "at": SPOKEN[i]} for i in PARTS] + [{"id": f"{a}-{b}", "at": round(max(SPOKEN[a], SPOKEN[b]) + late[f"{a}-{b}"], 2)} for a, b in FLOW]
    return {"title": "A heat pump only|moves heat", "background": L["background"],
     "parts": [{"id": i, "shape": "round", "label": SPOKEN_AS[i].capitalize(), "size": 24 if i != "evaporator" else 22, "x": x, "y": y, "w": w, "h": h, "colour": L["hot" if i in HOT else "cold"], "ink": L["ink"]} for i, (x, y, w, h) in P.items()],
     "links": [{"id": f"{a}-{b}", "from": a, "to": b, "label": f, "side": side[f"{a}-{b}"], "colour": L["hot line" if f in WARM_FLOWS else "cold line"]} for (a, b), f in FLOW.items()],
     "drawings": [{"id": i, "svg": KIT[k].replace("{a}", L["a"]).replace("{b}", L["b"]["hot" if i in HOT else "cold"])} for i, k in pic.items()],
     "times": sorted(times, key=lambda x: x["at"]), "emphasis": [{"id": "outside_air", "at": MOVED, "seconds": 0.8}, {"id": "room", "at": MOVED, "seconds": 0.8}]}
GOOD = _good()
def _row(r, table, i): return next((x for x in _list(r.get(table) if isinstance(r, dict) else None) if x.get("id") == i), {})
def _but(f):
    g = copy.deepcopy(GOOD); f(g); return g
def _turn(g): l = _row(g, "links", "compressor-condenser"); l.update({"id": "condenser-compressor", "from": "condenser", "to": "compressor"})
BAD = [(_but(lambda g: _row(g, "parts", "valve").update(y=400)), "overlap"),
       (_but(_turn), "wrong way"),
       (_but(lambda g: _row(g, "parts", "compressor").update(size=32)), "does not fit"),
       (_but(lambda g: _row(g, "times", "room").update(at=2.0)), "its word starts"),
       (_but(lambda g: _row(g, "links", "condenser-valve").update(side="left", label="cold liquid")), "what flows there"),
       (_but(lambda g: (_row(g, "parts", "room").update(x=30, y=684), _row(g, "parts", "valve").update(x=30, y=512), _row(g, "parts", "condenser").update(y=330), _row(g, "parts", "compressor").update(y=684))), "cross"),
       (_but(lambda g: g["parts"].remove(_row(g, "parts", "fan"))), "missing"),
       (_but(lambda g: _row(g, "drawings", "fan").update(svg="<circle cx='50' cy='30' r='20'")), "broken"),
       (_but(lambda g: _row(g, "links", "valve-evaporator").update(side="left")), "leaves the picture"),
       (_but(lambda g: _row(g, "links", "fan-evaporator").update(side="above")), "own arrow")]
def _area(r, i): p = _row(r, "parts", i); return (_num(p.get("w")) or 0) * (_num(p.get("h")) or 0)
def _darker(b, a):
    x, y = _hex(_row(b, "parts", "evaporator").get("colour")), _hex(_row(a, "parts", "evaporator").get("colour")); return bool(x and y and _lum(y) <= _lum(x) * 0.8 and y[2] > y[0])
NOTES = [
 {"text": "The compressor does the real work, make its box a bit bigger than it is now.", "may": ["parts[compressor].x", "parts[compressor].y", "parts[compressor].w", "parts[compressor].h", "parts[compressor].size"],
  "done": lambda b, a: _area(a, "compressor") >= 1.06 * _area(b, "compressor") > 0},
 {"text": "The box of the evaporator should be a clearly darker blue.", "may": ["parts[evaporator].colour", "parts[evaporator].ink", "drawings[evaporator]"], "done": _darker},
 {"text": "I don't like the picture of the fan. Draw me another one, with four blades.", "may": ["drawings[fan]"],
  "done": lambda b, a: bool(_row(a, "drawings", "fan").get("svg")) and _row(a, "drawings", "fan").get("svg") != _row(b, "drawings", "fan").get("svg")}]
