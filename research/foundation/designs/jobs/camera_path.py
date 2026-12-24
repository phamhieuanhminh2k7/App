"""A camera path over one big still picture (a drawn city map) on the narrator's words."""
import json, math, random
ID = "camera_path"; TITLE = "a camera path over a drawn city map, on the words"
PROPERTIES = {"new": "chosen", "shared": False, "check": "all", "reading": "short"}
PREDICT = {"design": "form", "why": "Everything the worker must judge is which place when; zoom, edges of the picture and speeds are arithmetic, "
           "which code does without a fault. The stops come one after another, so side by side may also hold, but the maths stays with Haiku there."}
W, H = 540, 960
MW, MH, END = 2400, 3200, 14.0
STILLS = [0.6, 2.4, 4.3, 6.5, 11.2, 13.4]
SPOTS = {"harbour": (90, 2380, 640, 440), "market": (1080, 2060, 460, 360), "old tower": (1890, 1330, 260, 380), "school": (1180, 830, 420, 320),
         "park": (200, 330, 620, 480), "stadium": (1560, 260, 560, 400), "museum": (380, 1480, 440, 320), "station": (1740, 2500, 480, 320), "hospital": (1130, 1440, 360, 300)}
SAID = [("harbour", 2.1, 2.6), ("market", 4.1, 4.5), ("old tower", 6.2, 6.9), ("school", 8.7, 9.1), ("park", 10.9, 11.2)]
TOP = {"old tower": .95}
LOOKS = ("frame", "pin", "glow")
COL = {"red": "#e5484d", "orange": "#f2872f", "yellow": "#f5bd2b", "blue": "#2f6fe0", "purple": "#7d5bd6", "pink": "#e8559a", "white": "#ffffff"}
LINES = [(0.2, 2.6, "Every morning starts here,", "at the harbour."), (2.9, 4.5, "The fish goes up", "to the market."), (4.8, 6.9, "A tram takes it past", "the old tower,"),
         (7.1, 9.1, "to the kitchen", "of the school."), (9.4, 12.1, "And at noon the whole park", "smells of lunch.")]
WORDS = """line 1: Every 0.2-0.6, morning 0.6-1.0, starts 1.0-1.3, here 1.3-1.6, at 1.9-2.0, the 2.0-2.1, harbour 2.1-2.6
line 2: The 2.9-3.0, fish 3.0-3.4, goes 3.4-3.6, up 3.6-3.8, to 3.8-3.9, the 3.9-4.1, market 4.1-4.5
line 3: A 4.8-4.9, tram 4.9-5.2, takes 5.2-5.5, it 5.5-5.6, past 5.7-6.0, the 6.0-6.2, old 6.2-6.5, tower 6.5-6.9
line 4: to 7.1-7.2, the 7.2-7.3, kitchen 7.4-7.9, of 8.4-8.5, the 8.5-8.7, school 8.7-9.1
line 5: And 9.4-9.6, at 9.6-9.7, noon 9.7-10.1, the 10.3-10.4, whole 10.4-10.8, park 10.9-11.2, smells 11.3-11.6, of 11.6-11.7, lunch 11.7-12.1
then silence until 14.0"""
INPUT = f"""THE VIDEO: upright, 540 wide and 960 high, 14.0 seconds, one single shot: a camera over one big drawn city map. Nobody draws anything.
THE NARRATION with the seconds of every word:
{WORDS}
THE MAP is {MW} px wide and {MH} px high; x grows to the right, y grows DOWN. Places on it and the box that holds each drawing with its name:
""" + "\n".join(f"{n}: left {x}, top {y}, width {w}, height {h}" for n, (x, y, w, h) in SPOTS.items()) + """
HOW THE CAMERA WORKS: a key says where the MIDDLE of the frame is on the map (x, y) and the zoom. At zoom z the frame shows a piece of the map
540/z wide and 960/z high (zoom 1: 540 x 960 px of the map; zoom 0.3: 1800 x 3200, the full height). Between two keys the camera goes from the
one to the next with the ease of the FIRST of the two; after the last key it stands still. A mark is drawn on the map around or above a place."""
GOAL = """Lead the eye over the map so that a viewer on a phone always sees the place the narrator is talking about, and still understands where in the city
it lies. GOOD means: the camera arrives just before the word, rests while the place is spoken about, and travels in one clear move to the next; places are large
enough to enjoy the drawing; one look over the whole city gives the overview; nothing races, nothing drifts without a reason."""
RULES = [
 "stops holds exactly six rows in the order of time: the five places of the narration in the order they are said, and ONE overview. The overview begins at second 0 or ends at second 14.0. No two stops run at the same time.",
 "The stop of a place begins at the start of its word or earlier and ends at the end of its word or later (old tower: from 'old' 6.2 to 'tower' 6.9). Every stop, also the overview, lasts at least 1.2 s.",
 "During a stop the camera rests: from its beginning to its end the middle moves at most 40 px on the map and the zoom changes by at most 5 percent.",
 "During the stop of a place its whole box is inside the frame, and lies in the upper 80 percent of the frame's height, because subtitles stand in the lowest fifth.",
 "Size: during its stop the width of a place's box fills 50 to 80 percent of the frame's width (width x zoom / 540 = 0.50 to 0.80). Only the old tower may fill up to 95 percent.",
 "During the overview the zoom is at most 0.36.",
 "The frame never shows anything outside the map, at no moment: x is at least 270/zoom from the left and right edge, y at least 480/zoom from the top and bottom edge (so the zoom is never below 0.30).",
 "Speed between two keys: the middle travels at most 1500 map px per second, and the larger zoom divided by the smaller zoom is at most 1 + 2 x seconds.",
 "keys has 8 to 16 rows in the order of time, the first at second 0, none after 14.0, at least 0.2 s apart. The camera never stands completely still for more than 3.5 s.",
 "ease is one of: smooth, slow start, slow end, even.",
 "marks holds exactly one row for each of the five places, none for the overview. look is one of: frame, pin, glow. colour is one of: red, orange, yellow, blue, purple, pink, white. Its second `at` lies inside the stop of its place. Two places said one after the other never have the same colour.",
 "(eyes) The camera rests on its place a moment before the word, and the moves feel calm and wanted."]
