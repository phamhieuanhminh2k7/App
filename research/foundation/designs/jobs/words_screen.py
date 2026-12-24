"""test job: words on screen (chosen, shares space and time, code checks part, short)"""
import json, math
from xml.sax.saxutils import escape
ID = "words_screen"; TITLE = "words on screen for 14 seconds of a narrator"
PROPERTIES = {"new": "chosen", "shared": True, "check": "part", "reading": "short"}
PREDICT = {"design": "form", "why": "the words share one frame and must fill it without touching: that is arithmetic, which code does for nothing; the worker should only decide screens, key words and acts"}
W, H = 540, 960
# the narrator's words with their seconds: the first 41 of research/night of roles/words D carried/times cold.json (estimated times)
_T = """You .1 .3|drop .3 .54|one .54 .73|seed .73 .97|in .97 1.13|the 1.13 1.32|dirt. 1.32 1.56|It 2.05 2.2|is 2.2 2.35|smaller 2.35 2.72|than 2.72 2.96|a 2.96 3.07|fingernail. 3.07 3.58|
Nothing 4.06 4.43|happens. 4.43 4.8|A 5.28 5.39|week 5.39 5.63|later, 5.63 5.92|still 6.13 6.42|nothing. 6.42 6.79|Under 7.27 7.56|the 7.56 7.75|ground, 7.75 8.08|one 8.3 8.5|root 8.5 8.74|goes 8.74 8.98|down. 8.98 9.22|
Then 9.7 9.94|a 9.94 10.05|shoot 10.05 10.33|breaks 10.33 10.66|through, 10.66 11.03|with 11.25 11.49|two 11.49 11.69|leaves. 11.69 12.02|After 12.5 12.78|a 12.78 12.89|year 12.89 13.13|it 13.13 13.29|reaches 13.29 13.66|your 13.66 13.9|knee. 13.9 14.14"""
WORDS = [(p.split()[0], float(p.split()[1]), float(p.split()[2])) for p in _T.replace("\n", "").split("|")]
N = len(WORDS); LENGTH = 15.4
def _w(n): return WORDS[n - 1][0]
def _s(n): return WORDS[n - 1][1]
def _bare(n): return _w(n).strip(".,:").lower()
SENT = {n for n in range(1, N + 1) if _w(n)[-1] == "."}
_CW = {'a': .56, 'b': .61, 'c': .56, 'd': .61, 'e': .56, 'f': .33, 'g': .61, 'h': .61, 'i': .28, 'j': .28, 'k': .56, 'l': .28, 'm': .89, 'n': .61, 'o': .61, 'p': .61, 'q': .61, 'r': .39, 's': .56, 't': .33, 'u': .61, 'v': .56, 'w': .78, 'x': .56, 'y': .56, 'z': .5,
 'A': .72, 'B': .72, 'C': .72, 'D': .72, 'E': .67, 'F': .61, 'G': .78, 'H': .72, 'I': .28, 'J': .56, 'K': .72, 'L': .61, 'M': .83, 'N': .72, 'O': .78, 'P': .67, 'Q': .78, 'R': .72, 'S': .67, 'T': .61, 'U': .72, 'V': .67, 'W': .94, 'X': .67, 'Y': .67, 'Z': .61, '.': .28, ',': .28}
def _show(n, case): return _w(n).upper() if case == "upper" else _w(n).lower() if case == "lower" else _w(n)
def _ww(n, case): return sum(_CW.get(c, .6) for c in _show(n, case))
def _lw(a, b, case): return sum(_ww(n, case) for n in range(a, b + 1)) + .28 * (b - a)
CASES = ["normal", "lower", "upper"]; ROLES = ["main", "key", "extra"]
MOVES = ["pop", "rise", "drop", "from left", "from right", "fade", "zoom", "type"]
ACTS = ["still", "grow", "shrink", "sink", "rise up", "shake", "stretch", "underline", "strike", "flood", "blink", "crack"]
X0, X1, Y0, Y1 = 30, 510, 60, 860
AREA = W * H
GROUND = {_bare(n) for n in range(1, N + 1)}
STILL_ = [n for n in range(1, N + 1) if _bare(n) == "nothing"]; ALIVE = [n for n in range(1, N + 1) if _bare(n) in ("root", "down", "shoot", "breaks", "through", "leaves", "year", "knee")]

INPUT = ("A narrator speaks for 14 seconds; the video is upright, 540 wide and 960 high, and ends at %.1f. There is no picture but the words. Every word: number, word, the second it begins, "
  "and its width at size 1 in normal / upper case (times the size = pixels).\n" % LENGTH
  + "\n".join(f"{n} {_w(n)} {_s(n):.2f} {_ww(n,'normal'):.2f}/{_ww(n,'upper'):.2f}" for n in range(1, N + 1))
  + "\nA space is 0.28 wide at size 1. (A line of two words at size 60: (first + 0.28 + second) x 60 pixels.) The font is Arial bold.")
GOAL = ("Turn these 14 seconds into WORDS ON SCREEN (kinetic type): the spoken words themselves are the picture. Each screen has one key word that is huge and DOES what it means, "
  "the small words serve it. Good means: bold, clearly built screens that differ from each other, filled but never crowded, an act that a viewer understands without sound, "
  "and the story felt: nothing, nothing, then something breaks out and grows.")
