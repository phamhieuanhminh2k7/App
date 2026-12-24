"""test job: a cut-open lock in four states (data and pure functions only, see JOB_SPEC.md)"""
import json, math, re, copy
import xml.etree.ElementTree as ET

# ---- small geometry: what box does a drawn fragment fill (no transforms are allowed in fragments) ----
TAGS = {"g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}
_NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
def num(v, d=None):
    if isinstance(v, bool): return d
    if isinstance(v, (int, float)): return float(v) if math.isfinite(v) else d
    if isinstance(v, str):
        try: f = float(v.strip().removesuffix("px")); return f if math.isfinite(f) else d
        except ValueError: return d
    return d
def pair(v):
    if isinstance(v, (list, tuple)) and len(v) == 2 and None not in (num(v[0]), num(v[1])): return (num(v[0]), num(v[1]))
def _arc(p, rx, ry, rot, big, sweep, q):
    rx, ry = abs(rx), abs(ry)
    if not rx or not ry or p == q: return [q]
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); dx, dy = (p[0]-q[0])/2, (p[1]-q[1])/2
    x, y = c*dx+s*dy, -s*dx+c*dy; k = x*x/rx/rx+y*y/ry/ry
    if k > 1: rx *= math.sqrt(k); ry *= math.sqrt(k)
    m = max(0, (rx*rx*ry*ry-rx*rx*y*y-ry*ry*x*x)/(rx*rx*y*y+ry*ry*x*x)); m = math.sqrt(m)*(-1 if big == sweep else 1)
    cx, cy = m*rx*y/ry, -m*ry*x/rx; X, Y = c*cx-s*cy+(p[0]+q[0])/2, s*cx+c*cy+(p[1]+q[1])/2
    a = math.atan2((y-cy)/ry, (x-cx)/rx); b = math.atan2((-y-cy)/ry, (-x-cx)/rx); d = b-a
    if sweep and d < 0: d += 2*math.pi
    if not sweep and d > 0: d -= 2*math.pi
    return [(X+rx*math.cos(a+d*i/12)*c-ry*math.sin(a+d*i/12)*s, Y+rx*math.cos(a+d*i/12)*s+ry*math.sin(a+d*i/12)*c) for i in range(1, 13)]
def path_lines(d):
    """a path as polylines (curves sampled)"""
    out, cur, p, start, last, lastc = [], [], (0.0, 0.0), (0.0, 0.0), None, ""
    for cmd, rest in re.findall(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)", d):
        C, rel = cmd.upper(), cmd.islower()
        if C == "A":   # the two flags may be written without spaces
            v = []
            for m in re.finditer(r"\s*,?\s*([-+]?[\d.]+(?:e[-+]?\d+)?)[\s,]*([-+]?[\d.]+(?:e[-+]?\d+)?)[\s,]+([-+]?[\d.]+)[\s,]+([01])[\s,]*([01])[\s,]*([-+]?(?:\d+\.?\d*|\.\d+))[\s,]*([-+]?(?:\d+\.?\d*|\.\d+))", rest): v += [float(x) for x in m.groups()]
        else: v = [float(x) for x in _NUM.findall(rest)]
        n = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}[C]
        if C == "Z":
            if cur: cur.append(start)
            p = start; lastc = "Z"; continue
        if not v or len(v) % n: raise ValueError(f"the path command {cmd} has {len(v)} numbers, it needs {n}")
        for i in range(0, len(v), n):
            a = v[i:i+n]; ox, oy = p if rel else (0, 0)
            if C == "M" and i == 0:
                if cur: out.append(cur)
                p = start = (a[0]+ox, a[1]+oy); cur = [p]; lastc = "M"; continue
            if not cur: cur = [p]
            if C in "ML": q = [(a[0]+ox, a[1]+oy)]
            elif C == "H": q = [(a[0]+ox, p[1])]
            elif C == "V": q = [(p[0], a[0]+oy)]
            elif C == "A": q = _arc(p, a[0], a[1], a[2], a[3], a[4], (a[5]+ox, a[6]+oy))
            else:
                pts = [(a[k]+ox, a[k+1]+oy) for k in range(0, n, 2)]
                mir = (2*p[0]-last[0], 2*p[1]-last[1]) if last else p
                if C == "S": pts = [mir if lastc in "CS" else p] + pts
                if C == "T": pts = [mir if lastc in "QT" else p] + pts
                last = pts[-2]; al = [p] + pts; q = []
                for k in range(1, 11):
                    t = k/10; b = al
                    while len(b) > 1: b = [((1-t)*u[0]+t*w[0], (1-t)*u[1]+t*w[1]) for u, w in zip(b, b[1:])]
                    q.append(b[0])
            cur += q; p = q[-1]; lastc = C
    if cur: out.append(cur)
    if not out: raise ValueError("a path without points")
    return out
def shapes(frag):
    """[(points, half stroke)] of a fragment, or ValueError with a plain sentence"""
    if not isinstance(frag, str) or not frag.strip(): raise ValueError("the drawing is empty")
    if len(frag) > 6000: raise ValueError(f"the drawing has {len(frag)} letters, at most 6000 are allowed")
    try: root = ET.fromstring("<g>" + frag + "</g>")
    except ET.ParseError as e: raise ValueError(f"the drawing is broken XML ({e})")
    out = []
    def walk(e, sw, stroke):
        if e.tag not in TAGS: raise ValueError(f"the tag <{str(e.tag)[:20]}> is not allowed")
        for k in e.attrib:
            if k in ("transform", "href", "style", "class", "filter", "clip-path", "mask") or k.startswith(("on", "{")): raise ValueError(f"the attribute {k[-20:]} is not allowed")
        if any("url(" in x for x in e.attrib.values()): raise ValueError("url(...) is not allowed")
        sw = num(e.get("stroke-width"), sw); stroke = e.get("stroke", stroke); h = sw/2 if stroke and stroke != "none" else 0
        g = lambda k: num(e.get(k), 0.0)
        if e.tag == "rect": x, y, w, z = g("x"), g("y"), g("width"), g("height"); out.append(([(x, y), (x+w/2, y), (x+w, y), (x+w, y+z/2), (x+w, y+z), (x+w/2, y+z), (x, y+z), (x, y+z/2), (x, y)], h))
        elif e.tag in ("circle", "ellipse"):
            rx, ry = (g("r"), g("r")) if e.tag == "circle" else (g("rx"), g("ry"))
            out.append(([(g("cx")+rx*math.cos(i*math.pi/12), g("cy")+ry*math.sin(i*math.pi/12)) for i in range(25)], h))
        elif e.tag == "line": out.append(([(g("x1"), g("y1")), (g("x2"), g("y2"))], h))
        elif e.tag in ("polyline", "polygon"):
            v = [float(x) for x in _NUM.findall(e.get("points", ""))]; pts = list(zip(v[::2], v[1::2]))
            if len(pts) < 2: raise ValueError(f"a {e.tag} without points")
            out.append((pts + (pts[:1] if e.tag == "polygon" else []), h))
        elif e.tag == "path": out.extend((l, h) for l in path_lines(e.get("d", "")))
        for c in e: walk(c, sw, stroke)
    for c in root: walk(c, 1.0, None)
    if not out: raise ValueError("the drawing holds no shape")
    return out
def box_of(sh): 
    return (min(p[0]-h for l, h in sh for p in l), min(p[1]-h for l, h in sh for p in l), max(p[0]+h for l, h in sh for p in l), max(p[1]+h for l, h in sh for p in l))
def rows(result, key, idname, add):
    v = result.get(key) if isinstance(result, dict) else None
    if not isinstance(v, list): add(key, f"'{key}' must be a list of rows"); return []
    good, seen = [], set()
    for i, r in enumerate(v):
        if not isinstance(r, dict) or r.get(idname) in (None, "") or isinstance(r.get(idname), (list, dict)): add(key, f"{key}: row {i+1} has no '{idname}'"); continue
        r = dict(r); r[idname] = str(r[idname])
        if r[idname] in seen: add(key, f"{key}: the {idname} '{r[idname]}' is there twice"); continue
        seen.add(r[idname]); good.append(r)
    return good
