"""test job: a chart that builds itself from real numbers on the narrator's words, upright 540x960"""
import json, copy, math, re
from xml.sax.saxutils import escape

ID = "chart_anim"; TITLE = "a chart animation from real numbers"
PROPERTIES = {"new": "chosen", "shared": True, "check": "all", "reading": "short"}
PREDICT = {"design": "form", "why": "Nothing is drawn and every number follows from the table and the words, so the worker should only decide (order, title, look, "
           "which bar on which word) and code should work out every pixel and second."}
W, H = 540, 960
STILLS = [1.0, 3.2, 5.5, 8.5, 10.6, 12.8]
LEFT, RIGHT, TOP, BOTTOM = 24, 516, 170, 770

SAID = ("India now has more people than any other country, one point four five billion. China is right behind. Then comes a cliff. "
        "The United States, in third place, has only 345 million. Indonesia, Pakistan, Nigeria and Brazil follow. And China alone outnumbers those five together.")
def _words(said, total):
    raw = []; t = 0.0
    for w in said.split():
        d = 0.10 + 0.05 * (12 if w == "345" else len(w.strip(".,"))); raw.append([w, t, t + d]); t += d + (0.35 if w[-1] == "." else 0.18 if w[-1] == "," else 0.02)
    k = total / raw[-1][2]
    return [(i + 1, w, round(a * k, 2), round(b * k, 2)) for i, (w, a, b) in enumerate(raw)]
WORDS = _words(SAID, 13.0)
END = 13.6
# people in thousands, UN World Population Prospects 2024, year 2024
DATA = {"brazil": ("Brazil", 211999), "china": ("China", 1419321), "india": ("India", 1450936), "indonesia": ("Indonesia", 283488), "nigeria": ("Nigeria", 232679),
        "pakistan": ("Pakistan", 251269), "united_states": ("United States", 345427)}
VALUE = {i: v / 1000 for i, (n, v) in DATA.items()}
ORDER = sorted(DATA, key=lambda i: -VALUE[i])
def _hits(word): return [w for w in WORDS if w[1].strip(".,").lower() == word]
FIRST = {i: _hits(DATA[i][0].split()[0].lower())[0] for i in DATA}
SPOKEN = {i: w[2] for i, w in FIRST.items()}
# the bars a sentence speaks about: (bar, second of its name, second by which the light must be off)
LIT = [("india", SPOKEN["india"], SPOKEN["china"]), ("china", SPOKEN["china"], SPOKEN["united_states"]), ("united_states", SPOKEN["united_states"], SPOKEN["indonesia"]), ("china", _hits("china")[1][2], END)]

INPUT = ("THE NARRATOR'S WORDS (number, word, second it starts - second it ends):\n" + "\n".join(f"{n} {w} {a:.2f}-{b:.2f}" for n, w, a, b in WORDS) +
f"\n\nThe video ends at {END:.2f} s.\n\nTHE NUMBERS (people in THOUSANDS, year 2024; United Nations, World Population Prospects 2024):\nid | country | thousands of people\n" +
"\n".join(f"{i} | {n} | {v:,}" for i, (n, v) in DATA.items()))
GOAL = ("Make the chart of one upright short (540 x 960 px, watched on a phone): seven lying bars that grow on the narrator's words, the number at the end of every bar, and a light that always sits on the bar "
        "the sentence is about. It is good when the cliff between the two giants and all the others hits the eye at once, nothing is crowded, every name and number can be read on a phone, and the title says the finding, not the subject.")
RULES = [
 "All seven countries are bars, each once, largest at the top, smallest at the bottom.",
 "`value` is millions of people with one decimal (1,234,567 thousand is 1234.6). A bar's width is value / axis_top x axis_px, right within 2 px; bars start at base_x, which is the zero. The axis (base_x to base_x + axis_px) lies in x 24 to 524.",
 "axis_top is a multiple of 100, at least the largest value and at most 1.25 times the largest value.",
 "ticks are 3 to 5 lines on round values (multiples of 100), the first at 0, none above axis_top, evenly spaced, x = base_x + value / axis_top x axis_px within 2 px, at least 60 px apart.",
 "Bars lie in y 170 to 770 (the title is above, the axis numbers and subtitles below). All have the same height h, 28 to 70 px, and the same distance from one to the next (within 2 px); at least 12 px are free between two bars. From the top of the first to the bottom of the last bar it is at least 440 px.",
 "Every bar has two labels, ids '<country id>_name' and '<country id>_value'. A name is written as in the table. A value is rounded: from 1000 million on in billions with two decimals and 'bn' ('2.35 bn'), below in whole millions with 'm' ('87 m').",
 "A label's x is its LEFT edge, y its MIDDLE; it is 0.55 x size x letters wide and `size` high; size is 18 to 28, all names one size, all values one size. Labels stay inside x 16 to 524 and touch no bar and no other label.",
 "A name stands either left of its bar (its right edge 4 to 24 px before base_x, its middle within 6 px of the bar's middle) or above it (its lower edge 2 to 14 px above the bar, its left edge within 12 px of base_x). A value stands right of its bar: left edge 4 to 16 px after the bar's end, middle within 6 px of the bar's middle.",
 "Colours are #rrggbb. On the background: ink at least 4.5 to 1, highlight at least 3 to 1, bar at least 1.5 to 1. bar and highlight must be clearly different (contrast between them at least 1.5 to 1).",
 "A bar starts to grow when its country is named for the first time (0.05 s before to 0.25 s after the word starts) and grows for 0.3 to 1.0 s.",
 "highlights (each with an id of its own) holds the four moments in which a sentence is about ONE country, in order: each lights that country's bar from the word that names it (0.05 s before to 0.25 s after the word starts), for at least 0.8 s, and is off again when the next country is named, or at the end of the video. The sentence that only lists four countries gets no light.",
 "The title has one or two lines (split with |) of at most 22 letters each and says the finding: it names India or China (or both), and any number in it is true.",
 "(eyes) The title is a finding one remembers, not a heading like 'Population 2024'."]
