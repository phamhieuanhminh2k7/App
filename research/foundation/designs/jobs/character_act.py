"""test job: a drawn character that acts (data and pure functions only, see JOB_SPEC.md)"""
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

ID = "character_act"; TITLE = "a small drawn character that acts seven beats of a spoken line"
PROPERTIES = {"new": "drawn", "shared": True, "check": "eyes", "reading": "short"}
PREDICT = {"design": "strongfirst", "why": "the figure is drawn from nothing and only eyes can judge it, so the stronger model should draw; the acting is a table that hangs on the drawing's joints (shared space and time), so side by side workers will miss each other, while Haiku can fill the keys once the figure stands."}
W, H = 540, 960
GROUND = 760.0
WORDS = [("Miko", .2), ("walks", .5), ("in,", .8), ("sees", 1.3), ("the", 1.55), ("box,", 1.65), ("lifts.", 2.25), ("Nope,", 3.0), ("too", 3.35), ("heavy.", 3.5),
         ("He", 4.05), ("scratches", 4.2), ("his", 4.6), ("head.", 4.75), ("Aha!", 5.0), ("He", 5.35), ("just", 5.5), ("pushes", 5.7), ("it.", 6.1)]
BEATS = ["enter", "notice", "lift", "fail", "scratch", "idea", "push"]
WORD_OF = {"enter": ("walks", .5), "notice": ("sees", 1.3), "lift": ("lifts", 2.25), "fail": ("Nope", 3.0), "scratch": ("scratches", 4.2), "idea": ("Aha", 5.0), "push": ("pushes", 5.7)}
END = 7.0
PARENT = {"body": "all", "leg_l": "all", "leg_r": "all", "eyes": "body", "mouth": "body", "arm_l": "body", "arm_r": "body"}
PIVOT = {"body": (180, 690), "leg_l": (155, 685), "leg_r": (205, 685), "arm_l": (160, 595), "arm_r": (225, 595)}
NEED = list(PARENT); EASES = ("smooth", "in", "out", "linear", "pop")

INPUT = """A flat 2D cartoon moment of 7 seconds inside an upright short (frame 540 wide, 960 high, x to the right, y DOWN).
The character: Miko, a small courier who is a thing with legs (a coffee mug is the first idea; any friendly household thing is fine). The prop: one heavy box.
The narrator says (word, second it begins):
""" + ", ".join(f"{w} {s:g}" for w, s in WORDS) + """. The moment ends at second 7.0.

THE STAGE (all numbers in the frame): the ground is the line y = 760. Everything is drawn ONCE, at its REST place, in frame coordinates:
Miko stands at the left around x = 180, the box stands on the ground at the right, x 320 to 460, y 620 to 760.
Miko's skeleton is fixed, the figure is drawn over it:
  body: inside x 100 to 262, y 470 to 700; it leans around its pivot [180, 690]
  arm_l: shoulder pivot [160, 595], arm_r: shoulder pivot [225, 595]; both hang straight DOWN at rest, hand 110 below the shoulder (y about 705)
  leg_l: pivot [155, 685], leg_r: pivot [205, 685]; the soles stand on y = 760
  idea sign (a bulb, a star, an exclamation mark...): over the head, inside x 120 to 260, y 320 to 462

HOW IT MOVES: a key says where a part is at one second, as a CHANGE from its rest place. Between two keys code moves smoothly; before a part's first key it holds the first key,
after the last it holds the last. "all" is the whole of Miko (legs, body and what hangs on it, and the idea sign): it only walks (dx) and hops (dy).
body hangs on all; eyes, mouth, arm_l, arm_r hang on body and lean with it; legs hang on all. The box is alone.
rot turns clockwise in degrees: a hanging arm at rot -90 points RIGHT (to the box), at -180 straight UP, at +90 left. If the body leans by 12, its arms lean by 12 too.
A worked reach: all dx 45, body rot 12 puts the shoulders at (225, 593) and (289, 607); arm_l rot -74 and arm_r rot -30 then lay both hands on the box's left side."""
GOAL = """Draw Miko and the box from nothing and let Miko ACT the line in seven beats: he comes in, notices the box, tries to lift it, fails, scratches his head, has an idea, pushes it.
It is for viewers who scroll with the sound off: they must understand the little story from the picture alone, and like him.
Good means: a charming, clean, flat drawing with one clear silhouette and few colours that fit; a face that shows what he feels; poses that read at once, with a small wind-up before and a settle after a big move; arms and legs that never come loose.
Correct but stiff, or a pile of plain rectangles, is not good."""
RULES = [
 "parts holds exactly these ids, each with its parent and its pivot (at most 12 px from the skeleton's point): body, eyes, mouth, arm_l, arm_r, leg_l, leg_r. props holds exactly: box, idea.",
 "Every svg is a well-formed fragment in frame coordinates at the rest place, made only of path, rect, circle, ellipse, line, polyline, polygon, g; no transform, style, class, text, gradient, link; at most 6000 letters. body and box have at least 4 shapes each, eyes at least 2.",
 "At rest: the body fills at least 110 x 170 px inside x 100 to 262, y 470 to 700; eyes and mouth lie on the body; each arm begins at its shoulder (at most 12 px off) and its hand ends 100 to 125 px below the shoulder; each leg begins at its pivot (at most 12 px off) and its sole is at y 754 to 768; the box fills x 320 to 460, y 620 to 760 (at most 10 px off); the idea sign lies inside x 120 to 260, y 320 to 462 and is at least 40 px high.",
 "beats holds the seven beats in order: enter, notice, lift, fail, scratch, idea, push. enter starts at 0; every other beat starts 0 to 0.25 s before its word begins (sees, lifts, Nope, scratches, Aha, pushes). A beat lasts until the next one starts, push until 7.0.",
 "Every key belongs to one beat and its t lies inside that beat (0.05 s of grace). Two keys of one part are at least 0.08 s apart. Every beat has keys for at least 2 different parts; at most 150 keys in all (70 to 110 are plenty).",
 "enter: at second 0 all has dx -270 or less (Miko is outside); when notice starts he is inside the frame. Both legs swing: each leg's rot covers at least 25 degrees and changes direction at least twice.",
 "notice: the eyes move at least 3 px to the right (dx) in this beat. lift: from second 2.6 to 2.85 BOTH hands are at most 20 px from the box.",
 "The box never moves more than 12 px or turns more than 6 degrees before push. fail: at some moment the body leans back (rot -4 or less), and when the beat ends both hands are at least 30 px away from the box.",
 "scratch: for at least 0.3 s one hand is at most 25 px from the top of the head (the upper third of the body's rest box, moved along with the body), and that arm changes direction at least twice, 8 degrees or more each time.",
 "idea: the idea sign has s 0 before second 4.75 and s 0.9 or more at second 5.4; all hops (dy -12 or less) once in this beat.",
 "push: the box slides at least 60 px to the right and stays in the frame (right edge at most 540); from second 6.05 to 7.0 the hand of arm_r is at most 20 px from the box, so all and box move with the same dx steps at the same seconds.",
 "Except in the idea beat the lower foot stays on the ground (y 746 to 774) and the body never sinks more than 10 px into the box. From notice on Miko is inside the frame (x 0 to 540).",
 "(eyes) The figure reads at once as a character, the colours fit the scene, the face helps the feeling, moves have wind-up and settle."]
