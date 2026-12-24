"""Motion of ready objects: 8 finished pictures move, stop, grow and leave through 10 s of narration."""
import json, math
ID = "ready_motion"; TITLE = "motion of ready objects through 10 seconds of narration"
PROPERTIES = {"new": "chosen", "shared": True, "check": "all", "reading": "short"}
PREDICT = {"design": "form", "why": "Nothing new is drawn; the hard part is arithmetic (boxes that must not touch while they move, speeds, "
           "seconds), and that is what code does without a fault. Pieces share one screen, so workers side by side should collide."}
W, H = 540, 960
STILLS = [1.2, 2.5, 4.6, 6.6, 7.8, 9.4]
SIZE = {"mia": (120, 220), "phone": (110, 200), "coin": (90, 90), "shop": (220, 200), "box": (110, 100), "truck": (200, 120),
        "house": (220, 210), "star": (100, 100), "heart": (100, 100), "clock": (100, 100)}
SIGNS = ("star", "heart", "clock"); NEEDED = ("mia", "phone", "coin", "shop", "box", "truck", "house")
COL = {"red": "#e5484d", "orange": "#f2872f", "yellow": "#f5bd2b", "green": "#3fa66a", "blue": "#3b7de0", "purple": "#7d5bd6", "pink": "#e86aa0", "teal": "#1fa3a3"}
LINES = [(0.1, 1.9, "Mia taps her phone once."), (2.1, 3.9, "One coin flies into the shop."), (4.2, 5.9, "A box drops into the truck."),
         (6.2, 8.0, "The truck drives to her house."), (8.2, 9.5, "And Mia gets her box.")]
WORDS = """line 1: Mia 0.1-0.4, taps 0.4-0.7, her 0.7-0.9, phone 1.0-1.5, once 1.5-1.9
line 2: One 2.1-2.3, coin 2.3-2.7, flies 2.8-3.1, into 3.1-3.3, the 3.3-3.4, shop 3.4-3.9
line 3: A 4.2-4.4, box 4.4-4.8, drops 4.9-5.2, into 5.2-5.4, the 5.4-5.5, truck 5.5-5.9
line 4: The 6.2-6.4, truck 6.4-6.8, drives 6.9-7.2, to 7.2-7.3, her 7.3-7.5, house 7.5-8.0
line 5: And 8.2-8.4, Mia 8.4-8.7, gets 8.7-8.9, her 8.9-9.1, box 9.1-9.5"""
HERO = [("phone", 1.0, 1.5), ("coin", 2.3, 2.7), ("box", 4.4, 4.8), ("truck", 6.4, 6.8), ("box", 9.1, 9.5)]
TOUCH = [("coin", "phone", 1.5, 2.5), ("coin", "shop", 2.8, 4.1), ("box", "truck", 4.8, 6.1), ("box", "truck", 8.0, 9.0)]
X0, X1, Y0, Y1 = 20, 520, 40, 780
INPUT = f"""THE VIDEO: upright, 540 wide and 960 high, 10.0 seconds. x grows to the right, y grows DOWN. Subtitles stand below y = 780.
THE NARRATION with the seconds of every word:
{WORDS}
THE FINISHED OBJECTS (nobody draws; you only place and move them). Width x height in px at scale 1:
""" + "\n".join(f"{n}: {w} x {h}" for n, (w, h) in SIZE.items()) + """
star, heart and clock are closing signs: one of them is used, at the end.
HOW THE PLAYER WORKS: a "show" is one stay of an object in the picture. It fades in at `from` and is gone at `until`; it may come back
later as another show. x, y of a key is the MIDDLE of the object; at scale s it is width*s wide and height*s high. Between two keys the
player goes smoothly from the one to the next; after the last key of a show the object stands still until `until`.
The truck's front points by itself to the side it travels to.
WHO MAY TOUCH WHOM, AND WHEN (everything else never touches):
coin and phone from 1.5 to 2.5 (the coin comes out of the phone); coin and shop from 2.8 to 4.1 (it goes in);
box and truck from 4.8 to 6.1 (it drops in); box and truck from 8.0 to 9.0 (it comes out again)."""
GOAL = """Tell this small story with the finished objects so that somebody without sound understands it: a tap, a coin into the shop, a box into the truck,
the truck to the house, the box at Mia's side. It is for a short on a phone. GOOD means: the eye always knows where to look, because the thing
being spoken about is large and in the middle while the others wait smaller at the side; things move when their word is said and rest otherwise; the picture is calm, filled and never crowded."""
RULES = [
 "All seven of mia, phone, coin, shop, box, truck, house are shown at least once, and exactly ONE closing sign (star, heart or clock), whose show begins at 8.2 or later and lasts at least 0.8 s. Every object used has one row in things.",
 "Colours come from: red, orange, yellow, green, blue, purple, pink, teal. Shop, truck and house have three different colours.",
 "A show lies between 0 and 10, lasts at least 0.8 s and has 1 to 5 keys. Its first key is at the second of `from`; all its keys lie between from and until, at least 0.2 s apart. Two shows of the same object never run at the same time.",
 "Scale is from 0.5 to 1.8 (only the coin may go up to 2.4).",
 "Every object is whole inside x 20 to 520 and y 40 to 780 at every moment.",
 "No two objects touch or cover each other at any moment, also while they move, except the pairs and seconds in the list of the input.",
 "While its word is spoken the thing spoken about is the hero: phone 1.0-1.5, coin 2.3-2.7, box 4.4-4.8, truck 6.4-6.8, box 9.1-9.5. During all that time its middle is at x 180 to 360 and y 260 to 540, and its scale is larger than the scale of every other object in the picture.",
 "Going in: the coin's show ends between 3.4 and 4.1 with the coin's middle inside the shop. The first box show ends between 5.4 and 6.1 with its middle inside the truck. The last box show begins between 8.0 and 8.6 with its middle inside the truck.",
 "The truck drives: its middle travels at least 100 px between 6.8 and 7.6. From 7.6 to 8.0 it stands beside the house: the gap between their edges is at most 40 px. At 9.4 the gap between box and Mia is at most 40 px.",
 "Speed: from one key to the next the middle travels at most 500 px per second, and the scale changes by at most 2.5 per second.",
 "No object stands unchanged in the picture for more than 3 s (a change is at least 20 px of travel or 0.08 of scale). From 0.3 to 9.9 there are always 1 to 5 objects in the picture.",
 "(eyes) What waits stands quietly at the side, no thing jumps about without a reason in the words, and the picture is filled well."]
