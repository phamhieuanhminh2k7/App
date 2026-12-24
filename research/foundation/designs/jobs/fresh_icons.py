"""four small icons in one style, drawn new"""
import json, re, math, xml.etree.ElementTree as ET
ID = "fresh_icons"; TITLE = "four icons in one style for a budget video"
PROPERTIES = {"new": "drawn", "shared": False, "check": "eyes", "reading": "short"}
PREDICT = {"design": "strongfirst", "why": "Something new is drawn, the pieces stand alone, and only eyes can judge it: quality comes from the hand that draws, so the drawing should go to the stronger model; more checking or more workers of the same strength would not make a weak drawing good."}
NAMES = ["rent", "sleep", "bus", "garden"]; GROUND = "#F4EFE6"
INPUT = f"""A short video "Where a month goes" shows four words, each with an icon above it. The words and the sentence each is said in:
rent: "First the rent, half of it gone on day one."
sleep: "A third of my hours go to sleep, and that part is free."
bus: "The bus takes forty minutes, twice a day."
garden: "And on Sunday, the garden, which costs nothing and gives tomatoes."
The icons are shown one after the other at 380 pixels, then all four together, then very small (54 pixels) in a table.
The ground behind them is {GROUND}. Each icon has a box of its own: 200 x 200 units, x to the right, y DOWN, 0,0 is the upper left corner."""
GOAL = "Draw four small icons as SVG for people who scroll fast. Good means: each word is recognised in half a second without reading it, also at 54 pixels; the four look as if one hand drew them (same outline, same kind of corners, same amount of detail); and they have some charm, a detail that belongs to the sentence, instead of a bare box."
RULES = ["style has exactly four rows: width (outline 5 to 12 units), line, main, accent (three colours as #RRGGBB). line has a contrast of at least 4.5 on the ground " + GROUND + "; the three colours differ from each other.",
 "icons has exactly one row for each word: rent, sleep, bus, garden.",
 "svg is a fragment of well-formed XML (no <svg> around it, every tag closed). Allowed tags only: g, path, rect, circle, ellipse, line, polyline, polygon. No text, no letters, no images, no links, no scripts.",
 "Colours are written as the WORDS line, main, accent, ground or none in fill and stroke, never as hex. Code puts the colours of the style table in.",
 "Never write stroke-width, transform, style, class or opacity: code gives every stroke the same width, round ends and round joins. Every shape has its own fill and stroke, or takes them from a g around it.",
 "Every icon has 4 to 14 shapes (g does not count).",
 "Every icon stays inside its box with its outline, and fills it: its whole width and its whole height are each 110 to 190 units (55 to 95 percent of the box). Its middle lies at most 15 units from the middle of the box (100, 100), across and down.",
 "Every icon uses the stroke colour line and at least one fill of main or accent.",
 "(eyes) Each word is recognised at once from its icon alone.",
 "(eyes) The four belong together: same corners, same amount of detail, the same use of main and accent.",
 "(eyes) Clean at 54 pixels: no tiny parts, no lines that nearly touch."]
FORM = """{"style": [{"id": "width", "value": <units, 5 to 12>}, {"id": "line", "value": "#RRGGBB"}, {"id": "main", "value": "#RRGGBB"}, {"id": "accent", "value": "#RRGGBB"}],
 "icons": [{"name": "rent|sleep|bus|garden", "svg": "<the shapes, in single quotes inside: <circle cx='100' cy='100' r='60' fill='main' stroke='line'/>...>"}]}   4 rows"""
EXAMPLE = json.dumps({"_about": "another video, one word only: lamp", "style": [{"id": "width", "value": 7}, {"id": "line", "value": "#3B2A4A"}, {"id": "main", "value": "#F2B84B"}, {"id": "accent", "value": "#7FB8A4"}],
 "icons": [{"name": "lamp", "svg": "<g stroke='line'><path d='M62 30 H138 L166 98 H34 Z' fill='main'/><line x1='100' y1='98' x2='100' y2='156' fill='none'/><rect x='64' y='156' width='72' height='16' rx='8' fill='accent'/><path d='M130 98 V122' fill='none'/><circle cx='130' cy='128' r='5' fill='accent'/></g>"}]})