FORM = """{"title": text, a | splits it into two lines,
 "look": {"background": "#rrggbb", "ink": "#rrggbb" of all text, "bar": "#rrggbb" of a quiet bar, "highlight": "#rrggbb" of the lit bar},
 "chart": {"base_x": x px where every bar starts, "axis_px": length px of the whole axis, "axis_top": value in millions at the end of the axis},
 "ticks": [{"id": "t0", "value": millions, "x": px}],
 "bars": [{"id": country id, "value": millions with one decimal, "y": top edge px, "h": height px, "w": width px}],   (7 rows, from top to bottom)
 "labels": [{"id": "<country id>_name" or "<country id>_value", "text": text, "x": left edge px, "y": middle px, "size": letter size px}],   (14 rows)
 "times": [{"id": country id, "at": second the bar starts to grow, "grow": seconds it grows}],   (7 rows)
 "highlights": [{"id": "h1", "bar": country id, "from": second, "to": second}]}
The app draws the axis numbers under the lowest bar, the title above and the subtitles below."""
EXAMPLE = json.dumps({"title": "Berlin beats|Hamburg twice over", "look": {"background": "#14161c", "ink": "#ffffff", "bar": "#5a6374", "highlight": "#ffb020"},
 "chart": {"base_x": 130, "axis_px": 300, "axis_top": 4000}, "ticks": [{"id": "t0", "value": 0, "x": 130}, {"id": "t1", "value": 2000, "x": 280}, {"id": "t2", "value": 4000, "x": 430}],
 "bars": [{"id": "berlin", "value": 3685.3, "y": 180, "h": 60, "w": 276.4}, {"id": "hamburg", "value": 862.6, "y": 600, "h": 60, "w": 64.7}],
 "labels": [{"id": "berlin_name", "text": "Berlin", "x": 52, "y": 210, "size": 20}, {"id": "berlin_value", "text": "3.69 bn", "x": 414.4, "y": 210, "size": 20},
            {"id": "hamburg_name", "text": "Hamburg", "x": 41, "y": 630, "size": 20}, {"id": "hamburg_value", "text": "863 m", "x": 202.7, "y": 630, "size": 20}],
 "times": [{"id": "berlin", "at": 0.4, "grow": 0.7}, {"id": "hamburg", "at": 2.2, "grow": 0.5}],
 "highlights": [{"id": "h1", "bar": "berlin", "from": 0.4, "to": 2.1}, {"id": "h2", "bar": "hamburg", "from": 2.2, "to": 4.0}]})
LAYERS = [
 {"name": "scale", "keys": ["chart", "ticks", "bars"], "order": "Decide the axis and work out every bar and every tick in px; leave room for the names (left of the bars or above them) and for the numbers after the longest bar."},
 {"name": "words", "keys": ["title", "labels"], "order": "Write the title and the fourteen labels and place every label beside its bar."},
 {"name": "look", "keys": ["look"], "order": "Decide the four colours."},
 {"name": "timing", "keys": ["times", "highlights"], "order": "Decide from the narrator's words when every bar grows and which bar is lit from when to when."}]
STRONG = "scale"
TOP_PIECE = {"india", "china", "united_states"}
PIECES = [
 {"name": "top three", "order": "Make title, look, chart (base_x 180, axis_px 250, axis_top 1500), all ticks, all four highlights, and only the bars, labels and times of the three largest countries. Your bars are 48 px high; the first starts at y 190, each next one 82 px lower."},
 {"name": "other four", "order": "Leave ticks and highlights empty and make only the bars, labels and times of the four smallest countries, on the shared axis base_x 180, axis_px 250, axis_top 1500. Your bars are 48 px high; the first starts at y 436, each next one 82 px lower."}]