FORM = """{"things": [{"name": object name, "colour": one of the eight colours}],
 "shows": [{"id": short unique name such as "coin_1", "thing": object name, "from": second, "until": second}],
 "keys": [{"id": unique name such as "coin_1_a", "show": id of a show, "at": second, "x": px of the middle, "y": px of the middle, "scale": number}]}
Seconds with at most two decimals."""
EXAMPLE = json.dumps({"things": [{"name": "ball", "colour": "red"}, {"name": "tree", "colour": "green"}],
 "shows": [{"id": "tree_1", "thing": "tree", "from": 0, "until": 2.6}, {"id": "ball_1", "thing": "ball", "from": 0.2, "until": 2.6}],
 "keys": [{"id": "tree_1_a", "show": "tree_1", "at": 0, "x": 110, "y": 600, "scale": 0.8}, {"id": "ball_1_a", "show": "ball_1", "at": 0.2, "x": 400, "y": 600, "scale": 0.7},
          {"id": "ball_1_b", "show": "ball_1", "at": 1.0, "x": 300, "y": 400, "scale": 1.6}, {"id": "ball_1_c", "show": "ball_1", "at": 1.6, "x": 300, "y": 400, "scale": 1.6}]})
LAYERS = [{"name": "timing", "keys": ["shows"], "order": "Decide which object is in the picture from when until when (the shows). No places yet."},
          {"name": "path", "keys": ["keys"], "order": "Decide the keys of every show: where its middle is and how large it is at which second."},
          {"name": "colours", "keys": ["things"], "order": "One row for every object that has a show, with its colour."}]
STRONG = "path"
PIECES = [{"name": "tap and coin", "order": "Make only 0 to 4.1 s (lines 1 and 2): mia, phone, coin, shop. All your shows end at 4.1 or earlier. Begin every id with a_."},
          {"name": "box and truck", "order": "Make only 4.1 to 8.0 s (lines 3 and 4): box, truck, house. All your shows begin at 4.1 or later and end at 8.0 or earlier. Begin every id with b_."},
          {"name": "Mia gets it", "order": "Make only 8.0 to 10 s (line 5): truck, house, mia, box and the closing sign. All your shows begin at 8.0 or later. Begin every id with c_."}]
def _rows(r, k):
    v = r.get(k) if isinstance(r, dict) else None
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
def join(parts):
    out = {"things": [], "shows": [], "keys": []}; seen = set()
    for p in parts.values():
        for x in _rows(p, "things"):
            if str(x.get("name")) not in seen: seen.add(str(x.get("name"))); out["things"].append(x)
        out["shows"] += _rows(p, "shows"); out["keys"] += _rows(p, "keys")
    return out
def _num(v):
    if isinstance(v, bool): return None
    try: f = float(v)
    except (TypeError, ValueError): return None
    return f if math.isfinite(f) else None
def _piece(t): return PIECES[0 if t < 4.1 else 1 if t < 8.0 else 2]["name"]
def _plan(r):
    """[(id, thing, from, until, [(at, x, y, scale)])], only what can be read"""
    keys = {}
    for k in _rows(r, "keys"):
        v = [_num(k.get(c)) for c in ("at", "x", "y", "scale")]
        if None not in v and v[3] > 0: keys.setdefault(str(k.get("show")), []).append(tuple(v))
    out = []
    for s in _rows(r, "shows"):
        a, b, n = _num(s.get("from")), _num(s.get("until")), str(s.get("thing")).lower()
        if a is None or b is None or n not in SIZE or str(s.get("id")) not in keys: continue
        out.append((str(s.get("id")), n, a, b, sorted(keys[str(s.get("id"))])))
    return out