FORM = """{"scene": [{"id": "wall"|"floor"|"accent", "color": "#rrggbb"}],            the three background colours (accent: a big calm shape on the wall behind the action)
 "parts": [{"id": part, "parent": "all" or "body", "pivot": [x, y], "z": whole number (higher = nearer), "svg": "fragment"}],
 "props": [{"id": "box"|"idea", "pivot": [x, y], "z": whole number, "svg": "fragment"}],
 "beats": [{"id": beat, "start": seconds}],
 "keys":  [{"id": short unique name, "beat": beat, "part": "all"|a part|"box"|"idea", "t": seconds (of the whole moment), "rot": degrees, "dx": px, "dy": px, "s": size, "ease": how it ARRIVES at this key}]}
A key sets ALL its values: a cell left out means rest (rot 0, dx 0, dy 0, s 1), NOT "as before". s 0 hides, 1 is the drawn size. "all" uses only dx and dy.
ease: "smooth" (default), "in" (speeds up), "out" (slows down), "linear", "pop" (goes a little too far and comes back)."""
EXAMPLE = json.dumps({"scene": [{"id": "wall", "color": "#dfe7f5"}, {"id": "floor", "color": "#8e9cc0"}, {"id": "accent", "color": "#c6d3ee"}],
 "parts": [{"id": "body", "parent": "all", "pivot": [180, 690], "z": 5, "svg": "<path d='M130 690 L150 520 Q180 480 210 520 L232 690 Z' fill='#6b57c9'/><path d='M205 512 Q214 520 214 530 L232 690 L212 690 Z' fill='#5443a8'/><circle cx='180' cy='497' r='13' fill='#f5c451'/><path d='M136 650 H227' stroke='#f5c451' stroke-width='7' fill='none'/>"},
           {"id": "eyes", "parent": "body", "pivot": [180, 570], "z": 6, "svg": "<circle cx='166' cy='570' r='8' fill='#ffffff'/><circle cx='194' cy='570' r='8' fill='#ffffff'/><circle cx='167' cy='571' r='4' fill='#1f1a3a'/><circle cx='195' cy='571' r='4' fill='#1f1a3a'/>"}],
 "props": [{"id": "box", "pivot": [390, 760], "z": 7, "svg": "<rect x='320' y='620' width='140' height='140' rx='70' fill='#e46a5a'/>"}],
 "beats": [{"id": "wake", "start": 0}, {"id": "nod", "start": 1.2}],
 "keys": [{"id": "w1", "beat": "wake", "part": "body", "t": 0.1, "rot": -8}, {"id": "w2", "beat": "wake", "part": "body", "t": 0.7, "rot": 6, "ease": "pop"}, {"id": "w3", "beat": "wake", "part": "eyes", "t": 0.5, "s": 0.2},
          {"id": "n1", "beat": "nod", "part": "all", "t": 1.3, "dy": 0}, {"id": "n2", "beat": "nod", "part": "all", "t": 1.5, "dy": -14, "ease": "out"}, {"id": "n3", "beat": "nod", "part": "eyes", "t": 1.6, "dx": 4}]})
LAYERS = [{"name": "drawing", "keys": ["scene", "parts", "props"], "order": "draw the scene colours, Miko's seven parts over the fixed skeleton, the box and the idea sign, all at their rest places"},
          {"name": "timing", "keys": ["beats"], "order": "set the second at which each of the seven beats starts, on the narrator's words"},
          {"name": "acting", "keys": ["keys"], "order": "write the keys that make Miko act the seven beats with the parts as drawn"}]
STRONG = "drawing"
PIECES = [{"name": "figure", "order": "make only scene, parts and props (the whole drawing); beats and keys stay empty lists"},
          {"name": "first acts", "order": "make only the beats enter, notice, lift, fail and their keys; scene, parts and props stay empty lists"},
          {"name": "last acts", "order": "make only the beats scratch, idea, push and their keys (when scratch begins Miko stands at rest: all dx 0, body rot 0); scene, parts and props stay empty lists"}]
def _piece(beat): return "first acts" if beat in BEATS[:4] else "last acts"
def join(parts):
    out = {k: [] for k in ("scene", "parts", "props", "beats", "keys")}; seen = set()
    for p in PIECES:
        d = parts.get(p["name"]) if isinstance(parts, dict) else None
        for k in out:
            v = d.get(k) if isinstance(d, dict) else None
            for r in v if isinstance(v, list) else []:
                r = dict(r) if isinstance(r, dict) else r
                if k == "keys" and isinstance(r, dict) and str(r.get("id")) in seen: r["id"] = p["name"].split()[0] + "_" + str(r["id"])
                if k == "keys" and isinstance(r, dict): seen.add(str(r.get("id")))
                out[k].append(r)
    return out

# ---- moving ----
def _ease(k, u):
    if k == "in": return u*u
    if k == "out": return 1-(1-u)**2
    if k == "linear": return u
    if k == "pop": u -= 1; return 1+2.7*u**3+1.7*u*u
    return u*u*(3-2*u)
def _tracks(keys):
    tr = {}
    for k in keys:
        t = num(k.get("t"))
        if t is None: continue
        tr.setdefault(str(k.get("part")), []).append((t, num(k.get("rot"), 0), num(k.get("dx"), 0), num(k.get("dy"), 0), max(0, num(k.get("s"), 1)), k.get("ease") or "smooth"))
    for v in tr.values(): v.sort(key=lambda x: x[0])
    return tr
def _val(tr, part, t):
    v = tr.get(part)
    if not v: return (0, 0, 0, 0 if part == "idea" else 1)
    if t <= v[0][0]: return v[0][1:5]
    for a, b in zip(v, v[1:]):
        if t <= b[0]:
            u = _ease(b[5], (t-a[0])/max(1e-6, b[0]-a[0])); r = [x+(y-x)*u for x, y in zip(a[1:5], b[1:5])]
            r[3] = max(0, r[3]); return tuple(r)
    return v[-1][1:5]
def _chain(part): return {"body": ["body", "all"], "leg_l": ["leg_l", "all"], "leg_r": ["leg_r", "all"], "idea": ["idea", "all"], "box": ["box"]}.get(part, [part, "body", "all"])
def _move(tr, piv, part, t, p):
    """a rest point of a part, where it is at second t"""
    x, y = p
    for n in _chain(part):
        r, dx, dy, s = _val(tr, n, t)
        if n == "all": x += dx; y += dy; continue
        px, py = piv.get(n, (0, 0)); c, q = math.cos(math.radians(r)), math.sin(math.radians(r)); a, b = (x-px)*s, (y-py)*s
        x, y = px+a*c-b*q+dx, py+a*q+b*c+dy
    return x, y
def _turns(vals, least):
    """how often a line of numbers changes direction by at least `least`"""
    n, d, ext = 0, 0, vals[0]
    for v in vals:
        if d == 0:
            if abs(v-ext) >= least: d = 1 if v > ext else -1; ext = v
        elif (v-ext)*d > 0: ext = v
        elif (ext-v)*d >= least: n += 1; d = -d; ext = v
    return n

def check(result):
    out = []
    def add(key, text, piece=None):
        f = {"key": key, "text": text}
        piece = piece or ("figure" if key in ("scene", "parts", "props") else None)
        if piece: f["piece"] = piece
        out.append(f)
    try: _check(result, add)
    except Exception as e: add("keys", f"the result cannot be read ({type(e).__name__}: {str(e)[:80]})")
    return out[:12]