def _list(v): return [r for r in v if isinstance(r, dict)] if isinstance(v, list) else []
def _dict(v): return v if isinstance(v, dict) else {}
def join(parts):
    out = {}
    for p in parts.values():
        if not isinstance(p, dict): continue
        for k, v in p.items():
            if isinstance(v, list): out[k] = (out[k] if isinstance(out.get(k), list) else []) + v
            elif k not in out: out[k] = v
    return out
def _num(v):
    try:
        if isinstance(v, bool): return None
        f = float(v); return f if math.isfinite(f) else None
    except (TypeError, ValueError): return None
def _s(v): return v if isinstance(v, str) else "" if v is None else str(v)
def _hex(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) else None
def _lum(c):
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = [f(v / 255) for v in c]; return 0.2126 * r + 0.7152 * g + 0.0722 * b
def _contrast(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True); return (x + 0.05) / (y + 0.05)
def _hit(a, b, d=0.5): return a[0] + d < b[2] and b[0] + d < a[2] and a[1] + d < b[3] and b[1] + d < a[3]
def _value_text(i): return f"{VALUE[i]/1000:.2f} bn" if VALUE[i] >= 1000 else f"{VALUE[i]:.0f} m"
def _value_ok(i, s):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(bn|m)\s*", s.lower())
    if not m: return False
    if VALUE[i] >= 1000: return m[2] == "bn" and bool(re.fullmatch(r"\d\.\d\d", m[1])) and abs(float(m[1]) * 1000 - VALUE[i]) <= 5.5
    return m[2] == "m" and "." not in m[1] and abs(float(m[1]) - VALUE[i]) <= 0.6
NUMBER = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
def _title_numbers(title):
    """numbers written in digits that are not in the table: '' or the first wrong one"""
    for m in re.finditer(r"\d+(?:[.,]\d+)?", title):
        n = float(m[0].replace(",", ".")); near = [VALUE[i] / d for i in VALUE for d in (1, 1000)] + [2024]
        if n in (1, 2, 3, 4, 5, 7): continue      # places and counts: "No. 1", "2 giants", "the next 5"
        if not any(abs(n - v) <= max(0.051 if v < 10 else 5.1, 0) for v in near): return m[0]
    return ""