def _at(ks, t):
    if t <= ks[0][0]: return ks[0][1:]
    for p, q in zip(ks, ks[1:]):
        if t <= q[0]:
            u = (t - p[0]) / max(q[0] - p[0], 1e-6); u = u * u * (3 - 2 * u)
            return tuple(a + (b - a) * u for a, b in zip(p[1:], q[1:]))
    return ks[-1][1:]
def _box(n, p):
    w, h = SIZE[n]; x, y, s = p
    return x - w * s / 2, y - h * s / 2, x + w * s / 2, y + h * s / 2
def _gap(a, b): return math.hypot(max(a[0] - b[2], b[0] - a[2], 0), max(a[1] - b[3], b[1] - a[3], 0))
def _seen(plan, t): return [(i, n, _at(ks, t)) for i, n, a, b, ks in plan if a - 1e-6 <= t < b - 1e-6]
def _find(plan, t, n):
    for i, m, p in _seen(plan, t):
        if m == n: return p
def _in(p, box, m=4): return box[0] - m <= p[0] <= box[2] + m and box[1] - m <= p[1] <= box[3] + m
def check(r):
    F = []
    def f(key, text, t=None):
        d = {"key": key, "text": text}
        if t is not None: d["piece"] = _piece(t)
        F.append(d)
    if not isinstance(r, dict): return [{"key": "shows", "text": "the result is not a JSON object"}]
    for k in ("things", "shows", "keys"):
        if not isinstance(r.get(k), list) or not r.get(k): f(k, f"the table {k} is missing or empty")
    if F: return F
    cols = {}
    for x in r["things"]:
        n = str(x.get("name")).lower() if isinstance(x, dict) else "?"; c = str(x.get("colour")).lower() if isinstance(x, dict) else "?"
        if n not in SIZE: f("things", f"things: '{n}' is not one of the finished objects")
        elif n in cols: f("things", f"things: {n} has two rows")
        else: cols[n] = c
        if c not in COL: f("things", f"things {n}: colour '{c}' is not one of the eight colours")
    ids, kids = set(), set(); nkeys = {}
    for s in r["shows"]:
        if not isinstance(s, dict): f("shows", "shows: a row is not an object with columns"); continue
        i, n, a, b = str(s.get("id")), str(s.get("thing")).lower(), _num(s.get("from")), _num(s.get("until"))
        if s.get("id") is None or i in ids: f("shows", f"shows: the id '{i}' is missing or used twice", a)
        ids.add(i); nkeys[i] = []
        if n not in SIZE: f("shows", f"show {i}: '{n}' is not one of the finished objects")
        elif n not in cols: f("things", f"things: {n} is shown ({i}) but has no row with a colour")
        if a is None or b is None: f("shows", f"show {i}: from and until must be seconds")
        elif a < -0.01 or b > 10.01 or b - a < 0.79: f("shows", f"show {i}: from {a:g} to {b:g}; it must lie in 0 to 10 and last at least 0.8 s", a)
    for k in r["keys"]:
        if not isinstance(k, dict): f("keys", "keys: a row is not an object with columns"); continue
        i, sh = str(k.get("id")), str(k.get("show")); v = [_num(k.get(c)) for c in ("at", "x", "y", "scale")]
        if k.get("id") is None or i in kids: f("keys", f"keys: the id '{i}' is missing or used twice", v[0])
        kids.add(i)
        if sh not in nkeys: f("keys", f"key {i}: there is no show '{sh}'", v[0]); continue
        if None in v: f("keys", f"key {i}: at, x, y and scale must be numbers"); continue
        nkeys[sh].append((v[0], i, v[3]))
    if len(F) >= 12: return F[:12]
    plan = _plan(r)
    for s in r["shows"]:
        if not isinstance(s, dict): continue
        i, n, a, b = str(s.get("id")), str(s.get("thing")).lower(), _num(s.get("from")), _num(s.get("until")); ks = sorted(nkeys.get(i, []))
        if not 1 <= len(ks) <= 5: f("keys", f"show {i} has {len(ks)} keys; allowed are 1 to 5", a)
        if not ks or a is None or b is None or n not in SIZE: continue
        if abs(ks[0][0] - a) > 0.06: f("keys", f"show {i} begins at {a:g} but its first key is at {ks[0][0]:g}", a)
        if ks[-1][0] > b + 0.06: f("keys", f"key {ks[-1][1]} is at {ks[-1][0]:g}, after its show ends at {b:g}", a)
        top = 2.4 if n == "coin" else 1.8
        for t, ki, sc in ks:
            if not 0.495 <= sc <= top + 0.005: f("keys", f"key {ki}: scale {sc:g}; allowed is 0.5 to {top:g}", t)
        for p, q in zip(ks, ks[1:]):
            if q[0] - p[0] < 0.19: f("keys", f"keys {p[1]} and {q[1]} are {q[0]-p[0]:.2f} s apart; at least 0.2 s", p[0])
    shown = {p[1] for p in plan}
    for n in NEEDED:
        if n not in shown: f("shows", f"{n} is never shown")
    signs = [p for p in plan if p[1] in SIGNS]
    if len({p[1] for p in signs}) != 1: f("shows", f"exactly one closing sign (star, heart or clock) must be shown, found {len({p[1] for p in signs})}", 9)
    for p in signs:
        if p[2] < 8.19: f("shows", f"show {p[0]}: the closing sign begins at {p[2]:g}; 8.2 or later", 9)
    three = [cols.get(n) for n in ("shop", "truck", "house")]
    if None not in three and len(set(three)) < 3: f("things", f"shop, truck and house need three different colours, found {', '.join(three)}")
    for x in range(len(plan)):
        for y in range(x + 1, len(plan)):
            p, q = plan[x], plan[y]
            if p[1] == q[1] and min(p[3], q[3]) - max(p[2], q[2]) > 0.02: f("shows", f"shows {p[0]} and {q[0]} show {p[1]} twice at the same time", max(p[2], q[2]))
    for i, n, a, b, ks in plan:
        still = ks[0][0]
        for p, q in zip(ks, ks[1:]):
            d, dt = math.hypot(q[1] - p[1], q[2] - p[2]), max(q[0] - p[0], 0.01)
            if d / dt > 510: f("keys", f"show {i}: from {p[0]:g} to {q[0]:g} it travels {d:.0f} px, that is {d/dt:.0f} px per second; at most 500", p[0])
            if abs(q[3] - p[3]) / dt > 2.56: f("keys", f"show {i}: from {p[0]:g} to {q[0]:g} its scale changes by {abs(q[3]-p[3])/dt:.1f} per second; at most 2.5", p[0])
            if d >= 19.5 or abs(q[3] - p[3]) >= 0.078:
                if p[0] - still > 3.06: f("keys", f"show {i} stands unchanged from {still:g} to {p[0]:g} ({p[0]-still:.1f} s); at most 3 s", still)
                still = q[0]
        if b - still > 3.06: f("keys", f"show {i} stands unchanged from {still:g} to {b:g} ({b-still:.1f} s); at most 3 s", still)
    out, hit, crowd = {}, {}, {}
    for c in range(0, 200):
        t = c / 20; v = _seen(plan, t); bs = [(i, n, _box(n, p)) for i, n, p in v]
        for i, n, b in bs:
            o = max(X0 - b[0], b[2] - X1, Y0 - b[1], b[3] - Y1)
            if o > 2 and o > out.get(i, (0, 0))[0]: out[i] = (o, t, b)
        for x in range(len(bs)):
            for y in range(x + 1, len(bs)):
                a, b = bs[x], bs[y]
                if a[1] == b[1]: continue
                over = min(min(a[2][2], b[2][2]) - max(a[2][0], b[2][0]), min(a[2][3], b[2][3]) - max(a[2][1], b[2][1]))
                if over <= 4 or any({a[1], b[1]} == {p, q} and s - 0.06 <= t <= e + 0.06 for p, q, s, e in TOUCH): continue
                h = hit.setdefault((a[0], b[0]), [t, t, 0]); h[1] = t; h[2] = max(h[2], over)
        if 0.3 <= t <= 9.9 and not 1 <= len(v) <= 5: crowd.setdefault(len(v), []).append(t)
    for i, (o, t, b) in out.items(): f("keys", f"show {i} is {o:.0f} px outside the allowed area at {t:g} s: it covers x {b[0]:.0f} to {b[2]:.0f}, y {b[1]:.0f} to {b[3]:.0f}; allowed x 20 to 520, y 40 to 780", t)
    for (a, b), h in hit.items(): f("keys", f"{a} and {b} cover each other between {h[0]:g} and {h[1]:g} s, by up to {h[2]:.0f} px; they must not touch then", h[0])
    for n, ts in crowd.items(): f("shows", f"{n} objects are in the picture at {ts[0]:g} s; it must be 1 to 5 from 0.3 to 9.9", ts[0])
    for n, a, b in HERO:
        for c in range(5):
            t = a + (b - a) * c / 4 - (0.02 if c == 4 else 0); p = _find(plan, t, n)
            if p is None: f("shows", f"{n} is not in the picture at {t:.2f} s, while its word is spoken", t); break
            if not (178 <= p[0] <= 362 and 258 <= p[1] <= 542): f("keys", f"{n} is spoken about at {t:.2f} s but its middle is at x {p[0]:.0f}, y {p[1]:.0f}; allowed x 180 to 360, y 260 to 540", t); break
            big = [(m, q[2]) for _, m, q in _seen(plan, t) if m != n and q[2] >= p[2] - 0.001]
            if big: f("keys", f"{n} is spoken about at {t:.2f} s with scale {p[2]:.2f}, but {big[0][0]} has {big[0][1]:.2f}; the hero must have the largest scale", t); break
    def into(p, end, other, lo, hi, what):
        t = p[3] if end else p[2]
        if not lo - 0.06 <= t <= hi + 0.06: f("shows", f"show {p[0]} {'ends' if end else 'begins'} at {t:g}; {what} between {lo} and {hi}", t); return
        tt = t - 0.02 if end else t + 0.02; o = _find(plan, tt, other)
        if o is None: f("shows", f"{other} is not in the picture at {t:g} s, when {p[1]} {'goes into' if end else 'comes out of'} it", t)
        elif not _in(_at(p[4], tt), _box(other, o)): f("keys", f"show {p[0]}: at {t:g} s its middle is not inside the {other}", t)
    coins = sorted((p for p in plan if p[1] == "coin"), key=lambda p: p[2]); boxes = sorted((p for p in plan if p[1] == "box"), key=lambda p: p[2])
    if coins: into(coins[-1], True, "shop", 3.4, 4.1, "the coin must be gone into the shop")
    if boxes: into(boxes[0], True, "truck", 5.4, 6.1, "the box must be gone into the truck")
    if len(boxes) == 1: f("shows", "the box is shown only once; it must come out of the truck again between 8.0 and 8.6", 8.1)
    if len(boxes) > 1: into(boxes[-1], False, "truck", 8.0, 8.6, "the box must come out of the truck")
    a, b = _find(plan, 6.8, "truck"), _find(plan, 7.6, "truck")
    if a and b:
        d = math.hypot(a[0] - b[0], a[1] - b[1])
        if d < 98: f("keys", f"the truck travels only {d:.0f} px between 6.8 and 7.6; at least 100", 7)
    for a, b, ts in (("truck", "house", (7.6, 7.8, 7.95)), ("box", "mia", (9.4,))):
        for t in ts:
            p, q = _find(plan, t, a), _find(plan, t, b)
            if not p or not q: f("shows", f"{b if p else a} is not in the picture at {t:g} s; {a} and {b} must stand side by side then", t); break
            g = _gap(_box(a, p), _box(b, q))
            if g > 42: f("keys", f"the gap between {a} and {b} is {g:.0f} px at {t:g} s; at most 40", t); break
    return F[:12]
