# geometry, word times, frame(t) and the checks. Positions live only here.
import json, re, math
ITEMS = "tri right_angle label_a label_b label_c sq_a cells_a num_9 sq_b cells_b num_16 sq_c cells_c num_25 eq_numbers eq_letters".split()
NUMWORD = {"num_9": "nine", "num_16": "sixteen", "num_25": "twenty-five"}
NEEDS = {"right_angle": ["tri"], "label_a": ["tri"], "label_b": ["tri"], "label_c": ["tri"],
         "sq_a": ["tri"], "sq_b": ["tri"], "sq_c": ["tri"], "cells_a": ["sq_a"], "cells_b": ["sq_b"], "cells_c": ["sq_c"],
         "num_9": ["cells_a"], "num_16": ["cells_b"], "num_25": ["cells_c"],
         "eq_numbers": ["num_9", "num_16", "num_25"], "eq_letters": ["tri"]}
W, H, U, OX, OY, STRIP = 1080, 1920, 90, 360, 930, 1620
def P(x, y): return (OX + x * U, OY + y * U)
def lerp(p, q, f): return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
def poly(*v): return [(v[i], v[(i + 1) % len(v)]) for i in range(len(v))]
def grid(o, ex, ey, n):
    s = []
    for i in range(1, n):
        for d, e in ((ex, ey), (ey, ex)):
            a = (o[0] + d[0] * i, o[1] + d[1] * i); s.append((P(*a), P(a[0] + e[0] * n, a[1] + e[1] * n)))
    return s
STROKES = {
 "tri": poly(P(0, 0), P(0, -3), P(4, 0)),
 "right_angle": [(P(0, -.35), P(.35, -.35)), (P(.35, -.35), P(.35, 0))],
 "sq_a": poly(P(0, 0), P(0, -3), P(-3, -3), P(-3, 0)),
 "sq_b": poly(P(0, 0), P(4, 0), P(4, 4), P(0, 4)),
 "sq_c": poly(P(0, -3), P(4, 0), P(7, -4), P(3, -7)),
 "cells_a": grid((-3, -3), (1, 0), (0, 1), 3),
 "cells_b": grid((0, 0), (1, 0), (0, 1), 4),
 "cells_c": grid((0, -3), (.8, .6), (.6, -.8), 5),
}
# text: centre x, centre y, size, text
TEXT = {"label_a": (*P(.75, -1.7), 40, "a = 3"), "label_b": (*P(1.8, -.3), 40, "b = 4"), "label_c": (*P(1.6, -1.0), 40, "c = 5"),
        "num_9": (*P(-1.5, -3.5), 80, "9"), "num_16": (*P(2, 4.6), 80, "16"), "num_25": (*P(6.2, -6.4), 80, "25"),
        "eq_numbers": (540, 1455, 80, "9 + 16 = 25"), "eq_letters": (540, 1560, 80, "a² + b² = c²")}
def box(i):
    if i in TEXT:
        x, y, s, t = TEXT[i]; w = .58 * s * len(t); return (x - w / 2, y - s * .5, x + w / 2, y + s * .5)
    xs = [p[0] for st in STROKES[i] for p in st]; ys = [p[1] for st in STROKES[i] for p in st]
    return (min(xs), min(ys), max(xs), max(ys))
def norm(w): return re.sub(r"[^a-z0-9\-]", "", str(w).lower())
def word_times(line):
    ws = line["text"].split(); tot = sum(len(w) + 1 for w in ws); t = line["start"]; out = []
    for w in ws:
        out.append((norm(w), round(t, 2))); t += (len(w) + 1) / tot * (line["end"] - line["start"])
    return out
def find_word(line, word):
    for w, t in word_times(line):
        if w == norm(word): return t
def draw_start(r, L):
    if r.get("word"): return find_word(L[r["line"]], r["word"])
    return r.get("at")