RULES = [
 "Every spoken word stands exactly once: the screens follow each other without a gap from word 1 to word %d, and the lines of a screen hold all its words, in order. A screen never runs over the end of a sentence (.). 7 to 11 screens, each with at most 8 words." % N,
 "Time: a word appears at its second minus the screen's `early` (0 to 0.45). In a line with show \"together\" all words appear with its first word, so its last word must begin at most 0.45 s after that moment. A screen is cleared when the first word of the next screen appears. Every word must be seen at least 0.5 s.",
 "No screen opens on a lone little word: if its first word has 3 letters or fewer, the second word must appear at most 0.15 s after it (put them in one line shown \"together\").",
 "A line is a box: its width is the sum of the word widths and spaces x size, its height is the size; x and y are the MIDDLE of the box. Boxes of one screen never overlap, and lie inside x %d to %d and y %d to %d." % (X0, X1, Y0, Y1),
 "Lines are read top to bottom: a later line lies lower than the one before, or beside it on the right.",
 "The key word stands alone in its line, and its size is at least 1.8 times every other size on that screen. No size under 28.",
 "All boxes of a screen together cover at least 13%% of the frame (%d square pixels)." % round(AREA * .13),
 "The same `move` never stands on three screens in a row, the same `act` never on two in a row; \"still\" at most once.",
 "Two to four colours: back, main, key, and extra if you want. Contrast against back: main at least 4.5, key and extra at least 3. The key word has the colour key, the other words main or extra.",
 "The point: \"nothing\" (%s) is a key word at least once, and so is at least one word of what then lives: %s." % (" or ".join(map(str, STILL_)), ", ".join(f"{_bare(n)} ({n})" for n in ALIVE)),
 "(eyes) The act shows the meaning of its key word. (eyes) Neighbouring screens are built differently: place, size, side.",
]
FORM = """One JSON object with three tables:
"screens": [{"id": "s1", "from": first word number, "to": last word number, "key": number of the key word, "early": seconds 0 to 0.45, "move": how its words come in, one of %s, "act": what the key word does right after it came, one of %s}, ...]
"lines": [{"id": "l1", "screen": id of its screen, "from": first word number, "to": last word number, "x": middle in pixels from the left, "y": middle in pixels from the top, "size": letter size in pixels, "case": "normal"|"lower"|"upper", "colour": "main"|"key"|"extra", "show": "by word"|"together"}, ...]
"colours": [{"id": "back"|"main"|"key"|"extra", "hex": "#RRGGBB"}, ...]
What the acts look like: grow = swells from half to full size; shrink = starts full, ends at 80%%; sink = slides down out of a slit into its place; rise up = pushes up into its place; shake = trembles; stretch = pulled wide from narrow; underline / strike = a line is drawn under / through it; flood = its colour fills the frame behind it for a moment; blink = goes off and on twice; crack = splits in two halves.""" % ("|".join(f'"{m}"' for m in MOVES), "|".join(f'"{a}"' for a in ACTS))
EXAMPLE = json.dumps({"screens": [{"id": "s1", "from": 1, "to": 4, "key": 4, "early": 0.1, "move": "rise", "act": "shake"}],
  "lines": [{"id": "l1", "screen": "s1", "from": 1, "to": 3, "x": 200, "y": 330, "size": 64, "case": "normal", "colour": "main", "show": "by word"}, {"id": "l2", "screen": "s1", "from": 4, "to": 4, "x": 270, "y": 450, "size": 150, "case": "upper", "colour": "key", "show": "by word"}],
  "colours": [{"id": "back", "hex": "#101820"}, {"id": "main", "hex": "#F4F1EA"}, {"id": "key", "hex": "#F2545B"}]})
LAYERS = [{"name": "screens", "keys": ["screens"], "order": "which words share a screen, the key word of each, how it comes in and what the key word does"},
          {"name": "layout", "keys": ["lines"], "order": "the lines of every screen: which words, where, how big, which case and colour"},
          {"name": "colours", "keys": ["colours"], "order": "the two to four colours of the whole video"}]
STRONG = "screens"
_CUT = 20
PIECES = [{"name": "first part", "order": f"make only the screens and lines for words 1 to {_CUT}, 3 to 5 screens; ids sa1, sa2, ... and la1, la2, ...; colours: back #14213D, main #FFFFFF, key #FCA311"},
          {"name": "second part", "order": f"make only the screens and lines for words {_CUT+1} to {N}, 4 to 6 screens; ids sb1, sb2, ... and lb1, lb2, ...; colours: back #14213D, main #FFFFFF, key #FCA311"}]
def join(parts):
    ps = [p for p in parts.values() if isinstance(p, dict)]
    out = {k: [r for p in ps for r in (p.get(k) if isinstance(p.get(k), list) else [])] for k in ("screens", "lines")}
    out["colours"] = next((p["colours"] for p in ps if p.get("colours")), []); return out

PALETTES = {"night": ("#14213D", "#FFFFFF", "#FCA311", "#9DB4D6"), "earth": ("#2B1D14", "#F6EBDD", "#8BD450", "#D9A066"), "paper": ("#F4EFE6", "#23201C", "#C8321F", "#7A6F60"),
            "forest": ("#0F2A1E", "#F1F7EC", "#A6E22E", "#7FB79A"), "sun": ("#FFD23F", "#1D1B16", "#B3261E", "#5B4A00"), "ink": ("#0B0B0F", "#F5F5F5", "#FF4D6D", "#8E9AAF")}