CHOICE_FORM = """{"colours": [{"name": object name, "colour": one of the eight colours}] (one row each for mia, phone, coin, shop, box, truck, house and the sign you pick),
 "mia_side": "left" or "right" (where she stands; shop and house stand on the other side),
 "hero_size": "large" or "huge" (how large the thing spoken about becomes),
 "phone_after": "leaves" (gone when the coin has flown out) or "waits small" (stands small in a corner until the coin is in the shop),
 "truck_waits": "below" or "straight below" (where the truck stands while the box drops: to the side, or under the box),
 "sign": "star", "heart" or "clock"}"""
CHOICE_EXAMPLE = json.dumps({"colours": [{"name": "ball", "colour": "red"}, {"name": "tree", "colour": "green"}], "mia_side": "left", "hero_size": "large",
                             "phone_after": "leaves", "truck_waits": "straight below", "sign": "star"})
def build(c):
    if not isinstance(c, dict): raise ValueError("the choice must be a JSON object")
    def pick(k, allowed):
        v = str(c.get(k, "")).strip().lower()
        if v not in allowed: raise ValueError(f"{k} is '{v}'; allowed: {', '.join(allowed)}")
        return v
    side, size = pick("mia_side", ("left", "right")), pick("hero_size", ("large", "huge")); after = pick("phone_after", ("leaves", "waits small"))
    waits, sign = pick("truck_waits", ("below", "straight below")), pick("sign", SIGNS); names = NEEDED + (sign,)
    cols = {str(x.get("name")).lower(): str(x.get("colour")).lower() for x in _rows(c, "colours")}
    for n in names:
        if cols.get(n) not in COL: raise ValueError(f"colours: {n} needs one of the eight colours, found '{cols.get(n)}'")
    if len({cols[n] for n in ("shop", "truck", "house")}) < 3: raise ValueError("shop, truck and house need three different colours")
    big = size == "huge"; P, C, B, T, B2 = (1.75, 2.0, 1.8, 1.6, 1.6) if big else (1.5, 1.6, 1.5, 1.4, 1.4); tx = 270 if waits == "straight below" else 200
    S = [("mia_1", "mia", 0, 1.6, [(0, 105, 430, .85), (.9, 105, 430, .95)]),
         ("phone_1", "phone", 0, 1.95 if after == "leaves" else 3.9, [(0, 330, 430, 1.1), (.9, 330, 410, P), (1.5, 330, 410, P)] + ([] if after == "leaves" else [(2.2, 90, 600, .65)])),
         ("coin_1", "coin", 1.7, 3.8, [(1.7, 280, 420, .6), (2.3, 270, 420, C), (2.75, 270, 420, C), (3.6, 410, 170, .6)]),
         ("shop_1", "shop", 2.0, 4.1, [(2.0, 410, 160, .7), (2.3, 410, 160, .8), (3.6, 410, 160, .8), (3.9, 410, 160, .9)]),
         ("box_1", "box", 4.1, 5.8, [(4.1, 270, 310, 1.1), (4.4, 270, 310, B), (4.85, 270, 310, B), (5.65, tx, 620, .6)]),
         ("truck_1", "truck", 4.1, 10, [(4.1, tx, 620, 1.2), (5.8, tx, 620, 1.2), (6.35, 220, 470, T), (6.85, 220, 470, T), (7.5, 390, 320, 1.0)]),
         ("house_1", "house", 5.9, 10, [(5.9, 430, 150, .6), (6.3, 430, 150, .7), (8.4, 430, 150, .7), (9.0, 412, 142, .9)]),
         ("mia_2", "mia", 7.9, 10, [(7.9, 95, 520, 1.0), (8.4, 95, 520, 1.1)]),
         ("box_2", "box", 8.1, 10, [(8.1, 390, 320, .5), (8.35, 390, 330, .6), (9.05, 285 if big else 272, 500, B2)]),
         (sign + "_1", sign, 9.0, 10, [(9.0, 285, 685, .6), (9.5, 285, 675, 1.1)])]
    m = (lambda x: x) if side == "left" else (lambda x: 540 - x)
    return {"things": [{"name": n, "colour": cols[n]} for n in names], "shows": [{"id": i, "thing": n, "from": a, "until": b} for i, n, a, b, _ in S],
            "keys": [{"id": f"{i}_{'abcde'[j]}", "show": i, "at": t, "x": m(x), "y": y, "scale": s} for i, n, a, b, ks in S for j, (t, x, y, s) in enumerate(ks)]}
