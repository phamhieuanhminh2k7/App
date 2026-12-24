# THE FIXED FORM of a drawing, owned by the app: draw(k, s, t, c) in a box of 1000x1000 around 0,0.
#   s = where in its states it is (0 = first state, 1 = second ... any number between = on the way), t = seconds, c = colours and label.
# A drawing is either a .py file (CARD, draw) or a .json composition of primitives (compose.py). Code places it, moves it, eases s, checks it.
import ast, json, math, os, sys, importlib.util
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); APP = os.path.join(H, "../../..")
TOOL = os.path.join(APP, "research/kinds by skill/words on screen/tool")
def load(p, n):
    if n in sys.modules: return sys.modules[n]
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
K = load(os.path.join(TOOL, "kinetic.py"), "kinetic"); P = load(os.path.join(TOOL, "paints.py"), "ready_paints_d")
sys.path.insert(0, H); import compose

PALETTES = {
 "blue":  {"ground": "#1E37D8", "ink": "#12131A", "paper": "#F4F1E8", "accent": "#FFD23F", "second": "#FF6B4A", "third": "#8FB4FF"},
 "warm":  {"ground": "#B9431A", "ink": "#2A140C", "paper": "#FBF0DC", "accent": "#FFD04A", "second": "#2E7D6B", "third": "#FF9E6B"},
 "green": {"ground": "#0E5B44", "ink": "#10201A", "paper": "#F4EFD9", "accent": "#FFB52E", "second": "#E8603C", "third": "#8FD0B0"},
 "black": {"ground": "#17171B", "ink": "#0E0E12", "paper": "#F2EEE6", "accent": "#FFC400", "second": "#FF5A36", "third": "#6C7BFF"},
 "paper": {"ground": "#F2EEE6", "ink": "#16161A", "paper": "#FFFFFF", "accent": "#E5391C", "second": "#1E37D8", "third": "#F5B52E"},
}
def colours(name="blue", label=""): return {**PALETTES.get(name, PALETTES["blue"]), "label": label}

# ---------- one style sheet for every drawing (a note "rounder everywhere" changes this, not the drawings) ----------
STYLE = {"round": 0.0, "thick": 1.0}
def chaikin(pts, n):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        pts = out
    return pts

class Pen:
    """all a drawing may touch"""
    def __init__(s, kit, style): s.k, s.st = kit, style
    def rect(s, x, y, w, h, colour="paper", turn=0, alpha=1.0, round=0): 
        if w > 0 and h > 0: s.k.rect(x, y, w, h, colour, turn=turn, alpha=alpha, round=max(round, s.st["round"] * min(w, h) / 2))
    def circle(s, x, y, r, colour="paper", alpha=1.0): s.k.circle(x, y, r, colour, alpha)
    def ring(s, x, y, rx, ry, thick, colour="paper", part=1.0, start=-90, turn=0, alpha=1.0):
        if rx > 1 and ry > 1: s.k.ring(x, y, rx, ry, thick * s.st["thick"], colour, part, start, turn, alpha)
    def line(s, x1, y1, x2, y2, thick=20, colour="paper", part=1.0, alpha=1.0):
        if part > 0: s.k.line(x1, y1, x2, y2, thick * s.st["thick"], colour, part, alpha)
    def arrow(s, x1, y1, x2, y2, thick=20, colour="paper", part=1.0, alpha=1.0):
        if part > 0: s.k.arrow(x1, y1, x2, y2, thick * s.st["thick"], colour, part, alpha)
    def poly(s, points, colour="paper", alpha=1.0):
        pts = [(float(a), float(b)) for a, b in points]
        if len(pts) < 3: return
        if s.st["round"] > 0: pts = chaikin(pts, 2)
        P.poly(s.k, pts, colour, alpha)
    def text(s, words, x, y, size, colour="paper", turn=0, alpha=1.0):
        if str(words).strip() and size >= 2: s.k.text(str(words), x, y, size, colour, turn=turn, alpha=alpha)

clamp = lambda t: max(0.0, min(1.0, t))
soft = lambda t: clamp(t) ** 2 * (3 - 2 * clamp(t))
ease_out = lambda t: 1 - (1 - clamp(t)) ** 3
back = lambda t: 1 + 2.7 * (clamp(t) - 1) ** 3 + 1.7 * (clamp(t) - 1) ** 2
lerp = lambda a, b, p: a + (b - a) * p
def state(s, values):
    """the value at state s from one value per state"""
    s = max(0.0, min(len(values) - 1.0, float(s))); i = int(s); j = min(i + 1, len(values) - 1); return values[i] + (values[j] - values[i]) * (s - i)

SAFE = {n: __builtins__[n] if isinstance(__builtins__, dict) else getattr(__builtins__, n) for n in
        "range len min max abs int float round enumerate zip sum list tuple dict set str sorted reversed any all bool isinstance map filter divmod pow True False None ValueError".split() if n not in ("True", "False", "None")}