FORM = """{"stops": [{"id": unique name, "spot": place name exactly as in the input, or "overview", "from": second, "until": second}],
 "keys": [{"id": unique name, "at": second, "x": map px of the frame's middle, "y": map px of the frame's middle, "zoom": number, "ease": "smooth"|"slow start"|"slow end"|"even"}],
 "marks": [{"id": unique name, "spot": place name, "look": "frame"|"pin"|"glow", "colour": one of the seven, "at": second when it appears}]}
Seconds and zoom with at most two or three decimals."""
EXAMPLE = json.dumps({"stops": [{"id": "s1", "spot": "overview", "from": 0, "until": 1.4}, {"id": "s2", "spot": "bakery", "from": 2.2, "until": 3.6}],
 "keys": [{"id": "k1", "at": 0, "x": 1200, "y": 1600, "zoom": 0.32, "ease": "smooth"}, {"id": "k2", "at": 1.4, "x": 1200, "y": 1600, "zoom": 0.32, "ease": "smooth"},
          {"id": "k3", "at": 2.2, "x": 900, "y": 1000, "zoom": 0.7, "ease": "even"}, {"id": "k4", "at": 3.6, "x": 900, "y": 1000, "zoom": 0.72, "ease": "smooth"}],
 "marks": [{"id": "m1", "spot": "bakery", "look": "frame", "colour": "orange", "at": 2.4}]})
LAYERS = [{"name": "timing", "keys": ["stops"], "order": "Decide the six stops: which place from when until when, and where the overview goes. Leave time to travel between them."},
          {"name": "camera", "keys": ["keys"], "order": "Work out the camera keys: for every stop where the frame's middle stands and the zoom, at its beginning and its end."},
          {"name": "marks", "keys": ["marks"], "order": "Give each of the five places its mark: look, colour and second."}]
STRONG = "camera"
PIECES = [{"name": "harbour and market", "order": "Make only 0 to 5.2 s: the stops harbour and market (no overview; the camera begins at the harbour at second 0). Last key at 5.2 or earlier. Begin every id with a_."},
          {"name": "tower and school", "order": "Make only 5.8 to 9.5 s: the stops old tower and school. First key at 5.8 or later, last key at 9.5 or earlier. Begin every id with b_. Colours of your marks: only blue, purple or white."},
          {"name": "park and overview", "order": "Make only 10.1 to 14.0 s: the park, then the overview as the last stop, until 14.0. First key at 10.1 or later. Begin every id with c_. Colour of your mark: only red, orange, yellow or pink."}]
PIECES[0]["order"] += " Colours of your marks: only red, orange, yellow or pink."
def _rows(r, k):
    v = r.get(k) if isinstance(r, dict) else None
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
def join(parts): return {k: [x for p in parts.values() for x in _rows(p, k)] for k in ("stops", "keys", "marks")}
def _num(v):
    if isinstance(v, bool): return None
    try: f = float(v)
    except (TypeError, ValueError): return None
    return f if math.isfinite(f) else None
def _low(v): return " ".join(str(v).lower().replace("_", " ").split())
def _piece(t): return PIECES[0 if t < 5.5 else 1 if t < 9.8 else 2]["name"]
def _keys(r):
    o = []
    for k in _rows(r, "keys"):
        v = [_num(k.get(c)) for c in ("at", "x", "y", "zoom")]
        if None not in v and v[3] > 0.01: o.append(tuple(v) + (_low(k.get("ease")), str(k.get("id"))))
    return sorted(o, key=lambda k: k[0])
def _cam(ks, t):
    if t <= ks[0][0]: return ks[0][1:4]
    for p, q in zip(ks, ks[1:]):
        if t <= q[0]:
            u = (t - p[0]) / max(q[0] - p[0], 1e-6); e = p[4]
            u = u * u * (3 - 2 * u) if e == "smooth" else u * u if e == "slow start" else 1 - (1 - u) ** 2 if e == "slow end" else u
            return tuple(a + (b - a) * u for a, b in zip(p[1:4], q[1:4]))
    return ks[-1][1:4]