LAYERS = [{"name": "style", "keys": ["style"], "order": "choose the outline width and the three colours for all four"}, {"name": "drawing", "keys": ["icons"], "order": "draw the four icons in this style"}]
STRONG = "drawing"
PIECES = [{"name": n, "order": f"make only the row {n} of icons, and the whole table style"} for n in NAMES]
def join(parts):
    out = {"style": [], "icons": []}
    for p in parts.values():
        if not isinstance(p, dict): continue
        if not out["style"] and isinstance(p.get("style"), list): out["style"] = p["style"]
        if isinstance(p.get("icons"), list): out["icons"] += p["icons"]
    return out
# ---------- measuring
TAGS = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}; WORDS = {"line", "main", "accent", "ground", "none"}
ALLOWED = set("d x y width height rx ry cx cy r x1 y1 x2 y2 points fill stroke fill-rule stroke-linecap stroke-linejoin id".split())
def _arc(x1, y1, rx, ry, phi, fa, fs, x2, y2):
    if rx == 0 or ry == 0 or (x1, y1) == (x2, y2): return [(x2, y2)]
    rx, ry, p = abs(rx), abs(ry), math.radians(phi); c, s = math.cos(p), math.sin(p); dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    a, b = c * dx + s * dy, -s * dx + c * dy; q = a * a / rx / rx + b * b / ry / ry
    if q > 1: rx, ry = rx * math.sqrt(q), ry * math.sqrt(q)
    k = math.sqrt(max(0, (rx * rx * ry * ry - rx * rx * b * b - ry * ry * a * a) / (rx * rx * b * b + ry * ry * a * a))) * (-1 if bool(fa) == bool(fs) else 1)
    u, v = k * rx * b / ry, -k * ry * a / rx; cx, cy = c * u - s * v + (x1 + x2) / 2, s * u + c * v + (y1 + y2) / 2
    t1 = math.atan2((b - v) / ry, (a - u) / rx); d = math.atan2((-b - v) / ry, (-a - u) / rx) - t1
    if fs and d < 0: d += 2 * math.pi
    if not fs and d > 0: d -= 2 * math.pi
    return [(cx + c * rx * math.cos(t1 + d * i / 24) - s * ry * math.sin(t1 + d * i / 24), cy + s * rx * math.cos(t1 + d * i / 24) + c * ry * math.sin(t1 + d * i / 24)) for i in range(1, 25)]
NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
def path_points(d):
    P = []; x = y = sx = sy = 0; last = None; segs = re.findall(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)", d); left = re.sub(r"[MmLlHhVvCcSsQqTtAaZz]|" + NUM + r"|[\s,]", "", d)
    if left or not segs or segs[0][0] not in "Mm": raise ValueError("the path cannot be read")
    for c, body in segs:
        up, rel = c.upper(), c.islower()
        if up == "A":
            v = []
            for m in re.finditer(rf"\s*,?\s*({NUM})[\s,]*({NUM})[\s,]*({NUM})[\s,]*([01])[\s,]*([01])[\s,]*({NUM})[\s,]*({NUM})", body): v += [float(g) for g in m.groups()]
        else: v = [float(n) for n in re.findall(NUM, body)]
        k = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}[up]
        if up == "Z": x, y = sx, sy; last = None; continue
        if not v or len(v) % k: raise ValueError(f"the path command {c} has {len(v)} numbers")
        for i in range(0, len(v), k):
            a = v[i:i + k]; ox, oy = (x, y) if rel else (0, 0)
            if up in "ML":
                x, y = a[0] + ox, a[1] + oy; P.append((x, y)); last = None
                if up == "M" and i == 0: sx, sy = x, y
            elif up == "H": x = a[0] + ox; P.append((x, y)); last = None
            elif up == "V": y = a[0] + oy; P.append((x, y)); last = None
            elif up == "A": P += _arc(x, y, a[0], a[1], a[2], a[3], a[4], a[5] + ox, a[6] + oy); x, y = a[5] + ox, a[6] + oy; last = None
            else:
                q = [(a[j] + ox, a[j + 1] + oy) for j in range(0, k, 2)]; kind = "C" if up in "CS" else "Q"
                if up in "ST": q.insert(0, (2 * x - last[1][0], 2 * y - last[1][1]) if last and last[0] == kind else (x, y))
                pts = [(x, y)] + q; m = len(pts) - 1
                for j in range(1, 17):
                    t = j / 16; w = [math.comb(m, r) * (1 - t) ** (m - r) * t ** r for r in range(m + 1)]
                    P.append((sum(w[r] * pts[r][0] for r in range(m + 1)), sum(w[r] * pts[r][1] for r in range(m + 1))))
                last = (kind, pts[-2]); x, y = pts[-1]
    return P