def frame(t, draw, accent, L):
    """SVG elements on the board at second t; nothing is ever removed."""
    out = []
    for r in draw:
        s = draw_start(r, L)
        if s is None or t < s: continue
        f = min(1, (t - s) / r["dur"]); i = r["item"]
        if i in TEXT:
            x, y, size, txt = TEXT[i]
            out.append(f'<text data-i="{i}" x="{x:.0f}" y="{y:.0f}" font-size="{size}" data-reveal="{f:.2f}" text-anchor="middle">{txt}</text>')
        else:
            n = len(STROKES[i]) * f
            for k, (p, q) in enumerate(STROKES[i]):
                g = max(0, min(1, n - k))
                if g > 0:
                    e = lerp(p, q, g); out.append(f'<line data-i="{i}" x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{e[0]:.0f}" y2="{e[1]:.0f}"/>')
    for r in accent:
        s = find_word(L[r["line"]], r["word"])
        if s is not None and s <= t < s + r["dur"]:
            b = box(r["item"]); out.append(f'<rect data-fx="{r["effect"]}" x="{b[0]:.0f}" y="{b[1]:.0f}" width="{b[2]-b[0]:.0f}" height="{b[3]-b[1]:.0f}"/>')
    return out

def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def check_words(d):
    F = []
    def bad(s): F.append(("words", s))
    ls = d.get("lines") if isinstance(d, dict) else None
    if not isinstance(ls, list) or [l.get("id") for l in ls] != ["L1", "L2", "L3", "L4", "L5"]:
        bad("need exactly the five lines L1 to L5 in order"); return F
    prev = 0; shown = []
    for l in ls:
        i = l["id"]
        if not (num(l.get("start")) and num(l.get("end")) and isinstance(l.get("text"), str) and isinstance(l.get("shows"), list)):
            bad(f"{i}: needs start, end (numbers), text, shows"); return F
        if l["start"] < prev - .001 or l["end"] <= l["start"]: bad(f"{i}: start {l['start']} overlaps the line before or end is not after start")
        prev = l["end"]; n = len(l["text"].split()); dur = l["end"] - l["start"]
        if dur > 0 and n / dur > 3.0: bad(f"{i}: {n} words in {dur:.1f} s is {n/dur:.1f} words a second, most 3.0")
        if re.search(r"\d", l["text"]): bad(f"{i}: has digits, write numbers as words")
        shown += l["shows"]
    if prev > 20: bad(f"last line ends at {prev}, most 19.5")
    elif prev > 19.5: bad(f"last line ends at {prev}, most 19.5")
    for it in ITEMS:
        if shown.count(it) != 1: bad(f"item {it} is in {shown.count(it)} 'shows' lists, must be in exactly one")
    for x in shown:
        if x not in ITEMS: bad(f"'{x}' is not an item name")
    where = {x: k for k, l in enumerate(ls) for x in l["shows"]}
    for it, need in NEEDS.items():
        for n_ in need:
            if it in where and n_ in where and where[n_] > where[it]: bad(f"{it} is in an earlier line than {n_}, which it needs")
    for it, w in NUMWORD.items():
        if it in where and w not in [x for x, _ in word_times(ls[where[it]])]:
            bad(f"the line that shows {it} (L{where[it]+1}) must say the word '{w}'")
    return F

def check_draw(d, words):
    F = []
    def bad(s): F.append(("drawing", s))
    L = {l["id"]: l for l in words["lines"]}
    rows = d.get("rows") if isinstance(d, dict) else None
    if not isinstance(rows, list): bad("need a list 'rows'"); return F
    names = [r.get("item") for r in rows]
    for it in ITEMS:
        if names.count(it) != 1: bad(f"item {it} has {names.count(it)} rows, must have exactly one")
    good = []
    for r in rows:
        it = r.get("item")
        if it not in ITEMS: bad(f"'{it}' is not an item name"); continue
        if r.get("line") not in L: bad(f"{it}: line must be L1 to L5"); continue
        if it not in L[r["line"]]["shows"]: bad(f"{it}: the narration shows it in another line than {r['line']}")
        if not num(r.get("dur")) or not .2 <= r["dur"] <= (4.0 if it.startswith("eq_") else 2.0): bad(f"{it}: dur must be 0.2 to 2.0 seconds (eq_ items up to 4.0)"); continue
        if it in NUMWORD and norm(r.get("word")) != NUMWORD[it]: bad(f"{it}: must have word '{NUMWORD[it]}'")
        s = draw_start(r, L)
        if not num(s):
            bad(f"{it}: word '{r.get('word')}' is not in {r['line']}" if r.get("word") else f"{it}: needs a word or a number 'at'"); continue
        l = L[r["line"]]
        if not l["start"] - .01 <= s <= l["end"]: bad(f"{it}: starts at {s}, outside {r['line']} ({l['start']} to {l['end']})")
        if s + r["dur"] > 20.001: bad(f"{it}: ends at {s+r['dur']:.2f}, after 20.0")
        good.append((s, s + r["dur"], it))
    good.sort()
    for (s0, e0, a), (s1, e1, b) in zip(good, good[1:]):
        if s1 < e0 - .02: bad(f"one hand: {b} starts at {s1:.2f} while {a} is drawn until {e0:.2f}")
    end = {i: e for _, e, i in good}; start = {i: s for s, _, i in good}
    for it, need in NEEDS.items():
        for n_ in need:
            if it in start and n_ in end and start[it] < end[n_] - .02: bad(f"{it} starts at {start[it]:.2f} before {n_} is finished at {end[n_]:.2f}")
    return F