def check(r):
    F = []
    def f(key, text, t=None):
        d = {"key": key, "text": text}
        if t is not None: d["piece"] = _piece(t)
        F.append(d)
    if not isinstance(r, dict): return [{"key": "keys", "text": "the result is not a JSON object"}]
    for k in ("stops", "keys", "marks"):
        if not isinstance(r.get(k), list) or not r.get(k): f(k, f"the table {k} is missing or empty"); continue
        ids = [str(x.get("id")) if isinstance(x, dict) and x.get("id") is not None else None for x in r[k]]
        if None in ids: f(k, f"{k}: a row has no id")
        elif len(set(ids)) < len(ids): f(k, f"{k}: the id '{next(i for i in ids if ids.count(i) > 1)}' is used twice")
    stops = []
    for s in _rows(r, "stops"):
        n, a, b = _low(s.get("spot")), _num(s.get("from")), _num(s.get("until")); i = str(s.get("id"))
        if n not in SPOTS and n != "overview": f("stops", f"stop {i}: '{n}' is no place of the map and not 'overview'", a); continue
        if a is None or b is None: f("stops", f"stop {i}: from and until must be seconds"); continue
        if a < -0.01 or b > END + 0.01: f("stops", f"stop {i} runs from {a:g} to {b:g}; the video is 0 to 14", a)
        if b - a < 1.19: f("stops", f"stop {i} ({n}) lasts {b-a:.2f} s; at least 1.2 s", a)
        stops.append((a, b, n, i))
    want = [n for n, _, _ in SAID]; have = [s[2] for s in sorted(stops) if s[2] != "overview"]; ov = [s for s in stops if s[2] == "overview"]
    for n in want:
        if have.count(n) != 1: f("stops", f"{n} has {have.count(n)} stops; it needs exactly one", next(a for m, a, _ in SAID if m == n))
    for n in sorted(set(have) - set(want)): f("stops", f"{n} has a stop but is never spoken about")
    if len(ov) != 1: f("stops", f"there are {len(ov)} overview stops; exactly one", 13)
    elif ov[0][0] > 0.05 and ov[0][1] < END - 0.05: f("stops", f"the overview runs from {ov[0][0]:g} to {ov[0][1]:g}; it must begin at 0 or end at 14.0", ov[0][0])
    st = sorted(stops)
    for p, q in zip(st, st[1:]):
        if q[0] < p[1] - 0.02: f("stops", f"the stops {p[3]} and {q[3]} run at the same time from {q[0]:g} to {p[1]:g}", q[0])
    if [(s[0], s[1]) for s in stops] != [(s[0], s[1]) for s in st]: f("stops", "the stops are not in the order of time")
    for n, a, b in SAID:
        for s in stops:
            if s[2] == n:
                if s[0] > a + 0.06: f("stops", f"stop {s[3]}: {n} is said from {a:g}, but its stop begins only at {s[0]:g}", a)
                if s[1] < b - 0.06: f("stops", f"stop {s[3]}: {n} is said until {b:g}, but its stop ends at {s[1]:g}", a)
    raw = r.get("keys") if isinstance(r.get("keys"), list) else []; ks = _keys(r)
    if len(ks) < len(raw): f("keys", f"{len(raw)-len(ks)} rows of keys lack a number for at, x, y or zoom")
    for k in ks:
        if k[4] not in ("smooth", "slow start", "slow end", "even"): f("keys", f"key {k[5]}: ease '{k[4]}' is not allowed", k[0]); break
    if raw and not 8 <= len(raw) <= 16: f("keys", f"there are {len(raw)} keys; allowed are 8 to 16")
    if ks:
        if ks[0][0] > 0.05: f("keys", f"the first key is at {ks[0][0]:g}; it must be at second 0", 0)
        if ks[-1][0] > END + 0.02: f("keys", f"key {ks[-1][5]} is at {ks[-1][0]:g}, after the end at 14.0", 13)
        still = ks[0][0]
        for p, q in zip(ks, ks[1:] + [(max(END, ks[-1][0]),) + ks[-1][1:]]):
            dt, d, z = q[0] - p[0], math.hypot(q[1] - p[1], q[2] - p[2]), max(p[3], q[3]) / min(p[3], q[3])
            if q[5] != p[5]:
                if dt < 0.19: f("keys", f"keys {p[5]} and {q[5]} are {dt:.2f} s apart; at least 0.2 s", p[0])
                dt = max(dt, 0.01)
                if d / dt > 1530: f("keys", f"from key {p[5]} ({p[0]:g} s) to {q[5]} ({q[0]:g} s) the camera travels {d:.0f} px, that is {d/dt:.0f} px per second; at most 1500", p[0])
                if z > 1 + 2 * dt + 0.04: f("keys", f"from key {p[5]} ({p[0]:g} s) to {q[5]} ({q[0]:g} s) the zoom changes {z:.2f} times; in {dt:.2f} s at most {1+2*dt:.2f} times", p[0])
            if d > 1 or z > 1.002:
                if p[0] - still > 3.55: f("keys", f"the camera stands completely still from {still:g} to {p[0]:g}; at most 3.5 s", still)
                still = q[0]
        if END - still > 3.55: f("keys", f"the camera stands completely still from {still:g} to 14; at most 3.5 s", still)
        worst = None; seg = {}
        for c in range(0, 281):
            t = c / 20; x, y, z = _cam(ks, t); hw, hh = 270 / z, 480 / z
            o = max(hw - x, x + hw - MW, hh - y, y + hh - MH)
            if o > 6:
                n = next((s[3] for s in stops if s[0] - .3 <= t <= s[1] + .3), "between stops")
                if o > seg.get(n, (0,))[0]: seg[n] = (o, t, x, y, z)
        for n, (o, t, x, y, z) in seg.items():
            f("keys", f"at {t:g} s ({n}) the frame shows {o:.0f} px outside the map: middle {x:.0f}, {y:.0f} at zoom {z:.2f} shows x {x-270/z:.0f} to {x+270/z:.0f}, y {y-480/z:.0f} to {y+480/z:.0f}", t)
        for a, b, n, i in st:
            ps = [_cam(ks, a + (b - a) * j / 10) for j in range(11)]
            mv = max(math.hypot(p[0] - q[0], p[1] - q[1]) for p in ps for q in ps); zz = max(p[2] for p in ps) / min(p[2] for p in ps)
            if mv > 42 or zz > 1.055: f("keys", f"stop {i} ({n}, {a:g} to {b:g}): the camera does not rest, its middle moves {mv:.0f} px (at most 40) and the zoom changes {100*(zz-1):.0f} percent (at most 5)", a); continue
            if n == "overview":
                z = max(p[2] for p in ps)
                if z > 0.363: f("keys", f"stop {i}: the overview has zoom {z:.2f}; at most 0.36", a)
                continue
            X, Y, w, h = SPOTS[n]; top = TOP.get(n, .8)
            for x, y, z in ps:
                share = w * z / 540; l, rr, u, d = x - 270 / z, x + 270 / z, y - 480 / z, y - 480 / z + 768 / z
                if not 0.495 <= share <= top + 0.005: f("keys", f"stop {i}: {n} fills {100*share:.0f} percent of the frame's width at zoom {z:.2f}; allowed 50 to {100*top:.0f}", a); break
                if X < l - 3 or X + w > rr + 3 or Y < u - 3: f("keys", f"stop {i}: {n} is not whole in view; the frame shows x {l:.0f} to {rr:.0f} from y {u:.0f}, its box is x {X} to {X+w}, y {Y} to {Y+h}", a); break
                if Y + h > d + 3: f("keys", f"stop {i}: {n} reaches down to y {Y+h}, but the subtitles begin at y {d:.0f} of the map (upper 80 percent of the frame)", a); break
    ms = {}
    for m in _rows(r, "marks"):
        n, i, a = _low(m.get("spot")), str(m.get("id")), _num(m.get("at")); T = next((s for m_, s, _ in SAID if m_ == n), None)
        if n not in want: f("marks", f"mark {i}: '{n}' is not one of the five places spoken about"); continue
        if n in ms: f("marks", f"mark {i}: {n} has two marks", T)
        ms[n] = _low(m.get("colour"))
        if _low(m.get("look")) not in LOOKS: f("marks", f"mark {i}: look '{_low(m.get('look'))}' is not frame, pin or glow", T)
        if ms[n] not in COL: f("marks", f"mark {i}: colour '{ms[n]}' is not one of the seven", T)
        s = next((s for s in stops if s[2] == n), None)
        if a is None: f("marks", f"mark {i}: at must be a second", T)
        elif s and not s[0] - 0.06 <= a <= s[1] + 0.06: f("marks", f"mark {i} appears at {a:g}, outside the stop of {n} ({s[0]:g} to {s[1]:g})", T)
    for n in want:
        if n not in ms: f("marks", f"{n} has no mark", next(a for m, a, _ in SAID if m == n))
    for p, q in zip(want, want[1:]):
        if p in ms and ms[p] == ms.get(q): f("marks", f"the marks of {p} and {q} have the same colour, {ms[p]}")
    return F[:12]