def check(result):
    F = []; r = result if isinstance(result, dict) else {}
    def bad(key, text, row=None):
        f = {"key": key, "text": text}
        if row: f["piece"] = "top three" if row in TOP_PIECE else "other four"
        F.append(f)
    # the scale
    c = _dict(r.get("chart")); base, px, top = (_num(c.get(k)) for k in ("base_x", "axis_px", "axis_top")); big = max(VALUE.values())
    scale = None
    if None in (base, px, top) or px <= 0 or top <= 0: bad("chart", "chart needs numbers for base_x, axis_px and axis_top")
    else:
        scale = lambda v: v / top * px
        if top < big or top > 1.25 * big or abs(top / 100 - round(top / 100)) > 1e-6: bad("chart", f"axis_top is {top:g}, it must be a multiple of 100 from {big:.0f} to {1.25*big:.0f}")
        if base < LEFT - 1 or base + px > RIGHT + 9: bad("chart", f"the axis runs from x {base:.0f} to {base+px:.0f}, allowed are 24 to 524")
    ticks = []
    for k in _list(r.get("ticks")):
        v, x = _num(k.get("value")), _num(k.get("x"))
        if v is None or x is None: bad("ticks", f"tick {_s(k.get('id'))[:12]} needs numbers for value and x"); continue
        ticks.append((v, x))
        if abs(v / 100 - round(v / 100)) > 1e-6: bad("ticks", f"the tick {v:g} is not a multiple of 100")
        if scale and abs(base + scale(v) - x) > 2.05: bad("ticks", f"the tick {v:g} stands at x {x:.1f}, right is {base+scale(v):.1f}")
        if top and v > top: bad("ticks", f"the tick {v:g} is above axis_top {top:g}")
    ticks.sort(); steps = [b[0] - a[0] for a, b in zip(ticks, ticks[1:])]
    if not 3 <= len(ticks) <= 5: bad("ticks", f"there are {len(ticks)} ticks, allowed are 3 to 5")
    elif ticks[0][0] != 0 or max(steps) - min(steps) > 1: bad("ticks", "the ticks must begin at 0 and be evenly spaced")
    elif min(b[1] - a[1] for a, b in zip(ticks, ticks[1:])) < 59: bad("ticks", "two ticks are closer than 60 px")
    # the bars
    rect = {}; order = []; val = {}
    for b in _list(r.get("bars")):
        i = _s(b.get("id")); n = [_num(b.get(k)) for k in ("value", "y", "h", "w")]
        if i not in DATA: bad("bars", f"the bar '{i[:20]}' is no country of the table"); continue
        if i in rect or i in order: bad("bars", f"the bar {i} is there twice", i); continue
        order.append(i)
        if None in n: bad("bars", f"the bar {i} needs numbers for value, y, h and w", i); continue
        v, y, h, w = n
        if abs(v - VALUE[i]) > 0.11: bad("bars", f"the value of {i} is {v:g}, the table gives {VALUE[i]:.1f} million", i)
        if scale and abs(w - scale(VALUE[i])) > 2.05: bad("bars", f"the bar {i} is {w:.1f} px wide, on this axis it must be {scale(VALUE[i]):.1f}", i)
        if y < TOP - 1 or y + h > BOTTOM + 1: bad("bars", f"the bar {i} lies at y {y:.0f} to {y+h:.0f}, allowed are 170 to 770", i)
        if not 27.5 <= h <= 70.5: bad("bars", f"the bar {i} is {h:.0f} px high, allowed are 28 to 70", i)
        rect[i] = (base if base is not None else 0, y, (base if base is not None else 0) + w, y + h)
    for i in DATA:
        if i not in order: bad("bars", f"the bar {i} is missing", i)
    down = sorted(rect, key=lambda i: rect[i][1])
    if len(down) == 7:
        if down != ORDER: k = next(n for n in range(7) if down[n] != ORDER[n]); bad("bars", f"the order is wrong: place {k+1} from the top is {down[k]}, by size it is {ORDER[k]}", down[k])
        hs = [rect[i][3] - rect[i][1] for i in down]; st = [rect[b][1] - rect[a][1] for a, b in zip(down, down[1:])]; free = min(rect[b][1] - rect[a][3] for a, b in zip(down, down[1:]))
        if max(hs) - min(hs) > 2.05: bad("bars", f"the bars are {min(hs):.0f} to {max(hs):.0f} px high, all must have one height")
        if max(st) - min(st) > 2.05: bad("bars", f"the distance from one bar to the next goes from {min(st):.0f} to {max(st):.0f} px, it must be the same")
        if free < 11.5: bad("bars", f"only {free:.0f} px are free between two bars, at least 12 are needed")
        span = rect[down[-1]][3] - rect[down[0]][1]
        if span < 439: bad("bars", f"the bars use only {span:.0f} px of the height, at least 440 are needed")
    # the labels
    lab = {}; sizes = {"name": {}, "value": {}}
    for l in _list(r.get("labels")):
        i = _s(l.get("id")); who, _, kind = i.rpartition("_"); t = _s(l.get("text")); x, y, z = (_num(l.get(k)) for k in ("x", "y", "size"))
        if who not in DATA or kind not in sizes: bad("labels", f"the label id '{i[:30]}' must be a country id and _name or _value"); continue
        if i in lab: bad("labels", f"the label {i} is there twice", who); continue
        lab[i] = None
        if None in (x, y, z): bad("labels", f"the label {i} needs numbers for x, y and size", who); continue
        if kind == "name" and t.strip().lower() not in (DATA[who][0].lower(), "usa" if who == "united_states" else ""): bad("labels", f"the label {i} says '{t[:24]}', the table says '{DATA[who][0]}'", who)
        if kind == "value" and not _value_ok(who, t): bad("labels", f"the label {i} says '{t[:24]}', which is not the rounded number of the table (two decimals and bn, or whole millions and m)", who)
        if not 17.5 <= z <= 28.5: bad("labels", f"the label {i} has size {z:g}, allowed are 18 to 28", who)
        sizes[kind][z] = i; q = lab[i] = (x, y - z / 2, x + 0.55 * z * len(t), y + z / 2)
        if q[0] < 15 or q[2] > 525: bad("labels", f"the label {i} leaves the picture: x {q[0]:.0f} to {q[2]:.0f}, allowed are 16 to 524", who)
        for b, k in rect.items():
            if _hit(q, k): bad("labels", f"the label {i} (x {q[0]:.0f} to {q[2]:.0f}, y {q[1]:.0f} to {q[3]:.0f}) lies on the bar {b}", who); break
        if who in rect:
            b = rect[who]; mid = abs(y - (b[1] + b[3]) / 2) <= 6.5
            if kind == "value" and not (mid and 3 <= q[0] - b[2] <= 17): bad("labels", f"the label {i} is not at the end of its bar: left edge {q[0]-b[2]:.0f} px after the end (allowed 4 to 16), middle {abs(y-(b[1]+b[3])/2):.0f} px off (allowed 6)", who)
            if kind == "name" and not (mid and 3 <= b[0] - q[2] <= 25) and not (1 <= b[1] - q[3] <= 15 and abs(q[0] - b[0]) <= 13):
                bad("labels", f"the label {i} is not beside its bar: its right edge is {b[0]-q[2]:.0f} px before base_x (allowed 4 to 24) with its middle {abs(y-(b[1]+b[3])/2):.0f} px off (allowed 6), and it is not just above the bar either", who)
    for i in DATA:
        for kind in sizes:
            if f"{i}_{kind}" not in lab: bad("labels", f"the label {i}_{kind} is missing", i)
    q = [(i, b) for i, b in lab.items() if b]
    for n, (i, a) in enumerate(q):
        for k, b in q[n + 1:]:
            if _hit(a, b): bad("labels", f"the labels {i} and {k} lie on each other", i.rpartition("_")[0])
    for kind, z in sizes.items():
        if len(z) > 1 and max(z) - min(z) > 0.6: bad("labels", f"the {kind}s have different sizes ({min(z):g} to {max(z):g}), they must have one size")
    # the look
    look = _dict(r.get("look")); col = {k: _hex(look.get(k)) for k in ("background", "ink", "bar", "highlight")}
    for k, v in col.items():
        if not v: bad("look", f"the colour {k} must be #rrggbb")
    if all(col.values()):
        for k, need in (("ink", 4.5), ("highlight", 3), ("bar", 1.5)):
            n = _contrast(col[k], col["background"])
            if n < need - 0.04: bad("look", f"the contrast of {k} on the background is {n:.1f} to 1, at least {need:g} is needed")
        n = _contrast(col["bar"], col["highlight"])
        if n < 1.46: bad("look", f"bar and highlight are too alike: contrast {n:.1f} to 1, at least 1.5 is needed")
    # the title
    title = _s(r.get("title")); lines = title.split("|")
    if not title.strip(): bad("title", "the title is missing")
    else:
        if len(lines) > 2 or any(len(l.strip()) > 22 for l in lines): bad("title", f"the title '{title[:60]}' needs one or two lines (split with |) of at most 22 letters each")
        if not re.search(r"\b(india|china)\b", title.lower()): bad("title", "the title does not name India or China, so it cannot say the finding")
        n = _title_numbers(title)
        if n: bad("title", f"the number {n} in the title is not a number of the table")
    # the times
    seen = {}
    for t in _list(r.get("times")):
        i, a, g = _s(t.get("id")), _num(t.get("at")), _num(t.get("grow"))
        if i not in DATA: bad("times", f"times has a row '{i[:20]}' that is no country"); continue
        if i in seen: bad("times", f"the time of {i} is there twice", i); continue
        seen[i] = 1
        if a is None or g is None: bad("times", f"the time of {i} needs numbers for at and grow", i); continue
        w = SPOKEN[i]
        if not w - 0.09 <= a <= w + 0.29: bad("times", f"the bar {i} starts to grow at {a:.2f} s, its word starts at {w:.2f} s (allowed {w-0.05:.2f} to {w+0.25:.2f})", i)
        if not 0.28 <= g <= 1.02: bad("times", f"the bar {i} grows for {g:.2f} s, allowed are 0.3 to 1.0", i)
    for i in DATA:
        if i not in seen: bad("times", f"the time of {i} is missing", i)
    # the light sits on the bar the sentence speaks about (the point)
    rows = _list(r.get("highlights"))
    if len(rows) != 4: bad("highlights", f"there are {len(rows)} highlights, four sentences are about one country")
    ids = [_s(h.get("id")) for h in rows]
    if len(set(ids)) != len(ids) or "" in ids: bad("highlights", "every highlight needs an id of its own")
    for h, (bar, word, off) in zip(rows, LIT):
        i, a, b = _s(h.get("bar")), _num(h.get("from")), _num(h.get("to")); name = _s(h.get("id"))[:12]
        if a is None or b is None: bad("highlights", f"the highlight {name} needs numbers for from and to"); continue
        if i != bar: bad("highlights", f"the highlight {name} lights {i[:20] or 'nothing'}, but the sentence at {word:.2f} s is about {bar}"); continue
        if not word - 0.09 <= a <= word + 0.29: bad("highlights", f"the highlight {name} on {bar} starts at {a:.2f} s, the word that names it starts at {word:.2f} s (allowed {word-0.05:.2f} to {word+0.25:.2f})")
        if b - a < 0.78: bad("highlights", f"the highlight {name} on {bar} lasts {b-a:.2f} s, at least 0.8 is needed")
        if b > off + 0.04: bad("highlights", f"the highlight {name} on {bar} is still on at {b:.2f} s, it must be off by {off:.2f} s")
    return F[:12]

