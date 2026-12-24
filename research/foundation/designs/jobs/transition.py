"""A TRANSITION between two shots, newly drawn: one shape of shot A carries over into one shape of shot B."""
import json, math, re
import xml.etree.ElementTree as ET
from functools import lru_cache
ID = "transition"; TITLE = "a drawn transition between two shots"
PROPERTIES = {"new": "drawn", "shared": True, "check": "part", "reading": "short"}
PREDICT = {"design": "strongfirst", "why": "New drawing decides the quality and its layers share space and time, so side by side should collide; a stronger model that draws the layers first and Haiku that then sets the keyframes with code checking the cover should look best for the money."}
W, H = 540, 960; T0 = 0.5
# world: shapes that may carry (name: kind, x, y, w, h, colour, words) and the colours of both shots
WORLD = dict(
 A={"sun": ("circle", 70, 220, 150, 150, "#F6A13A"), "container": ("rect", 150, 480, 110, 80, "#2E8B6F")},
 B={"coffee": ("circle", 200, 430, 180, 180, "#5A3219"), "napkin": ("rect", 340, 700, 150, 150, "#D9534A"), "biscuit": ("circle", 390, 280, 100, 100, "#D9A441")},
 colours=["#F6A13A", "#2E8B6F", "#FBD9A5", "#1F5F7A", "#174A60", "#B23A2E", "#FFF3DC", "#5A3219", "#D9534A", "#D9A441", "#C89B6B", "#F4EFE6"])
NAMES = dict(zip("sun-orange container-green sky-peach sea-blue deep-blue hull-red sail-white coffee-brown napkin-red biscuit-gold table-tan cup-cream".split(), WORLD["colours"]))
def _shapes(d): return "\n".join(f"  {n}: {k}, x {x}, y {y}, width {w}, height {h} (centre {x+w/2:g}, {y+h/2:g}), colour {c}" for n, (k, x, y, w, h, c) in d.items())
INPUT = f"""THE PLACE IN THE VIDEO: a short about how coffee reaches your cup. Voice: "Three weeks on the sea... and then it is on your table." The transition lies on the pause between the two halves.
The picture is upright, 540 wide and 960 high (x to the right, y downwards, 0,0 top left). Boxes are given by their top left corner.

SHOT A, a container ship at sunset. Everything moves to the RIGHT at 120 px per second until the transition begins; then shot A stands still.
Shapes of A that can carry, at the second the transition begins (t = 0):
{_shapes(WORLD["A"])}
Also in A: the sky #FBD9A5 (whole upper part), the sea #1F5F7A (y 600 to 960) with deeper waves #174A60, the ship's hull #B23A2E (x 40 to 330, y 560 to 640), the bridge #FFF3DC.

SHOT B, a breakfast table seen from above. It stands still while the transition runs, then slides slowly to the RIGHT.
Shapes of B that can be landed on:
{_shapes(WORLD["B"])}
Also in B: the table #C89B6B (whole picture), the cup #F4EFE6 round the coffee (x 160 to 420, y 390 to 650) with its saucer #FFF3DC.

HOW CODE PLAYS IT: under your layers lies shot A until the swap second, from then on shot B. Code takes the chosen shape out of shot A as soon as the transition begins and leaves the chosen shape out of shot B until it ends, so your layers must BE that shape at the start and at the end. After the end your layers are gone and shot B is complete.
A layer is a small drawing in its own square of 100 x 100 units (centre 50, 50). Its keyframes put that square on the picture: x, y = centre, w, h = width and height in px (w and h may differ: the drawing is stretched), turn in degrees, opacity 0 to 1. Between two keyframes code moves everything smoothly; before the first one the first values hold, after the last one the last.
A full circle is <circle cx="50" cy="50" r="50" fill="..."/>, a full rectangle <rect x="0" y="0" width="100" height="100" fill="..."/>. A circle that must cover the whole picture from its middle needs w and h of about 1150 or more."""
GOAL = ("Invent the transition: one shape of shot A becomes, covers or carries into one shape of shot B in about a second. The viewer should feel ONE movement that starts in the first world and lands in the second, without seeing a cut. "
 "Good means: the idea fits (from the sea to the table), the covering is beautifully drawn and not just a plain block, the pace has a swing, and the landing is exact.")
RULES = ["The transition lasts 0.8 to 1.2 s. The swap lies between 35 % and 65 % of its length.",
 "2 to 5 layers. Exactly one has the role carrier; the others are helpers. Every layer has 2 to 6 keyframes; the first at t = 0, the last at t = length, at least 0.08 s apart, all values numbers.",
 "At t = 0 the carrier's square is the box of the chosen shape of A, at t = length the box of the chosen shape of B (centre, width and height each within 12 px).",
 "At t = 0 the picture shows the colour of the chosen A shape at its centre, at t = length the colour of the chosen B shape at its centre, both with opacity 1 (a helper on top that takes over the colour is the usual way).",
 "At t = 0 and at t = length no helper may be seen anywhere else: it lies wholly outside the picture, or has opacity 0, or lies within the box of the chosen shape (12 px tolerance).",
 "From 0.03 s before to 0.03 s after the swap, the layers with opacity 1 cover the WHOLE picture (code tests points up to 5 px from every edge, turn counted in).",
 "The whole picture is covered for at most 0.4 s in all, and at the swap at least two colours are seen, the second one on at least 5 % of the picture: never one empty colour.",
 "The movement goes on to the right as in both shots: no layer's centre x becomes smaller by more than 10 px from one keyframe to the next.",
 "Every colour in the drawings is one of the 12 colours of the two shots, written as the hex code.",
 "A drawing uses only path, circle, ellipse, rect and polygon with a fill, no groups, no transform, no opacity inside, no text, no arcs (letter A) in paths; at most 8 shapes and 900 letters. Coordinates may go beyond 0 to 100 only up to -20 and 120.",
 "(eyes) The covering looks like something of the two worlds (a wave, sails, coffee, a sunbeam), with an edge that has a form and at least a second tone.",
 "(eyes) The pace swings: it starts fast and settles softly on the landing."]