CHOICE_FORM = """{"overview": "start" or "end" (when the whole city is shown),
 "rest": "still" or "slow push" (whether the camera stands or goes in very slowly while it rests),
 "travel": "calm" or "brisk" (calm: longer moves, shorter rests; brisk: the other way round),
 "places": [{"spot": place name, "size": "small", "middle" or "large" (how much of the frame it fills), "look": "frame", "pin" or "glow",
             "colour": red, orange, yellow, blue, purple, pink or white}] (one row for each of the five places spoken about, in their order; neighbours never the same colour)}"""
CHOICE_EXAMPLE = json.dumps({"overview": "start", "rest": "still", "travel": "calm", "places": [{"spot": "bakery", "size": "middle", "look": "frame", "colour": "orange"}]})
def build(c):
    if not isinstance(c, dict): raise ValueError("the choice must be a JSON object")
    def pick(d, k, allowed, who=""):
        v = _low(d.get(k, ""))
        if v not in allowed: raise ValueError(f"{who}{k} is '{v}'; allowed: {', '.join(allowed)}")
        return v
    ov, rest, tr = pick(c, "overview", ("start", "end")), pick(c, "rest", ("still", "slow push")), pick(c, "travel", ("calm", "brisk"))
    rows = {_low(p.get("spot")): p for p in _rows(c, "places")}; want = [n for n, _, _ in SAID]
    for n in want:
        if n not in rows: raise ValueError(f"places: {n} is missing")
    if set(rows) - set(want): raise ValueError(f"places: {sorted(set(rows)-set(want))[0]} is not spoken about")
    cols = [pick(rows[n], "colour", tuple(COL), n + ": ") for n in want]
    for a, b, n in zip(cols, cols[1:], want):
        if a == b: raise ValueError(f"places: {n} and the next place have the same colour, {a}")
    cam = {}
    for n in want:
        size = pick(rows[n], "size", ("small", "middle", "large"), n + ": "); pick(rows[n], "look", LOOKS, n + ": ")
        X, Y, w, h = SPOTS[n]; top = TOP.get(n, .8); z = {"small": {"harbour": .635, "market": .57}.get(n, .54), "middle": .67, "large": top - (.1 if n == "old tower" else .06)}[size] * 540 / w
        z = min(z, 740 / h); x = X + w / 2; y = Y + h / 2 + 96 / z
        cam[n] = [min(max(x, 270 / z), MW - 270 / z), min(max(y, 480 / z), MH - 480 / z), z]
    go = 1.2 if tr == "calm" else 0.95; S = []
    for j, (n, a, b) in enumerate(SAID):
        lead = .15 if tr == "calm" else .3; s = a - (.22 if j == 1 else lead)
        if j == 0: s = 0 if ov == "end" else 2.0
        nxt = SAID[j + 1][1] - lead if j < 4 else (14 if ov == "start" else 12.6)
        e = max(b, s + 1.2, nxt - go) if j < 4 or ov == "end" else 14
        if j == 4 and ov == "end": e = 12.0
        S.append([n, s, min(e, s + 2.95) if j else e])
    if ov == "start": S.insert(0, ["overview", 0, 1.2]); S[1][2] = 3.2
    else: S.append(["overview", 12.75, 14.0])
    if S[-1][0] == "park": S[-1][2] = 13.9
    keys = []
    for j, (n, s, e) in enumerate(S):
        near = cam["harbour" if ov == "start" else "park"]
        x, y, z = cam.get(n) or (min(max(near[0], 900), 1500), 1600, .302)
        z2 = z * 1.035 if rest == "slow push" and n != "overview" or e - s > 3 else z
        keys += [(s, x, y, z, "even" if z2 != z else "smooth", n + " a"), (e, x, y, z2, "smooth", n + " b")]
    return {"stops": [{"id": n, "spot": n, "from": round(s, 2), "until": round(e, 2)} for n, s, e in S],
            "keys": [{"id": i, "at": round(t, 2), "x": round(x, 1), "y": round(y, 1), "zoom": round(z, 4), "ease": e} for t, x, y, z, e, i in keys],
            "marks": [{"id": n, "spot": n, "look": _low(rows[n]["look"]), "colour": k, "at": round(a - .05, 2) if a - .05 >= next(s for m, s, _ in S if m == n) else a} for (n, a, _), k in zip(SAID, cols)]}