def points(e):
    g = lambda k, d=0: float(e.get(k, d)); t = e.tag
    if t == "path": return path_points(e.get("d", ""))
    if t == "rect": return [(g("x"), g("y")), (g("x") + g("width"), g("y") + g("height"))]
    if t in ("circle", "ellipse"): rx, ry = (g("r"), g("r")) if t == "circle" else (g("rx"), g("ry")); return [(g("cx") - rx, g("cy") - ry), (g("cx") + rx, g("cy") + ry)]
    if t == "line": return [(g("x1"), g("y1")), (g("x2"), g("y2"))]
    v = [float(n) for n in re.findall(NUM, e.get("points", ""))]
    if len(v) < 4 or len(v) % 2: raise ValueError(f"{t} needs pairs of points")
    return list(zip(v[::2], v[1::2]))
def look(frag, width=8):
    """-> (box or None, number of shapes, strokes used, fills used, faults)"""
    bad = []; n = 0; S = set(); Fi = set(); X = []; Y = []
    if not isinstance(frag, str) or not frag.strip(): return None, 0, S, Fi, ["svg is empty or no text"]
    try: root = ET.fromstring("<r>" + frag + "</r>")
    except ET.ParseError as e: return None, 0, S, Fi, [f"svg is broken XML ({e})"]
    def walk(e, f, s):
        nonlocal n
        for c in e:
            tag = c.tag if isinstance(c.tag, str) else "?"
            if tag != "g" and tag not in TAGS: bad.append(f"the tag {tag} is not allowed"); continue
            for a in c.attrib:
                if a not in ALLOWED: bad.append(f"the attribute {a} is not allowed (on {tag})")
            f2, s2 = c.get("fill", f), c.get("stroke", s)
            for w in (f2, s2):
                if w is not None and w not in WORDS: bad.append(f"the colour {w!r} is not allowed, only the words line, main, accent, ground, none")
            if (c.text or "").strip() or (c.tail or "").strip(): bad.append("loose words stand between the shapes")
            if tag == "g": walk(c, f2, s2); continue
            n += 1
            if f2 is None or s2 is None: bad.append(f"shape {n} ({tag}) has no {'fill' if f2 is None else 'stroke'}: write a colour word or none")
            if f2 == "none" and s2 == "none": bad.append(f"shape {n} ({tag}) has neither fill nor stroke, it is not seen")
            Fi.add(f2); S.add(s2)
            try: p = points(c)
            except (ValueError, OverflowError) as x: bad.append(f"shape {n} ({tag}) cannot be measured: {x}"); continue
            h = width / 2 if s2 not in (None, "none") else 0
            for a, b in p: X.extend((a - h, a + h)); Y.extend((b - h, b + h))
    walk(root, None, None)
    if (root.text or "").strip(): bad.append("loose words stand before the shapes")
    return ((min(X), min(Y), max(X), max(Y)) if X else None), n, S, Fi, list(dict.fromkeys(bad))
def lum(h):
    f = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]; f = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in f]; return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]
