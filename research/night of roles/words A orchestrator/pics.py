# THE PICTURE CATALOGUE: small pictures that act out what is said, drawn once, set by the worker. One paint function, `picture`.
# Every piece: LINE (read by the planner), KEYS (what the small worker fills), draw(c) where c holds: k (the drawing kit), t (frames since the
# moment began), u (0..1 of the moment), at(i) (frame of word i), n (its settings), ink/key (the ground's colours), f (frame), live (True = it was
# already on screen: no entrance). The picture lives in the lower part: x 100..980, y 800..1620.
import math, sys, os, importlib.util
_s = importlib.util.spec_from_file_location("ready_p", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../kinds by skill/words on screen/tool/paints.py")); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
CX, TOP, BOT = 540, 800, 1600
PAPER, DARK, EDGE, SUN, RED, BLUE, GREEN = "#F2EEE6", "#14151F", "#A39B88", "#FFC91F", "#D9301A", "#2B55E8", "#2E8B57"
clamp, soft, out, back = P.clamp, P.soft, P.out, P.back
def mix(a, b, p): return a + (b - a) * p
def grow(c, delay=0, over=9): return 1.0 if c.live else max(0.0, back((c.t - delay) / over)) if c.t > delay else 0.0
def value(c, over=None):
    """a number that goes from n['from'] to n['to'] and lands near the last word"""
    a, b = float(c.n.get("from", 0)), float(c.n.get("to", 1)); end = max(12, c.land)
    return mix(a, b, soft((c.t - 4) / max(8, end - 4)))

# ---------- the things that can be named ----------
THINGS = "paper block building house person hand tree flower bee jar spoon drop sun moon planet clock book heart coin star".split()
def icon(c, name, x, y, h, a=1.0, turn=0):
    """a thing of height h with its middle at x, y"""
    k = c.k; K = P.tool(k); keep = k.M; k.M = keep @ K.T(x, y) @ K.R(turn) @ K.S(h / 100); I, Y = c.ink, c.key
    R = lambda x, y, w, h, col, r=0: k.rect(x, y, w, h, col, round=r, alpha=a); C = lambda x, y, r, col: k.circle(x, y, r, col, a); G = lambda pts, col: P.poly(k, pts, col, a); L = lambda x1, y1, x2, y2, t, col: k.line(x1, y1, x2, y2, t, col, alpha=a)
    if name == "paper": R(0, 0, 74, 100, DARK, 3); R(0, 0, 70, 96, PAPER, 2); [L(-24, v, 24, v, 4, EDGE) for v in (-22, -6, 10, 26)]
    elif name == "block": R(0, 8, 104, 64, DARK, 4); R(0, 8, 100, 60, PAPER, 3); [L(-50, v, 50, v, 1.6, EDGE) for v in range(-14, 36, 8)]; G([(-50, -22), (50, -22), (38, -38), (-38, -38)], EDGE)
    elif name == "building": R(0, 6, 46, 88, Y); R(0, -44, 26, 14, Y); L(0, -50, 0, -66, 4, Y); [R(i * 12, j, 7, 7, DARK) for i in (-1, 0, 1) for j in range(-28, 45, 13)]
    elif name == "house": R(0, 22, 78, 56, Y); G([(-50, -4), (0, -48), (50, -4)], RED); R(0, 33, 18, 34, DARK); R(-24, 12, 15, 15, PAPER); R(24, 12, 15, 15, PAPER)
    elif name == "person": C(0, -34, 15, Y); R(0, 5, 32, 46, Y, 14); R(-9, 38, 11, 30, Y, 5); R(9, 38, 11, 30, Y, 5)
    elif name == "hand": R(0, 18, 56, 50, Y, 20); [R(-20 + i * 13.5, -16 - (6 if i in (1, 2) else 0), 12, 46, Y, 6) for i in range(4)]; L(-24, 24, -44, 0, 13, Y)
    elif name == "tree": R(0, 30, 14, 40, "#8A5A32"); [C(x_, y_, r, GREEN) for x_, y_, r in ((-18, -4, 24), (18, -4, 24), (0, -24, 28))]
    elif name == "flower": L(0, 10, 0, 50, 6, GREEN); [C(22 * math.cos(i * math.pi / 3), -14 + 22 * math.sin(i * math.pi / 3), 15, RED if Y != "accent" else SUN) for i in range(6)]; C(0, -14, 13, SUN)
    elif name == "bee":
        fl = math.sin(c.f * 2.4) * 8
        for sx in (-1, 1): G([(0, -8), (sx * 34, -42 - fl), (sx * 44, -22 - fl)], "#9FC3FF")
        R(0, 10, 66, 42, DARK, 21); R(0, 10, 60, 36, SUN, 18); [R(v, 10, 8, 36, DARK) for v in (-10, 8)]; C(36, 6, 13, DARK)
    elif name == "jar": R(0, -38, 50, 12, EDGE, 4); R(0, 8, 72, 80, DARK, 14); R(0, 8, 68, 76, PAPER, 13); R(0, 18, 62, 52, "#E8A317", 10)
    elif name == "spoon": k.ring(-24, 0, 24, 17, 2, EDGE, 1, alpha=a); G([(-48, -2), (-42, -13), (-24, -18), (-6, -13), (0, -2), (-6, 9), (-24, 15), (-42, 9)], EDGE); L(-2, -2, 50, 8, 9, EDGE); G([(-42, -4), (-34, -12), (-24, -15), (-14, -12), (-6, -4)], "#E8A317")
    elif name == "drop": C(0, 14, 28, "#E8A317"); G([(-26, 4), (0, -46), (26, 4)], "#E8A317")
    elif name == "sun": C(0, 0, 26, SUN); [L(34 * math.cos(i * math.pi / 4), 34 * math.sin(i * math.pi / 4), 48 * math.cos(i * math.pi / 4), 48 * math.sin(i * math.pi / 4), 7, SUN) for i in range(8)]
    elif name == "moon": C(0, 0, 46, SUN); [C(x_, y_, r, "#E0B52C") for x_, y_, r in ((-15, -12, 9), (16, 8, 12), (-6, 24, 6))]
    elif name == "planet": C(0, 0, 46, BLUE); C(-12, -10, 14, GREEN); C(15, 14, 17, GREEN)
    elif name == "clock": C(0, 0, 46, DARK); C(0, 0, 41, PAPER); L(0, 0, 0, -30, 6, DARK); ang = c.f * .12; L(0, 0, 24 * math.sin(ang), -24 * math.cos(ang), 5, RED)
    elif name == "book": R(0, 0, 82, 92, DARK, 5); R(2, 0, 74, 86, RED, 4); R(4, 44, 70, 8, PAPER); L(-28, -43, -28, 40, 4, DARK)
    elif name == "heart": C(-20, -12, 23, RED); C(20, -12, 23, RED); G([(-41, -3), (0, 44), (41, -3), (0, -10)], RED)
    elif name == "coin": C(0, 0, 44, "#C99A12"); C(0, 0, 37, SUN); k.text("1", 0, 2, 50, "#8A6A08", alpha=a)
    else: G([(46 * math.cos(math.pi * i / 5 - math.pi / 2) * (1 if i % 2 == 0 else .45), 46 * math.sin(math.pi * i / 5 - math.pi / 2) * (1 if i % 2 == 0 else .45)) for i in range(10)], SUN)
    k.M = keep

# ---------- shared parts ----------
def ruled_box(c, x, base, w, h, label=None, size=None):
    k = c.k
    if h < 2: return
    k.rect(x, base - h / 2, w + 10, h + 10, DARK); k.rect(x, base - h / 2, w, h, PAPER)
    y = base - 12
    while y > base - h + 4: k.line(x - w / 2, y, x + w / 2, y, 2.4, EDGE, round=False); y -= 14
    if label: s = size or min(190, max(60, h * .5)); lw = min(w * .9, len(label) * s * .5 + 30); ly = base - h / 2 if h < 520 else base - h + 180; k.rect(x, ly, lw, s * 1.15, PAPER, round=12); k.text(label, x, ly, min(s, lw / max(1, len(label)) * 1.9), DARK)
def counter(c, x, y, v, word):
    k = c.k
    if word: k.text(word.upper(), x, y - 105, 62, DARK)
    k.text(f"{v:,.0f}", x, y, 200 if v < 1000 else 130, DARK)
def stars(c, a):
    for i in range(60): c.k.circle((i * 397 + 61) % 1080, (i * 733 + 140) % 1900, 2.5 + (i * 7) % 4, PAPER, a * .8)

# ---------- the pieces ----------
PIECES = {}
def piece(name, line, keys=None, ask=""):
    def put(fn): PIECES[name] = {"LINE": line, "KEYS": keys or {}, "ASK": ask, "draw": fn}; return fn
    return put
@piece("sheet", "a sheet of paper stands with a word on it; it can tip over flat until only a hairline is left", {"label": "short text", "flat": ["yes", "no"]}, '"label": the word written on the sheet (at most 8 letters); "flat": "yes" if the words say it is nothing, thin or flat.')
def sheet(c):
    k = c.k; g = grow(c); tip = soft((c.u - .35) / .5) if c.n["flat"] == "yes" else 0; w, h = 520 * g, max(8, 700 * g * (1 - tip)); y = 1180
    k.rect(CX + 14, y + 18, w, h, "#000000", alpha=.25); k.rect(CX, y, w + 10 + 200 * tip, h + 10, DARK); k.rect(CX, y, w + 200 * tip, h, PAPER)
    if h > 120: k.text(c.n["label"].upper(), CX, y, min(200, w * 1.7 / max(3, len(c.n["label"]))), DARK, sy=1 - tip)
@piece("hairline", "two arrows pinch a hair-thin line: something very thin or very small, a tiny measure", {"label": "short text"}, '"label": the measure the words name, shown under the line, at most 10 characters. Only a measure the words say.')
def hairline(c):
    k = c.k; y = 1140; g = grow(c); k.line(CX - 420 * g, y, CX + 420 * g, y, 7, c.ink, round=False); q = out((c.t - 6) / 10); k.arrow(CX, y - 300 + 70 * q, CX, y - 22, 24, c.key, q); k.arrow(CX, y + 300 - 70 * q, CX, y + 26, 24, c.key, q)
    k.text(c.n["label"].upper(), CX, y + 380, 150, c.key, alpha=clamp((c.t - 12) / 6))
@piece("folding", "a sheet with a word on it really folds in half, again and again, and gets thicker", {"faces": "list of [text, word number]"}, '"faces": [[text on the sheet, word number]]: the first stands from the start (word number 0), each next pair is one fold on that word, numbers rising. 2 to 4 pairs. A text is what the sheet reads at that point: the layer count or fold number (2, 4, 8, FOLD 7), at most 6 characters, never a filler word.')
def folding(c):
    F = [[str(t).upper(), c.s.t0 if j == 0 else max(c.s.t0 + 2, c.at(int(i)) - 6)] for j, (t, i) in enumerate(c.n["faces"])]
    P.fold_sheet(c.k, c.f, Shim({"faces": F, "x": CX, "y": 1180, "box": [760, 720], "over": 9, "zoom": 7, "paper": "#FFFFFF" if c.ink == "ink" else PAPER, "edge": "#9C9280", "line": "#8A8272", "ink": DARK, "least": 5}))
class Shim:
    def __init__(s, note): s.q = {"note": note}
    def at(s, m): return m
@piece("block", "a thick stack of paper as a block with its name on it; it can grow thicker or get squeezed", {"label": "tag", "from": "number", "to": "number"}, '"label": the words on the block, at most 8 letters; "from","to": its thickness before and after, 1 (thin) to 10 (very thick).')
def block(c):
    v = value(c); h = (70 + v * 55) * grow(c); c.k.rect(CX, 1500 + 14, 700, 30, "#000000", alpha=.25, round=15); ruled_box(c, CX, 1500, 640, h, c.n["label"].upper())
@piece("push", "two hands press down on the paper block, shake, then give up and fly off: effort that fails", {"label": "tag", "give_word": "word number"}, '"label": the one thing that is pressed on, as ONE short word from the script (like PAPER); "give_word": the word on which the hands give up.')
def push(c):
    k = c.k; g = c.at(c.n["give_word"]) - c.s.t0; press = soft((c.t - 2) / 10); gone = max(0, c.t - g); shake = 8 * math.sin(c.f * 2.5) if 10 < c.t < g else 0
    ruled_box(c, CX + shake, 1540, 620, 330, c.n["label"].upper())
    for sx in (-1, 1):
        x = CX + sx * 190 + shake + sx * 12 * gone; y = mix(960, 1140, press) - 22 * gone + 1.4 * gone * gone
        icon(c, "hand", x, y, 250, turn=180 + sx * min(60, gone * 4))
@piece("column", "a tall ruled column with a big counter on it shoots up: a number of steps climbing higher and higher", {"from": "number", "to": "number", "counter_word": "short text"}, '"from","to": the counter runs between these numbers (the numbers the words speak of); "counter_word": one word over the number (like FOLD, DAY).')
def column(c):
    v = value(c); top = mix(1180, 640 if v > 20 else 900, soft(c.u * 1.5)) if not c.live else 700; ruled_box(c, 300, 1960, 300, (1960 - top) * grow(c)); counter(c, 300, top + 190, v, c.n["counter_word"])
@piece("beside", "the column stands next to a real thing drawn at its side with its name (hand, house, building, tree, person...): as big as, taller than", {"thing": THINGS, "name": "short text", "from": "number", "to": "number", "counter_word": "short text", "win": ["column", "thing"]}, '"thing": what the column is compared with; "name": its name, at most 2 short words; "from","to": the counter on the column (the numbers the words speak of); "counter_word": like FOLD; "win": "column" if the column ends up taller than the thing, else "thing" (same size).')
def beside(c):
    k = c.k; v = value(c); base = 1560; th = 560 * grow(c, 2); top = mix(1300, 760 if c.n["win"] == "column" else base - 560, soft(c.u * 1.6))
    k.rect(CX, base + 10, 900, 12, c.ink); ruled_box(c, 290, base, 260, (base - top) * grow(c)); counter(c, 290, max(top + 170, 940) if base - top > 300 else top - 130, v, c.n["counter_word"]) if base - top > 300 else counter(c, 290, base - 90, v, "")
    icon(c, c.n["thing"], 750, base - th / 2 - 6, max(1, th)); k.text(c.n["name"].upper(), 750, max(830, base - th * 1.2 - 55), min(90, 560 / max(4, len(c.n["name"]))*1.6), c.key, alpha=clamp((c.t - 8) / 6))
@piece("space", "the column rises out of the blue planet into black space with stars", {"from": "number", "to": "number", "counter_word": "short text"}, '"from","to": the counter; "counter_word": like FOLD.')
def space(c):
    k = c.k; q = soft(c.u * 1.4); v = value(c); stars(c, q if not c.live else 1); k.circle(400, mix(2300, 2420, q), 800, BLUE); top = mix(1150, 830, q)
    ruled_box(c, 400, 1660, 270, (1660 - top) * grow(c)); counter(c, 400, top + 170, v, c.n["counter_word"]); icon(c, "star", 820, mix(1100, 900, q), 130 * grow(c, 6))
@piece("moon", "from the small planet the column reaches up past the Moon: unimaginably far", {"from": "number", "to": "number", "counter_word": "short text", "pass_word": "word number"}, '"from","to": the counter; "counter_word": like FOLD; "pass_word": the word on which it passes the moon.')
def moon(c):
    k = c.k; stars(c, 1); p = max(12, c.at(c.n["pass_word"]) - c.s.t0); v = value(c); my = 1010; top = mix(1420, 780, soft(c.t / (p + 6))); k.circle(330, 1640, 130, BLUE); k.circle(295, 1610, 40, GREEN)
    icon(c, "moon", 760, my, 230 * grow(c, 2)); ruled_box(c, 330, 1520, 230, 1520 - top); counter(c, 330, max(top + 170, 960), v, c.n["counter_word"])
    if c.t > p: k.line(455, my, 640, my, 10, SUN, part=out((c.t - p) / 8), round=False)
@piece("figure", "one giant number or sign fills the lower screen and beats once", {"text": "short text"}, '"text": the number or sign, at most 6 characters.')
def figure(c):
    s = str(c.n["text"]); g = grow(c); c.k.text(s, CX, 1210, min(620, 1500 / max(2, len(s))) * g, c.key) if g > .01 else None
@piece("crowd", "a crowd of little people appears, part of them lights up: how many, everybody, out of so many", {"n": "number", "lit": "number"}, '"n": people shown, 6 to 60; "lit": how many of them light up.')
def crowd(c):
    n = int(clamp(int(c.n["n"]) / 60) * 60) or 6; cols = max(3, round(math.sqrt(n * 1.3))); rows = math.ceil(n / cols); h = min(230, 760 / rows)
    for i in range(n):
        x = CX + (i % cols - (cols - 1) / 2) * min(h * .75, 860 / cols); y = 880 + (i // cols + .5) * h; g = grow(c, i * 24 / n, 6)
        if g > 0: icon(c, "person", x, y, h * .95 * g, 1.0 if c.u > .4 and i < int(c.n["lit"]) else .35)
@piece("container", "a big jar fills up or drains: an amount, so much of it, gone", {"from": "0..1", "to": "0..1", "label": "short text"}, '"from","to": how full, 0 to 1; "label": at most 2 short words on the jar.')
def container(c):
    k = c.k; v = clamp(value(c)); g = grow(c); W, H, base = 500 * g, 640 * g, 1570
    k.rect(CX, base - H - 30, W * .66, 60 * g, EDGE, round=14); k.rect(CX, base - H / 2, W + 16, H + 16, c.ink, round=70); k.rect(CX, base - H / 2, W, H, PAPER, round=62); fh = (H - 40) * v
    if fh > 4: k.rect(CX, base - 20 - fh / 2, W - 40, fh, "#E8A317", round=min(40, fh / 2))
    k.text(c.n["label"].upper(), CX, base - H / 2, min(120, 420 / max(4, len(c.n["label"])) * 1.7), DARK)
@piece("icon", "one big drawing of a named thing pops in (flower, bee, jar, spoon, sun, clock, book, heart, person, tree, house...)", {"thing": THINGS, "move": ["pop", "spin", "shake", "float"]}, '"thing": the thing the words name; "move": "pop", "spin", "shake" or "float".')
def one(c):
    m = c.n["move"]; icon(c, c.n["thing"], CX + (14 * math.sin(c.f * 2.3) if m == "shake" else 0), 1180 + (30 * math.sin(c.f / 7) if m == "float" else 0), max(1, 620 * grow(c)), turn=c.t * 3 if m == "spin" else 0)
@piece("many", "many small drawings of one thing appear one after another until there are lots: millions, many, again and again", {"thing": THINGS, "count": "number"}, '"thing": what there is many of; "count": how many to draw, 9 to 60.')
def many(c):
    n = max(9, min(60, int(c.n["count"]))); cols = max(3, round(math.sqrt(n * 1.1))); rows = math.ceil(n / cols); h = min(820 / rows, 880 / cols); over = max(10, c.land)
    for i in range(n):
        g = grow(c, over * (i / n) ** .7, 6)
        if g > 0: icon(c, c.n["thing"], CX + (i % cols - (cols - 1) / 2) * h, 820 + (i // cols + .5) * h, h * .82 * g)
@piece("travel", "a thing flies or walks along a dotted winding path: a journey, going somewhere, showing the way", {"thing": THINGS}, '"thing": what travels (a bee, a person, the planet).')
def travel(c):
    pos = lambda p: (150 + 780 * p, 1230 + 260 * math.sin(p * math.pi * 3))
    q = soft(c.u * 1.15)
    for i in range(int(40 * q)): c.k.circle(*pos(i / 40), 11, c.key)
    x, y = pos(q); icon(c, c.n["thing"], x, y, 230)
@piece("beat", "a thing in the middle beats very fast, ripples run out from it: speed, buzzing, so many times a second", {"thing": THINGS, "rate_text": "short text"}, '"thing": what beats; "rate_text": the rate as figures, at most 8 characters (like 200/S).')
def beat(c):
    k = c.k
    for i in range(4): p = ((c.t / 14) + i / 4) % 1; k.ring(CX, 1100, 120 + 360 * p, 120 + 360 * p, 16 * (1 - p) + 2, c.key, 1, alpha=1 - p)
    icon(c, c.n["thing"], CX + 16 * math.sin(c.f * 3.1), 1100, 320 * grow(c)); k.text(c.n["rate_text"].upper(), CX, 1520, 170, c.ink, alpha=clamp((c.t - 8) / 6))
@piece("fall", "things drop from above and pile at the bottom: losing, letting go, giving up", {"thing": THINGS}, '"thing": what falls.')
def fall(c):
    for i in range(14):
        t = c.t - i * 2.2
        if t < 0: continue
        floor = 1540 - (i % 3) * 30; y = min(floor, 760 + 3.2 * t * t); icon(c, c.n["thing"], 140 + (i * 263) % 800, y, 150, turn=(i * 71) % 90 - 45 if y >= floor else t * 9 + i * 40)
@piece("parade", "a row of the same sign marches across again and again: it goes on and on, never tires", {"sign": "sign"}, '"sign": 1 to 3 characters (like x2, +1).')
def parade(c):
    for i in range(12):
        for row, y in ((0, 1010), (1, 1290)):
            x = 1200 + i * 300 - c.t * (24 + 10 * row) - 500
            if -200 < x < 1300: c.k.text(str(c.n["sign"]), x + row * 150, y, 220, c.key if row == 0 else c.ink)
@piece("line_burst", "one hair-thin line lies still, doubles and doubles and floods the whole lower screen: from nothing to everything", {"at_words": "list of word numbers"}, '"at_words": 2 to 4 rising word numbers, the line doubles on each.')
def line_burst(c):
    h = 8.0; A = [c.at(i) for i in c.n["at_words"]]
    for j, a in enumerate(A):
        if c.f >= a: h += h * out((c.f - a) / 5) * (1 if j < len(A) - 1 else 120)
    c.k.rect(CX, 1190, 1100 if h > 300 else 880, min(900, h), c.key)
@piece("grid", "crease lines cut the lower screen in halves, quarters, more: doubling, dividing, how a thing multiplies", {"at_words": "list of word numbers"}, '"at_words": 3 to 6 rising word numbers, one doubling on each.')
def grid(c):
    k = c.k; k.rect(CX, 1200, 860, 760, PAPER); A = [c.at(i) for i in c.n["at_words"]]
    for i, a in enumerate(A):
        if c.f < a: continue
        q = out((c.f - a) / 5); N = 2 ** (i // 2)
        for j in range(N):
            v = (j + .5) / N
            if i % 2 == 0: k.line(110, 820 + 760 * v, 970, 820 + 760 * v, 12 - i, DARK, q, round=False)
            else: k.line(110 + 860 * v, 820, 110 + 860 * v, 1580, 12 - i, DARK, q, round=False)
    k.text(f"{2 ** sum(c.f >= a for a in A):,}", CX, 1200, 300, RED)
@piece("tiny", "a tiny paper block far off in a big empty space, it can come nearer and grow: small, still looks small, only the start", {"label": "tag", "near": ["yes", "no"]}, '"label": words on the block, at most 8 letters; "near": "yes" if at these words we come closer to it.')
def tiny(c):
    q = soft(c.u * 1.3) if c.n["near"] == "yes" else 0; z = mix(.17, .95, q); ruled_box(c, CX, 1180 + 160 * z, 620 * z, 320 * z * grow(c), c.n["label"].upper() if z > .3 else None)

def picture(k, f, s):
    n = s.q["note"]; C = lambda: None; C.k, C.f, C.s, C.n = k, f, s, n["set"]; C.t = f - s.t0; L = max(1, s.t1 - s.t0); C.u = clamp(C.t / L); C.live = n.get("live", False); C.ink, C.key = n["ink"], n["key"]; C.land = s.at(n["land"]) - s.t0 if "land" in n else L - 8
    C.at = lambda i: s.at(n["refs"][max(0, min(len(n["refs"]) - 1, int(i)))])
    keep = k.M
    if n["piece"] not in ("space", "moon", "line_burst", "column"): K_ = P.tool(k); k.M = keep @ K_.T(540, 1225) @ K_.S(.93) @ K_.T(-540, -1180)      # a little lower and smaller: clear of the words
    PIECES[n["piece"]]["draw"](C); k.M = keep