def esc(s): return re.sub(r"[^\x20-\uD7FF\uE000-\uFFFD]", "", str(s)).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
def dist_rect(p, b): return math.hypot(max(b[0]-p[0], 0, p[0]-b[2]), max(b[1]-p[1], 0, p[1]-b[3]))
def is_hex(c): return isinstance(c, str) and bool(re.fullmatch(r"#[0-9a-fA-F]{6}", c))
# ---- end of the small geometry ----

ID = "drawing_states"; TITLE = "a cut-open lock that explains itself in four states"
PROPERTIES = {"new": "drawn", "shared": True, "check": "eyes", "reading": "short"}
PREDICT = {"design": "strongfirst", "why": "the lock is drawn from nothing and must look good, which only eyes judge; pins, key cuts and the line share exact places, so one hand should draw them all. The states and labels then only read the drawing, which Haiku can do. Close second: form, because a ready lock with computed cuts cannot be wrong."}
W, H = 540, 960
LINE = 430.0; PX = [215, 265, 315, 365]; END = 11.0
WORDS = [("Without", .2), ("a", .55), ("key,", .65), ("little", 1.1), ("pins", 1.45), ("block", 1.8), ("the", 2.1), ("lock.", 2.2), ("The", 3.0), ("key", 3.1), ("slides", 3.4), ("in", 3.75), ("and", 4.0), ("lifts", 4.15), ("every", 4.5), ("pin.", 4.75),
         ("Now", 5.5), ("all", 5.75), ("the", 5.95), ("gaps", 6.05), ("sit", 6.4), ("on", 6.65), ("one", 6.8), ("line.", 7.05), ("So", 7.8), ("the", 8.0), ("core", 8.1), ("turns,", 8.4), ("and", 8.95), ("the", 9.1), ("bolt", 9.2), ("slides", 9.5), ("back.", 9.85)]
STATES = ["locked", "key_in", "lined_up", "open"]; WORD_OF = {"locked": ("(start)", 0), "key_in": ("slides", 3.4), "lined_up": ("one", 6.8), "open": ("turns", 8.4)}
LOW = [f"pin_low_{i}" for i in range(1, 5)]; TOP = [f"pin_top_{i}" for i in range(1, 5)]
NEED = ["shell", "core", "strike", "bolt", "key", "line", "turn_mark"] + LOW + TOP
PROPS = ("dx", "dy", "turn", "sy", "opacity"); LABELS = {"pins": "locked", "key": "key_in", "line": "lined_up", "bolt": "open"}
INPUT = """An explainer drawing inside an upright short (frame 540 wide, 960 high, x to the right, y DOWN), 11 seconds: how a pin lock works, the lock cut open and seen from the side.
The narrator says (word, second it begins):
""" + ", ".join(f"{w} {s:g}" for w, s in WORDS) + """. The picture ends at second 11.0.

HOW THE LOCK WORKS: a round core sits in a shell. The border between them is one straight line, the "shear line". Four holes go from the shell down into the core;
in each stands a lower pin (in the core) and right on top of it an upper pin (pressed down from the shell by a spring). Without a key the lower pins stand too low, so each upper pin reaches across
the line and nails the core to the shell. The lower pins have DIFFERENT lengths. The key's upper edge has cuts of different depth: each cut lifts its own pin just so far that the place where lower and upper pin
meet lies exactly on the line. Then nothing crosses the line, the core can turn and pulls the bolt out of the door frame.

THE STAGE (numbers in the frame):
  the shear line is y = 430; the core lies directly under it, the rest of the shell over and around it
  the four pins stand at x = 215, 265, 315, 365 (pin 1 is the leftmost), each at most 32 wide
  the key comes in from the RIGHT and points left, its blade under the pins, its handle ends up right of the shell
  the bolt is at the left, at the height y 300 to 400, and sticks into the strike (the piece of door frame) at the far left, x 15 to 75
  subtitles are drawn by code below y = 840: keep that free
The four states: locked (from second 0), key_in, lined_up, open.
HOW IT MOVES: every part is drawn once in frame coordinates. A change sets one property of one part to a value during a state; the value stays until another change sets it again. Changes of "locked" hold from second 0."""
GOAL = """Draw the cut-open lock from nothing as separate parts, and give the table of changes that takes it through four states on the narrator's words, with four short labels.
It is for people who never saw the inside of a lock: with the sound off they must see WHY it is stuck, and that the key's cuts bring all four breaks onto one line.
Good means: a clean, solid, good-looking cut-away drawing (depth by two or three tones per material, few colours, lower and upper pins clearly different colours), the important thing always the most visible, calm movements one after the other, nothing overlapping by accident."""
RULES = [
 "parts holds exactly one row for each of: shell, core, strike, bolt, key, line, turn_mark, pin_low_1 to pin_low_4, pin_top_1 to pin_top_4. Up to 8 more parts are allowed if their id begins with extra_ (springs, screws).",
 "Every svg is a well-formed fragment in frame coordinates, made only of path, rect, circle, ellipse, line, polyline, polygon, g; no transform, style, class, text, gradient, link; at most 6000 letters. shell, core and key have at least 3 shapes each.",
 "The shell lies inside x 90 to 420, y 240 to 620 and is at least 250 x 250 px. The core lies on the shell, its upper edge at y 430 (at most 6 px off), and it reaches at least from x 195 to 385.",
 "Pins: pin_low_i and pin_top_i stand at x 215, 265, 315, 365 (middle at most 4 px off), 14 to 32 px wide, always on the shell. In every state the upper pin stands on the lower one (gap or overlap at most 6 px). Among the four lower pins at least 3 lengths differ by 6 px or more. Lower and upper pins have clearly different main colours (the first fill).",
 "locked: every meeting place of lower and upper pin lies 12 to 75 px BELOW y 430 and every upper pin reaches above it; the key is outside (its left end at x 400 or more); the bolt reaches at least 20 px into the strike; line and turn_mark have opacity 0.",
 "key_in: the key's tip is at x 200 or less, its right end inside the frame; all four meeting places lie on y 430 (at most 5 px off) and stay there to the end; each lower pin's lower end stands on the key's upper edge right under it (at most 8 px off).",
 "line: a thin mark, at most 12 px high, at y 430 (at most 5 px off), from x 200 or less to 380 or more; opacity 0 before lined_up, 0.8 or more at the end of lined_up. turn_mark (a curved arrow on or beside the core): opacity 0 before open, 0.8 or more at the end.",
 "open: the bolt has left the strike (at least 5 px free) and does not reach the pins (right end at x 198 or less). It begins to move at second 9.0 to 9.6, on the word \"bolt\".",
 "states holds the four states in order; locked starts at 0, the others 0 to 0.2 s before their word begins: key_in \"slides\" 3.4, lined_up \"one\" 6.8, open \"turns\" 8.4.",
 "A change begins `after` seconds after its state starts and takes 0.2 to 1.6 s (in locked both are 0); it is finished before the next state starts (open: before 11.0). While the key slides in the pins rise one after the other from the right: pin 4 not later than pin 3, then 2, then 1; a lower pin and its upper pin move together (same after, same takes).",
 "labels holds exactly the four ids pins, key, line, bolt, shown from the states locked, key_in, lined_up, open. Each has 1 to 3 words, size 26 to 44, and points to its own part (pins: any pin). A letter is about 0.56 x size wide. Labels lie inside x 15 to 525, y 90 to 830, do not touch the shell, the strike, the key in its place or each other (6 px free).",
 "scene has the colours back and ink (#rrggbb); ink, the colour of the labels, is clearly readable on back (contrast 4.5 or more).",
 "(eyes) It looks like a real lock cut open; the pins are easy to see against shell and core; the eye goes to what the words speak of."]