def _check(result, add):
    sc = {r["id"]: r for r in rows(result, "scene", "id", add)}
    for n in ("wall", "floor", "accent"):
        if n not in sc or not is_hex(sc[n].get("color")): add("scene", f"scene: '{n}' needs a color like #a1b2c3")
    P = {r["id"]: r for r in rows(result, "parts", "id", add)}; Q = {r["id"]: r for r in rows(result, "props", "id", add)}
    for n in NEED:
        if n not in P: add("parts", f"parts: '{n}' is missing")
    for n in P:
        if n not in NEED: add("parts", f"parts: '{n}' is not one of the seven parts")
    for n in ("box", "idea"):
        if n not in Q: add("props", f"props: '{n}' is missing")
    for n in Q:
        if n not in ("box", "idea"): add("props", f"props: '{n}' is not allowed, only box and idea")
    sh, piv = {}, {}
    for key, tab in (("parts", P), ("props", Q)):
        for n, r in tab.items():
            if n not in NEED + ["box", "idea"]: continue
            if num(r.get("z")) is None: add(key, f"{key}: '{n}' needs a number z")
            p = pair(r.get("pivot"))
            if not p: add(key, f"{key}: '{n}' needs a pivot [x, y]"); p = PIVOT.get(n, (0, 0))
            piv[n] = p
            if key == "parts" and r.get("parent") != PARENT[n]: add(key, f"parts: the parent of '{n}' must be '{PARENT[n]}', it is '{str(r.get('parent'))[:20]}'")
            if n in PIVOT and math.dist(p, PIVOT[n]) > 12.5: add(key, f"parts: the pivot of '{n}' is {[round(x) for x in p]}, the skeleton says {list(PIVOT[n])} (at most 12 px off)")
            try: sh[n] = shapes(r.get("svg"))
            except (ValueError, IndexError) as e: add(key, f"{key}: the svg of '{n}': {e}")
    B = {n: box_of(s) for n, s in sh.items()}; f = lambda b: f"x {b[0]:.0f} to {b[2]:.0f}, y {b[1]:.0f} to {b[3]:.0f}"
    for n, least in (("body", 4), ("box", 4), ("eyes", 2)):
        if n in sh and len(sh[n]) < least: add("props" if n == "box" else "parts", f"'{n}' has {len(sh[n])} shapes, at least {least} are needed")
    def inside(n, z, g, key):
        b = B[n]
        if b[0] < z[0]-g or b[1] < z[1]-g or b[2] > z[2]+g or b[3] > z[3]+g: add(key, f"{key}: '{n}' fills {f(b)}, it must stay inside x {z[0]:.0f} to {z[2]:.0f}, y {z[1]:.0f} to {z[3]:.0f}")
    if "body" in B:
        inside("body", (100, 470, 262, 700), 3, "parts"); b = B["body"]
        if b[2]-b[0] < 109 or b[3]-b[1] < 169: add("parts", f"parts: 'body' is {b[2]-b[0]:.0f} x {b[3]-b[1]:.0f} px, at least 110 x 170 is needed")
        for n in ("eyes", "mouth"):
            if n in B: inside(n, b, 2, "parts")
    for n in ("arm_l", "arm_r", "leg_l", "leg_r"):
        if n not in B: continue
        b, p = B[n], PIVOT[n]
        if dist_rect(p, b) > 12.5 or b[1] > p[1]+12.5: add("parts", f"parts: '{n}' fills {f(b)} and does not begin at its joint {list(p)}")
        if n[0] == "a" and not 98 <= b[3]-p[1] <= 127: add("parts", f"parts: the hand of '{n}' ends {b[3]-p[1]:.0f} px below the shoulder, it must be 100 to 125")
        if n[0] == "l" and not 753 <= b[3] <= 769: add("parts", f"parts: the sole of '{n}' is at y {b[3]:.0f}, it must stand at 754 to 768")
    if "box" in B and max(abs(a-c) for a, c in zip(B["box"], (320, 620, 460, 760))) > 10.5: add("props", f"props: 'box' fills {f(B['box'])}, it must fill x 320 to 460, y 620 to 760 (at most 10 px off)")
    if "idea" in B:
        inside("idea", (120, 320, 260, 462), 3, "props")
        if B["idea"][3]-B["idea"][1] < 39: add("props", f"props: 'idea' is only {B['idea'][3]-B['idea'][1]:.0f} px high, at least 40 is needed")
    # beats
    R = rows(result, "beats", "id", add); names = [r["id"] for r in R]; st = {}
    if names != BEATS: add("beats", f"beats must be {', '.join(BEATS)} in this order; found: {', '.join(names)[:120] or 'none'}")
    for r in R:
        if r["id"] not in BEATS: continue
        s = num(r.get("start"))
        if s is None: add("beats", f"beats: '{r['id']}' has no start", _piece(r["id"])); continue
        w, ws = WORD_OF[r["id"]]; st[r["id"]] = s; lo, hi = (0, .05) if r["id"] == "enter" else (ws-.25, ws)
        if not lo-.03 <= s <= hi+.05: add("beats", f"beats: '{r['id']}' starts at {s:g}, it must start between {lo:g} and {hi:g}" + ("" if r["id"] == "enter" else f" (the word '{w}' begins at {ws:g})"), _piece(r["id"]))
    for i, b in enumerate(BEATS): st.setdefault(b, 0 if b == "enter" else WORD_OF[b][1]-.1)
    en = {b: (st[BEATS[i+1]] if i < 6 else END) for i, b in enumerate(BEATS)}
    # keys
    K = rows(result, "keys", "id", add); per = {b: set() for b in BEATS}; ok = []
    if len(K) > 150: add("keys", f"keys: {len(K)} rows, at most 150 are allowed")
    for k in K:
        b, p, t = str(k.get("beat")), str(k.get("part")), num(k.get("t")); pc = _piece(b)
        if b not in BEATS: add("keys", f"keys: '{k['id']}' names the beat '{b[:20]}' which does not exist"); continue
        if p not in NEED + ["all", "box", "idea"]: add("keys", f"keys: '{k['id']}' moves '{p[:20]}' which does not exist", pc); continue
        if t is None: add("keys", f"keys: '{k['id']}' has no second t", pc); continue
        bad = [c for c in ("rot", "dx", "dy", "s") if k.get(c) is not None and num(k.get(c)) is None]
        if bad: add("keys", f"keys: '{k['id']}': {bad[0]} is not a number", pc); continue
        if k.get("ease") not in (None, "") + EASES: add("keys", f"keys: '{k['id']}' has the ease '{str(k.get('ease'))[:20]}', allowed are {', '.join(EASES)}", pc); k["ease"] = "smooth"
        if not st[b]-.06 <= t <= en[b]+.06: add("keys", f"keys: '{k['id']}' ({p}) is at {t:g} s, outside its beat '{b}' ({st[b]:g} to {en[b]:g})", pc)
        per[b].add(p); ok.append(k)
    for b in BEATS:
        if len(per[b]) < 2: add("keys", f"keys: the beat '{b}' moves {len(per[b])} parts, at least 2 are needed", _piece(b))
    tr = _tracks(ok)
    for p, v in tr.items():
        for a, b in zip(v, v[1:]):
            if b[0]-a[0] < .075: add("keys", f"keys: two keys of '{p}' at {a[0]:g} and {b[0]:g} s, at least 0.08 s must lie between"); break
    if not K: return
    grid = lambda a, b, d=.05: [a+i*d for i in range(int(max(0, b-a)/d+1e-6)+1)]
    A = lambda t: _val(tr, "all", t)
    if A(0)[1] > -269: add("keys", f"keys: enter: all has dx {A(0)[1]:.0f} at second 0, it must be -270 or less (Miko begins outside)", "first acts")
    for n in ("leg_l", "leg_r"):
        v = [_val(tr, n, t)[0] for t in grid(st["enter"], en["enter"], .03)]
        if max(v)-min(v) < 24.5: add("keys", f"keys: enter: {n} swings over {max(v)-min(v):.0f} degrees, at least 25 are needed", "first acts")
        elif _turns(v, 10) < 2: add("keys", f"keys: enter: {n} changes direction {_turns(v, 10)} times, at least 2 are needed (he must walk)", "first acts")
    e = [_val(tr, "eyes", t)[1] for t in grid(st["notice"], en["notice"])]
    if max(e) < 2.9: add("keys", f"keys: notice: the eyes reach dx {max(e):.0f}, at least 3 to the right is needed", "first acts")
    hand = lambda a, t: _move(tr, piv, a, t, ((B[a][0]+B[a][2])/2 if a in B else PIVOT[a][0], min(B[a][3], PIVOT[a][1]+125)-6 if a in B else PIVOT[a][1]+104))
    for a in ("arm_l", "arm_r"): piv.setdefault(a, PIVOT[a])
    piv.setdefault("body", PIVOT["body"]); piv.setdefault("box", (390, 760)); piv.setdefault("idea", (180, 440))
    bx = B.get("box", (320, 620, 460, 760)); rect = lambda t: (lambda v: (bx[0]+v[1], bx[1]+v[2], bx[2]+v[1], bx[3]+v[2]))(_val(tr, "box", t))
    far = lambda a, t: dist_rect(hand(a, t), rect(t))
    for a in ("arm_l", "arm_r"):
        t = max(grid(2.6, 2.85), key=lambda t: far(a, t)); h = hand(a, t)
        if far(a, t) > 20.5: add("keys", f"keys: lift: at {t:.2f} s the hand of {a} is at ({h[0]:.0f}, {h[1]:.0f}), {far(a, t):.0f} px from the box; at most 20 are allowed from 2.6 to 2.85", "first acts")
        t = en["fail"]
        if far(a, t) < 29.5: add("keys", f"keys: fail: when it ends ({t:g} s) the hand of {a} is {far(a, t):.0f} px from the box, he must have let go (at least 30)", "first acts")
    for t in grid(0, st["push"]-.05):
        v = _val(tr, "box", t)
        if math.hypot(v[1], v[2]) > 12.5 or abs(v[0]) > 6.3 or abs(v[3]-1) > .1: add("keys", f"keys: the box moves {math.hypot(v[1], v[2]):.0f} px and turns {v[0]:.0f} degrees at {t:.2f} s, before push at most 12 px and 6 degrees are allowed"); break
    lean = min(_val(tr, "body", t)[0] for t in grid(st["fail"], en["fail"]))
    if lean > -3.9: add("keys", f"keys: fail: the body leans back to rot {lean:.0f} at most, -4 or less is needed", "first acts")
    if "body" in B:
        b = B["body"]; top = [(b[0]+(b[2]-b[0])*i/8, b[1]+(b[3]-b[1])/3*j/4) for i in range(9) for j in range(5)]; best = (0, 0, -999, 0)
        for a in ("arm_l", "arm_r"):
            g = grid(st["scratch"], en["scratch"], .05); d = []
            for t in g: h = hand(a, t); d.append(min(math.dist(h, _move(tr, piv, "body", t, p)) for p in top)-0)
            near = [t for t, x in zip(g, d) if x <= 35]   # 25 px, and the points of the head lie up to 20 px from each other
            n = _turns([_val(tr, a, t)[0] for t in near], 7.5) if near else 0
            best = max(best, (n >= 2 and len(near) >= 6, len(near)*.05+n, -min(d), n))
        if best[0] is not True:
            add("keys", f"keys: scratch: no hand scratches the top of the head: it must be at most 25 px from it for 0.3 s and the arm must change direction twice by 8 degrees (the best hand comes to {max(0, -best[2]-10):.0f} px; near the head it changes direction {best[3]} times)", "last acts")
    s0 = max(_val(tr, "idea", t)[3] for t in grid(0, 4.7)); s1 = _val(tr, "idea", 5.4)[3]
    if s0 > .05: add("keys", f"keys: the idea sign is already seen before second 4.75 (s {s0:.2f}); it needs a key with s 0 as its first key", "last acts")
    if s1 < .89: add("keys", f"keys: idea: the sign has s {s1:.2f} at second 5.4, at least 0.9 is needed", "last acts")
    hop = min(A(t)[2] for t in grid(st["idea"], en["idea"]))
    if hop > -11.5: add("keys", f"keys: idea: all hops to dy {hop:.0f}, -12 or less is needed", "last acts")
    v = _val(tr, "box", END)
    if v[1] < 59.5: add("keys", f"keys: push: the box ends at dx {v[1]:.0f}, at least 60 is needed", "last acts")
    if bx[2]+v[1] > 541: add("keys", f"keys: push: the box's right edge ends at x {bx[2]+v[1]:.0f}, at most 540 is allowed", "last acts")
    t = max(grid(6.05, 7.0), key=lambda t: far("arm_r", t)); h = hand("arm_r", t)
    if far("arm_r", t) > 20.5: add("keys", f"keys: push: at {t:.2f} s the hand of arm_r is at ({h[0]:.0f}, {h[1]:.0f}), {far('arm_r', t):.0f} px from the box; at most 20 are allowed from 6.05 to 7.0", "last acts")
    if "leg_l" in B and "leg_r" in B:
        for n in ("leg_l", "leg_r"): piv.setdefault(n, PIVOT[n])
        for t in grid(0, END, .1):
            if st["idea"]-.05 <= t <= en["idea"]+.05: continue
            y = max(_move(tr, piv, n, t, p)[1] for n in ("leg_l", "leg_r") for l, _ in sh[n] for p in l)
            if not 745 <= y <= 775: add("keys", f"keys: at {t:.1f} s the lower foot is at y {y:.0f}, it must stay at 746 to 774", "first acts" if t < en["fail"] else "last acts"); break
    if "body" in sh:
        pts = [p for l, _ in sh["body"] for p in l]; deep = frame = None
        for t in grid(st["notice"], END, .1):
            r = rect(t); m = [_move(tr, piv, "body", t, p) for p in pts]
            d = max((min(x-r[0], r[2]-x, y-r[1], r[3]-y) for x, y in m), default=0)
            if d > 10.5 and not deep: deep = 1; add("keys", f"keys: at {t:.1f} s the body is {d:.0f} px inside the box, at most 10 are allowed", "first acts" if t < en["fail"] else "last acts")
            lo, hi = min(x for x, _ in m), max(x for x, _ in m)
            if (lo < -1 or hi > 541) and not frame: frame = 1; add("keys", f"keys: at {t:.1f} s Miko fills x {lo:.0f} to {hi:.0f}, he must be inside the frame", "first acts" if t < en["fail"] else "last acts")