# ---------- the design where the worker only decides
LOOKS = {"night gold": {"background": "#10141f", "ink": "#ffffff", "bar": "#4d5a75", "highlight": "#ffb52e"}, "paper red": {"background": "#f7f3ea", "ink": "#1c2130", "bar": "#b3b7c2", "highlight": "#c8321f"},
         "deep mint": {"background": "#0d2226", "ink": "#f2fffb", "bar": "#3f6269", "highlight": "#4fe3b0"}, "white blue": {"background": "#ffffff", "ink": "#151a26", "bar": "#b9c2d0", "highlight": "#1f5fd6"}}
CHOICE_FORM = """{"title": the finding, one or two lines split with |, at most 22 letters each, names India or China,
 "look": "night gold" | "paper red" | "deep mint" | "white blue"   (background and colour of the light),
 "names": "left" | "above"   (where the names stand at the bars),
 "bars": "thin" | "normal" | "thick",
 "growing": "quick" | "calm",
 "order": [the seven country ids from the top bar to the bottom bar],
 "named": [{"id": country id, "word": NUMBER of the word in the narrator's list that names it first}],   (7 rows)
 "lights": [{"bar": country id, "word": NUMBER of the word at which it lights up, "until": NUMBER of the word at which it goes off, or 0 for the end of the video}]}   (one row for every sentence that is about ONE country, in order)"""