FORM = """{"scene": [{"id": "back"|"ink", "color": "#rrggbb"}],      back: the whole background; ink: the labels and their pointing lines
 "parts": [{"id": part, "z": whole number (higher = nearer), "pivot": [x, y] (the point it turns or stretches around), "svg": "fragment"}],
 "states": [{"id": "locked"|"key_in"|"lined_up"|"open", "word": the word it starts on ("" for locked), "start": seconds}],
 "changes": [{"id": short unique name, "state": state, "part": part, "prop": "dx"|"dy"|"turn"|"sy"|"opacity", "value": number, "after": seconds after the state's start, "takes": seconds}],
 "labels": [{"id": "pins"|"key"|"line"|"bolt", "text": words, "part": the part it points to, "state": the state it appears with, "x": middle, "y": baseline, "size": px}]}
dx, dy: px away from the drawn place (not from the last place). turn: degrees clockwise around the pivot. sy: height as a factor around the pivot (1 = as drawn). opacity: 0 to 1. Never set: dx 0, dy 0, turn 0, sy 1, opacity 1."""
EXAMPLE = json.dumps({"scene": [{"id": "back", "color": "#fff4e0"}, {"id": "ink", "color": "#3a2a1a"}],
 "parts": [{"id": "pump_body", "z": 1, "pivot": [270, 600], "svg": "<rect x='220' y='380' width='100' height='220' rx='10' fill='#4a90b8'/><rect x='296' y='380' width='24' height='220' rx='10' fill='#34708f'/><rect x='234' y='394' width='72' height='192' fill='#123447'/>"},
           {"id": "piston", "z": 2, "pivot": [270, 420], "svg": "<path d='M264 300 H276 V420 H264 Z' fill='#c9d2d8'/><rect x='236' y='420' width='68' height='26' rx='4' fill='#e2574c'/>"},
           {"id": "air", "z": 3, "pivot": [270, 586], "svg": "<path d='M250 560 H290 M250 575 H290' stroke='#bfe9ff' stroke-width='6'/>"}],
 "states": [{"id": "up", "word": "", "start": 0}, {"id": "down", "word": "press", "start": 1.9}],
 "changes": [{"id": "c1", "state": "up", "part": "air", "prop": "opacity", "value": 0, "after": 0, "takes": 0}, {"id": "c2", "state": "down", "part": "piston", "prop": "dy", "value": 95, "after": 0.1, "takes": 0.8}, {"id": "c3", "state": "down", "part": "air", "prop": "opacity", "value": 1, "after": 0.7, "takes": 0.4}],
 "labels": [{"id": "piston", "text": "piston", "part": "piston", "state": "up", "x": 420, "y": 400, "size": 32}]})
LAYERS = [{"name": "drawing", "keys": ["scene", "parts"], "order": "draw every part of the cut-open lock and choose the colours; plan pin lengths and key cuts together, each part where the changes can move it from"},
          {"name": "states", "keys": ["states", "changes"], "order": "set the four states on the words and write every change of a part (place, opacity) that takes the drawn lock through them"},
          {"name": "labels", "keys": ["labels"], "order": "write and place the four labels around the drawn lock"}]
STRONG = "drawing"
PIECES = [{"name": "lock body", "order": "make scene, states, and the parts shell, core, strike, bolt, line, turn_mark with their changes; no pins, no key, no labels"},
          {"name": "pins and key", "order": "make only the parts pin_low_1 to 4, pin_top_1 to 4, key (and springs as extra_ parts) with their changes; scene, states and labels stay empty lists"},
          {"name": "labels", "order": "make only the four labels; every other list stays empty (the shell fills about x 100 to 410, y 250 to 610)"}]
def join(parts):
    out = {k: [] for k in ("scene", "parts", "states", "changes", "labels")}; seen = set()
    for p in PIECES:
        d = parts.get(p["name"]) if isinstance(parts, dict) else None
        for k in out:
            v = d.get(k) if isinstance(d, dict) else None
            for r in v if isinstance(v, list) else []:
                r = dict(r) if isinstance(r, dict) else r
                if k == "changes" and isinstance(r, dict):
                    if str(r.get("id")) in seen: r["id"] = p["name"].split()[0] + "_" + str(r["id"])
                    seen.add(str(r.get("id")))
                out[k].append(r)
    return out

def _plan(d):
    """(part, prop) -> [(begin, end, value)] in time order"""
    n = lambda *a: None; st = {r["id"]: num(r.get("start")) for r in rows(d, "states", "id", n)}; pl = {}
    for c in rows(d, "changes", "id", n):
        s, v = st.get(str(c.get("state"))), num(c.get("value"))
        if s is None or v is None: continue
        a, k = max(0, num(c.get("after"), 0)), max(0, num(c.get("takes"), 0)); first = c.get("state") == "locked"
        pl.setdefault((str(c.get("part")), str(c.get("prop"))), []).append((-1 if first else s+a, -1 if first else s+a+k, v))
    for v in pl.values(): v.sort(key=lambda x: x[0])
    return pl
def _get(pl, part, prop, t):
    v = 1.0 if prop in ("sy", "opacity") else 0.0
    for a, b, x in pl.get((part, prop), []):
        if t >= b: v = x
        elif t > a: u = (t-a)/(b-a); v += (x-v)*u*u*(3-2*u)
    return v
def _at(pl, part, piv, t, p):
    g = lambda k: _get(pl, part, k, t); r = math.radians(g("turn")); x, y = p[0]-piv[0], (p[1]-piv[1])*g("sy")
    return piv[0]+x*math.cos(r)-y*math.sin(r)+g("dx"), piv[1]+x*math.sin(r)+y*math.cos(r)+g("dy")
def _lum(c): return sum(w*(v/12.92 if v <= .03928 else ((v+.055)/1.055)**2.4) for w, v in zip((.2126, .7152, .0722), (int(c[i:i+2], 16)/255 for i in (1, 3, 5))))
def _fill(s): m = re.search(r"fill=['\"](#[0-9a-fA-F]{6})", str(s)); return m.group(1) if m else None
def _lab(r):
    x, y, s = num(r.get("x")), num(r.get("y")), num(r.get("size")); t = str(r.get("text") or "")
    if None in (x, y, s): return None
    w = len(t)*s*.56; return (x-w/2, y-s*.76, x+w/2, y+s*.22)
def _touch(a, b, g=0): return a[0] < b[2]+g and b[0] < a[2]+g and a[1] < b[3]+g and b[1] < a[3]+g

def check(result):
    out = []
    def add(key, text, part=None):
        f = {"key": key, "text": text}
        pc = "labels" if key == "labels" else "lock body" if key in ("scene", "states") else None
        if part: pc = "pins and key" if part.startswith(("pin", "key", "extra")) else "lock body"
        if pc: f["piece"] = pc
        out.append(f)
    try: _check(result, add)
    except Exception as e: add("parts", f"the result cannot be read ({type(e).__name__}: {str(e)[:80]})")
    return out[:12]