def contrast(a, b): x, y = sorted([lum(a), lum(b)], reverse=True); return (x + .05) / (y + .05)
def ishex(s): return isinstance(s, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", s) is not None
def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
def table(res, k, i):
    v = res.get(k) if isinstance(res, dict) else None; return [r for r in v if isinstance(r, dict) and isinstance(r.get(i), str)] if isinstance(v, list) else []
def styles(res): return {r["id"]: r.get("value") for r in table(res, "style", "id")}
def icons(res): return {r["name"]: r.get("svg") for r in table(res, "icons", "name")}
def check(res):
    F = []; bad = lambda k, t, p=None: F.append({"key": k, "text": t, **({"piece": p} if p else {})}); res = res if isinstance(res, dict) else {}
    if not isinstance(res.get("style"), list): bad("style", "style is missing or no list")
    S = styles(res); w = S.get("width")
    if sorted(S) != ["accent", "line", "main", "width"]: bad("style", f"style has the rows {', '.join(sorted(S)) or 'none'}, it needs exactly width, line, main, accent")
    if not num(w) or not 5 <= w <= 12: bad("style", f"style width is {w!r}, allowed 5 to 12"); w = 8
    cs = [S.get(k) for k in ("line", "main", "accent")]
    for k, c in zip(("line", "main", "accent"), cs):
        if not ishex(c): bad("style", f"style {k} is {c!r}, it must be #RRGGBB")
    if all(map(ishex, cs)) and len({c.lower() for c in cs}) < 3: bad("style", "style: line, main and accent must be three different colours")
    if ishex(cs[0]) and contrast(cs[0], GROUND) < 4.48: bad("style", f"style line: contrast {contrast(cs[0], GROUND):.2f} on the ground, at least 4.5 is needed")
    if not isinstance(res.get("icons"), list): bad("icons", "icons is missing or no list")
    names = [r["name"] for r in table(res, "icons", "name")]
    for n in NAMES:
        if names.count(n) != 1: bad("icons", f"icons: the word {n} has {names.count(n)} rows, exactly 1 is needed", n)
    for n in names:
        if n not in NAMES: bad("icons", f"icons: {n!r} is not one of the four words")
    I = icons(res)
    for n in NAMES:
        if n not in I: continue
        box, k, st, fi, bb = look(I[n], w)
        for t in bb[:4]: bad("icons", f"icon {n}: {t}", n)
        if any("broken XML" in t or "empty" in t for t in bb): continue
        if not 4 <= k <= 14: bad("icons", f"icon {n}: {k} shapes, allowed 4 to 14", n)
        if "line" not in st: bad("icons", f"icon {n}: no shape has the stroke line", n)
        if not fi & {"main", "accent"}: bad("icons", f"icon {n}: no fill of main or accent", n)
        if box:
            x0, y0, x1, y1 = box; at = f"it reaches from x {x0:.0f} to {x1:.0f} and y {y0:.0f} to {y1:.0f} with its outline"
            if min(x0, y0) < -.6 or max(x1, y1) > 200.6: bad("icons", f"icon {n}: outside its box of 0 to 200 ({at})", n)
            for lab, v in (("wide", x1 - x0), ("high", y1 - y0)):
                if not 109 <= v <= 191: bad("icons", f"icon {n}: {v:.0f} units {lab}, allowed 110 to 190 ({at})", n)
            if abs((x0 + x1) / 2 - 100) > 15.6 or abs((y0 + y1) / 2 - 100) > 15.6: bad("icons", f"icon {n}: its middle is {(x0 + x1) / 2:.0f}, {(y0 + y1) / 2:.0f}, at most 15 from 100, 100 is allowed", n)
    return F[:12]
# ---------- the kit: ready parts, each drawn in its own box w x h; P maps kit units to the picture
def _parts():
    R = lambda x, y, w, h, r, f, s="line": ("rect", x, y, w, h, r, f, s); C = lambda x, y, r, f, s="line": ("circle", x, y, r, f, s); D = lambda d, f, s="line": ("path", d, f, s)
    return {
     "house": (120, 120, [D("M16 54 L16 116 L104 116 L104 54", "main"), D("M4 60 L60 6 L116 60 Z", "accent"), R(48, 76, 26, 40, 4, "ground"), C(60, 40, 7, "ground")]),
     "key": (120, 70, [C(32, 35, 28, "accent"), C(32, 35, 9, "ground"), D("M60 35 L114 35 L114 56", "none"), D("M92 35 L92 52", "none")]),
     "coin": (70, 70, [C(35, 35, 32, "accent"), C(35, 35, 18, "none"), D("M35 26 L35 44", "none")]),
     "calendar": (110, 110, [R(6, 14, 98, 92, 12, "ground"), D("M6 42 L6 26 Q6 14 18 14 L92 14 Q104 14 104 26 L104 42 Z", "main"), D("M32 4 L32 24", "none"), D("M78 4 L78 24", "none"), R(24, 56, 24, 22, 4, "accent"), D("M62 66 L86 66", "none"), D("M28 92 L82 92", "none")]),
     "bed": (150, 100, [D("M8 8 L8 96", "none"), R(8, 56, 134, 26, 6, "main"), R(18, 34, 40, 22, 9, "ground"), D("M58 56 L58 46 Q58 34 72 34 L124 34 Q142 34 142 56 Z", "accent"), D("M142 56 L142 96", "none")]),
     "moon": (90, 100, [D("M62 6 C20 8 0 44 14 72 C28 100 66 102 84 78 C48 82 34 38 62 6 Z", "accent"), C(74, 30, 5, "accent")]),
     "sleeping face": (110, 110, [C(55, 55, 50, "main"), D("M24 52 Q34 62 44 52", "none"), D("M66 52 Q76 62 86 52", "none"), C(55, 78, 8, "ground")]),
     "bus side": (170, 120, [R(6, 8, 158, 86, 16, "main"), R(20, 24, 34, 30, 5, "ground"), R(64, 24, 34, 30, 5, "ground"), R(112, 24, 36, 56, 5, "accent"), D("M8 68 L98 68", "none"), C(44, 96, 17, "ground"), C(126, 96, 17, "ground")]),
     "bus front": (120, 130, [R(12, 8, 96, 100, 18, "main"), R(24, 30, 72, 38, 8, "ground"), D("M44 19 L76 19", "none"), C(32, 88, 7, "accent"), C(88, 88, 7, "accent"), R(22, 108, 20, 18, 4, "line"), R(78, 108, 20, 18, 4, "line")]),
     "clock": (80, 80, [C(40, 40, 36, "ground"), D("M40 40 L40 18", "none"), D("M40 40 L56 48", "none")]),
     "stop sign": (50, 110, [C(25, 25, 21, "accent"), D("M25 46 L25 106", "none"), D("M10 106 L40 106", "none")]),
     "tomato": (90, 90, [C(45, 52, 36, "accent"), D("M45 24 Q32 12 20 20 Q30 32 45 26 Q60 32 70 20 Q58 12 45 24 Z", "main"), D("M45 22 L45 6", "none")]),
     "plant": (110, 130, [D("M55 124 L55 40", "none"), D("M55 84 C20 88 6 66 8 48 C36 46 54 60 55 84 Z", "main"), D("M55 66 C56 38 76 24 102 28 C104 54 82 68 55 66 Z", "main"), C(55, 26, 18, "accent"), D("M14 124 L96 124", "none")]),
     "spade": (60, 130, [D("M18 8 L42 8", "none"), D("M30 8 L30 74", "none"), D("M8 72 L52 72 L52 96 Q50 116 30 126 Q10 116 8 96 Z", "main")]),
     "sun": (80, 80, [C(40, 40, 18, "accent")] + [D(f"M{40 + 28 * math.cos(a):.1f} {40 + 28 * math.sin(a):.1f} L{40 + 37 * math.cos(a):.1f} {40 + 37 * math.sin(a):.1f}", "none") for a in [i * math.pi / 3 for i in range(6)]])}
PARTS = _parts(); PALETTES = {"warm brick": ("#3A2A2A", "#E07A5F", "#F2CC8F"), "garden green": ("#22382C", "#7DB46C", "#F0A04B"), "ink and coral": ("#1F2A44", "#8FB8DE", "#F2785C"), "plum and mustard": ("#3C2145", "#B58AC4", "#EFB83B"), "teal and tomato": ("#17383B", "#5FB3A8", "#E8604C")}
SMALL = ["key", "stop sign", "spade"]; SIMPLE = ["coin", "moon", "clock", "tomato"]      # too narrow, too simple to stand alone
WIDTHS = {"thin": 6, "middle": 8, "bold": 10}; WHERE = ["top left", "top right", "bottom left", "bottom right"]
CHOICE_FORM = f"""You put ready parts together; code draws and places them.
{{"width": thin|middle|bold, "palette": one of {', '.join(PALETTES)},
 "icons": [{{"name": "rent|sleep|bus|garden", "main": the big part, "extra": a small second part or none, "where": the corner for the small part: {'|'.join(WHERE)}}}]}}   4 rows
Parts for main or extra: {', '.join(p for p in PARTS if p not in SMALL)}. Parts for extra only: {', '.join(SMALL)}.
main and extra must not be the same part. {', '.join(SIMPLE)} as main always need an extra. Every other pair is fine."""
CHOICE_EXAMPLE = json.dumps({"_about": "another video, one word only: holiday", "width": "thin", "palette": "plum and mustard", "icons": [{"name": "holiday", "main": "calendar", "extra": "sun", "where": "top right"}]})
def _emit(part, ox, oy, k):
    o = []; q = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    for s in PARTS[part][2]:
        if s[0] == "rect": o.append(f"<rect x='{q(ox + s[1] * k)}' y='{q(oy + s[2] * k)}' width='{q(s[3] * k)}' height='{q(s[4] * k)}' rx='{q(s[5] * k)}' fill='{s[6]}' stroke='{s[7]}'/>")
        elif s[0] == "circle": o.append(f"<circle cx='{q(ox + s[1] * k)}' cy='{q(oy + s[2] * k)}' r='{q(s[3] * k)}' fill='{s[4]}' stroke='{s[5]}'/>")
        else:
            i = [0]
            def r(m): i[0] += 1; return q((ox if i[0] % 2 else oy) + float(m.group()) * k)
            o.append(f"<path d='{re.sub(NUM, r, s[1])}' fill='{s[2]}' stroke='{s[3]}'/>")
    return "".join(o)
def build(c):
    c = c if isinstance(c, dict) else {}
    def pick(d, k, lst):
        if not isinstance(d.get(k), str) or d[k] not in lst: raise ValueError(f"{k} is {d.get(k)!r}, allowed: {', '.join(lst)}")
        return d[k]
    w = WIDTHS[pick(c, "width", WIDTHS)]; p = PALETTES[pick(c, "palette", PALETTES)]; got = {r["name"]: r for r in table(c, "icons", "name")}; out = []
    for n in NAMES:
        if n not in got: raise ValueError(f"icons: the word {n} is missing")
        r = got[n]; m = pick(r, "main", PARTS); e = r.get("extra") or "none"
        if m in SMALL: raise ValueError(f"{n}: {m} may only be an extra, choose another main part")
        if m in SIMPLE and e == "none": raise ValueError(f"{n}: {m} alone is too simple, give it an extra part")
        if e != "none": pick(r, "extra", PARTS); at = pick(r, "where", WHERE)
        if e == m: raise ValueError(f"{n}: main and extra are the same part")
        def draw(k, dx, dy):
            mw, mh = PARTS[m][0] * k, PARTS[m][1] * k; s = _emit(m, dx, dy, k)
            if e != "none":
                ew, eh = PARTS[e][:2]; ek = .46 * max(mw, mh) / max(ew, eh); ew, eh = ew * ek, eh * ek     # the small part sits on a corner, a third outside
                s += _emit(e, dx + (mw - ew * .62 if "right" in at else -ew * .38), dy + (mh - eh * .72 if "bottom" in at else -eh * .28), ek)
            return s
        k = 1.0
        for _ in range(8):       # make it fill the box, then put it in the middle
            b = look(draw(k, 0, 0), w)[0]; k *= (184 - w) / (max(b[2] - b[0], b[3] - b[1]) - w)
        b = look(draw(k, 0, 0), w)[0]; s = draw(k, 100 - (b[0] + b[2]) / 2, 100 - (b[1] + b[3]) / 2); b = look(s, w)
        if b[1] < 4 or min(b[0][2] - b[0][0], b[0][3] - b[0][1]) < 110: raise ValueError(f"{n}: {m} alone is too narrow or too simple for the box: give it an extra part, or another main part")
        if b[1] > 14: raise ValueError(f"{n}: too many shapes, choose a simpler extra")
        out.append({"name": n, "svg": s})
    return {"style": [{"id": "width", "value": w}, {"id": "line", "value": p[0]}, {"id": "main", "value": p[1]}, {"id": "accent", "value": p[2]}], "icons": out}
# ---------- notes
def _size(r, n):
    b = look(icons(r).get(n), styles(r).get("width") if num(styles(r).get("width")) else 8)[0]; return (b[2] - b[0]) * (b[3] - b[1]) if b else 0
def _hue(h):
    import colorsys
    return colorsys.rgb_to_hls(*[int(h[i:i+2], 16) / 255 for i in (1, 3, 5)])[0] * 360 if ishex(h) else -1
NOTES = [{"text": "The outlines are too thick for me, make them a bit thinner everywhere.", "may": ["style[width].value"], "done": lambda b, a: num(styles(a).get("width")) and styles(a)["width"] <= max(5, .9 * (styles(b).get("width") or 0)) and styles(a) != styles(b)},
 {"text": "The main colour should be a lilac, a light purple.", "may": ["style[main].value"], "done": lambda b, a: 250 <= _hue(styles(a).get("main")) <= 320 and styles(a).get("main") != styles(b).get("main")},
 {"text": "I don't like the garden one. Draw me another one for garden, the others stay.", "may": ["icons[garden].svg"], "done": lambda b, a: _size(a, "garden") > 0 and re.sub(r"\s", "", str(icons(a).get("garden"))) != re.sub(r"\s", "", str(icons(b).get("garden"))) and not look(icons(a).get("garden"))[4]}]
W, H = 540, 960
STILLS = [1, 3, 5, 7, 9, 11]       # each icon big, then all four, then very small in a table
def svg(res, t):
    S = styles(res); I = icons(res); col = {k: (S.get(k) if ishex(S.get(k)) else "#888888") for k in ("line", "main", "accent")}; col.update(ground=GROUND, none="none"); w = S.get("width") if num(S.get("width")) else 8; w = max(0, min(30, w))
    def icon(n, x, y, size):
        s = I.get(n)
        try: ET.fromstring("<r>" + s + "</r>")
        except Exception: return f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="none" stroke="#c9c0b2" stroke-dasharray="8 8"/>'
        if re.search(r"<\s*(script|image|a|use|foreignObject|style|text)\b|href|\bon\w+\s*=|url\(|\bstyle\s*=", s): return ""
        s = re.sub(r"(fill|stroke)\s*=\s*(['\"])(\w+)\2", lambda m: f'{m[1]}="{col.get(m[3], m[3])}"', s)
        return f'<svg x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" viewBox="0 0 200 200"><g stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{s}</g></svg>'
    T = lambda x, y, s, z, a="middle": f'<text x="{x}" y="{y}" font-family="Arial" font-weight="700" font-size="{z}" fill="{col["line"]}" text-anchor="{a}">{s}</text>'
    o = [f'<rect width="540" height="960" fill="{GROUND}"/>']
    if t < 8:
        i = max(0, int(t // 2)); u = t % 2; p = 1 - (1 - min(1, u / .5)) ** 3; z = 380 * (.7 + .3 * p); n = NAMES[i]
        o += [icon(n, 270 - z / 2, 430 - z / 2, z), T(270, 730, n, 64)] + [f'<circle cx="{225 + k * 30}" cy="800" r="6" fill="{col["line"]}" opacity="{1 if k == i else .2}"/>' for k in range(4)]
    elif t < 10:
        for i, n in enumerate(NAMES): x, y = 45 + i % 2 * 235, 170 + i // 2 * 310; o += [icon(n, x, y, 215), T(x + 107, y + 262, n, 34)]
    else:
        o.append(T(60, 250, "Where a month goes", 36, "start"))
        for i, n in enumerate(NAMES): y = 310 + i * 100; o += [icon(n, 60, y, 54), T(140, y + 38, n, 32, "start"), f'<path d="M60 {y + 77} H480" stroke="{col["line"]}" stroke-opacity=".2" stroke-width="2"/>']
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" viewBox="0 0 540 960">{"".join(o)}</svg>'
def text(res):
    return "style: " + ", ".join(f"{k} {v}" for k, v in styles(res).items()) + "\n" + "\n".join(f"{n}: {look(s)[1]} shapes: {s}" for n, s in icons(res).items())
GOOD = {"style": [{"id": "width", "value": 7}, {"id": "line", "value": "#26344A"}, {"id": "main", "value": "#7FB49A"}, {"id": "accent", "value": "#F08A5D"}], "icons": [
 {"name": "rent", "svg": "<g stroke='line'><path d='M42 92 V168 Q42 176 50 176 H150 Q158 176 158 168 V92' fill='main'/><path d='M22 98 L92 32 Q100 25 108 32 L178 98 Z' fill='accent'/><circle cx='100' cy='124' r='15' fill='ground'/><path d='M100 139 V166 M100 153 H112' fill='none'/><path d='M138 58 V34 H152 V71' fill='accent'/></g>"},
 {"name": "sleep", "svg": "<g stroke='line'><path d='M26 74 V172' fill='none'/><path d='M174 128 V172' fill='none'/><rect x='26' y='128' width='148' height='26' rx='8' fill='main'/><rect x='36' y='106' width='44' height='22' rx='10' fill='ground'/><path d='M80 128 V116 Q80 98 98 98 H152 Q174 98 174 120 V128 Z' fill='main'/><path d='M130 24 C104 28 98 62 122 74 C136 81 152 74 158 62 C136 64 122 44 130 24 Z' fill='accent'/><circle cx='70' cy='52' r='5' fill='accent'/></g>"},
 {"name": "bus", "svg": "<g stroke='line'><rect x='16' y='46' width='168' height='98' rx='18' fill='main'/><rect x='32' y='62' width='34' height='32' rx='6' fill='ground'/><rect x='76' y='62' width='34' height='32' rx='6' fill='ground'/><rect x='124' y='62' width='42' height='66' rx='6' fill='accent'/><path d='M18 112 H112' fill='none'/><circle cx='56' cy='146' r='18' fill='ground'/><circle cx='142' cy='146' r='18' fill='ground'/></g>"},
 {"name": "garden", "svg": "<g stroke='line'><path d='M100 172 V32' fill='none'/><path d='M100 74 C70 78 52 62 52 38 C80 34 98 48 100 74 Z' fill='main'/><path d='M100 58 C102 36 122 24 146 28 C146 50 126 64 100 58 Z' fill='main'/><path d='M100 88 Q126 84 136 98 M100 112 Q74 106 62 118' fill='none'/><circle cx='138' cy='116' r='19' fill='accent'/><circle cx='60' cy='136' r='19' fill='accent'/><path d='M24 174 H176' fill='none'/></g>"}]}
def _bad(n, f):
    r = json.loads(json.dumps(GOOD)); [x.update(svg=f(x["svg"])) for x in r["icons"] if x["name"] == n]; return r
_s = json.loads(json.dumps(GOOD)); _s["style"][1]["value"] = "#C9B79A"; _m = json.loads(json.dumps(GOOD)); _m["icons"].pop()
BAD = [(_bad("bus", lambda s: s[:-4]), "broken XML"), (_bad("rent", lambda s: s.replace("</g>", "<circle cx='190' cy='100' r='20' fill='main' stroke='line'/></g>")), "outside"), (_bad("sleep", lambda s: s.replace("</g>", "<text x='90' y='50'>Z</text></g>")), "not allowed"),
       (_bad("garden", lambda s: "<circle cx='100' cy='100' r='70' fill='main' stroke='line'/>"), "1 shapes"), (_bad("bus", lambda s: s.replace("fill='main'", "fill='#ff0000'")), "colour"), (_bad("bus", lambda s: s.replace("rx='18'", "rx='18' stroke-width='3'")), "stroke-width"), (_s, "contrast"), (_m, "garden")]
GOOD_CHOICE = {"width": "middle", "palette": "ink and coral", "icons": [{"name": "rent", "main": "house", "extra": "key", "where": "bottom right"}, {"name": "sleep", "main": "bed", "extra": "moon", "where": "top right"}, {"name": "bus", "main": "bus side", "extra": "clock", "where": "top right"}, {"name": "garden", "main": "plant", "extra": "tomato", "where": "bottom right"}]}