def _stop(r, n): return next(((_num(s.get("from")) or 0, _num(s.get("until")) or 0, str(s.get("id"))) for s in _rows(r, "stops") if _low(s.get("spot")) == n), None)
def _mark(r, n): return next((m for m in _rows(r, "marks") if _low(m.get("spot")) == n), {})
def _near(r, a, b): return [f"keys[{k[5]}]" for k in _keys(r) if a <= k[0] <= b]
def _zoom(r, t): ks = _keys(r); return _cam(ks, t)[2] if ks else 0
def _long(r, n): s = _stop(r, n); return s[1] - s[0] if s else 0
def _may_tower(b): s = _stop(b, "old tower") or (6, 7); return _near(b, s[0] - .06, s[1] + .06)
def _may_harbour(b):
    s, m = _stop(b, "harbour") or (0, 3, "harbour"), _stop(b, "market") or (3.9, 5, "market")
    return [f"stops[{s[2]}]", f"stops[{m[2]}].from"] + _near(b, max(0, s[0] - .06), m[0] + .06)
NOTES = [{"text": "Go a little closer to the old tower.", "may": _may_tower, "done": lambda b, a: _zoom(a, 6.5) >= _zoom(b, 6.5) * 1.03},
         {"text": "The market should have another colour for its mark.", "may": lambda b: [f"marks[{_mark(b, 'market').get('id')}].colour"],
          "done": lambda b, a: _low(_mark(a, "market").get("colour")) in COL and _low(_mark(a, "market").get("colour")) != _low(_mark(b, "market").get("colour"))},
         {"text": "I don't like that sort of mark on the park, take another sort.", "may": lambda b: [f"marks[{_mark(b, 'park').get('id')}].look"],
          "done": lambda b, a: _low(_mark(a, "park").get("look")) in LOOKS and _low(_mark(a, "park").get("look")) != _low(_mark(b, "park").get("look"))}]