def _check(d, add):
    sc = {r["id"]: r.get("color") for r in rows(d, "scene", "id", add)}
    for n in ("back", "ink"):
        if not is_hex(sc.get(n)): add("scene", f"scene: '{n}' needs a color like #a1b2c3")
    if is_hex(sc.get("back")) and is_hex(sc.get("ink")):
        a, b = sorted((_lum(sc["back"]), _lum(sc["ink"]))); c = (b+.05)/(a+.05)
        if c < 4.45: add("scene", f"scene: ink {sc['ink']} on back {sc['back']} has contrast {c:.1f}, at least 4.5 is needed")
    P = {r["id"]: r for r in rows(d, "parts", "id", add)}; sh, piv = {}, {}
    miss = [n for n in NEED if n not in P]
    if miss: add("parts", f"parts: missing: {', '.join(miss)}", miss[0] if len(miss) == 1 else None)
    ex = [n for n in P if n not in NEED]
    for n in ex:
        if not n.startswith("extra_"): add("parts", f"parts: '{n[:30]}' is no part of the list; more parts must begin with extra_")
    if len(ex) > 8: add("parts", f"parts: {len(ex)} extra parts, at most 8 are allowed")
    for n, r in P.items():
        if num(r.get("z")) is None: add("parts", f"parts: '{n}' needs a number z", n)
        piv[n] = pair(r.get("pivot")) or (0, 0)
        if not pair(r.get("pivot")): add("parts", f"parts: '{n}' needs a pivot [x, y]", n)
        try: sh[n] = shapes(r.get("svg"))
        except (ValueError, IndexError) as e: add("parts", f"parts: the svg of '{n}': {e}", n)
    for n in ("shell", "core", "key"):
        if n in sh and len(sh[n]) < 3: add("parts", f"parts: '{n}' has {len(sh[n])} shapes, at least 3 are needed", n)
    # states and changes
    R = rows(d, "states", "id", add); names = [r["id"] for r in R]; st = {}
    if names != STATES: add("states", f"states must be {', '.join(STATES)} in this order; found: {', '.join(names)[:100] or 'none'}")
    for r in R:
        if r["id"] not in STATES: continue
        s = num(r.get("start")); w, ws = WORD_OF[r["id"]]
        if s is None: add("states", f"states: '{r['id']}' has no start"); continue
        st[r["id"]] = s
        if not (ws-.23 <= s <= ws+.05 if ws else abs(s) < .01): add("states", f"states: '{r['id']}' starts at {s:g}, it must start " + (f"between {ws-.2:g} and {ws:g} (the word '{w}')" if ws else "at 0"))
    for s in STATES: st.setdefault(s, max(0, WORD_OF[s][1]-.1))
    end = {s: (st[STATES[i+1]] if i < 3 else END) for i, s in enumerate(STATES)}; C = rows(d, "changes", "id", add); ok = []; once = set()
    for c in C:
        s, p, pr, v, a, k = str(c.get("state")), str(c.get("part")), str(c.get("prop")), num(c.get("value")), num(c.get("after"), 0), num(c.get("takes"), 0)
        if s not in STATES: add("changes", f"changes: '{c['id']}' names the state '{s[:20]}' which does not exist"); continue
        if p not in P: add("changes", f"changes: '{c['id']}' changes '{p[:30]}' which is not in parts", p); continue
        if pr not in PROPS: add("changes", f"changes: '{c['id']}' has the prop '{pr[:20]}', allowed are {', '.join(PROPS)}", p); continue
        if v is None: add("changes", f"changes: '{c['id']}' needs a number as value", p); continue
        if pr == "opacity" and not 0 <= v <= 1: add("changes", f"changes: '{c['id']}' sets opacity {v:g}, allowed is 0 to 1", p)
        if (s, p, pr) in once: add("changes", f"changes: {pr} of '{p}' is set twice in the state '{s}'", p)
        once.add((s, p, pr)); ok.append(c)
        if s == "locked":
            if a or k: add("changes", f"changes: '{c['id']}' is in locked, there after and takes must be 0", p)
            continue
        if a < 0 or not .19 <= k <= 1.61: add("changes", f"changes: '{c['id']}' ({p}) has after {a:g} and takes {k:g}; after must be 0 or more, takes 0.2 to 1.6", p)
        if st[s]+a+k > end[s]+.03: add("changes", f"changes: '{c['id']}' ({p}) ends at {st[s]+a+k:.2f} s, after its state '{s}' ({end[s]:g})", p)
    pl = _plan({"states": [{"id": s, "start": v} for s, v in st.items()], "changes": ok}); T = {s: end[s]-.001 for s in STATES}
    def B(n, s): return box_of([([_at(pl, n, piv[n], T[s], p) for p in l], h) for l, h in sh[n]])
    f = lambda b: f"x {b[0]:.0f} to {b[2]:.0f}, y {b[1]:.0f} to {b[3]:.0f}"
    # the body
    if "shell" in sh:
        b = B("shell", "locked")
        if b[0] < 87 or b[1] < 237 or b[2] > 423 or b[3] > 623: add("parts", f"parts: 'shell' fills {f(b)}, it must stay inside x 90 to 420, y 240 to 620", "shell")
        if b[2]-b[0] < 249 or b[3]-b[1] < 249: add("parts", f"parts: 'shell' is {b[2]-b[0]:.0f} x {b[3]-b[1]:.0f} px, at least 250 x 250 is needed", "shell")
        if "core" in sh:
            c = B("core", "locked")
            if abs(c[1]-LINE) > 6.5: add("parts", f"parts: the upper edge of 'core' is at y {c[1]:.0f}, it must be 430 (at most 6 px off)", "core")
            if c[0] > 196 or c[2] < 384 or c[0] < b[0]-3 or c[2] > b[2]+3 or c[3] > b[3]+3: add("parts", f"parts: 'core' fills {f(c)}, it must reach from x 195 to 385 and lie on the shell ({f(b)})", "core")
    # the pins
    lens = []; both = lambda i: LOW[i] in sh and TOP[i] in sh
    for i in range(4):
        for n in (LOW[i], TOP[i]):
            if n not in sh: continue
            b = B(n, "locked"); m = (b[0]+b[2])/2
            if abs(m-PX[i]) > 4.5 or not 13.5 <= b[2]-b[0] <= 32.6: add("parts", f"parts: '{n}' stands at x {m:.0f} and is {b[2]-b[0]:.0f} wide, it must stand at {PX[i]} and be 14 to 32 wide", n)
            for s in STATES:
                q = B(n, s)
                if "shell" in sh and (q[1] < B("shell", "locked")[1]-1 or q[3] > B("shell", "locked")[3]+1): add("parts", f"parts: '{n}' fills {f(q)} in '{s}', that is outside the shell", n); break
        if not both(i): continue
        l = B(LOW[i], "locked"); lens.append(l[3]-l[1]); a, z = _fill(P[LOW[i]].get("svg")), _fill(P[TOP[i]].get("svg"))
        if a and z and sum(abs(int(a[j:j+2], 16)-int(z[j:j+2], 16)) for j in (1, 3, 5)) < 90: add("parts", f"parts: the main colours of '{LOW[i]}' ({a}) and '{TOP[i]}' ({z}) are too much alike", LOW[i])
        for s in STATES:
            lo, up = B(LOW[i], s), B(TOP[i], s); meet = (lo[1]+up[3])/2; key = "changes" if s != "locked" else "parts"
            if abs(lo[1]-up[3]) > 6.5: add(key, f"{key}: '{s}': the top of {LOW[i]} is at y {lo[1]:.0f} but the lower end of {TOP[i]} at y {up[3]:.0f}, they must meet (at most 6 px)", LOW[i]); break
            if s == "locked":
                if not 11.5 <= meet-LINE <= 75.5 or up[1] > LINE-3: add(key, f"{key}: 'locked': {LOW[i]} and {TOP[i]} meet at y {meet:.0f} and the upper pin begins at y {up[1]:.0f}; they must meet at y 442 to 505 with the upper pin reaching above 430", LOW[i]); break
            elif abs(meet-LINE) > 5.5: add(key, f"{key}: '{s}': {LOW[i]} and {TOP[i]} meet at y {meet:.0f}, it must be 430 (at most 5 px off)", LOW[i]); break
    if len(lens) == 4:
        k = 1; v = sorted(lens); last = v[0]
        for x in v[1:]:
            if x-last >= 5.7: k += 1; last = x
        if k < 3: add("parts", f"parts: the lower pins have the lengths {', '.join(f'{x:.0f}' for x in lens)}, at least 3 must differ by 6 px or more", LOW[0])
    # the key
    if "key" in sh:
        b = B("key", "locked")
        if b[0] < 399 and _get(pl, "key", "opacity", 1) > .05: add("changes", f"changes: 'locked': the key's left end is at x {b[0]:.0f}, it must be outside (400 or more)", "key")
        b = B("key", "key_in")
        if b[0] > 201 or b[2] > 541: add("changes", f"changes: 'key_in': the key fills x {b[0]:.0f} to {b[2]:.0f}, its tip must be at 200 or less and its right end at 540 or less", "key")
        elif len(sh["key"]) > 0:
            segs = [(_at(pl, "key", piv["key"], T["key_in"], p), _at(pl, "key", piv["key"], T["key_in"], q)) for l, _ in sh["key"] for p, q in zip(l, l[1:])]
            for i in range(4):
                if LOW[i] not in sh: continue
                y = [p[1]+(q[1]-p[1])*(PX[i]-p[0])/(q[0]-p[0]) for p, q in segs if p[0] != q[0] and min(p[0], q[0]) <= PX[i] <= max(p[0], q[0])]; e = B(LOW[i], "key_in")[3]
                if not y: add("parts", f"parts: there is no key under {LOW[i]} (x {PX[i]}) in 'key_in'", "key")
                elif abs(min(y)-e) > 8.5: add("parts", f"parts: 'key_in': {LOW[i]} ends at y {e:.0f} but the key's upper edge at x {PX[i]} is at y {min(y):.0f}, the pin must stand on it (at most 8 px off)", "key")
    first = lambda n, p: next((c for c in ok if c.get("state") == "key_in" and c.get("part") == n and c.get("prop") == p), None); g = lambda c, k: num(c.get(k), 0)
    rise = [first(n, "dy") for n in LOW]; up = [first(n, "dy") for n in TOP]
    if all(rise):
        a = [g(c, "after") for c in rise]
        if any(x < y-.011 for x, y in zip(a, a[1:])): add("changes", f"changes: the pins 1 to 4 begin to rise after {', '.join(f'{x:g}' for x in a)} s; they must rise from the right: 4 first, 1 last", LOW[0])
    for i in range(4):
        if rise[i] and up[i] and (abs(g(rise[i], "after")-g(up[i], "after")) > .03 or abs(g(rise[i], "takes")-g(up[i], "takes")) > .03): add("changes", f"changes: {LOW[i]} and {TOP[i]} must rise together (same after, same takes)", LOW[i])
    # line, arrow, bolt
    if "line" in sh:
        b = B("line", "lined_up")
        if abs((b[1]+b[3])/2-LINE) > 5.5 or b[3]-b[1] > 12.6 or b[0] > 201 or b[2] < 379: add("parts", f"parts: 'line' fills {f(b)}, it must be a thin mark at y 430 from x 200 or less to 380 or more", "line")
    for n, s in (("line", "lined_up"), ("turn_mark", "open")):
        if n not in P: continue
        o0, o1 = max(_get(pl, n, "opacity", i*.1) for i in range(int(st[s]*10))), _get(pl, n, "opacity", T[s])
        if o0 > .03: add("changes", f"changes: '{n}' is already seen before '{s}' (opacity {o0:g}); it needs a change to 0 in 'locked'", n)
        if o1 < .79: add("changes", f"changes: '{n}' has opacity {o1:g} at the end of '{s}', at least 0.8 is needed", n)
    if "bolt" in sh and "strike" in sh:
        a, z, s = B("bolt", "locked"), B("bolt", "open"), B("strike", "locked")
        if min(a[2], s[2])-max(a[0], s[0]) < 19.5 or a[3] < s[1] or a[1] > s[3]: add("parts", f"parts: 'locked': the bolt ({f(a)}) reaches {max(0, min(a[2], s[2])-max(a[0], s[0])):.0f} px into the strike ({f(s)}), at least 20 are needed", "bolt")
        if z[0] < s[2]+4.5: add("changes", f"changes: 'open': the bolt begins at x {z[0]:.0f}, the strike ends at x {s[2]:.0f}; it must be at least 5 px free", "bolt")
        if z[2] > 198.6: add("changes", f"changes: 'open': the bolt reaches x {z[2]:.0f}, at most 198 is allowed (the pins stand there)", "bolt")
        m = [st[c["state"]]+g(c, "after") for c in ok if c.get("part") == "bolt" and c.get("prop") == "dx" and c.get("state") != "locked"]
        if m and not 8.95 <= min(m) <= 9.65: add("changes", f"changes: the bolt begins to move at {min(m):.2f} s, it must be 9.0 to 9.6 (the word 'bolt')", "bolt")
        if s[0] < 13 or s[2] > 77.5: add("parts", f"parts: 'strike' fills {f(s)}, it must stay inside x 15 to 75", "strike")
        if a[1] < 298 or a[3] > 402: add("parts", f"parts: 'bolt' fills {f(a)}, it must stay inside y 300 to 400", "bolt")
    # labels
    L = {r["id"]: r for r in rows(d, "labels", "id", add)}; bx = {}
    for n in L:
        if n not in LABELS: add("labels", f"labels: '{n[:20]}' is not one of the four")
    for n, s in LABELS.items():
        r = L.get(n)
        if not r: add("labels", f"labels: '{n}' is missing"); continue
        t = r.get("text"); b = _lab(r); p = str(r.get("part"))
        if not isinstance(t, str) or not 1 <= len(t.split()) <= 3: add("labels", f"labels: '{n}' has the text '{str(t)[:30]}', 1 to 3 words are allowed")
        if r.get("state") != s: add("labels", f"labels: '{n}' appears with '{str(r.get('state'))[:20]}', it must be '{s}'")
        if p not in P or not (p.startswith("pin_") if n == "pins" else p == n): add("labels", f"labels: '{n}' points to '{p[:20]}', it must point to its own part")
        if not b: add("labels", f"labels: '{n}' needs numbers x, y, size"); continue
        if not 25.9 <= num(r["size"]) <= 44.1: add("labels", f"labels: '{n}' has size {num(r['size']):g}, allowed is 26 to 44")
        if b[0] < 13 or b[2] > 527 or b[1] < 88 or b[3] > 832: add("labels", f"labels: '{n}' fills {f(b)}, it must stay inside x 15 to 525, y 90 to 830")
        for o in ("shell", "strike", "key"):
            if o in sh and _touch(b, B(o, "key_in"), 5): add("labels", f"labels: '{n}' ({f(b)}) touches the {o} ({f(B(o, 'key_in'))}), 6 px must stay free")
        for m, c in bx.items():
            if _touch(b, c, 5): add("labels", f"labels: '{n}' ({f(b)}) touches the label '{m}' ({f(c)})")
        bx[n] = b