SIDES = ["left", "middle", "right"]; PLACES = ["high", "middle", "low"]
CHOICE_FORM = """One JSON object. Code works out every size, place and second; you only decide:
"screens": [{"to": number of the screen's last word, "key": number of its key word, "move": one of %s, "act": one of %s, "side": "left"|"middle"|"right" (where the small words stand), "place": "high"|"middle"|"low", "loud": "upper"|"lower" (case of the key word)}, ...]   7 to 11 screens in order; each begins after the last one ended
"palette": one of %s
Acts: grow, shrink, sink and rise up = slides down / pushes up into place, shake, stretch, underline, strike = a line through it, flood = its colour fills the frame for a moment, blink, crack = splits in two.
Best key words are short (up to 8 letters): they become huge.""" % ("|".join(f'"{m}"' for m in MOVES), "|".join(f'"{a}"' for a in ACTS), "|".join(f'"{p}"' for p in PALETTES))
CHOICE_EXAMPLE = json.dumps({"screens": [{"to": 4, "key": 4, "move": "rise", "act": "shake", "side": "left", "place": "middle", "loud": "upper"}, {"to": 9, "key": 7, "move": "pop", "act": "grow", "side": "right", "place": "low", "loud": "lower"}], "palette": "ink"})

def _num(v):
    if isinstance(v, bool): return None
    try: f = float(v)
    except (TypeError, ValueError): return None
    return f if math.isfinite(f) else None
def _int(v):
    f = _num(v); return int(f) if f is not None and f == int(f) else None
def _wrap(a, b, size):
    """words a..b in lines of this size, or None"""
    out = []
    while a <= b:
        e = a
        if _lw(a, a, "normal") * size > X1 - X0: return None
        while e < b and _lw(a, e + 1, "normal") * size <= X1 - X0: e += 1
        out.append((a, e)); a = e + 1
    return out
def build(choice):
    if not isinstance(choice, dict) or not isinstance(choice.get("screens"), list): raise ValueError('"screens" must be a list')
    if choice.get("palette") not in PALETTES if isinstance(choice.get("palette"), str) else True: raise ValueError('"palette" must be one of ' + ", ".join(PALETTES))
    if not 7 <= len(choice["screens"]) <= 11: raise ValueError(f'there are {len(choice["screens"])} screens, 7 to 11 are allowed')
    S, L, a = [], [], 1
    for i, c in enumerate(choice["screens"], 1):
        if not isinstance(c, dict): raise ValueError(f"screen {i} is not an object")
        b, k = _int(c.get("to")), _int(c.get("key"))
        if b is None or not a <= b <= N: raise ValueError(f'screen {i}: "to" is {c.get("to")}, it must be a word number from {a} to {N}')
        if k is None or not a <= k <= b: raise ValueError(f'screen {i}: the key word {c.get("key")} is not one of its words {a} to {b}')
        for f, ok in (("move", MOVES), ("act", ACTS), ("side", SIDES), ("place", PLACES), ("loud", ["upper", "lower"])):
            if c.get(f) not in ok: raise ValueError(f'screen {i}: "{f}" is {c.get(f)}, it must be one of ' + ", ".join(ok))
        if b - a + 1 > 8: raise ValueError(f"screen {i} has {b-a+1} words, 8 are allowed")
        case = c["loud"]; big = min(230, 476 / _ww(k, case)); found = None
        for step in range(40):                       # from the biggest small words downwards
            z = math.floor(big / 1.82) - step * 2
            if z < 28: break
            up, dn = _wrap(a, k - 1, z), _wrap(k + 1, b, z)
            if up is None or dn is None: continue
            tall = big + (len(up) + len(dn)) * z * 1.12 + 24
            area = _ww(k, case) * big * big + sum(_lw(p, q, "normal") for p, q in up + dn) * z * z
            if tall > Y1 - Y0 - 20: continue
            # fewer lines and lines that break where the voice breathes are worth smaller words, as long as the frame stays filled
            cost = step + 7 * (len(up) + len(dn)) + 6 * sum(_w(m)[-1] == "," for p, q in up + dn for m in range(p, q)) + (100 if area < AREA * .134 else 0)
            if found is None or cost < found[5]: found = (z, up, dn, tall, area, cost)
        if not found: raise ValueError(f"screen {i} does not fit the frame: fewer words or a shorter key word")
        z, up, dn, tall, area, _ = found
        if area < AREA * .131: raise ValueError(f'screen {i} ("{" ".join(_w(n) for n in range(a, b+1))}") is too empty with the key word "{_w(k)}" ({100*area/AREA:.0f}% of the frame, 13% needed): choose a shorter key word or give the screen more words')
        top = {"high": Y0 + 30, "middle": (Y0 + Y1 - tall) / 2, "low": Y1 - tall - 55}[c["place"]]; top = max(Y0 + 4, min(top, Y1 - tall - 4)); y = top
        def put(p, q, size, cs, col):
            nonlocal y
            w = _lw(p, q, cs) * size; x = 270 if col == "key" and w > 400 else {"left": X0 + 6 + w / 2, "middle": 270, "right": X1 - 6 - w / 2}[c["side"]]
            L.append({"id": f"l{len(L)+1}", "screen": f"s{i}", "from": p, "to": q, "x": round(max(X0 + w / 2 + 1, min(X1 - w / 2 - 1, x)), 1), "y": round(y + size / 2, 1), "size": round(size, 1), "case": cs, "colour": col, "show": "by word"})
        for p, q in up: put(p, q, z, "normal", "main"); y += z * 1.12
        y += 12 if up else 0; put(k, k, math.floor(big), case, "key"); y += big + 12
        for p, q in dn: put(p, q, z, "normal", "main"); y += z * 1.12
        S.append({"id": f"s{i}", "from": a, "to": b, "key": k, "early": 0.1, "move": c["move"], "act": c["act"]})
        a = b + 1
    if a <= N: raise ValueError(f"the words {a} to {N} are on no screen")
    for i, s in enumerate(S):                        # seconds: the word before the cut must stay 0.5 s
        if i: 
            room = _s(s["from"]) - _s(s["from"] - 1) + S[i-1]["early"] - 0.5
            if room < 0: raise ValueError(f'screen {i+1} begins too soon after word {s["from"]-1} "{_w(s["from"]-1)}": that word would be seen under 0.5 s; cut at a pause')
            s["early"] = round(math.floor(min(.15, room) * 100) / 100, 2)
        if len(_bare(s["from"])) <= 3:
            l = next(l for l in L if l["screen"] == s["id"]); gap = _s(s["from"] + 1) - _s(s["from"]) if s["to"] > s["from"] else 0
            if gap > .15:
                if l["to"] == l["from"]: raise ValueError(f'screen {i+1} would open on the lone little word "{_w(s["from"])}": do not make word {s["from"]} or {s["from"]+1} its key word')
                if _s(l["to"]) - _s(l["from"]) + s["early"] > .45: raise ValueError(f'screen {i+1} opens on the little word "{_w(s["from"])}" with a long first line: take a shorter key word nearer to its beginning')
                l["show"] = "together"
    r = {"screens": S, "lines": L, "colours": [{"id": i, "hex": h} for i, h in zip(("back", "main", "key", "extra"), PALETTES[choice["palette"]])]}
    f = [x["text"] for x in check(r)]
    if f: raise ValueError("; ".join(f[:4]))
    return r