# ---------------------------------------------------------------- the map
def _map():
    rnd = random.Random(4); o = []; R = lambda x, y, w, h, f, r=0, e="": o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{r}" fill="{f}" {e}/>')
    C = lambda x, y, r, f, e="": o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{f}" {e}/>'); P = lambda d, f, e="": o.append(f'<path d="{d}" fill="{f}" {e}/>')
    def tree(x, y, s=1): C(x + 4, y + 6, 24 * s, "#5d9a5c", 'opacity=".5"'); C(x, y, 22 * s, "#79bd74"); C(x - 6 * s, y - 7 * s, 10 * s, "#97d08f")
    R(0, 0, MW, MH, "#f3ead9")
    xs, ys = [60, 420, 860, 1060, 1640, 1860, 2200], [60, 860, 1180, 1420, 1840, 2020, 2460]
    pal = ["#f7c9a8", "#f4d58d", "#e9b7b0", "#d9cbe8", "#c5dcec", "#efe0c0", "#f2b8a0"]
    def free(x, y, w, h): return all(x + w < a - 25 or x > a + c + 25 or y + h < b - 25 or y > b + d + 25 for a, b, c, d in SPOTS.values())
    for gx in range(40, MW - 60, 118):
        for gy in range(40, MH - 60, 104):
            if not free(gx, gy, 92, 78): continue
            if rnd.random() < .16: tree(gx + 30, gy + 40); tree(gx + 70, gy + 34, .8); continue
            c = rnd.choice(pal); R(gx + 6, gy + 8, 88, 72, "#cdbfa6", 8, 'opacity=".6"'); R(gx, gy, 88, 72, c, 8); P(f"M{gx} {gy+36} H{gx+88} V{gy+64} a8 8 0 0 1 -8 8 H{gx+8} a8 8 0 0 1 -8 -8Z", "#26304d", 'opacity=".1"'); R(gx + 14, gy + 10, 12, 14, "#fff", 2, 'opacity=".7"')
    for d in ("M-20 930 H1080 L1800 760 H2420", "M900 -20 V1300 L980 1950 V2480", "M-20 1950 H980 L1660 1950 L2420 2220", "M1700 740 V2460 L1640 3220", "M980 1330 H1830 L2420 1180", "M900 1880 L800 2280", "M980 2470 H2420"):
        P(d, "none", 'stroke="#ddcfb5" stroke-width="66" stroke-linejoin="round"'); P(d, "none", 'stroke="#ffffff" stroke-width="54" stroke-linejoin="round"'); P(d, "none", 'stroke="#ead9b4" stroke-width="4" stroke-dasharray="26 22"')
    P("M-20 2640 C300 2700 620 2580 860 2720 S1300 2900 1420 3220 H-20Z", "#8fd0ea"); P("M-20 2640 C300 2700 620 2580 860 2720 S1300 2900 1420 3220", "none", 'stroke="#f7e2b0" stroke-width="22"')
    P("M2420 900 C2240 1000 2300 1130 2200 1240 S2280 1700 2420 1780Z", "#8fd0ea")
    for _ in range(46):
        x, y = rnd.randint(20, 1150), rnd.randint(2850, 3170); P(f"M{x} {y} q14 -12 28 0 t28 0", "none", 'stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"') if x < 700 + (y - 2700) else None
    P("M560 2560 C800 2520 960 2500 1010 2340 S1200 2010 1310 2010 S1680 1900 1700 1700 S1780 1290 1700 1210 S1640 1110 1500 1180", "none", 'stroke="#d8465a" stroke-width="11" stroke-dasharray="34 18" stroke-linecap="round" opacity=".85"')
    def ground(n, f): X, Y, w, h = SPOTS[n]; R(X - 16, Y - 16, w + 32, h + 32, "#ffffff", 46, 'opacity=".95"'); R(X, Y, w, h, f, 34); return X, Y, w, h
    X, Y, w, h = ground("harbour", "#bfe6f5"); P(f"M{X} {Y+34} a34 34 0 0 1 34 -34 H{X+w-34} a34 34 0 0 1 34 34 V{Y+150} H{X}Z", "#f2ddb0"); R(X + 60, Y + 150, 60, 190, "#b98455", 6); R(X + 330, Y + 150, 60, 150, "#b98455", 6)
    for i in range(6): R(X + 60, Y + 172 + i * 28, 60, 5, "#8c5f3a"); R(X + 330, Y + 172 + i * 22, 60, 5, "#8c5f3a")
    for i, c in enumerate(("#e5484d", "#3b7de0", "#f5bd2b", "#3fa66a", "#f2872f")): R(X + 390 + (i % 3) * 74, Y + 96 - (i // 3) * 42, 68, 38, c, 4); [R(X + 398 + (i % 3) * 74 + j * 14, Y + 102 - (i // 3) * 42, 4, 26, "#26304d", 0, 'opacity=".25"') for j in range(4)]
    P(f"M{X+40} {Y+120} V{Y+40} L{X+130} {Y+10} L{X+220} {Y+40} V{Y+120}Z", "#e7776a"); R(X + 100, Y + 66, 60, 54, "#fff", 4)
    for bx, by, c, s in ((X + 150, Y + 250, "#e5484d", 1), (X + 430, Y + 240, "#2f6fe0", 1.15)): P(f"M{bx} {by} h{150*s:.0f} l{-26*s:.0f} {46*s:.0f} h{-100*s:.0f}Z", c); R(bx + 40 * s, by - 40 * s, 56 * s, 40 * s, "#fff", 5); P(f"M{bx+68*s:.0f} {by-40*s:.0f} v{-46*s:.0f} l{34*s:.0f} {18*s:.0f} l{-34*s:.0f} {14*s:.0f}", c); P(f"M{bx-14} {by+58*s:.0f} q16 -14 32 0 t32 0 t32 0 t32 0 t32 0", "none", 'stroke="#fff" stroke-width="6"')
    X, Y, w, h = ground("market", "#fbe7bd")
    for j in range(2):
        for i in range(3):
            a, b, c = X + 34 + i * 136, Y + 34 + j * 122, ("#e5484d", "#3fa66a", "#f2872f", "#3b7de0", "#e86aa0", "#1fa3a3")[i + j * 3]; R(a + 6, b + 36, 108, 50, "#c79763", 4)
            for q in range(5): C(a + 20 + q * 20, b + 52, 10, ("#e5484d", "#f5bd2b", "#7bc26f", "#f2872f")[(q + i + j) % 4])
            for q in range(6): P(f"M{a+q*20} {b} h20 v30 a10 10 0 0 1 -20 0Z", c if q % 2 == 0 else "#fff")
    X, Y, w, h = ground("old tower", "#d9ecc4"); tree(X + 34, Y + 250); tree(X + 226, Y + 240); tree(X + 214, Y + 285, .7)
    R(X + 84, Y + 96, 92, 214, "#c98d64", 4); R(X + 84, Y + 96, 26, 214, "#b67a53"); P(f"M{X+70} {Y+100} L{X+130} {Y+16} L{X+190} {Y+100}Z", "#8d3f45"); C(X + 130, Y + 140, 28, "#fff", 'stroke="#5b3a2e" stroke-width="7"'); P(f"M{X+130} {Y+122} V{Y+140} L{X+142} {Y+148}", "none", 'stroke="#26304d" stroke-width="5" stroke-linecap="round"')
    for i in range(2): R(X + 122, Y + 186 + i * 40, 18, 26, "#5b3a2e", 9)
    P(f"M{X+112} {Y+310} v-28 a18 18 0 0 1 36 0 v28Z", "#5b3a2e")
    X, Y, w, h = ground("school", "#f8dcc8"); R(X + 50, Y + 96, 320, 138, "#e9a05b", 4); P(f"M{X+36} {Y+100} L{X+66} {Y+56} H{X+354} L{X+384} {Y+100}Z", "#b8513f"); P(f"M{X+160} {Y+96} L{X+210} {Y+34} L{X+260} {Y+96}Z", "#d46a50"); C(X + 210, Y + 76, 13, "#fff"); P(f"M{X+210} {Y+36} v-28 l30 9 l-30 9", "#3b7de0", 'stroke="#26304d" stroke-width="3"')
    for i in range(6):
        if i not in (2, 3): R(X + 68 + i * 50, Y + 118, 32, 36, "#cdeafa", 3); R(X + 68 + i * 50, Y + 172, 32, 36, "#cdeafa", 3)
    R(X + 180, Y + 156, 60, 78, "#7d3b30", 6); [C(X + 192 + i * 18, Y + 128, 6, "#fff") for i in range(3)]
    X, Y, w, h = ground("park", "#b9deA0".lower()); P(f"M{X+20} {Y+360} C{X+180} {Y+300} {X+240} {Y+140} {X+600} {Y+110}", "none", 'stroke="#f4e3bb" stroke-width="30"'); o.append(f'<ellipse cx="{X+440}" cy="{Y+280}" rx="120" ry="66" fill="#8fd0ea" stroke="#fff" stroke-width="8"/>')
    for a, b, s in ((60, 70, 1.4), (150, 60, 1.1), (110, 150, 1.5), (240, 90, 1.2), (330, 60, 1.4), (70, 240, 1.2), (470, 50, 1.1), (560, 190, 1.3), (250, 330, 1.3), (170, 270, 1)): tree(X + a, Y + b, s)
    R(X + 290, Y + 220, 70, 12, "#a26b3e", 4); R(X + 290, Y + 238, 70, 12, "#a26b3e", 4); P(f"M{X+400} {Y+278} q16 -24 34 -4 l12 -8 q2 26 -22 28 q-20 2 -24 -16Z", "#fff"); P(f"M{X+90} {Y+330} l60 -16 l22 46 l-62 18Z", "#e5484d"); C(X + 128, Y + 346, 9, "#fff")
    X, Y, w, h = ground("stadium", "#cfe5b5"); o.append(f'<ellipse cx="{X+280}" cy="{Y+168}" rx="240" ry="138" fill="#dfe3ee" stroke="#8b93a8" stroke-width="10"/><ellipse cx="{X+280}" cy="{Y+168}" rx="180" ry="92" fill="#5fae5c"/>'); R(X + 180, Y + 118, 200, 100, "none", 0, 'stroke="#fff" stroke-width="5"'); C(X + 280, Y + 168, 24, "none", 'stroke="#fff" stroke-width="5"')
    X, Y, w, h = ground("museum", "#e6def3"); P(f"M{X+60} {Y+92} L{X+220} {Y+22} L{X+380} {Y+92}Z", "#a593c9"); [R(X + 84 + i * 56, Y + 98, 26, 104, "#fff", 4) for i in range(5)]; R(X + 56, Y + 204, 328, 20, "#a593c9", 3); R(X + 40, Y + 224, 360, 14, "#8d7ab6", 3)
    X, Y, w, h = ground("station", "#dfe6ee"); R(X + 60, Y + 60, 360, 110, "#7fa3c0", 8); P(f"M{X+44} {Y+66} Q{X+240} {Y-20} {X+436} {Y+66}Z", "#55799a"); C(X + 240, Y + 44, 18, "#fff"); R(X + 40, Y + 180, 300, 52, "#e5484d", 14); [R(X + 58 + i * 44, Y + 192, 30, 18, "#fff", 3) for i in range(6)]
    X, Y, w, h = ground("hospital", "#e4f3f0"); R(X + 60, Y + 40, 240, 180, "#fff", 8, 'stroke="#b8d6d0" stroke-width="6"'); R(X + 166, Y + 60, 28, 84, "#e5484d", 4); R(X + 138, Y + 88, 84, 28, "#e5484d", 4); [R(X + 80 + i * 56, Y + 164, 30, 36, "#bfe6f5", 3) for i in range(4)]
    for n, (X, Y, w, h) in SPOTS.items():
        s = 46 if w > 300 else 40; o.append(f'<text x="{X+w/2}" y="{Y+h-24}" font-family="Arial" font-weight="bold" font-size="{s}" text-anchor="middle" fill="#26304d">{n[0].upper()+n[1:]}</text>')
    return "".join(o)
_MAP = _map()
def svg(r, t):
    ks = _keys(r); x, y, z = _cam(ks, t) if ks else (1200, 1600, .3)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><linearGradient id="sh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141a2e" stop-opacity="0"/><stop offset="1" stop-color="#141a2e" stop-opacity=".85"/></linearGradient></defs>'
         f'<rect width="{W}" height="{H}" fill="#101420"/><g transform="translate({270-x*z:.2f} {480-y*z:.2f}) scale({z:.4f})">', _MAP]
    for m in _rows(r, "marks"):
        n, a, c = _low(m.get("spot")), _num(m.get("at")), COL.get(_low(m.get("colour")), "#888888"); look = _low(m.get("look")); s = _stop(r, n)
        if n not in SPOTS or a is None or t < a: continue
        u = min(1, (t - a) / .35); u = 1 - (1 - u) ** 3; op = u * (1 if not s or t < s[1] else max(0, 1 - (t - s[1]) / .5)); X, Y, w, h = SPOTS[n]; g = 6 + 40 * (1 - u)
        if op <= 0: continue
        if look == "pin":
            px, py, k = X + w / 2, Y + h * .42 - 90 * (1 - u), w / 460
            o.append(f'<g opacity="{op:.2f}" transform="translate({px:.0f} {py:.0f}) scale({k:.2f})"><ellipse cx="0" cy="4" rx="30" ry="9" fill="#26304d" opacity=".35"/><path d="M0 0 C-14 -40 -56 -62 -56 -104 A56 56 0 0 1 56 -104 C56 -62 14 -40 0 0Z" fill="{c}" stroke="#26304d" stroke-width="6"/><circle cx="0" cy="-104" r="22" fill="{"#26304d" if c == "#ffffff" else "#fff"}"/></g>')
        elif look == "glow": o.append(f'<rect x="{X-10}" y="{Y-10}" width="{w+20}" height="{h+20}" rx="44" fill="{c}" opacity="{.28*op:.2f}"/>' + "".join(f'<rect x="{X-q}" y="{Y-q}" width="{w+2*q}" height="{h+2*q}" rx="{34+q}" fill="none" stroke="{c}" stroke-width="12" opacity="{op*(.62-q*.018):.2f}"/>' for q in (6, 18, 30)))
        else: o.append(f'<rect x="{X-g:.0f}" y="{Y-g:.0f}" width="{w+2*g:.0f}" height="{h+2*g:.0f}" rx="40" fill="none" stroke="{c}" stroke-width="{max(10, w*.03):.0f}" opacity="{op:.2f}"/>')
    o.append(f'</g><rect y="720" width="{W}" height="240" fill="url(#sh)"/>')
    for a, b, l1, l2 in LINES:
        if a - .1 <= t < b + .2:
            for k, l in enumerate((l1, l2)): o.append(f'<text x="270" y="{846+k*44}" font-family="Arial" font-weight="bold" font-size="36" text-anchor="middle" fill="#fff" stroke="#141a2e" stroke-width="7" paint-order="stroke" stroke-linejoin="round">{l}</text>')
    return "".join(o) + "</svg>"
def text(r):
    o = [f"{s.get('from')} to {s.get('until')} s: rests on {s.get('spot')}" for s in _rows(r, "stops")]
    o += [f"camera at {k[0]:g} s: middle {k[1]:g}, {k[2]:g}, zoom {k[3]:g}, then {k[4]}" for k in _keys(r)]
    return "\n".join(o + [f"mark on {m.get('spot')}: {m.get('look')}, {m.get('colour')}, at {m.get('at')} s" for m in _rows(r, "marks")])
def _mk(S, K, M):
    return {"stops": [{"id": n, "spot": n, "from": a, "until": b} for n, a, b in S], "keys": [{"id": f"k{i+1}", "at": t, "x": x, "y": y, "zoom": z, "ease": e} for i, (t, x, y, z, e) in enumerate(K)],
            "marks": [{"id": "m " + n, "spot": n, "look": l, "colour": c, "at": t} for n, l, c, t in M]}
GOOD = _mk([("harbour", 0, 2.9), ("market", 3.85, 5.1), ("old tower", 6.05, 7.3), ("school", 8.4, 9.6), ("park", 10.6, 11.9), ("overview", 12.8, 14.0)],
 [(0, 485, 2335, .56, "even"), (2.9, 485, 2335, .58, "smooth"), (3.85, 1310, 2360, .8, "even"), (5.1, 1310, 2360, .82, "smooth"), (6.05, 2020, 1600, 1.5, "even"), (7.3, 2020, 1600, 1.55, "smooth"),
  (8.4, 1390, 1090, .9, "even"), (9.6, 1390, 1090, .92, "smooth"), (10.6, 520, 820, .6, "even"), (11.9, 520, 820, .62, "smooth"), (12.8, 1000, 1600, .305, "smooth")],
 [("harbour", "frame", "orange", 1.9), ("market", "pin", "red", 4.05), ("old tower", "glow", "yellow", 6.2), ("school", "frame", "blue", 8.6), ("park", "pin", "pink", 10.85)])
def _b(fn): r = json.loads(json.dumps(GOOD)); fn(r); return r
BAD = [(_b(lambda r: r["keys"][0].update(x=300) or r["keys"][1].update(x=300)), "outside the map"), (_b(lambda r: [k.update(zoom=.5) for k in r["keys"][2:4]]), "percent of the frame's width"),
       (_b(lambda r: [k.update(y=2000) for k in r["keys"][2:4]]), "subtitles"), (_b(lambda r: r["keys"][4].update(at=5.5)), "px per second"), (_b(lambda r: r["stops"][3].update({"from": 9.0})), "begins only at"),
       (_b(lambda r: r["keys"][5].update(x=1800)), "does not rest"), (_b(lambda r: r["marks"][1].update(colour="orange")), "same colour"), (_b(lambda r: r["stops"].pop()), "overview stops"),
       (_b(lambda r: r["keys"][10].update(zoom=.5)), "at most 0.36")]
GOOD_CHOICE = {"overview": "start", "rest": "slow push", "travel": "calm", "places": [{"spot": "harbour", "size": "large", "look": "glow", "colour": "yellow"}, {"spot": "market", "size": "large", "look": "frame", "colour": "red"},
               {"spot": "old tower", "size": "middle", "look": "pin", "colour": "purple"}, {"spot": "school", "size": "large", "look": "frame", "colour": "white"}, {"spot": "park", "size": "large", "look": "frame", "colour": "red"}]}