# ---- the picture ----
def svg(result, t):
    d = result if isinstance(result, dict) else {}; none = lambda *a: None
    sc = {r["id"]: r.get("color") for r in rows(d, "scene", "id", none)}; col = lambda n, x: sc.get(n) if is_hex(sc.get(n)) else x
    keys = rows(d, "keys", "id", none); tr = _tracks(keys); al = _val(tr, "all", t); bx = _val(tr, "box", t); items = []
    tf = lambda n, p: (lambda v: f"translate({p[0]+v[1]:.2f} {p[1]+v[2]:.2f}) rotate({v[0]:.2f}) scale({v[3]:.4f}) translate({-p[0]:.2f} {-p[1]:.2f})")(_val(tr, n, t))
    P = rows(d, "parts", "id", none); body = next((pair(r.get("pivot")) for r in P if r["id"] == "body"), None) or PIVOT["body"]
    for r in P + rows(d, "props", "id", none):
        try: shapes(r.get("svg"))
        except (ValueError, IndexError): continue
        n, p = r["id"], pair(r.get("pivot")) or (0, 0); g = tf(n, p)
        if n not in ("body", "leg_l", "leg_r", "box", "idea"): g = tf("body", body) + " " + g
        if n != "box": g = f"translate({al[1]:.2f} {al[2]:.2f}) " + g
        items.append((num(r.get("z"), 0), f"<g transform='{g}'>{r['svg']}</g>"))
    items.sort(key=lambda x: x[0]); word = next((w for w, s in reversed(WORDS) if s <= t), "") if t < 6.7 else ""
    k = max(.5, 1+al[2]/120)
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'><rect width='{W}' height='{H}' fill='{col('wall', '#dddddd')}'/>"
        f"<circle cx='290' cy='545' r='245' fill='{col('accent', '#cccccc')}'/><rect y='735' width='{W}' height='225' fill='{col('floor', '#999999')}'/><rect y='735' width='{W}' height='6' fill='#000' opacity='.12'/>"
        f"<ellipse cx='{180+al[1]:.1f}' cy='764' rx='{74*k:.1f}' ry='9' fill='#000' opacity='.2'/><ellipse cx='{390+bx[1]:.1f}' cy='764' rx='84' ry='9' fill='#000' opacity='.2'/>"
        + "".join(x for _, x in items) + (f"<text x='270' y='868' text-anchor='middle' font-family='Arial' font-weight='800' font-size='54' fill='#ffffff' stroke='#1d1d28' stroke-width='9' paint-order='stroke' stroke-linejoin='round'>{esc(word)}</text>" if word else "") + "</svg>")