COLS_FORM = ", ".join(WORLD["colours"])
FORM = f"""{{"plan": [{{"name": "plan", "idea": one sentence, "from": "sun" | "container", "to": "coffee" | "napkin" | "biscuit", "length": seconds, "swap": second counted from the start of the transition}}],
 "layers": [{{"name": short word, "role": "carrier" | "helper", "z": whole number, higher lies on top, each number once, "svg": the drawing, SVG shapes in 100 x 100 units with fill}}],
 "keys": [{{"id": "k1", "k2" ..., each once, "layer": name of the layer, "t": second counted from the start, "x": centre in px, "y": centre in px, "w": px, "h": px, "turn": degrees, "opacity": 0 to 1, "ease": how it moves TOWARDS this keyframe: "linear" | "in" (slow start) | "out" (soft landing) | "inout"}}]}}
Colours allowed: {COLS_FORM}."""
# ---------- example for another subject, checked against its own world
EX_WORLD = dict(A={"ball": ("circle", 60, 600, 120, 120, "#E23B3B")}, B={"lamp": ("circle", 300, 200, 160, 160, "#FFD34D")}, colours=["#E23B3B", "#FFD34D", "#3E7D4F", "#22304A"])
def _keys(rows): return [dict(zip(("id", "layer", "t", "x", "y", "w", "h", "turn", "opacity", "ease"), (f"k{i+1}", *r))) for i, r in enumerate(rows)]
EX = {"plan": [{"name": "plan", "idea": "the ball flies up as a strip of night grass sweeps by, and becomes the lamp", "from": "ball", "to": "lamp", "length": 1.0, "swap": 0.5}],
 "layers": [{"name": "grass", "role": "helper", "z": 1, "svg": '<path d="M10 0H90Q100 50 90 100H10Q0 50 10 0Z" fill="#3E7D4F"/><path d="M30 0H60Q70 50 60 100H30Q40 50 30 0Z" fill="#22304A"/>'},
  {"name": "ball", "role": "carrier", "z": 2, "svg": '<circle cx="50" cy="50" r="50" fill="#E23B3B"/>'}, {"name": "light", "role": "helper", "z": 3, "svg": '<circle cx="50" cy="50" r="50" fill="#FFD34D"/>'}],
 "keys": _keys([("grass", 0, -650, 480, 1200, 1000, 0, 1, "linear"), ("grass", 1, 1190, 480, 1200, 1000, 0, 1, "linear"), ("ball", 0, 120, 660, 120, 120, 0, 1, "linear"), ("ball", .5, 270, 420, 240, 240, 0, 1, "out"), ("ball", 1, 380, 280, 160, 160, 0, 1, "out"),
  ("light", 0, 120, 660, 120, 120, 0, 0, "linear"), ("light", .5, 270, 420, 240, 240, 0, 0, "out"), ("light", 1, 380, 280, 160, 160, 0, 1, "out")])}
EXAMPLE = json.dumps(EX)
LAYERS = [{"name": "idea", "keys": ["plan"], "order": "decide the idea, which shape of A carries into which shape of B, the length and the swap second"},
 {"name": "drawing", "keys": ["layers"], "order": "draw the layers: the carrier, what takes over its colour, and what covers the picture"},
 {"name": "motion", "keys": ["keys"], "order": "set the keyframes of every layer"}]
STRONG = "drawing"
PIECES = [{"name": "the carried shape", "order": "make the plan with exactly: from sun, to coffee, length 1.0, swap 0.5. Make only the carrier and ONE helper that takes over its colour, with their keyframes; z 4 and 5; layer names carried and takeover; key ids c1, c2 ... Another worker makes what covers the whole picture at the swap, below yours."},
 {"name": "the covering", "order": "the plan is fixed: from sun, to coffee, length 1.0, swap 0.5 (write that plan too). Make only the 1 to 3 helper layers that cover the whole picture at the swap, with their keyframes; z 1 to 3; layer names cover1, cover2, cover3; key ids h1, h2 ... Another worker makes the shape that travels on top of yours and its change of colour."}]
def _rows(v): return [r for r in v if isinstance(r, dict)] if isinstance(v, list) else []
def join(parts):
    ps = [parts.get(p["name"]) if isinstance(parts.get(p["name"]), dict) else {} for p in PIECES]
    return {"plan": next((p["plan"] for p in ps if p.get("plan")), []), "layers": [r for p in ps for r in _rows(p.get("layers"))], "keys": [r for p in ps for r in _rows(p.get("keys"))]}
def _n(v):
    try: f = float(v) if not isinstance(v, bool) and v is not None else None
    except (TypeError, ValueError): return None
    return f if f is not None and math.isfinite(f) and abs(f) < 1e6 else None