def check_accent(d, words, draw):
    F = []
    def bad(s): F.append(("accent", s))
    L = {l["id"]: l for l in words["lines"]}
    rows = d.get("rows") if isinstance(d, dict) else None
    if not isinstance(rows, list) or not 3 <= len(rows) <= 10: bad("need 3 to 10 rows"); return F
    end = {r["item"]: draw_start(r, L) + r["dur"] for r in draw["rows"]}
    spans = []
    for k, r in enumerate(rows):
        tag = f"row {k+1} ({r.get('item')} on '{r.get('word')}')"
        if r.get("item") not in ITEMS or r.get("line") not in L or r.get("effect") not in ("glow", "fill", "pulse"): bad(tag + ": item, line or effect not allowed"); continue
        s = find_word(L[r["line"]], r.get("word"))
        if s is None: bad(tag + f": the word is not in {r['line']}"); continue
        if not num(r.get("dur")) or not .3 <= r["dur"] <= 2.0: bad(tag + ": dur 0.3 to 2.0"); continue
        if r["item"] not in end or s < end[r["item"]] - .02: bad(tag + f": starts at {s:.2f} but the item is only finished at {end.get(r['item'], 99):.2f}")
        if s + r["dur"] > 20.001: bad(tag + ": ends after 20.0")
    return F

def check_picture(words, draw, accent):
    """steps through the whole video"""
    F = []; L = {l["id"]: l for l in words["lines"]}; seen = set(); first = {}
    for k in range(201):
        t = k / 10; els = frame(t, draw["rows"], accent["rows"], L)
        if any("nan" in e for e in els): F.append(("code", f"NaN at {t}"))
        now = {re.search(r'data-i="(\w+)"', e)[1] for e in els if "data-i" in e}
        if seen - now: F.append(("code", f"erased at {t}: {seen - now}"))
        for i in now - seen: first[i] = t
        seen |= now
    for i in ITEMS:
        if i not in seen: F.append(("drawing", f"{i} never appears"))
        else:
            b = box(i)
            if b[0] < 20 or b[2] > W - 20 or b[1] < 20 or b[3] > STRIP: F.append(("code", f"{i} leaves the board: {[round(v) for v in b]}"))
    tx = list(TEXT)
    for n, a in enumerate(tx):
        for b in tx[n + 1:]:
            A, B = box(a), box(b)
            if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]: F.append(("code", f"texts {a} and {b} overlap"))
    for l in words["lines"]:
        if not any(r["line"] == l["id"] for r in draw["rows"] + accent["rows"]): F.append(("drawing", f"{l['id']}: nothing changes during the line"))
    return F

def svg(t, draw, accent, L):
    """the chalk look (added after the runs): green board, chalk strokes, text uncovered left to right"""
    body = []
    for e in frame(t, draw, accent, L):
        if e.startswith("<line"):
            body.append(e.replace("/>", ' stroke="#F2F0E6" stroke-width="7" stroke-linecap="round"/>'))
        elif e.startswith("<text"):
            i = re.search(r'data-i="(\w+)"', e)[1]; f = float(re.search(r'data-reveal="([\d.]+)"', e)[1]); b = box(i)
            body.append(f'<clipPath id="c_{i}"><rect x="{b[0]:.0f}" y="{b[1]-20:.0f}" width="{(b[2]-b[0])*f:.0f}" height="{b[3]-b[1]+40:.0f}"/></clipPath>'
                        + e.replace("<text", f'<text clip-path="url(#c_{i})" fill="#F2F0E6" font-family="Comic Sans MS, cursive"'))
        else:
            body.append(e.replace("/>", ' fill="#F5D76E" fill-opacity="0.3"/>'))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#2E5B3E"/>' + "".join(body) + "</svg>"