STILLS = [1.8, 3.9, 5.2, 7.6, 8.9, 10.6]
def svg(result, t):
    d = result if isinstance(result, dict) else {}; n0 = lambda *a: None; pl = _plan(d)
    sc = {r["id"]: r.get("color") for r in rows(d, "scene", "id", n0)}; back = sc.get("back") if is_hex(sc.get("back")) else "#eeeeee"; ink = sc.get("ink") if is_hex(sc.get("ink")) else "#222222"
    P = {}; items = []; dark = _lum(back) < .2
    for r in rows(d, "parts", "id", n0):
        try: s = shapes(r.get("svg"))
        except (ValueError, IndexError): continue
        n, p = r["id"], pair(r.get("pivot")) or (0, 0); g = lambda k: _get(pl, n, k, t); P[n] = (s, p)
        o = max(0, min(1, g("opacity")))
        if o > .001: items.append((num(r.get("z"), 0), f"<g opacity='{o:.3f}' transform='translate({p[0]+g('dx'):.2f} {p[1]+g('dy'):.2f}) rotate({g('turn'):.2f}) scale(1 {g('sy'):.4f}) translate({-p[0]:.2f} {-p[1]:.2f})'>{r['svg']}</g>"))
    items.sort(key=lambda x: x[0]); st = {r["id"]: num(r.get("start"), 0) for r in rows(d, "states", "id", n0)}; lab = ""
    for r in rows(d, "labels", "id", n0):
        b = _lab(r); a = max(0, min(1, (t-st.get(str(r.get("state")), 0)-.25)/.35)); n = str(r.get("part"))
        if not b or not a: continue
        if n in P:
            q = box_of([([_at(pl, n, P[n][1], t, p) for p in l], h) for l, h in P[n][0]]); cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
            x, y = min(max(cx, q[0]+6), q[2]-6), min(max(cy, q[1]+6), q[3]-6)   # the point of the part nearest to the label
            if q[2]-q[0] < 12: x = (q[0]+q[2])/2
            if q[3]-q[1] < 12: y = (q[1]+q[3])/2
            u = min([1]+[abs(h/v) for h, v in (((b[2]-b[0])/2+5, x-cx), ((b[3]-b[1])/2+4, y-cy)) if abs(v) > .5]) if abs(x-cx)+abs(y-cy) > 1 else 1
            if (abs(x-cx)*2 > b[2]-b[0]+10) or (abs(y-cy)*2 > b[3]-b[1]+8): lab += f"<g opacity='{a:.2f}'><path d='M{cx+(x-cx)*u:.1f} {cy+(y-cy)*u:.1f} L{x:.1f} {y:.1f}' stroke='{back}' stroke-width='7' stroke-linecap='round'/><path d='M{cx+(x-cx)*u:.1f} {cy+(y-cy)*u:.1f} L{x:.1f} {y:.1f}' stroke='{ink}' stroke-width='3' stroke-linecap='round'/><circle cx='{x:.1f}' cy='{y:.1f}' r='5.5' fill='{ink}' stroke='{back}' stroke-width='2'/></g>"
        lab += f"<text opacity='{a:.2f}' x='{num(r['x']):.1f}' y='{num(r['y']):.1f}' text-anchor='middle' font-family='Arial' font-weight='700' font-size='{num(r['size']):.1f}' fill='{ink}'>{esc(r.get('text'))}</text>"
    word = next((w for w, s in reversed(WORDS) if s <= t), "") if t < 10.5 else ""
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'><rect width='{W}' height='{H}' fill='{back}'/><circle cx='255' cy='430' r='330' fill='{'#ffffff' if not dark else '#7fa8ff'}' opacity='{.35 if not dark else .08}'/>"
        + "".join(x for _, x in items) + lab + (f"<text x='270' y='898' text-anchor='middle' font-family='Arial' font-weight='800' font-size='52' fill='#ffffff' stroke='#1d1d28' stroke-width='9' paint-order='stroke' stroke-linejoin='round'>{esc(word)}</text>" if word else "") + "</svg>")