# ---------- drawings into polygons
NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
def _path(d):
    tok = re.findall(r"[A-Za-z]|" + NUM.pattern, d); i = 0; polys = []; cur = []; x = y = sx = sy = 0; cmd = None; pc = None
    if re.sub(r"[A-Za-z\s,]|" + NUM.pattern, "", d): raise ValueError("a path holds characters that are no path")
    need = dict(M=2, L=2, H=1, V=1, C=6, S=4, Q=4, T=2, Z=0)
    while i < len(tok):
        if tok[i].isalpha(): cmd = tok[i]; i += 1
        elif cmd is None or cmd in "Zz": raise ValueError("a path has numbers without a letter")
        u = cmd.upper()
        if u == "A": raise ValueError("a path uses an arc (letter A), not allowed")
        if u not in need: raise ValueError(f"a path uses the letter {cmd}, that does not exist")
        a = tok[i:i + need[u]]
        if len(a) < need[u] or any(q.isalpha() for q in a): raise ValueError(f"a path has too few numbers after {cmd}")
        a = [float(q) for q in a]; i += need[u]; r = cmd.islower()
        if u == "Z":
            if cur: polys.append(cur)
            cur = []; x, y = sx, sy; pc = None; continue
        if u in "HV":
            if u == "H": x = a[0] + (x if r else 0)
            else: y = a[0] + (y if r else 0)
            pts = [(x, y)]; pc = None
        else:
            p = [(a[k] + (x if r else 0), a[k + 1] + (y if r else 0)) for k in range(0, len(a), 2)]
            if u == "M":
                if cur: polys.append(cur)
                cur = []; x, y = sx, sy = p[0]; pts = [(x, y)]; cmd = "l" if r else "L"; pc = None
            elif u == "L": pts = p; pc = None
            else:
                if u in "ST": p = [(2 * x - pc[0], 2 * y - pc[1]) if pc and pc[2] == (u == "S") else (x, y)] + p
                P = [(x, y)] + p; pc = (*P[-2], u in "CS"); pts = []
                for k in range(1, 11):
                    q = P; s = k / 10
                    while len(q) > 1: q = [(m[0] + (n[0] - m[0]) * s, m[1] + (n[1] - m[1]) * s) for m, n in zip(q, q[1:])]
                    pts.append(q[0])
            x, y = pts[-1]
        if not cur and u != "M": cur = [(sx, sy)]
        cur += pts
    if cur: polys.append(cur)
    return polys