CHOICE_EXAMPLE = json.dumps({"title": "Berlin beats|Hamburg twice over", "look": "night gold", "names": "left", "bars": "normal", "growing": "calm", "order": ["berlin", "hamburg"],
 "named": [{"id": "berlin", "word": 1}, {"id": "hamburg", "word": 9}], "lights": [{"bar": "berlin", "word": 1, "until": 9}, {"bar": "hamburg", "word": 9, "until": 0}]})
def build(choice):
    c = _dict(choice)
    for k, ok in (("look", LOOKS), ("names", ("left", "above")), ("bars", ("thin", "normal", "thick")), ("growing", ("quick", "calm"))):
        if not isinstance(c.get(k), str) or c[k] not in ok: raise ValueError(f"{k} must be one of {', '.join(ok)}")
    order = c.get("order")
    if not isinstance(order, list) or sorted(map(_s, order)) != sorted(DATA): raise ValueError(f"order must hold each of the seven ids once: {', '.join(DATA)}")
    def word(n, where, zero=False):
        n = _num(n)
        if zero and n == 0: return END
        if n is None or n != int(n) or not 1 <= n <= len(WORDS): raise ValueError(f"{where}: word must be a whole number from 1 to {len(WORDS)}")
        return WORDS[int(n) - 1][2]
    named = {_s(n.get("id")): n.get("word") for n in _list(c.get("named"))}
    if sorted(named) != sorted(DATA): raise ValueError("named must hold each of the seven ids once")
    lights = _list(c.get("lights"))
    if not lights or any(_s(l.get("bar")) not in DATA for l in lights): raise ValueError("lights needs rows with a country id as bar")
    above = c["names"] == "above"; size = 20 if not above else 22; top = 1500
    base = 30 if above else 182; vw = max(len(_value_text(i)) for i in DATA) * 0.55 * size; px = math.floor((520 - 8 - vw - base) / (max(VALUE.values()) / top))
    px = min(px, RIGHT - base)
    pitch = 82 if not above else 84; h = {"thin": 35, "normal": 44, "thick": 54}[c["bars"]] - (6 if above else 0); y0 = (186 if not above else 212) + (50 - h) / 2 * (not above)
    bars, labels = [], []
    for n, i in enumerate(order):
        y, w = round(y0 + n * pitch, 1), round(VALUE[i] / top * px, 1); mid = y + h / 2; name = DATA[i][0]
        bars.append({"id": i, "value": round(VALUE[i], 1), "y": y, "h": h, "w": w})
        labels.append({"id": i + "_name", "text": name, "x": base if above else round(base - 12 - 0.55 * size * len(name), 1), "y": round(y - 5 - size / 2, 1) if above else mid, "size": size})
        labels.append({"id": i + "_value", "text": _value_text(i), "x": round(base + w + 8, 1), "y": mid, "size": size})
    out = []
    for n, l in enumerate(lights):
        a = word(l.get("word"), f"lights row {n+1}"); b = word(l.get("until"), f"lights row {n+1}, until", True)
        if b <= a: raise ValueError(f"lights row {n+1}: until must be a later word than word")
        out.append({"id": f"h{n+1}", "bar": l["bar"], "from": a, "to": round(b - 0.02, 2)})
    return {"title": _s(c.get("title")), "look": dict(LOOKS[c["look"]]), "chart": {"base_x": base, "axis_px": px, "axis_top": top},
            "ticks": [{"id": f"t{k}", "value": k * 500, "x": round(base + k * 500 / top * px, 1)} for k in range(4)], "bars": bars, "labels": labels,
            "times": [{"id": i, "at": word(named[i], f"named {i}"), "grow": 0.4 if c["growing"] == "quick" else 0.8} for i in order], "highlights": out}