def text(result):
    n = lambda *a: None; out = ["parts: " + ", ".join(f"{r['id']} ({str(r.get('svg')).count('<')} tags)" for r in rows(result, "parts", "id", n))]; C = rows(result, "changes", "id", n)
    for s in rows(result, "states", "id", n): out.append(f"{s['id']} from {s.get('start')} s: " + "; ".join(f"{c.get('part')} {c.get('prop')} {c.get('value')} after {c.get('after', 0)} in {c.get('takes', 0)} s" for c in C if c.get("state") == s["id"]))
    return "\n".join(out + [f"label '{l.get('text')}' on {l.get('part')} with {l.get('state')} at {l.get('x')}, {l.get('y')}" for l in rows(result, "labels", "id", n)])

# ---- the kit: ready parts with states, the worker only picks ----
STYLE = {  # back, ink, shell (main, dark, light), hole, core (main, dark, light), slot
 "brass": ("#f4ead8", "#3b2c1c", ("#5f6f84", "#45536a", "#8797ac"), "#27303f", ("#dca640", "#b17f22", "#f4cf7d"), "#3d2d12"),
 "steel": ("#e4edf4", "#1e2d3d", ("#8a9bad", "#687a8e", "#b9c7d4"), "#2a3644", ("#4f7fb0", "#365f8b", "#83aed8"), "#16293c"),
 "night": ("#161c35", "#f2f4ff", ("#434d80", "#313a66", "#6774b0"), "#0d1126", ("#7a68c8", "#584a9c", "#a698ea"), "#1a1438"),
 "candy": ("#ffe9ec", "#4a1f3d", ("#7cc7c3", "#54a39f", "#b0e5e1"), "#1f4a4d", ("#ffb35c", "#e08d30", "#ffd49b"), "#5a3210")}
PINC = {"red and silver": ("#e5483c", "#b02d24", "#d5dde6", "#98a5b4"), "green and white": ("#2fae66", "#1c8047", "#f5f7fa", "#b3bdc9"), "orange and blue": ("#ff8a2a", "#cf6410", "#9fd0ff", "#5f98d0"), "pink and gold": ("#f0479a", "#b82a70", "#ffe08a", "#d1a63a")}
KEYC = {"gold": ("#f2bf3f", "#c08d1a", "#ffe08d"), "silver": ("#c9d3de", "#8f9dad", "#eef3f8"), "red": ("#e2574c", "#ab372e", "#ff9a90")}
SIZE = {"short": 60, "middle": 74, "long": 88, "longest": 100}
TXT = {"pins": ["pins", "small pins", "locked pins"], "key": ["key", "the right key"], "line": ["one line", "all level"], "bolt": ["bolt", "bolt free"]}
KIT = {"style": list(STYLE), "pin_colors": list(PINC), "key_color": list(KEYC), "key_handle": ["round", "square", "heart"], "shell_shape": ["block", "rounded", "cylinder"], "line_color": ["red", "green", "yellow", "white"], "arrow": ["one curve", "two curves"],
       "rise": ["quick wave", "slow wave"], "label_size": ["small", "big"], "label_side": ["mostly above", "mostly below"]}
def _r(x, y, w, h, c, r=0): return f"<rect x='{x:g}' y='{y:g}' width='{w:g}' height='{h:g}' rx='{r:g}' fill='{c}'/>"
def _p(d, c="none", s=None, w=0): return f"<path d='{d}' fill='{c}'" + (f" stroke='{s}' stroke-width='{w}' stroke-linecap='round' stroke-linejoin='round'" if s else "") + "/>"
def _keysvg(cuts, handle, c):
    """the blade's upper edge has a flat seat under every pin"""
    m, dk, l = c; e = "M184 540 L188 518 L202 %g" % cuts[0]
    for i, y in enumerate(cuts): e += f" H{PX[i]+10}" + (f" L{(PX[i]+PX[i+1])/2:g} {min(y, cuts[i+1])-12:g} L{PX[i+1]-10} {cuts[i+1]:g}" if i < 3 else f" L{PX[3]+22} 492")
    blade = _p(e + " H420 V562 H204 Z", m) + _p("M204 562 L196 552 H420 V562 Z", dk) + _p("M400 545 H222", s=dk, w=4)
    if handle == "square": h = _p("M420 478 Q420 466 432 466 H506 Q520 466 520 480 V574 Q520 588 506 588 H432 Q420 588 420 576 Z M468 506 V548 H498 V506 Z", m)
    elif handle == "heart": h = _p("M412 527 Q428 478 458 470 Q480 466 486 492 Q520 486 522 514 Q524 548 490 566 Q458 584 430 590 Q408 570 412 527 Z", m) + "<circle cx='490' cy='522' r='10' fill='%s'/>" % dk
    else: h = f"<circle cx='465' cy='527' r='57' fill='{m}'/><circle cx='465' cy='527' r='44' fill='{l}'/><circle cx='465' cy='527' r='36' fill='{m}'/><circle cx='488' cy='527' r='11' fill='{dk}'/>"
    return blade + h
def _pin(x, top, h, c, dk, low):
    b = top+h; body = _p(f"M{x-13} {top:g} H{x+13} V{b-11:g} L{x+6} {b:g} H{x-6} L{x-13} {b-11:g} Z", c) if low else _p(f"M{x-13} {top+4:g} Q{x-13} {top:g} {x-9} {top:g} H{x+9} Q{x+13} {top:g} {x+13} {top+4:g} V{b:g} H{x-13} Z", c)
    return body + _p(f"M{x+5} {top+1:g} H{x+13} V{(b-11 if low else b):g} L{x+5} {(b-3 if low else b):g} Z", dk) + _r(x-9, top+5, 4, h-20, "#ffffff", 2).replace("/>", " opacity='0.55'/>")