STILLS = [.7, 1.8, 2.75, 4.5, 5.4, 6.6]
def text(result):
    n = lambda *a: None; out = ["Miko's parts: " + ", ".join(f"{r['id']} ({str(r.get('svg')).count('<')} tags)" for r in rows(result, "parts", "id", n))]
    K = rows(result, "keys", "id", n)
    for b in rows(result, "beats", "id", n):
        out.append(f"{b['id']} from {b.get('start')} s: " + "; ".join(f"{k.get('part')} at {k.get('t')}" + "".join(f" {c} {k[c]}" for c in ("rot", "dx", "dy", "s") if k.get(c) is not None) for k in K if k.get("beat") == b["id"]))
    return "\n".join(out)

# ---- the kit: the worker only picks names ----
COL = {"coral": ("#f2705d", "#d4523f", "#ff9a87"), "teal": ("#1fa598", "#15807a", "#58cdbf"), "mustard": ("#f0b13a", "#cf8f1c", "#ffd274"), "lilac": ("#9a7be0", "#7a5bc2", "#bda6f3"), "sky": ("#4a9be8", "#2f79c4", "#86c1fa"), "cream": ("#fbf1dd", "#e3d2b1", "#ffffff")}
WALL = {"peach": ("#ffe3cf", "#c98a68", "#ffd0b0"), "mint": ("#d8f0e4", "#6fa38f", "#bfe4d2"), "evening": ("#3b3a66", "#25244a", "#54528a"), "sand": ("#f6ead2", "#b99a6b", "#ecd9b2"), "sky": ("#d9ebfb", "#7d9fc4", "#bfdcf6")}
INK = "#2b2338"
def _r(x, y, w, h, c, r=0, e=""): return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{c}'{e}/>"
def _p(d, c="none", s=None, w=0): return f"<path d='{d}' fill='{c}'" + (f" stroke='{s}' stroke-width='{w}' stroke-linecap='round' stroke-linejoin='round'" if s else "") + "/>"
def _body(shape, c):
    m, d, l = c
    if shape == "mug": return _p("M128 548 C100 538 100 642 132 630", s=d, w=14) + _p("M124 500 H248 V668 Q248 694 222 694 H150 Q124 694 124 668 Z", m) + _p("M224 500 H248 V668 Q248 694 222 694 H206 Q224 688 224 664 Z", d) + _r(135, 522, 9, 120, l, 4) + f"<ellipse cx='186' cy='500' rx='62' ry='15' fill='{l}'/><ellipse cx='186' cy='501' rx='51' ry='10' fill='#5b3324'/>" + _p("M170 487 q-8 -7 0 -12", s="#ffffff", w=5) + _p("M198 487 q-8 -7 0 -12", s="#ffffff", w=5)
    if shape == "jar": return _p("M130 520 Q112 530 112 560 V668 Q112 694 138 694 H226 Q252 694 252 668 V560 Q252 530 234 520 Z", m) + _p("M232 519 Q252 530 252 560 V668 Q252 694 226 694 H208 Q230 690 230 664 V556 Q230 530 212 519 Z", d) + _r(122, 552, 9, 88, l, 4) + _r(124, 478, 116, 40, INK, 10) + _r(124, 478, 116, 14, "#4a4060", 7) + _p("M136 503 H228", s="#6a5f85", w=4)
    if shape == "robot": return _p("M180 492 V480", s=INK, w=6) + "<circle cx='180' cy='478' r='7' fill='#ffd23f'/>" + _r(112, 492, 138, 202, m, 26) + _p("M226 492 Q250 494 250 518 V668 Q250 694 224 694 H206 Q228 690 228 668 V518 Q228 496 212 492 Z", d) + _r(126, 526, 100, 82, l, 18) + "".join(f"<circle cx='{x}' cy='668' r='6' fill='{d}'/>" for x in (150, 172, 194))
    return _p("M130 512 Q180 470 236 512 Q256 600 246 668 Q242 694 218 694 H146 Q122 694 118 668 Q108 600 130 512 Z", m) + _p("M224 503 L236 512 Q256 600 246 668 Q242 694 218 694 H200 Q224 690 228 664 Q236 590 212 495 Z", d) + _p("M140 530 Q132 570 134 610", s=l, w=9) + _p("M182 492 Q176 480 184 474", s="#4c8a3f", w=7) + _p("M186 484 Q204 466 218 482 Q202 494 186 484 Z", "#63b04f")
def _eyes(kind):
    if kind == "sleepy": return "".join(f"<circle cx='{x}' cy='562' r='12' fill='#ffffff'/><circle cx='{x+2}' cy='565' r='6' fill='{INK}'/>" + _p(f"M{x-13} 560 Q{x} 543 {x+13} 560 Z", INK) for x in (164, 206))
    r, q = (15, 8) if kind == "big" else (11, 6)
    return "".join(f"<circle cx='{x}' cy='562' r='{r}' fill='#ffffff'/><circle cx='{x+2}' cy='563' r='{q}' fill='{INK}'/><circle cx='{x+4}' cy='560' r='{q/3:.1f}' fill='#ffffff'/>" for x in (164, 206))
def _mouth(k):
    if k == "grin": return _p("M170 588 H200 Q198 606 185 606 Q172 606 170 588 Z", INK) + _p("M177 602 Q185 596 193 602 Q190 606 185 606 Q180 606 177 602 Z", "#ff8a80")
    if k == "small o": return f"<ellipse cx='185' cy='594' rx='6' ry='7' fill='{INK}'/>"
    return _p("M171 589 Q185 602 199 589", s=INK, w=5)
def _limbs(c, glove, shoe):
    a = lambda x: _p(f"M{x} 595 Q{x-5} 645 {x} 690", s=c, w=13) + f"<circle cx='{x}' cy='695' r='12' fill='{glove}'/>" + _p(f"M{x+6} 688 q8 1 8 8", s=glove, w=6)
    l = lambda x: _p(f"M{x} 685 V745", s=c, w=13) + _p(f"M{x-11} 762 V750 Q{x-10} 740 {x+2} 741 Q{x+22} 744 {x+23} 762 Z", shoe)
    return a(160), a(225), l(155), l(205)
def _box(kind):
    if kind == "safe": return _r(320, 620, 140, 134, "#5a6b86", 12) + _r(333, 633, 114, 108, "#73869f", 8) + _r(328, 752, 24, 8, INK) + _r(428, 752, 24, 8, INK) + "<circle cx='385' cy='687' r='26' fill='#3d4b62'/><circle cx='385' cy='687' r='16' fill='#c9d4e3'/>" + _p("M385 687 V674", s="#3d4b62", w=5) + _r(425, 670, 8, 34, "#c9d4e3", 4)
    if kind == "crate": return _r(320, 620, 140, 140, "#b97b3f", 5) + _p("M337 640 L443 742", s="#8f5a29", w=20) + "".join(_r(320, y, 140, 20, "#d49a5a", 4) for y in (620, 740)) + "".join(_r(x, 620, 20, 140, "#c98b4b", 4) for x in (320, 440)) + "".join(f"<circle cx='{x}' cy='{y}' r='3' fill='#6d421b'/>" for x in (330, 450) for y in (630, 750))
    return _r(320, 620, 140, 140, "#d9a066", 6) + _r(436, 620, 24, 140, "#bf8449", 6) + _r(377, 620, 26, 140, "#eec28f") + _r(320, 620, 140, 16, "#c48d52", 6) + _r(338, 706, 30, 38, "#fff3e0", 3) + _p("M344 716 H362 M344 726 H356", s="#8b5a2b", w=3)
def _idea(k):
    if k == "star": return "<polygon points='190,345 202,375 235,377 209,397 218,428 190,410 162,428 171,397 145,377 178,375' fill='#ffd23f' stroke='#f0a51e' stroke-width='5' stroke-linejoin='round'/>"
    if k == "exclamation mark": return _p("M177 340 H203 L198 398 H182 Z", "#ff5a4f", "#ffffff", 6) + "<circle cx='190' cy='422' r='12' fill='#ff5a4f' stroke='#ffffff' stroke-width='6'/>"
    return _p("M172 415 Q172 402 163 393 Q152 382 154 366 Q160 340 190 340 Q220 340 226 366 Q228 382 217 393 Q208 402 208 415 Z", "#ffd23f") + _p("M182 412 V390 L190 381 L198 390 V412", s="#e08a00", w=4) + _r(174, 417, 32, 7, "#6b7487", 3) + _r(177, 427, 26, 7, "#6b7487", 3) + _p("M136 366 L126 363 M144 338 L135 330 M236 338 L245 330 M244 366 L254 363", s="#ffd23f", w=6)