# ---------- picture
def _ease(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3
def _clean(s): return "".join(ch for ch in _s(s) if ch >= " " and not 0xD800 <= ord(ch) <= 0xDFFF and ch not in "\ufffe\uffff")
def _mix(a, b, u): return "#" + "".join(f"{round(x + (y - x) * u):02x}" for x, y in zip(_hex(a), _hex(b)))
def _tick(v): return "0" if v == 0 else f"{v/1000:g} bn" if v >= 1000 else f"{v:g} m"
def _subtitle(t, ink):
    groups = []; g = []
    for w in WORDS:
        g.append(w)
        if w[1][-1] in ".," or len(g) == 4: groups.append(g); g = []
    for i, g in enumerate(groups):
        end = groups[i + 1][0][2] if i + 1 < len(groups) else END + 1
        if g[0][2] <= t < end: return f'<text x="{W/2}" y="880" font-size="32" font-weight="700" text-anchor="middle" fill="{ink}">{escape(" ".join(w[1] for w in g))}</text>'
    return ""
def svg(result, t):
    r = _dict(result); look = _dict(r.get("look")); k = {n: look.get(n) if _hex(look.get(n)) else d for n, d in (("background", "#202020"), ("ink", "#ffffff"), ("bar", "#777777"), ("highlight", "#ffaa00"))}
    ink = k["ink"]; ch = _dict(r.get("chart")); base = _num(ch.get("base_x")) or 0
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial"><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="1" stop-color="#000000" stop-opacity="0.08"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="{k["background"]}"/><rect width="{W}" height="{H}" fill="url(#bg)"/>']
    for n, l in enumerate(_clean(r.get("title")).split("|")[:3]):
        o.append(f'<text x="{LEFT}" y="{72 + 46 * n}" font-size="40" font-weight="700" fill="{ink}">{escape(l.strip())}</text>')
    bars = [(b, *(_num(b.get(n)) for n in ("y", "h", "w"))) for b in _list(r.get("bars"))]; bars = [b for b in bars if None not in b[1:] and b[2] > 0 and b[3] > 0]
    if bars:
        y0, y1 = min(b[1] for b in bars) - 10, max(b[1] + b[2] for b in bars) + 10
        for q in _list(r.get("ticks")):
            v, x = _num(q.get("value")), _num(q.get("x"))
            if v is None or x is None: continue
            o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y0:.1f}" y2="{y1:.1f}" stroke="{ink}" stroke-width="{2 if v == 0 else 1}" opacity="{0.5 if v == 0 else 0.16}"/><text x="{x:.1f}" y="{y1+18:.1f}" font-size="16" text-anchor="middle" fill="{ink}" opacity="0.7">{_tick(v)}</text>')
    tm = {_s(x.get("id")): (_num(x.get("at")), _num(x.get("grow"))) for x in _list(r.get("times"))}
    hi = [(_s(h.get("bar")), _num(h.get("from")), _num(h.get("to"))) for h in _list(r.get("highlights"))]
    lab = {_s(l.get("id")): l for l in _list(r.get("labels"))}
    def label(i, op, weight):
        l = lab.get(i); x, y, z = (_num(l.get(n)) for n in ("x", "y", "size")) if l else (None,) * 3
        if None in (x, y, z) or op <= 0: return ""
        return f'<text x="{x:.1f}" y="{y+z*0.35:.1f}" font-size="{z:g}" font-weight="{weight}" fill="{ink}" opacity="{op:.2f}">{escape(_clean(l.get("text")))}</text>'
    for b, y, h, w in bars:
        i = _s(b.get("id")); at, grow = tm.get(i, (None, None))
        if at is None or t < at: continue
        lit = max([0.0] + [min(_ease((t - a) / 0.2), _ease((z + 0.2 - t) / 0.2)) for n, a, z in hi if n == i and a is not None and z is not None and a <= t <= z + 0.2])
        ww = w * _ease((t - at) / (grow or 0.5)); full = max(0.5, ww)
        o.append(f'<path d="M{base:.1f} {y:.1f} h{max(0, full-6):.1f} q{min(6,full):.1f} 0 {min(6,full):.1f} 6 v{max(0,h-12):.1f} q0 6 {-min(6,full):.1f} 6 h{-max(0, full-6):.1f} z" fill="{_mix(k["bar"], k["highlight"], lit)}"/>')
        o.append(label(i + "_name", _ease((t - at) / 0.25), 400) + label(i + "_value", _ease((t - at - (grow or 0.5) * 0.6) / 0.3), 700))
    o.append(_subtitle(t, ink)); return "".join(o) + "</svg>"
def text(result):
    r = _dict(result); L = {_s(l.get("id")): _s(l.get("text")) for l in _list(r.get("labels"))}; T = {_s(x.get("id")): x.get("at") for x in _list(r.get("times"))}
    return "\n".join([f"Title: {_s(r.get('title'))}", f"Axis from 0 to {_dict(r.get('chart')).get('axis_top')} million over {_dict(r.get('chart')).get('axis_px')} px", "Bars from top to bottom:"]
        + [f"- {L.get(_s(b.get('id'))+'_name', '(no name)')}: {L.get(_s(b.get('id'))+'_value', '(no number)')}, {b.get('w')} px wide, grows at {T.get(_s(b.get('id')))} s" for b in _list(r.get("bars"))]
        + ["The light: " + "; ".join(f"{_s(h.get('bar'))} from {h.get('from')} to {h.get('to')} s" for h in _list(r.get("highlights")))])