def _own(r, n):
    ids = {str(s.get("id")) for s in _rows(r, "shows") if str(s.get("thing")).lower() in n}
    return ids, [str(k.get("id")) for k in _rows(r, "keys") if str(k.get("show")) in ids]
def _scale(r, n, t): p = _find(_plan(r), t, n); return p[2] if p else 0
def _colour(r, n): return next((str(x.get("colour")).lower() for x in _rows(r, "things") if str(x.get("name")).lower() == n), None)
def _sign(r): return sorted({str(s.get("thing")).lower() for s in _rows(r, "shows")} & set(SIGNS))
NOTES = [{"text": "Make the coin bigger when he says coin.", "may": lambda b: [f"keys[{i}]" for i in _own(b, ("coin",))[1]],
          "done": lambda b, a: _scale(a, "coin", 2.5) >= _scale(b, "coin", 2.5) + 0.08},
         {"text": "I don't like the colour of the truck, give it another one.", "may": ["things[truck].colour"],
          "done": lambda b, a: _colour(a, "truck") in COL and _colour(a, "truck") != _colour(b, "truck")},
         {"text": "Another closing sign at the end please, not this one.",
          "may": lambda b: [f"things[{s}]" for s in SIGNS] + [f"{t}[{s}" for s in SIGNS for t in ("shows", "keys")] + [f"shows[{i}]" for i in _own(b, SIGNS)[0]] + [f"keys[{i}]" for i in _own(b, SIGNS)[1]],
          "done": lambda b, a: len(_sign(a)) == 1 and _sign(a) != _sign(b)}]