KIT = {"body": ["mug", "jar", "robot", "pear"], "color": list(COL), "eyes": ["round", "big", "sleepy"], "mouth": ["smile", "grin", "small o"], "shoes": list(COL), "box": ["cardboard", "crate", "safe"], "idea": ["bulb", "star", "exclamation mark"], "wall": list(WALL),
       "enter": ["stroll", "march", "tiptoe"], "notice": ["peek", "surprise", "lean in"], "lift": ["heave", "jerk"], "fail": ["slump", "stagger back", "shake it off"], "scratch": ["slow", "quick"], "push": ["steady", "in three shoves"], "energy": ["calm", "lively"]}
def _reach(all_dx, lean, arm, tx, gap=0):
    """the arm's rot that lays the hand on x = tx"""
    c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean)); a, b = PIVOT[arm][0]-180, PIVOT[arm][1]-690
    x = 180+a*c-b*s+all_dx; q = max(-1, min(1, (tx-x)/104)); return round(-math.degrees(math.asin(q))-lean, 1)
def build(choice):
    if not isinstance(choice, dict): raise ValueError("the choice must be one JSON object")
    c = {}
    for k, v in KIT.items():
        x = choice.get(k)
        if not isinstance(x, str) or x.strip().lower() not in v: raise ValueError(f"'{k}' must be one of: {', '.join(v)}; it is '{str(x)[:30]}'")
        c[k] = x.strip().lower()
    if c["wall"] == "evening": limb = "#e9e4f5"
    else: limb = INK
    m = COL[c["color"]]; w = WALL[c["wall"]]; big = 1.35 if c["energy"] == "lively" else 1.0
    al, ar, ll, lr = _limbs(limb, "#ffffff" if c["color"] != "cream" else COL["coral"][0], COL[c["shoes"]][0]); parts = []
    for n, z, s in (("arm_l", 2, al), ("leg_l", 3, ll), ("leg_r", 4, lr), ("body", 5, _body(c["body"], m)), ("mouth", 6, _mouth(c["mouth"])), ("eyes", 7, _eyes(c["eyes"])), ("arm_r", 9, ar)):
        parts.append({"id": n, "parent": PARENT[n], "pivot": list(PIVOT.get(n, (185, 562 if n == "eyes" else 595))), "z": z, "svg": s})
    keys = []; cnt = {}
    def k(beat, part, t, rot=0, dx=0, dy=0, s=1, ease="smooth"):
        cnt[beat] = cnt.get(beat, 0)+1; r = {"id": f"{beat}{cnt[beat]}", "beat": beat, "part": part, "t": round(t, 2)}
        for a, b, d in (("rot", rot, 0), ("dx", dx, 0), ("dy", dy, 0), ("s", s, 1)):
            if b != d: r[a] = round(b, 2)
        if ease != "smooth": r["ease"] = ease
        keys.append(r)
    st = {b: 0 if b == "enter" else round(WORD_OF[b][1]-.1, 2) for b in BEATS}
    n, sw = {"stroll": (4, 24), "march": (4, 32), "tiptoe": (6, 17)}[c["enter"]]; k("enter", "all", 0, dx=-280); k("enter", "all", 1.12, dx=0, ease="out")
    for i in range(n+1):
        a = 0 if i == n else sw*(1 if i % 2 else -1); t = i*1.12/n
        k("enter", "leg_l", t, a); k("enter", "leg_r", t, -a); k("enter", "arm_l", t, -a*1.1); k("enter", "arm_r", t, a*1.1); k("enter", "body", t, 0 if i == n else 4+(2 if i % 2 else -2))
    k("enter", "eyes", 0)
    s = st["notice"]; k("notice", "eyes", s+.03); k("notice", "eyes", s+.2, dx=7, dy=2, s=1.15, ease="pop"); k("notice", "body", s+.05)
    if c["notice"] == "surprise": k("notice", "all", s+.05); k("notice", "all", s+.2, dy=-10, ease="out"); k("notice", "all", s+.36, ease="in"); k("notice", "body", s+.3, -7*big, ease="pop"); k("notice", "arm_l", s+.05); k("notice", "arm_l", s+.25, 40, ease="pop"); k("notice", "arm_r", s+.05); k("notice", "arm_r", s+.25, -55, ease="pop")
    else: k("notice", "all", s+.05); k("notice", "body", s+.35, 9 if c["notice"] == "lean in" else 5, ease="pop"); k("notice", "arm_l", s+.05); k("notice", "arm_l", s+.4, 14); k("notice", "arm_r", s+.05); k("notice", "arm_r", s+.4, 12)
    k("notice", "mouth", s+.05); k("notice", "mouth", s+.25, s=1.2)
    s = st["lift"]; L1, R1 = _reach(45, 13, "arm_l", 321), _reach(45, 13, "arm_r", 324)
    k("lift", "all", s); k("lift", "all", s+.28, dx=45); k("lift", "body", s+.02, 4); k("lift", "body", s+.3, 13); k("lift", "arm_l", s+.02); k("lift", "arm_l", s+.3, L1); k("lift", "arm_r", s+.02); k("lift", "arm_r", s+.3, R1); k("lift", "eyes", s+.3, dx=6, dy=4)
    k("lift", "leg_l", s+.05); k("lift", "leg_l", s+.3, 14)
    k("lift", "box", s+.3)
    for i in range(1, 5 if c["lift"] == "jerk" else 4): k("lift", "box", s+.3+i*.1, (1.6*big if i % 2 else 0), dy=-4 if i % 2 else 0)
    k("lift", "mouth", s+.4, s=.7); k("lift", "eyes", s+.55, dx=5, dy=2, s=.7)
    s = st["fail"]; k("fail", "all", s, dx=45); k("fail", "body", s, 13); k("fail", "arm_l", s, L1); k("fail", "arm_r", s, R1); k("fail", "leg_l", s, 14); k("fail", "box", s+.05)
    back = {"slump": -6, "stagger back": -13, "shake it off": -8}[c["fail"]]*big; k("fail", "all", s+.3, dx=-12 if back < -10 else 0, ease="out"); k("fail", "all", s+.6)
    k("fail", "body", s+.25, back, ease="out"); k("fail", "arm_l", s+.25, 46); k("fail", "arm_r", s+.25, -42); k("fail", "leg_l", s+.3, 12); k("fail", "leg_l", s+.55)
    if c["fail"] == "shake it off": k("fail", "body", s+.45, 4); k("fail", "body", s+.62, -4)
    k("fail", "body", s+.85, 5); k("fail", "arm_l", s+.7, 5); k("fail", "arm_r", s+.7, -5); k("fail", "eyes", s+.3, s=.6); k("fail", "eyes", s+.7, dx=2, dy=6); k("fail", "mouth", s+.5, s=.75)
    s = st["scratch"]; k("scratch", "arm_r", s); step = .1 if c["scratch"] == "quick" else .13; n = 4 if step == .1 else 3
    k("scratch", "body", s, 4); k("scratch", "body", s+.25, -4); k("scratch", "eyes", s+.25, dx=4, dy=-6); k("scratch", "arm_r", s+.22, -172)
    for i in range(1, n+1): k("scratch", "arm_r", s+.22+i*step, -172+(-15 if i % 2 else 0))
    s = st["idea"]; k("idea", "arm_r", s+.02, -165); k("idea", "arm_r", s+.22, -150 if big > 1 else -30, ease="pop"); k("idea", "arm_l", s); k("idea", "arm_l", s+.22, 60*big, ease="pop"); k("idea", "body", s+.05, 3); k("idea", "body", s+.25, -3); k("idea", "all", s)
    k("idea", "all", s+.2, dy=-22*big, ease="out"); k("idea", "all", s+.4, ease="in"); k("idea", "eyes", s+.15, dy=-5, s=1.2, ease="pop"); k("idea", "mouth", s+.15, s=1.35, ease="pop"); k("idea", "idea", s, s=0); k("idea", "idea", s+.25, s=1, ease="pop"); k("idea", "idea", s+.65, s=1); k("idea", "arm_l", s+.6)
    k("idea", "arm_r", s+.6, -20); k("idea", "body", s+.6)
    s = st["push"]; Lp, Rp = _reach(28, 15, "arm_l", 322), _reach(28, 15, "arm_r", 324); go = [(s+.32, 0), (6.85, 74)]
    if c["push"] == "in three shoves": go = [(s+.32, 0), (6.15, 24), (6.3, 24), (6.5, 49), (6.62, 49), (6.88, 74)]
    k("push", "all", s); k("push", "body", s); k("push", "arm_l", s); k("push", "arm_r", s, -20); k("push", "body", s+.25, 15); k("push", "arm_l", s+.25, Lp); k("push", "arm_r", s+.25, Rp); k("push", "all", s+.2, dx=28); k("push", "idea", s+.2, s=0, ease="in"); k("push", "eyes", s+.2, dx=6, dy=1); k("push", "mouth", s+.3, s=1.1)
    for t, x in go: k("push", "all", t, dx=28+x); k("push", "box", t, dx=x)
    k("push", "leg_l", s); k("push", "leg_r", s)
    for i in range(5): a = 0 if i == 4 else 20*(1 if i % 2 else -1); k("push", "leg_l", s+.2+i*.25, a); k("push", "leg_r", s+.2+i*.25, -a)
    return {"scene": [{"id": a, "color": b} for a, b in zip(("wall", "floor", "accent"), w)], "parts": parts,
            "props": [{"id": "box", "pivot": [390, 760], "z": 8, "svg": _box(c["box"])}, {"id": "idea", "pivot": [190, 440], "z": 10, "svg": _idea(c["idea"])}],
            "beats": [{"id": b, "start": st[b]} for b in BEATS], "keys": keys}