GOOD_CHOICE = {"title": "China alone beats|the next five", "look": "night gold", "names": "above", "bars": "normal", "growing": "calm", "order": ORDER,
 "named": [{"id": i, "word": FIRST[i][0]} for i in DATA],
 "lights": [{"bar": "india", "word": FIRST["india"][0], "until": FIRST["china"][0]}, {"bar": "china", "word": FIRST["china"][0], "until": FIRST["united_states"][0]},
            {"bar": "united_states", "word": FIRST["united_states"][0], "until": FIRST["indonesia"][0]}, {"bar": "china", "word": _hits("china")[1][0], "until": 0}]}
def _good():
    """by hand: names at the left, light paper"""
    base, px, top, h = 180, 252, 1500, 48; bars, labels = [], []
    for n, i in enumerate(ORDER):
        y, w = 190 + 82 * n, round(VALUE[i] / top * px, 1); name = DATA[i][0]
        bars.append({"id": i, "value": round(VALUE[i], 1), "y": y, "h": h, "w": w})
        labels += [{"id": i + "_name", "text": name, "x": round(base - 12 - 11 * len(name), 1), "y": y + 24, "size": 20}, {"id": i + "_value", "text": _value_text(i), "x": round(base + w + 8, 1), "y": y + 24, "size": 20}]
    return {"title": "India and China stand|far above the rest", "look": dict(LOOKS["paper red"]), "chart": {"base_x": base, "axis_px": px, "axis_top": top},
            "ticks": [{"id": f"t{k}", "value": 500 * k, "x": base + 84 * k} for k in range(4)], "bars": bars, "labels": labels,
            "times": [{"id": i, "at": SPOKEN[i], "grow": 0.7} for i in ORDER], "highlights": [{"id": f"h{n+1}", "bar": b, "from": a, "to": round(z - 0.05, 2)} for n, (b, a, z) in enumerate(LIT)]}
GOOD = _good()
def _row(r, table, i): return next((x for x in _list(_dict(r).get(table)) if x.get("id") == i), {})
def _but(f):
    g = copy.deepcopy(GOOD); f(g); return g
def _swap(g): a, b = _row(g, "bars", "nigeria"), _row(g, "bars", "pakistan"); a["y"], b["y"] = b["y"], a["y"]
BAD = [(_but(lambda g: _row(g, "bars", "united_states").update(w=90)), "on this axis it must be"),
       (_but(_swap), "order is wrong"),
       (_but(lambda g: _row(g, "labels", "china_value").update(text="1.32 bn")), "not the rounded number"),
       (_but(lambda g: _row(g, "highlights", "h4").update(bar="india")), "is about china"),
       (_but(lambda g: _row(g, "times", "brazil").update(at=1.0)), "its word starts"),
       (_but(lambda g: g["look"].update(ink="#c9c2b0")), "contrast of ink"),
       (_but(lambda g: g["chart"].update(axis_top=3000)), "axis_top"),
       (_but(lambda g: _row(g, "labels", "india_value").update(x=300)), "lies on the bar"),
       (_but(lambda g: g.update(title="Population in 2024")), "does not name"),
       (_but(lambda g: g["highlights"].pop()), "there are 3 highlights")]
def _pink(r):
    c = _hex(_dict(_dict(r).get("look")).get("highlight"))
    return bool(c) and c[0] >= 150 and c[2] >= 70 and c[1] <= min(c[0] - 60, c[2] + 20)
def _high(r):
    v = [_num(b.get("h")) or 0 for b in _list(_dict(r).get("bars"))]; return sum(v) / len(v) if v else 0
NOTES = [
 {"text": "Make the bars a little thicker, they look thin to me.", "may": lambda before: [f"bars[{i}].{k}" for i in DATA for k in ("h", "y")] + [f"labels[{i}_{k}].y" for i in DATA for k in ("name", "value")],
  "done": lambda b, a: _high(a) >= 1.05 * _high(b) > 0},
 {"text": "The colour of the lit bar should be a strong pink.", "may": ["look.highlight"], "done": lambda b, a: _pink(a) and _dict(a.get("look")).get("highlight") != _dict(b.get("look")).get("highlight")},
 {"text": "Write USA instead of United States.", "may": ["labels[united_states_name]"], "done": lambda b, a: _s(_row(a, "labels", "united_states_name").get("text")).strip() == "USA" != _s(_row(b, "labels", "united_states_name").get("text")).strip()}]