def _mix(h, o, u):
    a, b = [int(h[i:i+2], 16) for i in (1, 3, 5)], [int(o[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x+(y-x)*u):02x}" for x, y in zip(a, b))
def _draw(n, c):
    """the finished picture of an object, its middle at 0 0, filling its size"""
    d, l, k = _mix(c, "#1b2340", .3), _mix(c, "#ffffff", .45), "#26304d"
    R = lambda x, y, w, h, f, r=0, e="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {e}/>'
    O = lambda x, y, r, f, e="": f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {e}/>'
    Pt = lambda p, f, e="": f'<path d="{p}" fill="{f}" {e}/>'
    if n == "mia": return (Pt("M-36 -70 Q-40 -110 0 -110 Q40 -110 36 -70 L40 -34 Q0 -20 -40 -34Z", "#4a2c2a") + R(-24, 40, 20, 62, k, 8) + R(4, 40, 20, 62, k, 8) + R(-32, 96, 30, 14, "#fff", 7) + R(2, 96, 30, 14, "#fff", 7)
        + Pt("M-36 -16 Q0 -34 36 -16 L42 56 Q0 68 -42 56Z", c) + Pt("M-34 -12 Q-58 10 -52 40", "none", f'stroke="{d}" stroke-width="16" stroke-linecap="round"') + Pt("M34 -12 Q58 10 52 40", "none", f'stroke="{d}" stroke-width="16" stroke-linecap="round"')
        + O(-52, 44, 8, "#f3c5a3") + O(52, 44, 8, "#f3c5a3") + R(-9, -36, 18, 20, "#e8b28d", 6) + O(0, -62, 29, "#f3c5a3") + Pt("M-31 -62 Q-30 -98 4 -94 Q32 -92 31 -62 Q18 -80 0 -78 Q-20 -78 -31 -62Z", "#4a2c2a")
        + O(-10, -60, 3.5, k) + O(10, -60, 3.5, k) + Pt("M-9 -49 Q0 -40 9 -49", "none", f'stroke="{k}" stroke-width="3" stroke-linecap="round"') + O(-18, -51, 4, "#ee9a8a") + O(18, -51, 4, "#ee9a8a"))
    if n == "phone": return (R(-55, -100, 110, 200, k, 20) + R(-47, -90, 94, 180, "#f7f9ff", 13) + R(-47, -90, 94, 52, c, 13) + R(-47, -58, 94, 22, c) + R(-16, -84, 32, 8, k, 4) + O(0, -52, 12, "#fff")
        + R(-34, -22, 68, 10, l, 5) + R(-34, -4, 46, 10, "#d9deec", 5) + R(-34, 32, 68, 30, c, 15) + Pt("M-10 47 L-2 55 L12 39", "none", 'stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"') + R(-14, 78, 28, 5, "#c4cbe0", 2))
    if n == "coin": return O(0, 0, 45, d) + O(0, 0, 40, c) + O(0, 0, 30, l) + O(0, 0, 27, c) + '<text x="0" y="14" font-family="Arial" font-weight="bold" font-size="40" text-anchor="middle" fill="#fff">$</text>' + Pt("M-28 -20 Q-18 -34 -2 -36", "none", 'stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"')
    if n == "shop":
        aw = "".join(Pt(f"M{-110+i*36.7:.1f} -60 h36.7 v22 a18.35 18 0 0 1 -36.7 0Z", c if i % 2 == 0 else "#fff") for i in range(6))
        return (R(-96, -60, 192, 160, "#fff4e2", 6) + R(-104, -100, 208, 42, d, 8) + '<text x="0" y="-70" font-family="Arial" font-weight="bold" font-size="28" letter-spacing="4" text-anchor="middle" fill="#fff">SHOP</text>'
            + R(-82, -8, 88, 70, "#9fd3ee", 6, f'stroke="{d}" stroke-width="5"') + Pt("M-74 44 L-40 -2 h16 L-58 56Z", "#fff", 'opacity=".5"') + R(24, -8, 56, 108, d, 6) + R(32, 0, 40, 46, "#9fd3ee", 4) + O(68, 58, 4, "#fff") + R(-110, 94, 220, 6, k, 3) + aw)
    if n == "box": return (R(-55, -28, 110, 78, c, 5) + Pt("M-55 -26 L-40 -50 H40 L55 -26Z", l) + Pt("M-12 -50 H12 L14 -26 V2 H-14 V-26Z", "#fff", 'opacity=".75"') + R(-55, -28, 110, 5, d) + R(18, 22, 26, 18, "#fff", 3) + R(22, 27, 18, 3, k) + R(22, 33, 12, 3, k))
    if n == "truck": return (R(-100, -58, 124, 92, c, 8) + R(-100, 10, 124, 10, d) + R(-86, -38, 56, 8, l, 4) + R(-86, -22, 34, 8, l, 4) + Pt("M28 -34 H64 Q74 -34 80 -22 L92 2 Q100 6 100 14 V34 H28Z", d) + Pt("M40 -22 H60 Q66 -22 70 -14 L78 4 H40Z", "#bfe6f7")
        + R(-100, 30, 200, 9, k, 4) + O(-58, 38, 22, k) + O(-58, 38, 10, "#dfe4f0") + O(58, 38, 22, k) + O(58, 38, 10, "#dfe4f0") + O(96, 18, 4, "#ffe48a"))
    if n == "house": return (R(48, -92, 24, 50, d) + R(-84, -24, 168, 129, "#fff4e2", 4) + Pt("M-110 -14 L0 -105 L110 -14 L98 0 L0 -80 L-98 0Z", c) + Pt("M-84 -12 L0 -80 L84 -12 V-6 H-84Z", "#fff4e2") + O(0, -34, 14, "#9fd3ee", f'stroke="{d}" stroke-width="5"')
        + R(-22, 30, 44, 75, c, 5) + O(12, 68, 4, "#fff") + "".join(R(x, 14, 34, 34, "#ffe08a", 4, f'stroke="{d}" stroke-width="5"') for x in (-70, 36)) + R(-110, 99, 220, 6, "#5aa469", 3))
    if n == "star": return Pt("M0 -50 L14.7 -18 L50 -14 L24 10 L31 46 L0 28 L-31 46 L-24 10 L-50 -14 L-14.7 -18Z", c, f'stroke="{d}" stroke-width="4" stroke-linejoin="round"') + Pt("M-4 -30 L-12 -10 L-30 -6", "none", 'stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"')
    if n == "heart": return Pt("M0 46 C-70 0 -50 -48 -22 -46 C-8 -45 0 -34 0 -26 C0 -34 8 -45 22 -46 C50 -48 70 0 0 46Z", c, f'stroke="{d}" stroke-width="4"') + Pt("M-32 -14 Q-32 -30 -18 -32", "none", 'stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".7"')
    return O(0, 0, 50, d) + O(0, 0, 41, "#fff") + "".join(f'<path d="M0 -36 V-29" stroke="{k}" stroke-width="4" transform="rotate({a})"/>' for a in range(0, 360, 90)) + Pt("M0 -24 V0 L16 10", "none", f'stroke="{c}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"')
def _turn(ks):
    """the truck looks where its longest way sideways goes"""
    d = max((q[1] - p[1] for p, q in zip(ks, ks[1:])), key=abs, default=0); return -1 if d < -1 else 1
def svg(r, t):
    plan = _plan(r); o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
      '<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9ecfb"/><stop offset="1" stop-color="#fdf3e3"/></linearGradient></defs>'
      f'<rect width="{W}" height="{H}" fill="url(#bg)"/><circle cx="270" cy="400" r="250" fill="#fff" opacity=".4"/><rect y="800" width="{W}" height="160" fill="#26304d"/>']
    cols = {str(x.get("name")).lower(): COL.get(str(x.get("colour")).lower(), "#8b93a8") for x in _rows(r, "things")}
    v = []
    for i, n, a, b, ks in plan:
        if a <= t < b: v.append((n in ("coin", "box"), n, _at(ks, t) + (_turn(ks) if n == "truck" else 1,), min(1, (t - a) / .15 + .1, (b - t) / .15 if b < 9.95 else 1)))
    for _, n, (x, y, s, side), op in sorted(v, key=lambda q: q[0]):
        w, h = SIZE[n]
        o.append(f'<g opacity="{op:.2f}" transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">' + ("" if n in ("coin", "phone") + SIGNS else f'<ellipse cx="0" cy="{h/2:.0f}" rx="{w*.46:.0f}" ry="7" fill="#26304d" opacity=".16"/>') + (f'<g transform="scale({side} 1)">' + _draw(n, cols.get(n, "#8b93a8")) + "</g></g>"))
    for a, b, s in LINES:
        if a - .1 <= t < b + .2: o.append(f'<text x="270" y="888" font-family="Arial" font-weight="bold" font-size="31" text-anchor="middle" fill="#fff">{s}</text>')
    return "".join(o) + "</svg>"