def build(choice):
    if not isinstance(choice, dict): raise ValueError("the choice must be one JSON object")
    c = {}
    def pick(k, v, allowed):
        v = v.strip().lower() if isinstance(v, str) else v
        if v not in allowed: raise ValueError(f"'{k}' must be one of: {', '.join(allowed)}; it is '{str(v)[:30]}'")
        return v
    for k, v in KIT.items(): c[k] = pick(k, choice.get(k), v)
    pins = choice.get("pins")
    if not isinstance(pins, list) or len(pins) != 4: raise ValueError("'pins' must be a list of 4 lengths, from left to right")
    pins = [pick(f"pins, number {i+1}", p, list(SIZE)) for i, p in enumerate(pins)]
    if len(set(pins)) < 3: raise ValueError("'pins': at least 3 of the 4 lengths must differ")
    lab = choice.get("labels") if isinstance(choice.get("labels"), dict) else {}
    lab = {k: pick(f"labels, {k}", lab.get(k), v) for k, v in TXT.items()}
    back, ink, sh, hole, co, slot = STYLE[c["style"]]; pc = PINC[c["pin_colors"]]; parts = []; ch = []
    def part(n, z, s, p=(0, 0)): parts.append({"id": n, "z": z, "pivot": list(p), "svg": s})
    def change(s, n, pr, v, a=0, k=0): ch.append({"id": f"c{len(ch)+1}", "state": s, "part": n, "prop": pr, "value": v, "after": round(a, 2), "takes": round(k, 2)})
    r = {"block": 12, "rounded": 40, "cylinder": 24}[c["shell_shape"]]
    s = _r(105, 250, 300, 360, sh[1], r) + _r(105, 250, 300, 350, sh[0], r) + _r(122, 262, 266, 8, sh[2], 4)
    if c["shell_shape"] == "cylinder": s += _r(105, 300, 300, 10, sh[1]) + _r(105, 580, 300, 8, sh[1])
    s += _r(105, 312, 100, 76, hole, 4) + "".join(_r(x-16, 290, 32, 142, hole, 5) for x in PX) + "".join(f"<circle cx='{x}' cy='{y}' r='8' fill='{sh[2]}'/><path d='M{x-5} {y} H{x+5}' stroke='{sh[1]}' stroke-width='3'/>" for x, y in ((130, 285), (130, 590), (384, 590)))
    part("shell", 1, s)
    part("core", 2, _r(150, 430, 255, 146, co[1], 6) + _r(150, 430, 255, 136, co[0], 6) + _r(156, 433, 243, 7, co[2], 3) + _r(176, 482, 229, 84, slot, 5) + "".join(_r(x-16, 430, 32, 60, slot) for x in PX))
    part("strike", 0, _r(18, 280, 54, 150, sh[1], 5) + _r(18, 280, 46, 150, sh[0], 5) + _r(30, 314, 42, 72, hole, 3) + f"<circle cx='41' cy='296' r='5' fill='{sh[2]}'/><circle cx='41' cy='412' r='5' fill='{sh[2]}'/>")
    k = KEYC["silver"]; part("bolt", 3, _p("M38 330 Q38 322 46 322 H140 V378 H46 Q38 378 38 370 Z", k[0]) + _p("M38 364 V370 Q38 378 46 378 H140 V364 Z", k[1]) + _r(48, 329, 86, 6, k[2], 3) + _r(140, 336, 10, 28, k[1], 2))
    L = [SIZE[p] for p in pins]; tk = .32 if c["rise"] == "quick wave" else .55
    for i, x in enumerate(PX):
        drop = 562-(430+L[i]); part(LOW[i], 5, _pin(x, 430, L[i], pc[0], pc[1], True), (x, 430)); part(TOP[i], 5, _pin(x, 354, 76, pc[2], pc[3], False), (x, 354)); part(f"extra_spring_{i+1}", 4, _p(f"M{x} 293 " + " ".join(f"L{x+(10 if j % 2 else -10)} {296+j*6.6:g}" for j in range(9)) + f" L{x} 354", s="#aeb9c6", w=3.5), (x, 293))
        drop = min(drop, 66); a = .35+(3-i)*(.22 if tk < .4 else .28)
        for n in (LOW[i], TOP[i]): change("locked", n, "dy", drop); change("key_in", n, "dy", 0, a, tk)
        change("locked", f"extra_spring_{i+1}", "sy", round((61+drop)/61, 3)); change("key_in", f"extra_spring_{i+1}", "sy", 1, a, tk)
    part("key", 4, _keysvg([430+x for x in L], c["key_handle"], KEYC[c["key_color"]])); change("locked", "key", "dx", 232); change("key_in", "key", "dx", 0, 0, 1.25)
    lc = {"red": "#ff3b30", "green": "#22c55e", "yellow": "#ffd400", "white": "#ffffff"}[c["line_color"]]
    part("line", 9, _p("M166 430 H396", s="#1d1d28", w=9) + _p("M166 430 H396", s=lc, w=5)); change("locked", "line", "opacity", 0); change("lined_up", "line", "opacity", 1, 0, .4)
    one = "M108 462 Q84 505 112 552"; ar = _p(one, s=ink, w=9) + _p("M95 540 L114 556 L121 532", s=ink, w=9)
    if c["arrow"] == "two curves": ar += _p("M134 552 Q148 505 132 466", s=ink, w=7) + _p("M122 478 L131 463 L144 475", s=ink, w=7)
    part("turn_mark", 10, ar, (120, 507)); change("locked", "turn_mark", "opacity", 0); change("open", "turn_mark", "opacity", 1, 0, .4); change("open", "bolt", "dx", 44, .85, .8)
    z = 30 if c["label_size"] == "small" else 38; up = c["label_side"] == "mostly above"
    at = {"pins": (290, 200), "bolt": (110, 200) if up else (110, 700), "key": (440, 690), "line": (228, 770)}
    if up: at["pins"] = (350, 200)
    lr = []
    for n, st in LABELS.items():
        x, y = at[n]; w = len(lab[n])*z*.56/2
        lr.append({"id": n, "text": lab[n], "part": "pin_top_3" if n == "pins" and up else "pin_top_2" if n == "pins" else n, "state": st, "x": round(min(max(x, 18+w), 522-w), 1), "y": y, "size": z})
    return {"scene": [{"id": "back", "color": back}, {"id": "ink", "color": ink}], "parts": parts, "states": [{"id": s, "word": WORD_OF[s][0] if s != "locked" else "", "start": 0 if s == "locked" else round(WORD_OF[s][1]-.05, 2)} for s in STATES], "changes": ch, "labels": lr}
CHOICE_FORM = "Pick names only; code draws the lock from ready parts, cuts the key to fit the pins, and writes every number and time. One JSON object, every key needed:\n" + "\n".join(f'"{k}": ' + " | ".join(v) for k, v in KIT.items()) + '\n"pins": list of the 4 lower pins\' lengths from left to right, each short | middle | long | longest, at least 3 different\n"labels": {' + ", ".join(f'"{k}": ' + " | ".join(v) for k, v in TXT.items()) + "}\n(rise: how the pins go up while the key slides in; the line must stand out from pins and style)"
CHOICE_EXAMPLE = json.dumps({"style": "candy", "pin_colors": "pink and gold", "key_color": "red", "key_handle": "heart", "shell_shape": "rounded", "line_color": "white", "arrow": "two curves", "rise": "slow wave", "label_size": "small", "label_side": "mostly below", "pins": ["middle", "short", "longest", "short"], "labels": {"pins": "locked pins", "key": "the right key", "line": "all level", "bolt": "bolt free"}})
GOOD_CHOICE = {"style": "brass", "pin_colors": "red and silver", "key_color": "silver", "key_handle": "round", "shell_shape": "rounded", "line_color": "green", "arrow": "one curve", "rise": "quick wave", "label_size": "big", "label_side": "mostly above", "pins": ["middle", "longest", "short", "long"], "labels": {"pins": "small pins", "key": "key", "line": "one line", "bolt": "bolt"}}