def _rgb(h):
    h = str(h).strip().lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    try: return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) if len(h) == 6 else None
    except ValueError: return None
def _lum(c): return sum(k * ((v / 255 / 12.92) if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), c))
def _con(a, b): a, b = sorted((_lum(a), _lum(b)), reverse=True); return (a + .05) / (b + .05)
def _read(result):
    """clean rows: screens (dicts, in order) with their lines, only what can be read"""
    T = lambda k: [x for x in result.get(k) if isinstance(x, dict)] if isinstance(result, dict) and isinstance(result.get(k), list) else []
    S = []
    for r in T("screens"):
        a, b, k, e = _int(r.get("from")), _int(r.get("to")), _int(r.get("key")), _num(r.get("early"))
        if a and b and 1 <= a <= b <= N: S.append({"id": str(r.get("id")), "a": a, "b": b, "k": k, "e": e if e is not None and 0 <= e <= 2 else 0, "move": str(r.get("move")), "act": str(r.get("act")), "lines": []})
    S.sort(key=lambda s: s["a"])
    for r in T("lines"):
        a, b, x, y, z = _int(r.get("from")), _int(r.get("to")), _num(r.get("x")), _num(r.get("y")), _num(r.get("size"))
        s = next((s for s in S if s["id"] == str(r.get("screen"))), None)
        if s and a and b and 1 <= a <= b <= N and b - a < 12 and None not in (x, y, z) and 0 < z < 2000 and abs(x) < 5000 and abs(y) < 5000:
            cs = r.get("case") if r.get("case") in ("normal", "lower", "upper") else "normal"; w = _lw(a, b, cs) * z
            s["lines"].append({"id": str(r.get("id")), "a": a, "b": b, "x": x, "y": y, "z": z, "w": w, "case": cs, "col": str(r.get("colour")), "tog": r.get("show") == "together"})
    for s in S: s["lines"].sort(key=lambda l: l["a"])
    return S
def _at(s, l, n): return _s(l["a"] if l["tog"] else n) - s["e"]
def _open(s): return min([_at(s, l, n) for l in s["lines"] for n in range(l["a"], l["b"] + 1)] or [_s(s["a"]) - s["e"]])