def text(r):
    plan = _plan(r); o = ["colours: " + ", ".join(f"{x.get('name')} {x.get('colour')}" for x in _rows(r, "things"))]
    for i, n, a, b, ks in sorted(plan, key=lambda p: p[2]):
        o.append(f"{i} ({n}) from {a:g} to {b:g}: " + ", then ".join(f"at {t:g} s x {x:g} y {y:g} scale {s:g}" for t, x, y, s in ks))
    return "\n".join(o)
_C = lambda s: [{"name": p.split(":")[0], "colour": p.split(":")[1]} for p in s.split()]
def _mk(cols, S):
    return {"things": _C(cols), "shows": [{"id": i, "thing": i.split("_")[0], "from": a, "until": b} for i, a, b, _ in S],
            "keys": [{"id": f"{i}_{'abcde'[j]}", "show": i, "at": t, "x": x, "y": y, "scale": s} for i, a, b, ks in S for j, (t, x, y, s) in enumerate(ks)]}
GOOD = _mk("mia:teal phone:blue coin:yellow shop:red box:orange truck:green house:purple heart:pink", [
 ("mia_1", 0, 1.6, [(0, 110, 430, .9)]),
 ("phone_1", 0, 3.9, [(0, 350, 430, 1.0), (.9, 330, 400, 1.6), (1.5, 330, 400, 1.6), (2.2, 100, 620, .8)]),
 ("coin_1", 1.8, 3.8, [(1.8, 290, 400, .6), (2.3, 270, 400, 1.6), (2.75, 270, 400, 1.6), (3.6, 410, 190, .6)]),
 ("shop_1", 2.0, 4.1, [(2.0, 410, 170, .85)]),
 ("box_1", 4.1, 5.8, [(4.1, 270, 330, 1.2), (4.4, 270, 330, 1.7), (4.9, 270, 330, 1.7), (5.7, 270, 630, .7)]),
 ("truck_1", 4.1, 10, [(4.1, 270, 640, 1.2), (5.8, 270, 640, 1.2), (6.35, 210, 490, 1.5), (6.85, 210, 490, 1.5), (7.5, 400, 320, 1.0)]),
 ("house_1", 5.9, 10, [(5.9, 430, 150, .7), (8.4, 430, 150, .7), (9.0, 415, 142, .92)]),
 ("mia_2", 7.9, 10, [(7.9, 100, 500, 1.0)]),
 ("box_2", 8.1, 10, [(8.1, 400, 320, .6), (8.35, 400, 330, .7), (9.05, 285, 500, 1.6)]),
 ("heart_1", 9.0, 10, [(9.0, 285, 680, .7), (9.5, 285, 670, 1.1)])])