BAD = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "getattr", "setattr", "delattr", "vars", "input", "os", "sys", "subprocess", "__builtins__", "breakpoint"}
def python_drawing(src):
    tree = ast.parse(src); keep = []
    for node in tree.body:
        if isinstance(node, ast.Import) and all(a.name == "math" for a in node.names): continue
        if isinstance(node, ast.ImportFrom) and node.module == "math": continue
        keep.append(node)
    tree.body = keep
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)): raise ValueError("no imports")
        if isinstance(n, ast.Name) and n.id in BAD: raise ValueError(f"'{n.id}' may not be used")
        if isinstance(n, ast.Attribute) and n.attr.startswith("_"): raise ValueError("no _ attributes")
        if isinstance(n, ast.While): raise ValueError("no while loops")
    g = {"__builtins__": SAFE, "math": math, "clamp": clamp, "soft": soft, "ease_out": ease_out, "back": back, "lerp": lerp, "state": state,
         "pi": math.pi, "sin": math.sin, "cos": math.cos}
    exec(compile(tree, "drawing", "exec"), g)
    if not callable(g.get("draw")): raise ValueError("there is no function draw(k, s, t, c)")
    return g["draw"]

def source_of(text):
    """the model's answer -> (source, kind)"""
    t = text.strip()
    if "```" in t:
        parts = t.split("```"); t = max(parts[1::2], key=len); t = t.split("\n", 1)[1] if t.split("\n", 1)[0].strip().lower() in ("python", "json", "py") else t
    return t.strip(), ("json" if t.strip().startswith("{") else "py")

def load_drawing(path):
    src = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        spec = json.JSONDecoder().raw_decode(src[src.index("{"):])[0]; return lambda k, s, t, c: compose.draw(spec, k, s, t, c)
    return python_drawing(src)

def put(kit, fn, cx, cy, size, s, t, c, style=None, alpha=1.0):
    keep, ka = kit.M, kit.alpha; kit.M = keep @ K.T(cx, cy) @ K.S(size / 1000.0); kit.alpha = ka * alpha
    try: fn(Pen(kit, style or STYLE), float(s), float(t), c)
    finally: kit.M, kit.alpha = keep, ka

def picture(fn, s, t, c, px=270, style=None):
    """one still of the drawing alone, a square of px; the box fills 84% of it"""
    kit = K.Kit({"colours": {**{k: v for k, v in c.items() if k != "label"}}, "font": "impact"}, px / 1080.0); kit.a = np.zeros((px, px, 3), np.float32); kit.w = kit.h = px
    kit.M = K.S(px / 1080.0); kit.fill(c["ground"]); put(kit, fn, 540, 540, 900, s, t, c, style); return np.clip(kit.a + .5, 0, 255).astype(np.uint8)

def check(path, n_states, label="", style=None):
    """code's faults of a drawing: runs, inside its box, nothing empty, states differ, it moves between them"""
    bad = []
    try: fn = load_drawing(path)
    except Exception as e: return [f"does not load: {type(e).__name__}: {e}"]
    c = colours("blue", label); c = {**c, "ground": "#FF00FF"}; px = 240; inner = int(px * (1 - 900 / 1080) / 2)
    imgs = {}
    for k in range(2 * n_states - 1):
        s = k / 2
        try: im = picture(fn, s, .4, c, px, style).astype(int)
        except Exception as e: return [f"crashes at state {s:g}: {type(e).__name__}: {e}"]
        ink = (np.abs(im - np.array([255, 0, 255])).sum(2) > 40); imgs[s] = im
        if s == int(s):
            if ink.mean() < .04: bad.append(f"state {int(s)} is almost empty ({ink.mean():.0%} of the box painted; draw it much bigger, the box is 1000 wide)")
            edge = ink.copy(); edge[inner:px - inner, inner:px - inner] = False
            if edge.sum() > .004 * px * px: bad.append(f"state {int(s)} paints outside the box -500..500")
            ys, xs = np.nonzero(ink)
            if len(xs) and max(xs.max() - xs.min(), ys.max() - ys.min()) < .45 * px: bad.append(f"state {int(s)} is tiny in the box; use most of -500..500")
    diff = lambda a, b: (np.abs(imgs[a] - imgs[b]).sum(2) > 40).mean()
    for i in range(n_states - 1):
        if diff(i, i + 1) < .012: bad.append(f"states {i} and {i + 1} look the same")
        elif diff(i, i + .5) < .003 or diff(i + .5, i + 1) < .003: bad.append(f"nothing moves between states {i} and {i + 1}: it jumps (use s as a continuous number, e.g. state(s,[v0,v1,v2]))")
    return bad[:4]