def check(result):
    F = []
    def f(key, text, n=None):
        d = {"key": key, "text": text}
        if n is not None: d["piece"] = "first part" if n <= _CUT else "second part"
        F.append(d)
    if not isinstance(result, dict): return [{"key": "screens", "text": "the result is not one JSON object"}]
    raw = {}
    for k in ("screens", "lines", "colours"):
        v = result.get(k); raw[k] = []; seen = set()
        if not isinstance(v, list) or not v: f(k, f'the table "{k}" is missing, empty or not a list'); continue
        for r in v:
            if not isinstance(r, dict) or r.get("id") in (None, ""): f(k, f"{k}: a row is not an object with an id: {str(r)[:50]}"); continue
            if str(r["id"]) in seen: f(k, f'{k}: the id {r["id"]} stands twice')
            seen.add(str(r["id"])); raw[k].append(r)
    sid = {str(r["id"]) for r in raw["screens"]}
    for r in raw["screens"]:
        a, b, k, e = _int(r.get("from")), _int(r.get("to")), _int(r.get("key")), _num(r.get("early"))
        if a is None or b is None or not 1 <= a <= b <= N: f("screens", f'screen {r["id"]}: from {r.get("from")} to {r.get("to")} is no run of words between 1 and {N}'); continue
        if k is None or not a <= k <= b: f("screens", f'screen {r["id"]}: the key word {r.get("key")} is not one of its words {a} to {b}', a)
        if e is None or not 0 <= e <= .451: f("screens", f'screen {r["id"]}: early is {r.get("early")}, 0 to 0.45 is allowed', a)
        if r.get("move") not in MOVES: f("screens", f'screen {r["id"]}: the move "{r.get("move")}" is not in the list', a)
        if r.get("act") not in ACTS: f("screens", f'screen {r["id"]}: the act "{r.get("act")}" is not in the list', a)
    for r in raw["lines"]:
        a, b = _int(r.get("from")), _int(r.get("to"))
        if str(r.get("screen")) not in sid: f("lines", f'line {r["id"]}: there is no screen {r.get("screen")}')
        if a is None or b is None or not 1 <= a <= b <= N: f("lines", f'line {r["id"]}: from {r.get("from")} to {r.get("to")} is no run of words between 1 and {N}'); continue
        if None in (_num(r.get("x")), _num(r.get("y")), _num(r.get("size"))): f("lines", f'line {r["id"]}: x, y and size must be numbers', a)
        elif _num(r["size"]) < 27.9: f("lines", f'line {r["id"]}: size {r["size"]} is too small, 28 is the least', a)
        if r.get("case") not in CASES: f("lines", f'line {r["id"]}: the case "{r.get("case")}" is not normal, lower or upper', a)
        if r.get("colour") not in ROLES: f("lines", f'line {r["id"]}: the colour "{r.get("colour")}" is not main, key or extra', a)
        if r.get("show") not in ("by word", "together"): f("lines", f'line {r["id"]}: show "{r.get("show")}" is not "by word" or "together"', a)
    C = {}
    for r in raw["colours"]:
        i = str(r["id"]); C[i] = _rgb(r.get("hex"))
        if i not in ("back", "main", "key", "extra"): f("colours", f"colours: {i} is not back, main, key or extra")
        if C[i] is None: f("colours", f'colours: {i} "{r.get("hex")}" is no colour like #RRGGBB')
    for i in ("back", "main", "key"):
        if raw["colours"] and i not in C: f("colours", f"colours: the row {i} is missing")
    for i, need in (("main", 4.5), ("key", 3), ("extra", 3)):
        if C.get(i) and C.get("back") and _con(C[i], C["back"]) < need - .05: f("colours", f'colours: {i} against back has a contrast of {_con(C[i], C["back"]):.1f}, {need} is needed')
    if any(r.get("colour") == "extra" for r in raw["lines"]) and "extra" not in C: f("colours", "colours: a line uses extra, but the row extra is missing")
    S = _read(result); want = 1
    if S and not 7 <= len(S) <= 11: f("screens", f"there are {len(S)} screens, 7 to 11 are allowed")
    say = lambda s: f'screen {s["id"]} "' + " ".join(_w(n) for n in range(s["a"], s["b"] + 1))[:40] + '"'
    for s in S:
        if s["a"] != want: f("screens", f'{say(s)} begins at word {s["a"]}, but the next word due is {want}' + (f' "{_w(want)}"' if want <= N else "") + (": a word is missing" if s["a"] > want else ": a word stands twice"), min(s["a"], N))
        want = max(want, s["b"] + 1)
        if s["b"] - s["a"] + 1 > 8: f("screens", f'{say(s)} has {s["b"]-s["a"]+1} words, 8 are allowed', s["a"])
        for m in range(s["a"], s["b"]):
            if m in SENT: f("screens", f'{say(s)} runs over the end of a sentence after word {m} "{_w(m)}"', s["a"]); break
    if S and want <= N: f("screens", f"the words {want} to {N} are on no screen: words are missing", want)
    for i, s in enumerate(S):
        L = s["lines"]; a0 = s["a"]; due = a0
        for l in L:
            if l["a"] != due: f("lines", f'{say(s)}: line {l["id"]} begins at word {l["a"]}, but the next word due is {due}' + (" (a word is missing)" if l["a"] > due else " (a word stands twice)"), a0)
            due = max(due, l["b"] + 1)
        if due != s["b"] + 1: f("lines", f'{say(s)}: its lines end at word {due-1}, the screen at word {s["b"]}' + (" (a word is missing)" if due <= s["b"] else ""), a0)
        if not L: continue
        for l in L:
            t = f'line {l["id"]} "' + " ".join(_show(n, l["case"]) for n in range(l["a"], l["b"] + 1)) + '"'
            x0, x1, y0, y1 = l["x"] - l["w"] / 2, l["x"] + l["w"] / 2, l["y"] - l["z"] / 2, l["y"] + l["z"] / 2
            if x0 < X0 - 2 or x1 > X1 + 2: f("lines", f'{t} is {l["w"]:.0f} wide and goes from x {x0:.0f} to {x1:.0f}: outside the margins {X0} to {X1}', a0)
            if y0 < Y0 - 2 or y1 > Y1 + 2: f("lines", f'{t} goes from y {y0:.0f} to {y1:.0f}: outside the margins {Y0} to {Y1}', a0)
            if l["tog"] and _s(l["b"]) - _at(s, l, l["b"]) > .47: f("lines", f'{t} is shown together: word {l["b"]} "{_w(l["b"])}" appears {_s(l["b"])-_at(s, l, l["b"]):.2f} s before it is heard, 0.45 is allowed', a0)
        for p in range(len(L)):
            for q in range(p + 1, len(L)):
                A, B = L[p], L[q]; ox = (A["w"] + B["w"]) / 2 - abs(A["x"] - B["x"]); oy = (A["z"] + B["z"]) / 2 - abs(A["y"] - B["y"])
                if ox > 2 and oy > 2: f("lines", f'{say(s)}: the lines {A["id"]} and {B["id"]} overlap by {ox:.0f} x {oy:.0f} pixels', a0)
                elif q == p + 1 and B["y"] < A["y"] - 2 and not (oy > 2 and B["x"] > A["x"]): f("lines", f'{say(s)}: line {B["id"]} is read after {A["id"]} but stands above it', a0)
        kl = next((l for l in L if s["k"] and l["a"] <= s["k"] <= l["b"]), None)
        if kl:
            if kl["a"] != kl["b"]: f("lines", f'{say(s)}: the key word "{_w(s["k"])}" shares line {kl["id"]} with other words, it must stand alone', a0)
            o = max([l["z"] for l in L if l is not kl] or [0])
            if kl["z"] < 1.79 * o: f("lines", f'{say(s)}: the key word "{_w(s["k"])}" has size {kl["z"]:g}, only {kl["z"]/o:.2f} times the size {o:g} beside it; 1.8 times is needed', a0)
            if kl["col"] != "key": f("lines", f'{say(s)}: the key word\'s line {kl["id"]} has the colour {kl["col"]}, not key', a0)
        for l in L:
            if l is not kl and l["col"] == "key": f("lines", f'line {l["id"]} has the colour key, but holds no key word', a0)
        full = sum(l["w"] * l["z"] for l in L) / AREA
        if full < .1285: f("lines", f'{say(s)} is too empty: its boxes cover {100*full:.1f}% of the frame, 13% is needed', a0)
        end = _open(S[i + 1]) if i + 1 < len(S) else LENGTH
        for l in L:
            late = next((n for n in range(l["a"], l["b"] + 1) if end - _at(s, l, n) < .48), None)
            if late: f("screens", f'word {late} "{_w(late)}" on {say(s)} is seen only {end - _at(s, l, late):.2f} s before the next screen clears it, 0.5 s is needed', a0); break
        if len(_bare(a0)) <= 3 and s["b"] > a0:
            tt = {n: _at(s, l, n) for l in L for n in range(l["a"], l["b"] + 1)}
            if a0 in tt and a0 + 1 in tt and tt[a0 + 1] - tt[a0] > .16: f("lines", f'{say(s)} opens on the lone little word "{_w(a0)}" for {tt[a0+1]-tt[a0]:.2f} s, 0.15 is allowed: show its first line together', a0)
    for i in range(2, len(S)):
        if S[i]["move"] == S[i-1]["move"] == S[i-2]["move"]: f("screens", f'the move "{S[i]["move"]}" stands on three screens in a row, the third is {S[i]["id"]}', S[i]["a"])
    for i in range(1, len(S)):
        if S[i]["act"] == S[i-1]["act"]: f("screens", f'the act "{S[i]["act"]}" stands on two screens in a row: {S[i-1]["id"]} and {S[i]["id"]}', S[i]["a"])
    if sum(s["act"] == "still" for s in S) > 1: f("screens", 'the act "still" stands more than once')
    ks = {s["k"] for s in S}
    if S and not ks & set(STILL_): f("screens", 'the point is missing: "nothing" (%s) is never a key word' % " or ".join(map(str, STILL_)))
    if S and not ks & set(ALIVE): f("screens", "the point is missing: no word of what then lives (%s) is a key word" % ", ".join(f"{_bare(n)} {n}" for n in ALIVE))
    return F[:12]