def _b(fn): r = json.loads(json.dumps(GOOD)); fn(r); return r
def _k(r, i): return next(k for k in r["keys"] if k["id"] == i)
def _s(r, i): return next(k for k in r["shows"] if k["id"] == i)
BAD = [(_b(lambda r: _k(r, "phone_1_a").update(x=170)), "cover each other"), (_b(lambda r: _k(r, "mia_1_a").update(x=40)), "outside"),
       (_b(lambda r: _k(r, "coin_1_b").update(scale=.8) or _k(r, "coin_1_c").update(scale=.8)), "largest scale"),
       (_b(lambda r: _k(r, "truck_1_e").update(at=7.0)), "px per second"), (_b(lambda r: [r["keys"].remove(_k(r, "house_1_" + c)) for c in "bc"]), "unchanged"),
       (_b(lambda r: _k(r, "coin_1_d").update(x=300, y=330)), "not inside the shop"), (_b(lambda r: (r["shows"].remove(_s(r, "heart_1")), r["keys"].__delitem__(slice(-2, None)))), "closing sign"),
       (_b(lambda r: r["things"][5].update(colour="red")), "three different"), (_b(lambda r: _k(r, "mia_2_a").update(y=200)), "gap between box and mia")]
GOOD_CHOICE = {"colours": _C("mia:purple phone:teal coin:orange shop:blue box:red truck:yellow house:green star:orange"), "mia_side": "right", "hero_size": "huge",
               "phone_after": "leaves", "truck_waits": "below", "sign": "star"}