# ---- one result written by hand ----
_LEN = [66, 92, 78, 58]; _DROP = [58, 32, 46, 66]
def _good():
    P = [{"id": "strike", "z": 1, "pivot": [45, 350], "svg": "<path d='M16 270 H70 V322 H34 V382 H70 V440 H16 Z' fill='#a9744a'/><path d='M16 270 H26 V440 H16 Z' fill='#8a5a36'/><path d='M58 270 H70 V322 H58 Z M58 382 H70 V440 H58 Z' fill='#c9d1da'/>"},
      {"id": "shell", "z": 2, "pivot": [250, 430], "svg": "<path d='M104 272 Q104 250 126 250 H384 Q406 250 406 272 V590 Q406 612 384 612 H126 Q104 612 104 590 Z' fill='#2f8f8a'/><path d='M104 580 V590 Q104 612 126 612 H384 Q406 612 406 590 V580 Q406 600 384 600 H126 Q104 600 104 580 Z' fill='#1f6b67'/><path d='M124 262 H386' stroke='#7cc9c3' stroke-width='6' stroke-linecap='round'/><path d='M104 318 H204 V386 H104 Z' fill='#12383a'/>" + "".join(f"<rect x='{x-17}' y='286' width='34' height='146' rx='5' fill='#12383a'/>" for x in PX)},
      {"id": "core", "z": 3, "pivot": [280, 500], "svg": "<path d='M160 430 H406 V574 H172 Q160 574 160 562 Z' fill='#f0c04a'/><path d='M160 556 V562 Q160 574 172 574 H406 V564 H172 Q162 564 160 556 Z' fill='#c4922a'/><path d='M182 482 H406 V560 H190 Q182 560 182 552 Z' fill='#4b3510'/>" + "".join(f"<rect x='{x-17}' y='430' width='34' height='60' fill='#4b3510'/>" for x in PX)},
      {"id": "bolt", "z": 4, "pivot": [90, 352], "svg": "<path d='M40 338 L52 326 H146 V378 H40 Z' fill='#dfe5ec'/><path d='M40 366 H146 V378 H40 Z' fill='#a7b2bf'/><path d='M58 335 H138' stroke='#ffffff' stroke-width='5' stroke-linecap='round'/>"},
      {"id": "key", "z": 5, "pivot": [300, 520], "svg": "<path d='M186 546 L190 520 L204 496 H226 L240 512 L254 522 H276 L290 500 L304 508 H326 L340 482 L354 488 H376 L388 480 H424 V558 H200 Z' fill='#cfd8e3'/><path d='M200 558 L190 550 H424 V558 Z' fill='#93a1b1'/><path d='M226 540 H404' stroke='#93a1b1' stroke-width='4' stroke-linecap='round'/><path d='M420 486 Q440 462 474 462 Q522 466 522 520 Q522 574 474 578 Q440 578 420 554 Z' fill='#cfd8e3'/><path d='M436 492 Q450 478 474 478 Q506 482 506 520 Q506 558 474 562 Q450 562 436 548 Z' fill='#e8eef5'/><circle cx='484' cy='520' r='12' fill='#12383a'/>"},
      {"id": "line", "z": 9, "pivot": [280, 430], "svg": "<path d='M176 430 H398' stroke='#ffffff' stroke-width='10' stroke-linecap='round'/><path d='M176 430 H398' stroke='#ff2f6d' stroke-width='5' stroke-linecap='round'/>"},
      {"id": "turn_mark", "z": 10, "pivot": [132, 505], "svg": "<path d='M126 452 Q96 500 128 550' fill='none' stroke='#ffffff' stroke-width='9' stroke-linecap='round'/><path d='M108 540 L130 554 L136 530' fill='none' stroke='#ffffff' stroke-width='9' stroke-linecap='round' stroke-linejoin='round'/>"}]
    C = [("locked", "line", "opacity", 0, 0, 0), ("locked", "turn_mark", "opacity", 0, 0, 0), ("locked", "key", "dx", 226, 0, 0), ("key_in", "key", "dx", 0, 0, 1.2), ("lined_up", "line", "opacity", 1, 0, .4), ("open", "turn_mark", "opacity", 1, 0, .4), ("open", "bolt", "dx", 42, .8, .8)]
    for i, x in enumerate(PX):
        l, dr, a = _LEN[i], _DROP[i], .3+(3-i)*.22
        P += [{"id": LOW[i], "z": 6, "pivot": [x, 430], "svg": f"<path d='M{x-13} 430 H{x+13} V{430+l-12} L{x+5} {430+l} H{x-5} L{x-13} {430+l-12} Z' fill='#e8483f'/><path d='M{x+4} 430 H{x+13} V{430+l-12} L{x+4} {430+l-2} Z' fill='#b32f28'/>"},
              {"id": TOP[i], "z": 6, "pivot": [x, 354], "svg": f"<path d='M{x-13} 354 H{x+13} V430 H{x-13} Z' fill='#d7ecff'/><path d='M{x+4} 354 H{x+13} V430 H{x+4} Z' fill='#8fb8dc'/>"},
              {"id": f"extra_spring_{i+1}", "z": 5, "pivot": [x, 290], "svg": f"<path d='M{x-9} 292 H{x+9} L{x-9} 304 H{x+9} L{x-9} 316 H{x+9} L{x-9} 329 H{x+9} L{x-9} 341 H{x+9} L{x-9} 353 H{x+9}' fill='none' stroke='#9fb3bd' stroke-width='3' stroke-linejoin='round'/>"}]
        for n in (LOW[i], TOP[i]): C += [("locked", n, "dy", dr, 0, 0), ("key_in", n, "dy", 0, round(a, 2), .32)]
        C += [("locked", f"extra_spring_{i+1}", "sy", round(1+dr/62, 2), 0, 0), ("key_in", f"extra_spring_{i+1}", "sy", 1, round(a, 2), .32)]
    return {"scene": [{"id": "back", "color": "#fdeedd"}, {"id": "ink", "color": "#243040"}], "parts": P, "states": [{"id": "locked", "word": "", "start": 0}, {"id": "key_in", "word": "slides", "start": 3.35}, {"id": "lined_up", "word": "one", "start": 6.75}, {"id": "open", "word": "turns", "start": 8.35}],
            "changes": [{"id": f"{s[:2]}_{p}_{r}", "state": s, "part": p, "prop": r, "value": v, "after": a, "takes": k} for s, p, r, v, a, k in C],
            "labels": [{"id": "pins", "text": "four pins", "part": "pin_top_3", "state": "locked", "x": 360, "y": 205, "size": 36}, {"id": "key", "text": "key", "part": "key", "state": "key_in", "x": 470, "y": 660, "size": 36}, {"id": "line", "text": "one line", "part": "line", "state": "lined_up", "x": 280, "y": 690, "size": 36}, {"id": "bolt", "text": "bolt", "part": "bolt", "state": "open", "x": 110, "y": 205, "size": 36}]}
GOOD = _good()
def _broken(f): g = copy.deepcopy(GOOD); f(g); return g
def _row(g, k, i): return next(r for r in g[k] if r["id"] == i)
BAD = [(_broken(lambda g: _row(g, "parts", "shell").update(svg="<path d='M1 2'><rect>")), "broken XML"),
       (_broken(lambda g: _row(g, "changes", "ke_pin_low_2_dy").update(value=20)), "must meet"),
       (_broken(lambda g: [_row(g, "changes", f"ke_pin_{w}_3_dy").update(value=14) for w in ("low", "top")]), "it must be 430"),
       (_broken(lambda g: g["changes"].remove(_row(g, "changes", "lo_line_opacity"))), "already seen before"),
       (_broken(lambda g: _row(g, "changes", "op_bolt_dx").update(value=20)), "px free"),
       (_broken(lambda g: _row(g, "labels", "pins").update(y=300)), "touches the shell"),
       (_broken(lambda g: _row(g, "parts", "key").update(svg="<rect x='186' y='480' width='240' height='78' fill='#cccccc'/><circle cx='470' cy='520' r='50' fill='#cccccc'/><circle cx='484' cy='520' r='12' fill='#222222'/>")), "must stand on it"),
       (_broken(lambda g: _row(g, "states", "open").update(start=7.2)), "'open' starts at")]
def _cell(r, k, i, c):
    try: return next(x.get(c) for x in r[k] if x.get("id") == i)
    except Exception: return None
def _hues(s, test): return sum(test(*(int(c[i:i+2], 16) for i in (1, 3, 5))) for c in re.findall(r"#[0-9a-fA-F]{6}", str(s)))
NOTES = [{"text": "The words on the labels are too small, make all four clearly bigger.", "may": ["labels[" + n + "]" + c for n in LABELS for c in (".size", ".x", ".y")], "done": lambda b, a: all((num(_cell(a, "labels", n, "size"), 0) >= min(43.5, 1.12*num(_cell(b, "labels", n, "size"), 0))) and _cell(a, "labels", n, "size") != _cell(b, "labels", n, "size") for n in LABELS)},
         {"text": "I want the lower pins green.", "may": [f"parts[{n}].svg" for n in LOW], "done": lambda b, a: all(_cell(a, "parts", n, "svg") != _cell(b, "parts", n, "svg") and _hues(_fill(_cell(a, "parts", n, "svg")), lambda r, g, u: g > r+25 and g > u+10) for n in LOW)},
         {"text": "Take a completely different handle for the key, a triangle one, the rest of the key stays.", "may": ["parts[key].svg"], "done": lambda b, a: _cell(a, "parts", "key", "svg") not in (None, _cell(b, "parts", "key", "svg"))}]