def _rows(r, k): return [x for x in (r.get(k) or []) if isinstance(x, dict)] if isinstance(r, dict) and isinstance(r.get(k), list) else []
def _of(r, k, n): return next((x for x in _rows(r, k) if (_int(x.get("from")) or 999) <= n <= (_int(x.get("to")) or 0)), {})
def _last(r): return str(_of(r, "screens", N).get("id"))
def _hue(r):
    c = next((_rgb(x.get("hex")) for x in _rows(r, "colours") if x.get("id") == "key"), None)
    if not c or max(c) == min(c): return -1
    import colorsys; h, s, v = colorsys.rgb_to_hsv(*(q / 255 for q in c)); return h * 360 if s > .45 and v > .45 else -1
_BR = next(n for n in range(1, N + 1) if _bare(n) == "breaks")
NOTES = [
 {"text": 'On the very last screen the word "knee" should stand lower, nearer to where a knee is. Move only that word, about 40 pixels down.',
  "may": lambda b: [f'lines[{_of(b, "lines", N).get("id")}].y'], "done": lambda b, a: (_num(_of(a, "lines", N).get("y")) or 0) - (_num(_of(b, "lines", N).get("y")) or 0) >= 20},
 {"text": "I don't like the colour of the big words. Make them all violet, a light one that reads well.", "may": ["colours[key].hex"],
  "done": lambda b, a: 245 <= _hue(a) <= 310 or (_hue(a) == -1 and _hue(b) != -1 and _vio(a))},
 {"text": 'The big word on the screen where the shoot "breaks through" does something boring. Give it another act, one that feels like breaking out. Only that screen.',
  "may": lambda b: [f'screens[{_of(b, "screens", _BR).get("id")}].act'], "done": lambda b, a: _of(a, "screens", _BR).get("act") in ACTS and _of(a, "screens", _BR).get("act") != _of(b, "screens", _BR).get("act")},
]
def _vio(r):
    c = next((_rgb(x.get("hex")) for x in _rows(r, "colours") if x.get("id") == "key"), None)
    return bool(c) and c[2] >= c[1] + 30 and c[0] >= c[1] + 8 and c[2] > c[0]      # a pale violet counts too