CHOICE_FORM = "Pick names only; code draws Miko from ready parts and writes every number. One JSON object, every key needed, one value from its list:\n" + "\n".join(f'"{k}": ' + " | ".join(v) for k, v in KIT.items()) + "\n(color is the body's, shoes the shoes'; enter to push are the ways Miko plays that beat; the colours must stand out from the wall)"
CHOICE_EXAMPLE = json.dumps({"body": "pear", "color": "mustard", "eyes": "sleepy", "mouth": "smile", "shoes": "sky", "box": "crate", "idea": "star", "wall": "evening", "enter": "tiptoe", "notice": "lean in", "lift": "jerk", "fail": "shake it off", "scratch": "slow", "push": "in three shoves", "energy": "calm"})
GOOD_CHOICE = {"body": "mug", "color": "coral", "eyes": "big", "mouth": "grin", "shoes": "teal", "box": "cardboard", "idea": "bulb", "wall": "mint", "enter": "stroll", "notice": "surprise", "lift": "heave", "fail": "stagger back", "scratch": "quick", "push": "steady", "energy": "lively"}

# ---- one result written by hand ----
def _key_rows(txt):
    out = []
    for line in txt.strip().splitlines():
        beat, part, rest = line.split(None, 2)
        for i, cell in enumerate(rest.split("|")):
            v = cell.split(); r = {"id": f"{beat[:2]}_{part}_{i+1}", "beat": beat, "part": part, "t": float(v[0])}
            for x in v[1:]:
                a, _, b = x.partition("="); r[a] = b if a == "ease" else float(b)
            out.append(r)
    return out