@lru_cache(4096)
def _parse(svg):
    """-> ([(polys, colour, evenodd)], [plain faults])"""
    bad = []; out = []
    try: root = ET.fromstring(f'<g>{svg}</g>')
    except ET.ParseError as e: return [], [f"the drawing is broken XML ({e})"]
    if len(svg) > 900: bad.append(f"the drawing has {len(svg)} letters, at most 900")
    if not 1 <= len(root) <= 8: bad.append(f"the drawing has {len(root)} shapes, allowed 1 to 8")
    ok = {"path": {"d"}, "circle": {"cx", "cy", "r"}, "ellipse": {"cx", "cy", "rx", "ry"}, "rect": {"x", "y", "width", "height", "rx", "ry"}, "polygon": {"points"}}
    for el in list(root)[:12]:
        t = el.tag if isinstance(el.tag, str) else "?"
        if t not in ok or len(el): bad.append(f"<{t[:20]}> is not allowed, only path, circle, ellipse, rect, polygon without anything inside"); continue
        extra = set(el.attrib) - ok[t] - {"fill", "fill-rule"}
        if extra: bad.append(f"<{t}> has {', '.join(sorted(extra))[:60]}, only its form and fill are allowed")
        f = el.get("fill", "").strip().upper()
        try:
            g = lambda k, d=0.0: float(el.get(k, d))
            if t == "path": ps = _path(el.get("d", ""))
            elif t == "polygon": v = [float(q) for q in NUM.findall(el.get("points", ""))]; ps = [list(zip(v[::2], v[1::2]))]
            elif t == "rect":
                x, y, w, h = g("x"), g("y"), g("width"), g("height"); r = min(max(g("rx"), g("ry")), w / 2, h / 2)
                ps = [[(cx + r * math.cos(a), cy + r * math.sin(a)) for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)) for a in [math.radians(a0 + 15 * k) for k in range(7)]]] if r > 0 else [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
            else: rx, ry = (g("r"), g("r")) if t == "circle" else (g("rx"), g("ry")); ps = [[(g("cx") + rx * math.cos(k * math.pi / 24), g("cy") + ry * math.sin(k * math.pi / 24)) for k in range(48)]]
        except (ValueError, OverflowError) as e: bad.append(f"<{t}> cannot be read: {str(e)[:80]}"); continue
        ps = [p for p in ps if len(p) > 2]; al = [c for p in ps for q in p for c in q]
        if not al: bad.append(f"<{t}> is empty"); continue
        if min(al) < -20.5 or max(al) > 120.5: bad.append(f"<{t}> reaches from {min(al):.0f} to {max(al):.0f} units, allowed -20 to 120")
        out.append((ps, f, el.get("fill-rule") == "evenodd"))
    return out, bad
def _in(polys, eo, x, y):
    w = c = 0
    for p in polys:
        for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
            if (y1 <= y) != (y2 <= y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c += 1; w += 1 if y2 > y1 else -1
    return bool(c % 2) if eo else w != 0
EASE = {"linear": lambda p: p, "in": lambda p: p ** 2, "out": lambda p: 1 - (1 - p) ** 2.4, "inout": lambda p: p * p * (3 - 2 * p)}
V = ("x", "y", "w", "h", "turn", "opacity")
def _tracks(r):
    tr = {}
    for k in _rows(r.get("keys")):
        v = [_n(k.get(c)) for c in ("t",) + V]
        if None not in v: tr.setdefault(str(k.get("layer")), []).append((v[0], v[1:], str(k.get("ease")).lower()))
    for q in tr.values(): q.sort(key=lambda a: a[0])
    return tr
def _at(q, t):
    if t <= q[0][0]: return q[0][1]
    for (a, va, _), (b, vb, e) in zip(q, q[1:]):
        if t <= b: p = EASE.get(e, EASE["linear"])((t - a) / (b - a) if b > a else 1); return [m + (n - m) * p for m, n in zip(va, vb)]
    return q[-1][1]
def _state(r, tr, t):
    """layers from the top down: (name, role, shapes, values)"""
    ls = [(-(_n(l.get("z")) or 0), i, l) for i, l in enumerate(_rows(r.get("layers"))) if str(l.get("name")) in tr and isinstance(l.get("svg"), str)]
    return [(str(l["name"]), l.get("role"), _parse(l["svg"])[0], _at(tr[str(l["name"])], t)) for _, _, l in sorted(ls, key=lambda a: a[:2])]
def _top(st, x, y):
    for n, _, sh, (cx, cy, w, h, turn, op) in st:
        if op < .98 or w <= 0 or h <= 0: continue
        a = math.radians(-turn); dx, dy = x - cx, y - cy; u = (dx * math.cos(a) - dy * math.sin(a)) / w * 100 + 50; v = (dx * math.sin(a) + dy * math.cos(a)) / h * 100 + 50
        if not (-21 < u < 121 and -21 < v < 121): continue
        for ps, f, eo in reversed(sh):
            if _in(ps, eo, u, v): return f
    return None
GRID = [(5 + 530 * a / 11, 5 + 950 * b / 19) for b in range(20) for a in range(12)]
def _bounds(sh, v):
    cx, cy, w, h, turn, _ = v; a = math.radians(turn); P = [((x - 50) * w / 100, (y - 50) * h / 100) for ps, _, _ in sh for p in ps for x, y in p]
    if not P: return None
    X = [cx + x * math.cos(a) - y * math.sin(a) for x, y in P]; Y = [cy + x * math.sin(a) + y * math.cos(a) for x, y in P]; return min(X), min(Y), max(X), max(Y)
def _check(r, world):
    out = []; add = lambda k, s: out.append({"key": k, "text": s})
    if not isinstance(r, dict): return [{"key": "plan", "text": "the result is not an object"}]
    pl = (_rows(r.get("plan")) or [None])[0]; L = S = None; fr = to = None
    if not pl: add("plan", "the plan is missing")
    else:
        fr, to = str(pl.get("from")), str(pl.get("to")); L, S = _n(pl.get("length")), _n(pl.get("swap"))
        if fr not in world["A"]: add("plan", f"from is {fr[:30]!r}, allowed: {', '.join(world['A'])}"); fr = None
        if to not in world["B"]: add("plan", f"to is {to[:30]!r}, allowed: {', '.join(world['B'])}"); to = None
        if L is None or not .795 <= L <= 1.205: add("plan", f"length is {str(pl.get('length'))[:20]}, allowed 0.8 to 1.2 s"); L = None
        if S is None or L and not .345 * L <= S <= .655 * L: add("plan", f"swap is {str(pl.get('swap'))[:20]}, allowed 35 to 65 % of the length" + (f" ({.35*L:.2f} to {.65*L:.2f} s)" if L else "")); S = None
        if not isinstance(pl.get("idea"), str) or len(pl["idea"].split()) < 3: add("plan", "the idea is missing")
    ls = _rows(r.get("layers")); names = [str(l.get("name")) for l in ls]
    if not 2 <= len(ls) <= 5: add("layers", f"there are {len(ls)} layers, allowed 2 to 5")
    for n in {n for n in names if names.count(n) > 1}: add("layers", f"the layer name {n[:30]} stands there twice")
    car = [str(l.get("name")) for l in ls if l.get("role") == "carrier"]
    if len(car) != 1: add("layers", f"{len(car)} layers have the role carrier, exactly one is needed")
    if any(l.get("role") not in ("carrier", "helper") for l in ls): add("layers", "a layer has a role that is neither carrier nor helper")
    z = [_n(l.get("z")) for l in ls]
    if None in z or len(set(z)) != len(z): add("layers", "every layer needs its own number z")
    for l in ls[:6]:
        n = str(l.get("name"))[:30]
        if not isinstance(l.get("svg"), str): add("layers", f"{n}: the drawing svg is missing"); continue
        sh, bad = _parse(l["svg"])
        for b in bad[:3]: add("layers", f"{n}: {b}")
        wrong = sorted({f for _, f, _ in sh if f not in {c.upper() for c in world["colours"]}})
        if wrong: add("layers", f"{n}: the colour {', '.join(wrong)[:60] or 'nothing'} is not one of the colours of the two shots")
    ks = _rows(r.get("keys")); ids = [str(k.get("id")) for k in ks]; full = bool(ks)
    if not ks: add("keys", "there are no keyframes")
    if len(set(ids)) != len(ids): add("keys", "a keyframe id stands there twice")
    for k in ks:
        i = str(k.get("id"))[:20]; miss = [c for c in ("t",) + V if _n(k.get(c)) is None]
        if miss: add("keys", f"{i}: {', '.join(miss)} is no number"); full = False
        elif not 0 <= _n(k["opacity"]) <= 1 or _n(k["w"]) <= 0 or _n(k["h"]) <= 0: add("keys", f"{i}: opacity must be 0 to 1 and w, h above 0"); full = False
        if str(k.get("ease")).lower() not in EASE: add("keys", f"{i}: ease is {str(k.get('ease'))[:20]!r}")
        if str(k.get("layer")) not in names: add("keys", f"{i}: there is no layer {str(k.get('layer'))[:30]}")
    tr = _tracks(r)
    for n in names:
        q = tr.get(n, [])
        if not 2 <= len(q) <= 6: add("keys", f"{n[:30]} has {len(q)} keyframes, allowed 2 to 6"); full = full and len(q) > 0; continue
        if abs(q[0][0]) > .011 or L and abs(q[-1][0] - L) > .011: add("keys", f"{n[:30]}: its keyframes run from {q[0][0]:g} to {q[-1][0]:g}, needed 0 to {L if L else 'the length'}")
        for a, b in zip(q, q[1:]):
            if b[0] - a[0] < .079: add("keys", f"{n[:30]}: two keyframes lie {b[0]-a[0]:.2f} s apart (at {a[0]:g}), at least 0.08"); break
        for a, b in zip(q, q[1:]):
            if b[1][0] < a[1][0] - 10.5: add("keys", f"{n[:30]}: moves to the left from x {a[1][0]:g} to {b[1][0]:g} (t {a[0]:g} to {b[0]:g}), both shots move to the right"); break
    if not (full and L and S and ls): return out[:12]
    for t, nm, d, w in ((0, fr, "A", "begins"), (L, to, "B", "ends")):
        if not nm: continue
        kind, x, y, bw, bh, col = world[d][nm]; st = _state(r, tr, t); c = (x + bw / 2, y + bh / 2)
        for n, role, sh, v in st:
            if role == "carrier" and n in car[:1]:
                if max(abs(v[0] - c[0]), abs(v[1] - c[1]), abs(v[2] - bw), abs(v[3] - bh)) > 12.5: add("keys", f"the carrier {n[:30]} {w} at centre {v[0]:g}, {v[1]:g}, size {v[2]:g} x {v[3]:g}; the {nm} is at {c[0]:g}, {c[1]:g}, size {bw} x {bh}")
            elif v[5] > .02:
                b = _bounds(sh, v)
                if b and b[2] > 1 and b[3] > 1 and b[0] < W - 1 and b[1] < H - 1 and (b[0] < x - 12.5 or b[1] < y - 12.5 or b[2] > x + bw + 12.5 or b[3] > y + bh + 12.5):
                    add("keys", f"{n[:30]} is seen at t {t:g} from x {b[0]:.0f} to {b[2]:.0f}, y {b[1]:.0f} to {b[3]:.0f}, outside the {nm}; it must lie outside the picture, have opacity 0 or lie on the {nm}")
        got = _top(st, *c)
        if got != col.upper(): add("layers" if got else "keys", f"at t {t:g} the centre of the {nm} shows {got or 'nothing with opacity 1'}, needed is its colour {col}")
    for t in (S - .03, S, S + .03):
        st = _state(r, tr, t); g = [_top(st, x, y) for x, y in GRID]; op = [p for p, q in zip(GRID, g) if q is None]
        if op: add("keys", f"at t {t:.2f}, round the swap at {S:g}, {100*len(op)/len(GRID):.0f} % of the picture is not covered, for example at x {op[0][0]:.0f}, y {op[0][1]:.0f}; it must be the whole picture"); break
        if t == S:
            c = sorted((g.count(q) for q in set(g)), reverse=True)
            if len(c) < 2 or c[1] < .05 * len(g): add("layers", f"at the swap the picture is one flat colour ({max(set(g), key=g.count)}); a second colour must fill at least 5 %")
    n = 0
    for i in range(1, int(L * 40)):
        st = _state(r, tr, i / 40); n += all(_top(st, x, y) for x, y in GRID)
    if n / 40 > .43: add("keys", f"the whole picture is covered for {n/40:.2f} s, at most 0.4")
    return out[:12]
def check(r): return _check(r, WORLD)
# ---------- the kit of the worker that only decides
CHOICE_FORM = """{"idea": one sentence, "from": "sun" | "container", "to": "coffee" | "napkin" | "biscuit",
 "type": "swell" (the shape grows until it fills the picture, then shrinks onto the landing) | "ribbon" (a wide curved ribbon sweeps through from the left, the shape rides over it) | "wave" (a big wave rises from below, washes over the picture and leaves at the top, the shape rides on it) | "sails" (three curved sails follow each other from the left),
 "colour": main colour of the covering, "accent": its second colour (another one), "turn": "none" | "half" | "full" (how far the shape rolls on its way), "pace": "quick" | "normal" | "slow"}
Colours by name: """ + ", ".join(NAMES) + ". Code draws the layers and writes all keyframes."
CHOICE_EXAMPLE = json.dumps({"idea": "the ball flies up while a strip of grass sweeps by, and becomes the lamp", "from": "ball", "to": "lamp", "type": "ribbon", "colour": "grass-green", "accent": "night-blue", "turn": "full", "pace": "normal"})
def build(c):
    if not isinstance(c, dict): raise ValueError("the choice is no object")
    def pick(k, al):
        if not isinstance(c.get(k), str) or c[k] not in al: raise ValueError(f"{k} is {str(c.get(k))[:30]!r}, allowed: {', '.join(al)}")
        return c[k]
    fr, to = pick("from", WORLD["A"]), pick("to", WORLD["B"]); ty = pick("type", ("swell", "ribbon", "wave", "sails")); m, a = NAMES[pick("colour", NAMES)], NAMES[pick("accent", NAMES)]
    if m == a: raise ValueError("colour and accent are the same, take two")
    turn = {"none": 0, "half": 180, "full": 360}[pick("turn", ("none", "half", "full"))]; L = {"quick": .8, "normal": 1.0, "slow": 1.2}[pick("pace", ("quick", "normal", "slow"))]
    idea = c.get("idea"); idea = idea if isinstance(idea, str) and len(idea.split()) > 2 else f"the {fr} is carried into the {to} by a {ty}"
    S = L / 2; A, B = WORLD["A"][fr], WORLD["B"][to]
    form = lambda k, col: f'<circle cx="50" cy="50" r="50" fill="{col}"/>' if k == "circle" else f'<rect x="0" y="0" width="100" height="100" rx="6" fill="{col}"/>'
    ax, ay, bx, by = A[1] + A[3] / 2, A[2] + A[4] / 2, B[1] + B[3] / 2, B[2] + B[4] / 2; mx, my = (ax + bx) / 2, min(ay, by) - (0 if ty == "swell" else 60)
    lay, K = [], []
    def add(n, role, svg, keys): lay.append({"name": n, "role": role, "z": len(lay) + 1, "svg": svg}); K.extend((n, *k) for k in keys)
    if ty == "ribbon": add("ribbon", "helper", f'<path d="M12 0H92Q108 25 92 50T92 100H12Q-4 75 12 50T12 0Z" fill="{m}"/><path d="M58 0H72Q88 25 72 50T72 100H58Q42 75 58 50T58 0Z" fill="{a}"/><path d="M80 0H84Q100 25 84 50T84 100H80Q64 75 80 50T80 0Z" fill="{a}"/>',
        [(0, -870, 480, 1560, 1000, 0, 1, "linear"), (S, 240, 480, 1560, 1000, 0, 1, "in"), (L, 1420, 480, 1560, 1000, 0, 1, "out")])
    if ty == "wave": add("wave", "helper", f'<path d="M0 12Q12 -4 25 8T50 8T75 8T100 8V92Q88 104 75 92T50 92T25 92T0 92Z" fill="{m}"/><path d="M0 26Q12 14 25 24T50 24T75 24T100 24V34Q88 44 75 34T50 34T25 34T0 34Z" fill="{a}"/><path d="M0 62Q12 52 25 60T50 60T75 60T100 60V65Q88 73 75 65T50 65T25 65T0 65Z" fill="{a}"/>',
        [(0, 240, 2160, 720, 2200, 0, 1, "linear"), (S, 270, 480, 720, 2200, 0, 1, "in"), (L, 300, -1230, 720, 2200, 0, 1, "out")])
    if ty == "sails":
        for i, (p, q) in enumerate(((a, m), (m, a), (a, m))):
            d = i * .07 * L; add(f"sail{i+1}", "helper", f'<path d="M0 0H70Q118 50 70 100H0Q26 50 0 0Z" fill="{p}"/><path d="M8 0H16Q50 50 16 100H8Q42 50 8 0Z" fill="{q}"/>', [(0, -620, 480, 1000, 1000, 0, 1, "linear"), (.08 + d, -620, 480, 1000, 1000, 0, 1, "linear"), (min(L * .92, L * .72 + d), 1100, 480, 1000, 1000, 0, 1, "inout"), (L, 1120, 480, 1000, 1000, 0, 1, "linear")])
    if ty == "swell":
        big = 1640; R = [(0, ax, ay, A[3], A[4], 0, 1, "linear"), (S, 270, 480, big, big, turn / 2, 1, "in"), (L - .1, bx, by, B[3] * .75, B[4] * .75, turn, 1, "out"), (L, bx, by, B[3], B[4], turn, 0, "out")]
        wv = lambda col, r: f'<circle cx="50" cy="50" r="{r}" fill="{col}"/>'
        add("carried", "carrier", form(A[0], A[5]), R)
        add("inner", "helper", wv(m, 50) + wv(a, 41) + wv(m, 33), [(0, ax, ay, 20, 20, 0, 0, "linear"), (S, 270, 480, 1250, 1250, 0, 1, "in"), (L - .1, bx, by, B[3] * .9, B[4] * .9, 0, 1, "out"), (L, bx, by, 20, 20, 0, 0, "linear")])
        add("landing", "helper", form(B[0], B[5]), [(0, ax, ay, 10, 10, 0, 0, "linear"), (S, 270, 480, 330, 330 * B[4] / B[3], turn / 2, 1, "in"), (L - .1, bx, by, B[3] * 1.06, B[4] * 1.06, turn, 1, "out"), (L, bx, by, B[3], B[4], turn, 1, "out")])
    else:
        s = 1.55; mid = lambda b: (S, mx, my, b[3] * s, b[4] * s, turn / 2, 1, "out")
        add("carried", "carrier", form(A[0], A[5]), [(0, ax, ay, A[3], A[4], 0, 1, "linear"), mid(A), (L - .1, bx, by, B[3] * .75, B[4] * .75, turn, 1, "inout"), (L, bx, by, B[3], B[4], turn, 0, "out")])
        add("landing", "helper", form(B[0], B[5]), [(0, ax, ay, 12, 12, 0, 0, "linear"), (S, mx, my, B[3] * .45, B[4] * .45, turn / 2, 1, "out"), (L - .1, bx, by, B[3] * 1.08, B[4] * 1.08, turn, 1, "inout"), (L, bx, by, B[3], B[4], turn, 1, "out")])
    return {"plan": [{"name": "plan", "idea": idea, "from": fr, "to": to, "length": L, "swap": S}], "layers": lay, "keys": [{**k, **{c: round(k[c], 3) for c in ("t",) + V}} for k in _keys(K)]}
def _carrier(r): return next((str(l.get("name")) for l in _rows(r.get("layers")) if l.get("role") == "carrier"), None)
def _range(r):
    v = [q[1][4] for q in _tracks(r).get(_carrier(r), [])]; return max(v) - min(v) if v else 0
def _cols(r): return {str(l.get("name")): {f for _, f, _ in _parse(l["svg"])[0]} for l in _rows(r.get("layers")) if l.get("role") == "helper" and isinstance(l.get("svg"), str)}
def _to(r): p = (_rows(r.get("plan")) or [{}])[0]; return p.get("to")
def _lands(r):
    q = _tracks(r).get(_carrier(r)); b = WORLD["B"].get(_to(r)) if isinstance(_to(r), str) else None
    return bool(q and b) and math.hypot(q[-1][1][0] - b[1] - b[3] / 2, q[-1][1][1] - b[2] - b[4] / 2) < 15
NOTES = [{"text": "Let the thing that travels roll once more around itself on the way.", "may": lambda b: [f"keys[{k.get('id')}].turn" for k in _rows(b.get("keys"))], "done": lambda b, a: _range(a) >= _range(b) + 300},
 {"text": "I don't like the colours of what sweeps over the picture. Take other colours from the two shots for it.", "may": lambda b: [f"layers[{n}].svg" for n in _cols(b)], "done": lambda b, a: any(n in _cols(b) and c != _cols(b)[n] for n, c in _cols(a).items())},
 {"text": "Land on another thing of the table, not on that one.", "may": ["plan[plan].to", "plan[plan].idea", "layers", "keys"], "done": lambda b, a: _to(a) != _to(b) and _lands(a)}]
STILLS = [0.3, 0.72, 0.88, 1.0, 1.2, 1.9]
def _shotA(dx, hide):
    r = lambda x, y, w, h, c, o="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {o}/>'
    g = r(0, 0, W, 960, "#FBD9A5") + '<ellipse cx="420" cy="150" rx="120" ry="16" fill="#FFF3DC"/><ellipse cx="350" cy="172" rx="90" ry="12" fill="#FFF3DC"/><ellipse cx="300" cy="420" rx="150" ry="12" fill="#FFF3DC" opacity=".7"/>'
    if hide != "sun": g += f'<circle cx="{145+dx:.1f}" cy="295" r="75" fill="#F6A13A"/>'
    g += r(0, 600, W, 360, "#1F5F7A") + f'<g transform="translate({dx:.1f} 0)">' + r(272, 470, 46, 92, "#FFF3DC") + r(280, 482, 30, 14, "#174A60") + r(286, 440, 14, 32, "#B23A2E") + r(60, 520, 84, 40, "#D9A441") + r(60, 478, 84, 40, "#FFF3DC")
    if hide != "container": g += r(150, 480, 110, 80, "#2E8B6F") + "".join(r(162 + 18 * i, 488, 5, 64, "#174A60", 'opacity=".35"') for i in range(6))
    g += '<path d="M40 560H330L306 640H72Z" fill="#B23A2E"/><path d="M66 620H312L306 640H72Z" fill="#174A60"/></g>'
    return g + "".join(f'<path d="M-60 {y}q30 -16 60 0t60 0t60 0t60 0t60 0t60 0t60 0t60 0t60 0t60 0t60 0" transform="translate({(dx*.4+i*23)%60:.1f} 0)" fill="none" stroke="#174A60" stroke-width="7"/>' for i, y in enumerate((640, 700, 770, 850, 930)))
def _shotB(dx, hide):
    g = f'<rect width="540" height="960" fill="#C89B6B"/>' + "".join(f'<path d="M0 {y}H540" stroke="#5A3219" stroke-opacity=".18" stroke-width="4"/>' for y in (170, 350, 660, 880)) + f'<g transform="translate({dx:.1f} 0)"><circle cx="290" cy="528" r="185" fill="#5A3219" opacity=".16"/><circle cx="290" cy="520" r="180" fill="#FFF3DC"/><circle cx="290" cy="520" r="150" fill="#D9A441" opacity=".25"/><path d="M405 560Q480 600 462 640Q430 660 380 600Z" fill="#F4EFE6"/><circle cx="290" cy="520" r="130" fill="#F4EFE6"/><circle cx="290" cy="520" r="104" fill="#C89B6B" opacity=".45"/>'
    if hide != "coffee": g += '<circle cx="290" cy="520" r="90" fill="#5A3219"/>'
    if hide != "napkin": g += '<rect x="340" y="700" width="150" height="150" fill="#D9534A"/>'
    if hide != "biscuit": g += '<circle cx="440" cy="330" r="50" fill="#D9A441"/>'
    return g + '<path d="M90 640Q70 560 90 520Q120 480 124 540Q124 600 104 640L100 860H88Z" fill="#F4EFE6"/></g>'
def svg(r, t):
    p = (_rows(r.get("plan")) or [{}])[0]; L, S = _n(p.get("length")) or 1.0, _n(p.get("swap")) or .5; u = t - T0
    if u < 0: g = _shotA(120 * u, None)
    elif u > L: g = _shotB(24 * (u - L), None)
    else:
        g = _shotA(0, p.get("from")) if u < S else _shotB(0, p.get("to")); tr = _tracks(r)
        for n, _, sh, (x, y, w, h, a, o) in reversed(_state(r, tr, u)):
            g += f'<g transform="translate({x:.2f} {y:.2f}) rotate({a:.2f}) scale({w/100:.4f} {h/100:.4f}) translate(-50 -50)" opacity="{max(0, min(1, o)):.3f}">' + "".join(f'<path d="{"".join("M" + "L".join(f"{q[0]:.2f} {q[1]:.2f}" for q in pp) + "Z" for pp in ps)}" fill="{f if re.fullmatch("#[0-9A-F]{3,8}", f) else "#000"}" fill-rule="{"evenodd" if eo else "nonzero"}"/>' for ps, f, eo in sh) + "</g>"
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{g}</svg>'
def text(r):
    p = (_rows(r.get("plan")) or [{}])[0]; out = [f"Idea: {p.get('idea')} | from {p.get('from')} to {p.get('to')}, {p.get('length')} s, swap at {p.get('swap')} s"]
    for l in _rows(r.get("layers")):
        out.append(f"layer {l.get('name')} ({l.get('role')}, z {l.get('z')}): {str(l.get('svg'))[:300]}")
        out += [f"   t {k.get('t')}: centre {k.get('x')}, {k.get('y')}, size {k.get('w')} x {k.get('h')}, turn {k.get('turn')}, opacity {k.get('opacity')}, {k.get('ease')}" for k in _rows(r.get("keys")) if k.get("layer") == l.get("name")]
    return "\n".join(out)
GOOD = {"plan": [{"name": "plan", "idea": "the sun is washed over by a big wave of the sea and comes out of it as the coffee in the cup", "from": "sun", "to": "coffee", "length": 1.0, "swap": 0.5}],
 "layers": [{"name": "backwave", "role": "helper", "z": 1, "svg": '<path d="M5 0H72C96 14 100 30 86 46C76 60 100 74 92 100H5C-8 70 20 50 5 0Z" fill="#174A60"/>'},
  {"name": "wave", "role": "helper", "z": 2, "svg": '<path d="M6 0H60C92 10 100 34 80 44C72 52 90 70 78 100H6C-6 72 22 48 6 0Z" fill="#1F5F7A"/><path d="M54 0H60C92 10 100 34 80 44C72 52 90 70 78 100H72C84 70 64 52 73 42C90 32 84 12 54 0Z" fill="#FFF3DC"/><path d="M30 0H35C54 22 34 44 44 62C50 76 44 88 46 100H41C40 88 45 76 39 62C29 44 48 22 30 0Z" fill="#174A60"/>'},
  {"name": "sun", "role": "carrier", "z": 3, "svg": '<circle cx="50" cy="50" r="50" fill="#F6A13A"/>'},
  {"name": "coffee", "role": "helper", "z": 4, "svg": '<circle cx="50" cy="50" r="50" fill="#5A3219"/>'}],
 "keys": _keys([("backwave", 0, -760, 480, 1400, 1000, 0, 1, "linear"), ("backwave", .5, 300, 480, 1400, 1000, 0, 1, "in"), ("backwave", 1, 1320, 480, 1400, 1000, 0, 1, "out"),
  ("wave", 0, -800, 480, 1400, 1000, 0, 1, "linear"), ("wave", .5, 280, 480, 1400, 1000, 0, 1, "in"), ("wave", 1, 1350, 480, 1400, 1000, 0, 1, "out"),
  ("sun", 0, 145, 295, 150, 150, 0, 1, "linear"), ("sun", .5, 230, 270, 220, 220, 0, 1, "out"), ("sun", 1, 290, 520, 180, 180, 0, 1, "inout"),
  ("coffee", 0, 145, 295, 20, 20, 0, 0, "linear"), ("coffee", .5, 230, 270, 110, 110, 0, 1, "out"), ("coffee", 1, 290, 520, 180, 180, 0, 1, "inout")])}
def _b(f): b = json.loads(json.dumps(GOOD)); f(b); return b
def _k(b, i): return next(k for k in b["keys"] if k["id"] == i)
BAD = [(_b(lambda b: (_k(b, "k5").update(x=-300), _k(b, "k2").update(x=-300))), "not covered"), (_b(lambda b: b["plan"][0].update(swap=.36)), "not covered"), (_b(lambda b: _k(b, "k9").update(y=700)), "the coffee is at"),
 (_b(lambda b: _k(b, "k7").update(x=300)), "the sun is at"), (_b(lambda b: _k(b, "k8").update(x=120)), "moves to the left"), (_b(lambda b: b["layers"][1].update(svg=b["layers"][1]["svg"].replace("#1F5F7A", "#00FFAA"))), "not one of the colours"),
 (_b(lambda b: b["layers"][3].update(svg='<circle cx="50" cy="50" r="50" fill="#5A3219">')), "broken XML"), (_b(lambda b: _k(b, "k12").update(opacity=0)), "needed is its colour"), (_b(lambda b: _k(b, "k4").update(x=-500)), "is seen at t 0"), (_b(lambda b: b["plan"][0].update(length=2)), "allowed 0.8 to 1.2")]
GOOD_CHOICE = {"idea": "the sun rolls over a broad ribbon of sea and settles as the coffee", "from": "sun", "to": "coffee", "type": "ribbon", "colour": "sea-blue", "accent": "sail-white", "turn": "half", "pace": "normal"}