STILLS = [1.62, 3.5, 4.9, 9.4, 11.0, 14.7]
def _ease(p): p = max(0, min(1, p)); return 1 - (1 - p) ** 3
def _back(p): p = max(0, min(1, p)) - 1; return 1 + 2.7 * p ** 3 + 1.7 * p ** 2
def svg(result, t):
    t = float(t); S = _read(result); C = {str(r.get("id")): _rgb(r.get("hex")) for r in _rows(result, "colours")}
    hx = lambda c: "#%02x%02x%02x" % tuple(int(max(0, min(255, v))) for v in c)
    back = C.get("back") or (20, 20, 24); main = C.get("main") or (240, 240, 240); key = C.get("key") or main; col = {"main": main, "key": key, "extra": C.get("extra") or main}
    soft = [v + (18 if _lum(back) < .4 else -14) for v in back]; deep = [v * .82 for v in back]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><radialGradient id="b" cx=".5" cy=".42" r=".8"><stop offset="0" stop-color="{hx(soft)}"/><stop offset="1" stop-color="{hx(deep)}"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#b)"/>']
    now = [s for s in S if _open(s) <= t]
    if now and t < LENGTH:
        s = now[-1]; inv = 0; body = []; tk = None
        for l in s["lines"]:
            if s["k"] and l["a"] <= s["k"] <= l["b"]: tk = _at(s, l, s["k"])
        if s["act"] == "flood" and tk is not None and t > tk + .1: inv = _ease((t - tk - .1) / .25) * (1 - _ease((t - tk - .75) / .3))
        if inv > .01: o.append(f'<circle cx="270" cy="480" r="{inv*640:.0f}" fill="{hx(key)}"/>')
        for l in s["lines"]:
            z = l["z"]; x = l["x"] - l["w"] / 2; base = .36 * z
            for n in range(l["a"], l["b"] + 1):
                word = _show(n, l["case"]); w = _ww(n, l["case"]) * z; cx = x + w / 2; x += w + .28 * z; ta = _at(s, l, n)
                if t < ta: continue
                p = (t - ta) / .22; e = _ease(p); dx = dy = 0; sc = 1.0; sx = 1.0; op = min(1, .25 + p); mv = s["move"]; isk = n == s["k"]; act = s["act"] if isk else ""; q = _ease((t - ta - .05) / .5); extra = ""; clip = ""
                if act in ("sink", "rise up", "grow", "stretch"): op = 1; mv = ""
                if mv == "pop": sc = .5 + .5 * _back(p)
                elif mv == "rise": dy = (1 - e) * 50
                elif mv == "drop": dy = -(1 - e) * 50
                elif mv == "from left": dx = -(1 - e) * 110
                elif mv == "from right": dx = (1 - e) * 110
                elif mv == "zoom": sc = 1.5 - .5 * e
                elif mv == "type": op = 1
                fill = hx(col.get(l["col"], main)) if inv < .5 else hx(back); u = (t - ta - .2)
                if act == "grow": sc = .5 + .5 * _back((t - ta) / .5)
                elif act == "shrink": sc *= 1 - .2 * _ease((t - ta - .2) / .5)
                elif act in ("sink", "rise up"): dy = (-1 if act == "sink" else 1) * (1 - q) * z; clip = f'c{n}'
                elif act == "shake" and 0 < u < .6: dx += 7 * math.sin(u * 60) * (1 - u / .6); dy += 3 * math.sin(u * 47) * (1 - u / .6)
                elif act == "stretch": sx = .35 + .65 * q
                elif act in ("underline", "strike") and u > 0:
                    yy = .455 * z if act == "underline" else .06 * z; extra = f'<rect x="{-w/2:.1f}" y="{yy:.1f}" width="{w*_ease(u/.35):.1f}" height="{max(4, z*.06):.1f}" fill="{hx(main)}"/>'
                elif act == "blink" and 0 < u < .6: op = 1 if int(u / .15) % 2 else .08
                txt = f'<text text-anchor="middle" y="{base:.1f}" font-size="{z:g}" fill="{fill}">{escape(word)}</text>'
                if act == "crack" and u > 0:
                    g = 5 * _ease(u / .15); h = z
                    body.append(f'<defs><clipPath id="u{n}"><path d="M{-w} {-h} H{w} V{-.05*h:.1f} L{.2*w:.1f} {.08*h:.1f} L{.05*w:.1f} {-.06*h:.1f} L{-.18*w:.1f} {.1*h:.1f} L{-w} {-.02*h:.1f} Z"/></clipPath><clipPath id="d{n}"><path d="M{-w} {h} H{w} V{-.05*h:.1f} L{.2*w:.1f} {.08*h:.1f} L{.05*w:.1f} {-.06*h:.1f} L{-.18*w:.1f} {.1*h:.1f} L{-w} {-.02*h:.1f} Z"/></clipPath></defs>')
                    txt = f'<g transform="translate({-g:.1f} {-g*.6:.1f}) rotate({-g*.3:.2f})"><g clip-path="url(#u{n})">{txt}</g></g><g transform="translate({g:.1f} {g*.6:.1f}) rotate({g*.2:.2f})"><g clip-path="url(#d{n})">{txt}</g></g>'
                inner = f'<g transform="translate({dx:.1f} {dy:.1f}) scale({sc*sx:.3f} {sc:.3f})">{txt}{extra}</g>'
                if clip:
                    body.append(f'<defs><clipPath id="{clip}"><rect x="{-w:.1f}" y="{-.5*z:.1f}" width="{2*w:.1f}" height="{1.04*z:.1f}"/></clipPath></defs>'); inner = f'<g clip-path="url(#{clip})">{inner}</g>'
                body.append(f'<g transform="translate({cx:.1f} {l["y"]:.1f})" opacity="{op:.2f}">{inner}</g>')
        o.append('<g font-family="Arial" font-weight="700">' + "".join(body) + "</g>")
    return "".join(o) + "</svg>"