_C = "#3d2c2e"
GOOD = {"scene": [{"id": "wall", "color": "#cfe6ea"}, {"id": "floor", "color": "#e2b07a"}, {"id": "accent", "color": "#e6f3f3"}],
 "parts": [
  {"id": "arm_l", "parent": "body", "pivot": [160, 595], "z": 1, "svg": f"<path d='M160 595 C152 625 154 655 159 690' fill='none' stroke='{_C}' stroke-width='11' stroke-linecap='round'/><circle cx='159' cy='695' r='11' fill='#ffd9b8'/>"},
  {"id": "leg_l", "parent": "all", "pivot": [155, 685], "z": 2, "svg": f"<path d='M155 685 V748' fill='none' stroke='{_C}' stroke-width='11' stroke-linecap='round'/><path d='M143 762 V751 Q144 741 156 742 Q176 744 178 762 Z' fill='#d8432f'/><path d='M143 758 H178 V763 H143 Z' fill='#ffffff'/>"},
  {"id": "leg_r", "parent": "all", "pivot": [205, 685], "z": 3, "svg": f"<path d='M205 685 V748' fill='none' stroke='{_C}' stroke-width='11' stroke-linecap='round'/><path d='M193 762 V751 Q194 741 206 742 Q226 744 228 762 Z' fill='#d8432f'/><path d='M193 758 H228 V763 H193 Z' fill='#ffffff'/>"},
  {"id": "body", "parent": "all", "pivot": [180, 690], "z": 4, "svg": "<path d='M124 556 C96 552 98 640 134 636' fill='none' stroke='#2b4a78' stroke-width='13' stroke-linecap='round'/><path d='M120 512 H246 L238 672 Q236 695 212 695 H154 Q130 695 128 672 Z' fill='#3e6db0'/><path d='M222 512 H246 L238 672 Q236 695 212 695 H198 Q216 692 217 668 Z' fill='#2b4a78'/><path d='M126 632 L241 632 L239 656 L127 656 Z' fill='#ffd15c'/><path d='M136 530 L139 610' stroke='#8fb4e6' stroke-width='8' stroke-linecap='round' fill='none'/><path d='M118 512 Q120 482 152 480 H212 Q244 482 247 512 Z' fill='#d8432f'/><path d='M204 512 Q206 499 226 500 H250 Q261 502 260 512 Z' fill='#a82f1f'/><circle cx='176' cy='496' r='9' fill='#ffd15c'/>"},
  {"id": "mouth", "parent": "body", "pivot": [190, 600], "z": 5, "svg": f"<path d='M176 594 Q190 612 206 594 Z' fill='{_C}'/><circle cx='150' cy='592' r='8' fill='#ff9d8a' opacity='0.7'/><circle cx='228' cy='592' r='7' fill='#ff9d8a' opacity='0.7'/>"},
  {"id": "eyes", "parent": "body", "pivot": [190, 560], "z": 6, "svg": f"<ellipse cx='168' cy='560' rx='12' ry='15' fill='#ffffff'/><ellipse cx='208' cy='560' rx='12' ry='15' fill='#ffffff'/><circle cx='171' cy='562' r='6.5' fill='{_C}'/><circle cx='211' cy='562' r='6.5' fill='{_C}'/><circle cx='173' cy='559' r='2.2' fill='#ffffff'/><circle cx='213' cy='559' r='2.2' fill='#ffffff'/>"},
  {"id": "arm_r", "parent": "body", "pivot": [225, 595], "z": 9, "svg": f"<path d='M225 595 C217 625 219 655 224 690' fill='none' stroke='{_C}' stroke-width='11' stroke-linecap='round'/><circle cx='224' cy='695' r='11' fill='#ffd9b8'/>"}],
 "props": [
  {"id": "box", "pivot": [390, 760], "z": 7, "svg": "<path d='M320 626 H460 V760 H320 Z' fill='#c98d52'/><path d='M320 626 H460 V644 H320 Z' fill='#a96f38'/><path d='M438 644 H460 V760 H438 Z' fill='#b67c42'/><path d='M378 620 H402 V690 L390 682 L378 690 Z' fill='#f2d6a8'/><path d='M334 742 V716 M328 722 L334 714 L340 722 M354 742 V716 M348 722 L354 714 L360 722' stroke='#7a4b20' stroke-width='4' fill='none' stroke-linecap='round'/>"},
  {"id": "idea", "pivot": [195, 440], "z": 10, "svg": "<circle cx='195' cy='380' r='30' fill='#ffcf33'/><path d='M182 404 H208 V420 H182 Z' fill='#ffcf33'/><path d='M184 384 L195 394 L206 384 M195 394 V414' stroke='#d98a00' stroke-width='4' fill='none' stroke-linecap='round'/><path d='M184 424 H206 V434 Q195 442 184 434 Z' fill='#7b8597'/><path d='M150 380 H138 M240 380 H252 M163 350 L154 341 M227 350 L236 341 M195 338 V328' stroke='#ffcf33' stroke-width='6' stroke-linecap='round' fill='none'/>"}],
 "beats": [{"id": "enter", "start": 0}, {"id": "notice", "start": 1.2}, {"id": "lift", "start": 2.1}, {"id": "fail", "start": 2.95}, {"id": "scratch", "start": 4.05}, {"id": "idea", "start": 4.9}, {"id": "push", "start": 5.6}],
 "keys": _key_rows("""
enter all 0 dx=-280 | 1.1 dx=0 ease=out
enter leg_l 0 rot=-26 | 0.28 rot=26 | 0.56 rot=-26 | 0.84 rot=20 | 1.1 rot=0
enter leg_r 0 rot=26 | 0.28 rot=-26 | 0.56 rot=26 | 0.84 rot=-20 | 1.1 rot=0
enter arm_l 0 rot=28 | 0.28 rot=-28 | 0.56 rot=28 | 0.84 rot=-20 | 1.1 rot=0
enter arm_r 0 rot=-28 | 0.28 rot=28 | 0.56 rot=-28 | 0.84 rot=20 | 1.1 rot=0
enter body 0 rot=5 | 0.28 rot=2 | 0.56 rot=6 | 0.84 rot=2 | 1.1 rot=0
notice eyes 1.22 | 1.4 dx=7 dy=3 s=1.15 ease=pop | 2.0 dx=7 dy=3
notice body 1.25 | 1.45 rot=-6 ease=out | 1.8 rot=7
notice arm_l 1.25 | 1.5 rot=35 ease=pop | 1.9 rot=10
notice arm_r 1.25 | 1.5 rot=-45 ease=pop | 1.9 rot=5
lift all 2.12 | 2.42 dx=45
lift body 2.12 rot=-5 | 2.45 rot=12
lift arm_l 2.12 rot=20 | 2.45 rot=-74
lift arm_r 2.12 rot=15 | 2.45 rot=-30
lift leg_l 2.15 | 2.45 rot=16
lift eyes 2.5 dx=5 dy=4 s=0.75 | 2.85 dx=5 dy=1 s=0.6
lift mouth 2.2 | 2.5 s=0.6
lift box 2.5 | 2.6 rot=1.5 dy=-3 | 2.7 | 2.8 rot=2 dy=-4 | 2.9
fail all 2.97 dx=45 | 3.3 dx=-15 ease=out | 3.6 dx=0
fail body 2.97 rot=12 | 3.25 rot=-13 ease=out | 3.6 rot=6 | 3.9 rot=4
fail arm_l 2.97 rot=-74 | 3.2 rot=50 ease=out | 3.6 rot=-4 | 3.9 rot=0
fail arm_r 2.97 rot=-30 | 3.2 rot=-60 ease=out | 3.6 rot=-6 | 3.9 rot=0
fail leg_l 2.97 rot=16 | 3.2 rot=-14 | 3.5 rot=0
fail eyes 3.1 s=1.2 | 3.6 dy=6 s=0.8
fail mouth 3.2 s=1.3 | 3.6 s=0.6
scratch arm_r 4.07 | 4.27 rot=-178 ease=out | 4.39 rot=-190 | 4.51 rot=-176 | 4.63 rot=-190 | 4.75 rot=-176
scratch body 4.07 rot=4 | 4.35 rot=-5
scratch eyes 4.1 dy=4 | 4.35 dx=4 dy=-6
idea all 4.92 | 5.0 dy=3 | 5.18 dy=-26 ease=out | 5.36 dy=0 ease=in
idea idea 4.92 s=0 | 5.15 s=1 ease=pop | 5.55 s=1
idea arm_r 4.92 rot=-176 | 5.15 rot=-150 | 5.55 rot=-40
idea arm_l 4.92 | 5.15 rot=70 ease=pop | 5.5 rot=0
idea eyes 4.92 dx=3 dy=-4 | 5.1 dy=-4 s=1.25 ease=pop | 5.5
idea mouth 4.92 s=0.6 | 5.1 s=1.4 ease=pop | 5.5
idea body 4.95 rot=-5 | 5.2 rot=0
push all 5.62 | 5.85 dx=28 | 5.95 dx=28 | 6.85 dx=103
push body 5.62 | 5.85 rot=15
push arm_l 5.62 | 5.85 rot=-88
push arm_r 5.65 rot=-20 | 5.85 rot=-39
push box 5.95 | 6.85 dx=75
push idea 5.65 s=1 | 5.8 s=0
push eyes 5.65 | 5.85 dx=6 dy=2 s=0.9
push leg_l 5.85 | 6.1 rot=20 | 6.35 rot=-18 | 6.6 rot=20 | 6.85 rot=8
push leg_r 5.85 | 6.1 rot=-18 | 6.35 rot=20 | 6.6 rot=-18 | 6.85 rot=0
""")}
def _broken(f): g = copy.deepcopy(GOOD); f(g); return g
def _row(g, k, i): return next(r for r in g[k] if r["id"] == i)
def _shift(beat, part, **kw):
    def f(g):
        for r in g["keys"]:
            if r["beat"] == beat and r["part"] == part: r.update(kw)
    return f
BAD = [(_broken(lambda g: _row(g, "parts", "body").update(svg="<rect x='120'")), "broken XML"),
       (_broken(lambda g: g["parts"].remove(_row(g, "parts", "arm_l"))), "'arm_l' is missing"),
       (_broken(lambda g: _row(g, "beats", "lift").update(start=2.6)), "'lift' starts at"),
       (_broken(_shift("lift", "arm_l", rot=0)), "the hand of arm_l"),
       (_broken(_shift("push", "box", dx=0)), "the box ends at dx"),
       (_broken(_shift("enter", "leg_r", rot=0)), "leg_r swings"),
       (_broken(_shift("scratch", "arm_r", rot=-90)), "scratches the top of the head"),
       (_broken(lambda g: _row(g, "parts", "leg_l").update(svg="<rect x='140' y='700' width='20' height='90'/>")), "leg_l")]
def _ids(b, beat, *parts): return [f"keys[{k.get('id')}]" for k in b.get("keys", []) if k.get("beat") == beat and (not parts or k.get("part") in parts)]
def _hop(r):
    try: return min(_val(_tracks(r["keys"]), "all", 4.75+i*.05)[2] for i in range(17))
    except Exception: return 0
def _cell(r, k, i, c):
    try: return next(x.get(c) for x in r[k] if x.get("id") == i)
    except Exception: return None
def _blue(s):
    n = 0
    for c in re.findall(r"#[0-9a-fA-F]{6}", str(s)): r, g, b = (int(c[i:i+2], 16) for i in (1, 3, 5)); n += b > r+25 and b >= g
    return n
NOTES = [{"text": "When he gets the idea he should jump much higher, about twice as high.", "may": lambda b: ["keys[" + str(k.get("id")) + "]" for k in b.get("keys", []) if k.get("beat") == "idea" and k.get("part") == "all"], "done": lambda b, a: _hop(a) <= 1.6*_hop(b) and _hop(a) < -18},
         {"text": "Make the box blue instead.", "may": ["props[box].svg"], "done": lambda b, a: _cell(a, "props", "box", "svg") != _cell(b, "props", "box", "svg") and _blue(_cell(a, "props", "box", "svg")) >= 2},
         {"text": "I don't like the sign over his head, put a red question mark there instead.", "may": ["props[idea].svg", "props[idea].pivot"], "done": lambda b, a: _cell(a, "props", "idea", "svg") != _cell(b, "props", "idea", "svg") and any(int(c[1:3], 16) > 170 and int(c[3:5], 16) < 110 and int(c[5:7], 16) < 110 for c in re.findall(r"#[0-9a-fA-F]{6}", str(_cell(a, "props", "idea", "svg"))))}]