def text(result):
    S = _read(result); L = ["Words on screen, screen by screen (frame 540 x 960; x y = middle of the line):"]
    for s in S:
        L.append(f'{max(0,_open(s)):5.2f} s  screen {s["id"]}: comes in "{s["move"]}", key word "{_w(s["k"]) if s["k"] and s["k"] <= N and s["k"] > 0 else s["k"]}" does "{s["act"]}"')
        for l in s["lines"]: L.append(f'         "{" ".join(_show(n, l["case"]) for n in range(l["a"], l["b"]+1))}" size {l["z"]:g} at {l["x"]:.0f},{l["y"]:.0f} {l["col"]}')
    L.append("colours: " + ", ".join(f'{r.get("id")} {r.get("hex")}' for r in _rows(result, "colours"))); return "\n".join(L)

# ---- one correct result by hand: from to key early move act, then its lines: from to align/x y size case show
_G = [(1, 7, 4, 0, "drop", "sink", [(1, 3, "l", 180, 70, "normal", 1), (4, 4, 270, 345, 176, "upper", 0), (5, 7, "r", 500, 86, "normal", 0)]),
      (8, 13, 10, .1, "pop", "shrink", [(8, 9, "l", 330, 62, "normal", 1), (10, 10, 270, 430, 124, "lower", 0), (11, 12, "l", 530, 64, "normal", 0), (13, 13, "l", 600, 66, "normal", 0)]),
      (14, 15, 14, .15, "fade", "still", [(14, 14, 270, 440, 122, "normal", 0), (15, 15, "r", 540, 66, "normal", 0)]),
      (16, 20, 20, .1, "type", "strike", [(16, 18, "l", 130, 64, "normal", 0), (19, 19, "l", 205, 64, "normal", 0), (20, 20, 270, 760, 116, "lower", 0)]),
      (21, 27, 27, .15, "from left", "sink", [(21, 23, "l", 120, 52, "normal", 0), (24, 26, "l", 196, 68, "normal", 0), (27, 27, 270, 740, 136, "upper", 0)]),
      (28, 32, 31, .15, "zoom", "crack", [(28, 30, "r", 340, 62, "normal", 0), (31, 31, 270, 450, 113, "upper", 0), (32, 32, "r", 560, 62, "normal", 0)]),
      (33, 35, 35, .1, "rise", "grow", [(33, 34, "l", 380, 76, "normal", 0), (35, 35, 270, 510, 140, "lower", 0)]),
      (36, 42, 42, .15, "rise", "rise up", [(36, 38, "l", 210, 80, "normal", 0), (39, 41, "l", 300, 60, "normal", 0), (42, 42, 270, 640, 186, "lower", 0)])]
def _hand():
    r = {"screens": [], "lines": [], "colours": [{"id": "back", "hex": "#1B2A22"}, {"id": "main", "hex": "#F3EFE2"}, {"id": "key", "hex": "#A8E05F"}]}
    for i, (a, b, k, e, mv, act, L) in enumerate(_G, 1):
        r["screens"].append({"id": f"s{i}", "from": a, "to": b, "key": k, "early": e, "move": mv, "act": act})
        for p, q, x, y, z, cs, tog in L:
            w = _lw(p, q, cs) * z
            if isinstance(x, str): x = round(36 + w / 2 if x == "l" else 504 - w / 2)
            r["lines"].append({"id": f"l{len(r['lines'])+1}", "screen": f"s{i}", "from": p, "to": q, "x": x, "y": y, "size": z, "case": cs, "colour": "key" if p <= k <= q else "main", "show": "together" if tog else "by word"})
    return r
GOOD = _hand()
def _bad(fn):
    g = json.loads(json.dumps(GOOD)); fn(g); return g
BAD = [(_bad(lambda g: g["lines"][1].update(y=250)), "overlap"),
       (_bad(lambda g: g["lines"][0].update(x=100)), "outside the margins"),
       (_bad(lambda g: g["lines"][1].update(size=100)), "1.8 times"),
       (_bad(lambda g: g["lines"].pop(2)), "missing"),
       (_bad(lambda g: g["lines"][7].update(size=60) or g["lines"][8].update(size=30)), "too empty"),
       (_bad(lambda g: g["lines"][0].update(show="by word")), "lone little word"),
       (_bad(lambda g: g["screens"][2].update(early=0) or g["screens"][3].update(early=.45)), "is seen only"),
       (_bad(lambda g: [l.update(show="together") for l in g["lines"]]), "before it is heard"),
       (_bad(lambda g: [g["screens"][i].update(move="pop") for i in (1, 2, 3)]), "three screens in a row"),
       (_bad(lambda g: g["colours"][2].update(hex="#2F4038")), "contrast"),
       (_bad(lambda g: g["screens"][5].update(act="sink")), "two screens in a row")]
GOOD_CHOICE = {"palette": "night", "screens": [
  {"to": 7, "key": 4, "move": "drop", "act": "sink", "side": "left", "place": "high", "loud": "upper"},
  {"to": 13, "key": 10, "move": "pop", "act": "shrink", "side": "right", "place": "middle", "loud": "lower"},
  {"to": 15, "key": 14, "move": "fade", "act": "still", "side": "middle", "place": "middle", "loud": "lower"},
  {"to": 20, "key": 20, "move": "type", "act": "strike", "side": "left", "place": "low", "loud": "lower"},
  {"to": 27, "key": 27, "move": "from left", "act": "sink", "side": "left", "place": "low", "loud": "upper"},
  {"to": 32, "key": 31, "move": "zoom", "act": "crack", "side": "right", "place": "middle", "loud": "upper"},
  {"to": 35, "key": 35, "move": "rise", "act": "grow", "side": "middle", "place": "high", "loud": "lower"},
  {"to": 42, "key": 42, "move": "rise", "act": "rise up", "side": "left", "place": "low", "loud": "lower"}]}
