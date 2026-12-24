"""zooms, frames and speed-ups on a 60 second screen recording, from its long click log"""
import json, re, math
from xml.sax.saxutils import escape
ID = "fresh_zooms"; TITLE = "zooms and frames on a screen recording of one minute"
PROPERTIES = {"new": "chosen", "shared": True, "check": "all", "reading": "long"}
PREDICT = {"design": "form", "why": "Nothing is drawn: moments are chosen out of a long log, and every number (centre, scale, seconds) follows from the log. Because the pieces share time and picture, one place must hold them all, and code can both work out and check all of it: the worker should only name moments and elements."}
SW, SH = 1920, 1080; END = 60.0
SAY = [(1, .5, 5.0, "Want a friend to borrow your books? Here is the quick way."), (2, 6.0, 11.0, "Open the shelf called Holiday Reads."), (3, 16.0, 21.0, "Now press Share, up here in the corner."),
       (4, 22.0, 28.0, "In the field Invite, type the address of your friend."), (5, 29.0, 34.0, "Switch Can edit off, so nothing on the shelf gets changed."), (6, 40.0, 44.5, "Choose two weeks under Return date."),
       (7, 45.5, 50.5, "And press Send invite."), (8, 55.0, 59.5, "The shelf is now lent, and you find it here, under Lent.")]
EL = {"Holiday Reads": (96, 412, 300, 64), "Share": (1720, 96, 132, 48), "Sort": (1480, 96, 120, 48), "Invite": (610, 380, 700, 60), "Can edit": (1180, 500, 130, 44), "Return date": (610, 580, 340, 56), "Send invite": (1110, 760, 200, 60), "Lent": (96, 700, 180, 56),
      "All books": (96, 236, 300, 56), "New shelf": (96, 880, 220, 56), "Cancel": (900, 760, 170, 60), "Search": (560, 96, 520, 48)}
CLICKS = [(8.5, "Holiday Reads", 2), (13.0, None, 0), (16.75, "Sort", 0), (18.5, "Share", 3), (23.5, "Invite", 4), (31.0, "Can edit", 5), (42.0, "Return date", 6), (43.5, "two weeks", 0), (48.5, "Send invite", 7), (57.0, "Lent", 8)]
CLICKS = [c for c in CLICKS if c[1]]; EL["two weeks"] = (610, 690, 340, 48)
NEED = {n: (t, e) for t, e, n in CLICKS if n}              # line -> (second of the click, element)
GONE = {"Send invite": 49.25}                              # the panel closes: what lay on it is gone
IDLE = {2: (11.0, 15.75), 5: (34.25, 39.75), 7: (50.75, 54.5)}  # after which line: the still stretch with nobody speaking
CHANGE = {8.75: 'the row Holiday Reads turns grey, a loading ring turns in the middle', 15.75: 'the shelf Holiday Reads opens, 12 book covers at box 460,200,1380,800', 17.0: 'a small list opens under Sort at box 1480,150,220,180', 17.5: 'the small list under Sort closes',
  18.75: 'a panel "Share this shelf" opens at box 560,260,800,600', 23.75: 'the field Invite gets a blue edge', 31.25: 'the switch Can edit slides to off', 34.0: 'a small ring turns beside the address: it is being looked up', 39.75: 'a green tick stands beside the address', 42.25: 'a list opens under Return date at box 610,640,340,150',
  43.75: 'the list closes, the field Return date shows 8 January', 48.75: 'the button Send invite goes grey', 49.25: 'the panel "Share this shelf" closes, everything on it is gone', 50.5: 'a ring turns in the middle, the invite is being sent', 54.5: 'a line at the bottom says Invite sent', 57.25: 'the shelf Lent opens, one shelf stands in it'}
TYPED = {24.25 + i * .25: ch for i, ch in enumerate("mira@post.test")}
KEYS_PT = [(0, 960, 620), (1.0, 960, 620), (4.75, 960, 620), (6.25, 700, 560), (8.0, 246, 446), (11.0, 250, 450), (15.75, 250, 450), (16.6, 1540, 122), (17.4, 1560, 130), (18.25, 1786, 120), (20.5, 1786, 124), (23.25, 960, 412), (28.0, 960, 412), (30.75, 1246, 522), (33.75, 1250, 540),
           (39.75, 1250, 540), (41.75, 780, 606), (43.25, 760, 714), (45.75, 770, 716), (48.25, 1210, 790), (50.5, 1212, 794), (54.5, 1212, 794), (56.75, 186, 728), (58.5, 190, 730), (60, 520, 760)]
def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def pointer(t):
    for (a, x, y), (b, p, q) in zip(KEYS_PT, KEYS_PT[1:]):
        if t <= b: u = ease((t - a) / (b - a)); return x + (p - x) * u, y + (q - y) * u
    return KEYS_PT[-1][1:]
def _shown(e, t):
    if e in ("Invite", "Can edit", "Return date", "Send invite", "Cancel"): return 18.75 <= t < 49.25
    if e == "two weeks": return 42.25 <= t < 43.75
    if e in ("Share", "Sort"): return 15.75 <= t
    return True
def _over(x, y, t):
    hit = [e for e, (a, b, w, h) in EL.items() if a <= x <= a + w and b <= y <= b + h and _shown(e, t)]; panel = [e for e in hit if EL[e][0] >= 560 and e not in ("Share", "Sort", "Search")]
    return (panel or hit or [None])[0]
def _log():
    o = []; last = None
    for i in range(241):
        t = i / 4; x, y = map(round, pointer(t)); e = _over(x, y, t); c = next((c for c in CLICKS if c[0] == t), None)
        s = f"{t:.2f} | pointer {x},{y} {'rests' if last == (x, y) else 'moves'} | over " + (f'"{e}" box {",".join(map(str, EL[e]))}' if e else "empty page")
        if c: s += f' | CLICK on "{c[1]}" box {",".join(map(str, EL[c[1]]))}'
        if t in TYPED: s += f" | types {TYPED[t]}"
        o.append(s + " | page: " + CHANGE.get(t, "no change")); last = (x, y)
    return "\n".join(o)
INPUT = "THE NARRATION (line, from second to second, words)\n" + "\n".join(f"line {n}: {a:.1f} to {b:.1f}  \"{s}\"" for n, a, b, s in SAY) + f"""

THE RECORDING: {END:.0f} seconds of a web page for lending books, {SW} x {SH} pixels, x to the right, y down.
THE LOG, four rows a second: second | pointer x,y | what lies under it, with its box as x,y,width,height (x,y = upper left corner) | clicks, typed letters | what changed on the page
""" + _log()
GOAL = "Make this recording easy to follow on a phone: a zoom comes in shortly before each thing the narrator speaks of is clicked, a frame shows exactly which thing it is, the whole page is seen again between two zooms, and the waiting in which nobody speaks runs fast. Good means calm and exact: the viewer always sees the right thing in time, large enough, and is never thrown around."
RULES = [
 "A line NEEDS a zoom and a frame if, during its seconds, the log shows a CLICK on an element whose name is said in that line. Every such line gets exactly one zoom and one frame, with the id \"line <number>\". No other line and no other click gets one.",
 "A zoom begins 0.3 to 2.5 seconds before that click and ends at least 1.0 second after it. It lasts 2.0 to 6.5 seconds.",
 "scale is 1.4 to 3.0. The part of the page that is seen is 1920/scale wide and 1080/scale high, with its middle at cx, cy. It must lie wholly inside the page (0 to 1920, 0 to 1080).",
 "The whole box of the clicked element lies in that part, at least 15 pixels of the page away from its edges, and the element is 15 to 70 percent as wide as that part.",
 "Between two zooms the whole page is seen for at least 0.5 seconds.",
 "A frame has the box of the element from the log, each number at most 8 pixels off.",
 "A frame begins at or before the click and is seen at least 1.0 second, always inside the time of the zoom of the same line. If the page change says that the element is gone, the frame ends at that second or before.",
 "A still stretch is 3 seconds or more in which the pointer rests, nothing is clicked or typed AND no line is spoken. Each still stretch gets exactly one speed-up, with the id \"after line <number>\" of the line spoken before it. A changing page alone (a turning ring) does not end the stillness.",
 "A speed-up covers at least 80 percent of its still stretch, never reaches more than 0.3 seconds beyond it, and never overlaps a zoom or a spoken line. No speed-up stands anywhere else.",
 "factor is 2 to 8, so that the part lasts 0.5 to 1.5 seconds when it is played (seconds divided by factor).",
 "style of a frame is line, glow or dim; look is what fits the element, the same for most frames so that the video stays calm (at least 5 of them alike)."]
FORM = """{"zooms": [{"id": "line <number>", "from": <second>, "to": <second>, "cx": <pixel>, "cy": <pixel>, "scale": <1.4 to 3.0>}],
 "frames": [{"id": "line <number>", "element": "<name in the log>", "x": <pixel>, "y": <pixel>, "w": <pixel>, "h": <pixel>, "from": <second>, "to": <second>, "style": "line|glow|dim"}],
 "speed": [{"id": "after line <number>", "from": <second>, "to": <second>, "factor": <2 to 8>}]}
Seconds are seconds of the recording, two decimals. x, y is the upper left corner; cx, cy is the middle of what is seen."""
EXAMPLE = json.dumps({"_about": "another recording, 12 seconds: line 1 (1.0 to 5.0) 'Press Print' with the click at 3.0 on \"Print\" box 300,200,240,60; still from 5.25 to 9.25", "zooms": [{"id": "line 1", "from": 1.8, "to": 4.8, "cx": 480, "cy": 270, "scale": 2.0}],
 "frames": [{"id": "line 1", "element": "Print", "x": 300, "y": 200, "w": 240, "h": 60, "from": 2.2, "to": 4.6, "style": "line"}], "speed": [{"id": "after line 1", "from": 5.3, "to": 9.2, "factor": 4}]})
LAYERS = [{"name": "zooms", "keys": ["zooms"], "order": "find the lines that need a zoom and set its seconds, its middle and its scale"}, {"name": "frames", "keys": ["frames"], "order": "put a frame around the clicked element of every zoom"}, {"name": "speed", "keys": ["speed"], "order": "find the still stretches and speed them up"}]
STRONG = "zooms"
PIECES = [{"name": "first half", "order": "make only the rows for lines 1 to 4 and for still stretches that begin before second 28"}, {"name": "second half", "order": "make only the rows for lines 5 to 8 and for still stretches that begin after second 28"}]
KEYS = ["zooms", "frames", "speed"]
def join(parts):
    out = {k: [] for k in KEYS}
    for p in parts.values():
        for k in KEYS:
            if isinstance(p, dict) and isinstance(p.get(k), list): out[k] += p[k]
    return out
CHOICE_FORM = """You only name moments; code works out all seconds, boxes and scales from the log.
{"moments": [{"line": <number>, "element": "<name of the clicked element in the log>", "size": "close|middle|wide", "style": "line|glow|dim"}],
 "speed": [{"after_line": <number of the line spoken before the still stretch>, "pace": "fast|faster"}]}
size: how large the element stands in the picture. Only lines that need a zoom, only still stretches of 3 seconds or more without speech."""
CHOICE_EXAMPLE = json.dumps({"_about": "another recording: line 1 'Press Print' with a click on Print, a still stretch after it", "moments": [{"line": 1, "element": "Print", "size": "middle", "style": "line"}], "speed": [{"after_line": 1, "pace": "fast"}]})
def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
def build(c):
    c = c if isinstance(c, dict) else {}; out = {k: [] for k in KEYS}; seen = set()
    if not isinstance(c.get("moments"), list) or not isinstance(c.get("speed"), list): raise ValueError("moments and speed must both be lists")
    for m in c["moments"]:
        if not isinstance(m, dict): raise ValueError("a row of moments is no object")
        n = re.sub(r"\D", "", str(m.get("line"))); n = int(n) if n else 0; e = m.get("element"); s = next((x for x in SAY if x[0] == n), None)
        if not s: raise ValueError(f"moments: there is no line {m.get('line')!r}")
        if n in seen: raise ValueError(f"moments: line {n} stands twice")
        seen.add(n); k = next((k for k in CLICKS if k[1] == e and s[1] <= k[0] <= s[2]), None)
        if not k: raise ValueError(f"moments line {n}: the log shows no click on {e!r} between {s[1]} and {s[2]} s")
        if m.get("size") not in ("close", "middle", "wide"): raise ValueError(f"moments line {n}: size is {m.get('size')!r}, allowed close, middle, wide")
        if m.get("style") not in ("line", "glow", "dim"): raise ValueError(f"moments line {n}: style is {m.get('style')!r}, allowed line, glow, dim")
        t = k[0]; x, y, w, h = EL[e]; z = round(max(1.4, min(3, {"close": .5, "middle": .34, "wide": .24}[m["size"]] * SW / w)), 2); a = max(s[1] - .3, t - 1.8); b = min(t + 3, s[2] + .1)
        cx = max(SW / z / 2 + 1, min(SW - SW / z / 2 - 1, x + w / 2)); cy = max(SH / z / 2 + 1, min(SH - SH / z / 2 - 1, y + h / 2)); g = GONE.get(e, 99)
        out["zooms"].append({"id": f"line {n}", "from": round(a, 2), "to": round(b, 2), "cx": round(cx), "cy": round(cy), "scale": z})
        out["frames"].append({"id": f"line {n}", "element": e, "x": x, "y": y, "w": w, "h": h, "from": round(min(a + .6, t - .2), 2), "to": round(min(b - .3, g), 2), "style": m["style"]})
    seen = set()
    for r in c["speed"]:
        n = re.sub(r"\D", "", str(r.get("after_line"))) if isinstance(r, dict) else ""; n = int(n) if n else 0
        if n not in IDLE: raise ValueError(f"speed: after line {n} there is no still stretch of 3 seconds without speech")
        if n in seen: raise ValueError(f"speed: after line {n} stands twice")
        if r.get("pace") not in ("fast", "faster"): raise ValueError(f"speed after line {n}: pace is {r.get('pace')!r}, allowed fast, faster")
        seen.add(n); a, b = IDLE[n]; a += .15; b -= .1; out["speed"].append({"id": f"after line {n}", "from": round(a, 2), "to": round(b, 2), "factor": round((b - a) / (1.3 if r["pace"] == "fast" else .8), 1)})
    for k in KEYS: out[k].sort(key=lambda r: r["from"])
    return out
def rows(res, k):
    v = res.get(k) if isinstance(res, dict) else None; return [r for r in v if isinstance(r, dict)] if isinstance(v, list) else []
def nr(i, word): m = re.fullmatch(rf"\s*(?:{word}\s*)?(\d+)\s*", str(i).lower()); return int(m[1]) if m else None
def check(res):
    F = []; half = lambda n, t=0: "first half" if (n or 0) <= 4 and t < 28 else "second half"; res = res if isinstance(res, dict) else {}
    def bad(k, s, n=None): F.append({"key": k, "text": s, **({"piece": half(n)} if n else {})})
    for k in KEYS:
        if not isinstance(res.get(k), list): bad(k, f"{k} is missing or no list")
        elif any(not isinstance(r, dict) for r in res[k]): bad(k, f"{k}: a row is no object")
    T = {}
    for k, word, ok, fields in (("zooms", "line", NEED, ("from", "to", "cx", "cy", "scale")), ("frames", "line", NEED, ("x", "y", "w", "h", "from", "to")), ("speed", "after line", IDLE, ("from", "to", "factor"))):
        T[k] = {}
        for r in rows(res, k):
            n = nr(r.get("id"), word)
            if n is None: bad(k, f"{k}: the id {r.get('id')!r} must be \"{word} <number>\""); continue
            if n not in ok:
                bad(k, f"{k} {word} {n}: must not be there, " + ("no element named in this line is clicked during it" if k != "speed" else "no still stretch of 3 seconds without speech follows this line"), n); continue
            if n in T[k]: bad(k, f"{k} {word} {n}: stands twice", n); continue
            miss = [f for f in fields if not num(r.get(f))]
            if miss: bad(k, f"{k} {word} {n}: {', '.join(miss)} must be a number", n); T[k][n] = None; continue
            T[k][n] = r
        for n in ok:
            if n not in T[k]: bad(k, f"{k}: {word} {n} is missing" + (f" (\"{NEED[n][1]}\" is named and clicked at {NEED[n][0]:.2f} s)" if k != "speed" else f" (nothing happens from {ok[n][0]:.2f} to {ok[n][1]:.2f} s and nobody speaks)"), n)
    e = .06; Z = {n: r for n, r in T["zooms"].items() if r}
    for n, r in sorted(Z.items()):
        t, el = NEED[n]; x, y, w, h = EL[el]; a, b, z = r["from"], r["to"], r["scale"]
        if not .3 - e <= t - a <= 2.5 + e: bad("zooms", f"zooms line {n}: begins at {a:.2f}, that is {t - a:.2f} s before the click at {t:.2f}; allowed are 0.3 to 2.5", n)
        if b - t < 1 - e: bad("zooms", f"zooms line {n}: ends at {b:.2f}, {b - t:.2f} s after the click at {t:.2f}; at least 1.0 is needed", n)
        if not 2 - e <= b - a <= 6.5 + e: bad("zooms", f"zooms line {n}: lasts {b - a:.2f} s, allowed 2.0 to 6.5", n)
        if not 1.39 <= z <= 3.01: bad("zooms", f"zooms line {n}: scale {z}, allowed 1.4 to 3.0", n); continue
        vw, vh = SW / z, SH / z; l, u = r["cx"] - vw / 2, r["cy"] - vh / 2
        if l < -3 or u < -3 or l + vw > SW + 3 or u + vh > SH + 3: bad("zooms", f"zooms line {n}: what is seen reaches from x {l:.0f} to {l + vw:.0f} and y {u:.0f} to {u + vh:.0f}, outside the page of 1920 x 1080", n)
        if x - l < 13 or y - u < 13 or l + vw - x - w < 13 or u + vh - y - h < 13: bad("zooms", f"zooms line {n}: \"{el}\" (box {x},{y},{w},{h}) is not wholly seen with 15 pixels around it; seen is x {l:.0f} to {l + vw:.0f}, y {u:.0f} to {u + vh:.0f}", n)
        if not .148 <= w / vw <= .705: bad("zooms", f"zooms line {n}: \"{el}\" is {100 * w / vw:.0f} percent as wide as what is seen, allowed 15 to 70 (scale {z})", n)
    s = sorted(Z.items(), key=lambda p: p[1]["from"])
    for (n, a), (m, b) in zip(s, s[1:]):
        if b["from"] - a["to"] < .5 - e: bad("zooms", f"zooms line {m}: begins {b['from'] - a['to']:.2f} s after the end of the zoom of line {n}, at least 0.5 is needed", m)
    for n, r in sorted(T["frames"].items()):
        if not r: continue
        t, el = NEED[n]; B = EL[el]; a, b = r["from"], r["to"]
        if str(r.get("element")).strip().strip('"').lower() != el.lower(): bad("frames", f"frames line {n}: element is {r.get('element')!r}, clicked and named is \"{el}\"", n)
        if any(abs(r[k] - v) > 8.5 for k, v in zip("xywh", B)): bad("frames", f"frames line {n}: box {r['x']},{r['y']},{r['w']},{r['h']} is more than 8 pixels off the box of \"{el}\" in the log ({','.join(map(str, B))})", n)
        if a > t + e: bad("frames", f"frames line {n}: begins at {a:.2f}, after the click at {t:.2f}", n)
        if b - a < 1 - e: bad("frames", f"frames line {n}: is seen for {b - a:.2f} s, at least 1.0 is needed", n)
        if n in Z and (a < Z[n]["from"] - e or b > Z[n]["to"] + e): bad("frames", f"frames line {n}: {a:.2f} to {b:.2f} is not inside its zoom ({Z[n]['from']:.2f} to {Z[n]['to']:.2f})", n)
        if b > GONE.get(el, 99) + e: bad("frames", f"frames line {n}: ends at {b:.2f} but \"{el}\" is gone from the page at {GONE[el]:.2f}", n)
        if r.get("style") not in ("line", "glow", "dim"): bad("frames", f"frames line {n}: style is {r.get('style')!r}, allowed line, glow, dim", n)
    st = [r.get("style") for r in T["frames"].values() if r]
    if len(st) == len(NEED) and max(st.count(x) for x in st) < 5: bad("frames", f"frames: at most {max(st.count(x) for x in st)} have the same style, at least 5 are needed")
    for n, r in sorted(T["speed"].items()):
        if not r: continue
        a, b = r["from"], r["to"]; p, q = IDLE[n]; f = r["factor"]
        if a < p - .3 - e or b > q + .3 + e: bad("speed", f"speed after line {n}: {a:.2f} to {b:.2f} reaches more than 0.3 s beyond the still stretch ({p:.2f} to {q:.2f})", n)
        if min(b, q) - max(a, p) < .8 * (q - p) - e: bad("speed", f"speed after line {n}: {a:.2f} to {b:.2f} covers {max(0, min(b, q) - max(a, p)):.2f} s of the still stretch {p:.2f} to {q:.2f}, at least {.8 * (q - p):.2f} are needed", n)
        for i, x, y, _ in SAY:
            if min(b, y) - max(a, x) > e: bad("speed", f"speed after line {n}: {a:.2f} to {b:.2f} overlaps the spoken line {i} ({x} to {y})", n)
        for i, z in Z.items():
            if min(b, z["to"]) - max(a, z["from"]) > e: bad("speed", f"speed after line {n}: {a:.2f} to {b:.2f} overlaps the zoom of line {i} ({z['from']:.2f} to {z['to']:.2f})", n)
        if not 2 <= f <= 8: bad("speed", f"speed after line {n}: factor {f}, allowed 2 to 8", n)
        elif b > a and not .47 <= (b - a) / f <= 1.55: bad("speed", f"speed after line {n}: lasts {(b - a) / f:.2f} s when played, allowed 0.5 to 1.5", n)
    return F[:12]
def _g(r, k, n, word="line"): return next((x for x in rows(r, k) if nr(x.get("id"), word) == n), {})
NOTES = [{"text": "Go a bit closer when Holiday Reads is clicked.", "may": ["zooms[line 2].scale", "zooms[line 2].cx", "zooms[line 2].cy"], "done": lambda b, a: num(_g(a, "zooms", 2).get("scale")) and _g(a, "zooms", 2)["scale"] >= min(3, (_g(b, "zooms", 2).get("scale") or 9) * 1.08)},
 {"text": "The waiting before Return date still feels long to me, run it faster.", "may": ["speed[after line 5].factor"], "done": lambda b, a: num(_g(a, "speed", 5, "after line").get("factor")) and _g(a, "speed", 5, "after line")["factor"] >= min(8, (_g(b, "speed", 5, "after line").get("factor") or 9) * 1.1)},
 {"text": "I don't like the frame around Can edit. Take another sort of frame there, only there.", "may": ["frames[line 5].style"], "done": lambda b, a: _g(a, "frames", 5).get("style") in ("line", "glow", "dim") and _g(a, "frames", 5).get("style") != _g(b, "frames", 5).get("style")}]
# ---------- the picture: the page of the recording, seen through the zoom
W, H = 960, 540
STILLS = [8.7, 18.6, 25.5, 31.4, 37, 48.6]
def page(t):
    o = []; R = lambda x, y, w, h, f, r=10, s="none", sw=2: o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
    T = lambda x, y, s, z=24, f="#2B2F3A", w=400, a="start": o.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{z}" font-weight="{w}" fill="{f}" text-anchor="{a}">{escape(s)}</text>')
    R(0, 0, SW, SH, "#F6F4EF", 0); R(0, 0, 420, SH, "#ECE8DF", 0); R(0, 0, SW, 64, "#33415C", 0); T(40, 43, "Shelf by shelf", 28, "#fff", 700)
    on = "Lent" if t >= 57.25 else "Holiday Reads" if t >= 8.75 else "All books"; T(110, 200, "YOUR SHELVES", 18, "#8A8577", 700)
    for i, (n, y) in enumerate((("All books", 236), ("Kitchen", 324), ("Holiday Reads", 412), ("Crime", 508), ("For the children", 604), ("Lent", 700))):
        h = EL.get(n, (0, 0, 0, 56))[3]; w = EL.get(n, (0, 0, 300))[2]; R(96, y, w, h, "#D5DCEB" if n == on else "#F6F4EF", 12); o.append(f'<circle cx="124" cy="{y + h / 2}" r="9" fill="{["#C97B63", "#D9A441", "#5E9C8F", "#6B6FA8", "#A8658E", "#7A8B53"][i]}"/>'); T(146, y + h / 2 + 8, n, 24)
    R(96, 880, 220, 56, "none", 12, "#A9A393"); T(206, 916, "+ New shelf", 23, "#6C6759", 400, "middle"); R(560, 96, 520, 48, "#fff", 24, "#D8D2C4"); T(592, 128, "Search", 22, "#A9A393")
    load = 8.75 <= t < 15.75
    if t >= 15.75 or t < 8.75: R(1480, 96, 120, 48, "#fff", 10, "#D8D2C4"); T(1540, 128, "Sort", 22, a="middle")
    if t >= 15.75: R(1720, 96, 132, 48, "#33415C", 10); T(1786, 128, "Share", 23, "#fff", 700, "middle")
    if not load:
        n = 1 if t >= 57.25 else 12; col = ["#C97B63", "#33415C", "#D9A441", "#5E9C8F", "#A8658E", "#6B6FA8", "#7A8B53", "#B5533C"]; k0 = 3 if t >= 15.75 else 0
        for i in range(n): x, y = 480 + i % 6 * 228, 210 + i // 6 * 390; c = col[(i * 3 + k0) % 8]; R(x, y, 190, 270, c, 8); R(x + 18, y + 30, 154, 14, "#fff", 4); R(x + 18, y + 56, 100, 10, "#ffffff99", 4); o.append(f'<circle cx="{x + 95}" cy="{y + 170}" r="44" fill="#ffffff40"/>'); R(x, y + 288, 150, 14, "#CFC9BB", 4); R(x, y + 312, 96, 12, "#E0DBCF", 4)
    if 17 <= t < 17.5: R(1480, 150, 220, 180, "#fff", 10, "#D8D2C4"); [T(1504, 192 + i * 50, s, 22) for i, s in enumerate(("by title", "by author", "by colour"))]
    ring = lambda x, y, r: o.append(f'<path d="M{x} {y - r} A{r} {r} 0 1 1 {x - r} {y}" fill="none" stroke="#5E7BB5" stroke-width="{r / 4}" stroke-linecap="round" transform="rotate({t * 300 % 360:.0f} {x} {y})"/>')
    if load: ring(1150, 540, 44)
    if 18.75 <= t < 49.25:
        R(0, 0, SW, SH, "#1D223044", 0); R(560, 260, 800, 600, "#fff", 22); T(610, 336, "Share this shelf", 34, w=700); R(610, 380, 700, 60, "#fff", 10, "#4C7BD9" if t >= 23.75 else "#CFC9BB", 3); s = "".join(c for a, c in TYPED.items() if a <= t); T(632, 419, s or "Invite", 26, "#2B2F3A" if s else "#A9A393")
        if 34 <= t < 39.75: ring(1276, 410, 14)
        if t >= 39.75: o.append('<path d="M1264 411 l9 9 l17 -20" fill="none" stroke="#3E9B62" stroke-width="5" stroke-linecap="round"/>')
        T(610, 531, "Can edit", 26); off = ease((t - 31) / .25); T(1106, 531, "off" if off > .5 else "on", 22, "#8A8577"); R(1180, 500, 130, 44, "#CFC9BB" if off > .5 else "#3E9B62", 22); o.append(f'<circle cx="{1286 - off * 82:.0f}" cy="522" r="17" fill="#fff"/>')
        R(610, 580, 340, 56, "#fff", 10, "#CFC9BB"); T(632, 617, "8 January" if t >= 43.75 else "Return date", 24, "#2B2F3A" if t >= 43.75 else "#8A8577"); o.append('<path d="M912 603 l9 10 l9 -10" fill="none" stroke="#8A8577" stroke-width="3"/>')
        R(900, 760, 170, 60, "#fff", 12, "#CFC9BB"); T(985, 799, "Cancel", 25, a="middle"); R(1110, 760, 200, 60, "#A9B3C6" if t >= 48.75 else "#33415C", 12); T(1210, 799, "Send invite", 25, "#fff", 700, "middle")
        if 42.25 <= t < 43.75: R(610, 640, 340, 150, "#fff", 10, "#CFC9BB"); T(632, 673, "one week", 23); R(610, 690, 340, 48, "#E3E9F5", 0); T(632, 722, "two weeks", 23); T(632, 771, "four weeks", 23)
    if 50.5 <= t < 54.5: ring(960, 540, 44)
    if 54.5 <= t: R(760, 970, 400, 64, "#2F6B4A", 32); T(960, 1011, "Invite sent", 26, "#fff", 700, "middle")
    x, y = pointer(t); c = next((t - a for a, _, _ in CLICKS if 0 <= t - a < .5), None)
    if c is not None: o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{14 + c * 90:.0f}" fill="none" stroke="#E4572E" stroke-width="6" opacity="{1 - c * 2:.2f}"/>')
    return "".join(o), f'<path d="M{x:.0f} {y:.0f} l0 40 l10 -9 l7 17 l8 -4 l-7 -16 l14 -1Z" fill="#111" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>'
def svg(res, t):
    ok = lambda r, *k: all(num(r.get(x)) for x in k); cx, cy, z = SW / 2, SH / 2, 1.0
    for r in rows(res, "zooms"):
        if ok(r, "from", "to", "cx", "cy", "scale") and r["from"] <= t <= r["to"]:
            d = min(.6, max(.05, (r["to"] - r["from"]) / 3)); p = ease((t - r["from"]) / d) * ease((r["to"] - t) / d); z = 1 + (max(.2, min(12, r["scale"])) - 1) * p; cx, cy = cx + (r["cx"] - cx) * p, cy + (r["cy"] - cy) * p
    vw, vh = SW / z, SH / z; pg, ptr = page(t); o = [f'<rect x="-9999" y="-9999" width="30000" height="30000" fill="#15171E"/>', pg]
    for r in rows(res, "frames"):
        if ok(r, "from", "to", "x", "y", "w", "h") and r["from"] <= t <= r["to"] and r["w"] > 0 and r["h"] > 0:
            a = min(1, ease((t - r["from"]) / .25), ease((r["to"] - t) / .25)); x, y, w, h = r["x"] - 7, r["y"] - 7, r["w"] + 14, r["h"] + 14; box = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="14"'; s = r.get("style")
            if s == "dim": o.append(f'<path fill-rule="evenodd" d="M-99 -99 H2100 V1200 H-99Z M{x} {y} V{y + h} H{x + w} V{y}Z" fill="#10131C" opacity="{.6 * a:.2f}"/><rect {box} fill="none" stroke="#fff" stroke-width="{4 / z + 1:.1f}" opacity="{a:.2f}"/>')
            elif s == "glow": o += [f'<rect {box} fill="none" stroke="#FFB238" stroke-width="{q / z:.1f}" opacity="{v * a:.2f}"/>' for q, v in ((34, .18), (22, .28), (10, 1))]
            else: o.append(f'<rect {box} fill="none" stroke="#E4572E" stroke-width="{10 / z:.1f}" opacity="{a:.2f}"/>')
    o.append(ptr); over = []
    for r in rows(res, "speed"):
        if ok(r, "from", "to", "factor") and r["from"] <= t <= r["to"]: over.append(f'<g transform="translate(826 34)"><rect width="104" height="46" rx="23" fill="#15171E" fill-opacity=".85"/><path d="M18 13 l14 10 l-14 10Z M33 13 l14 10 l-14 10Z" fill="#fff"/><text x="55" y="31" font-family="Arial" font-weight="700" font-size="21" fill="#fff">{r["factor"]:g}x</text></g>')
    say = next((s for _, a, b, s in SAY if a <= t <= b), None)
    if say: w = len(say) * 11.4 + 44; over.append(f'<rect x="{480 - w / 2:.0f}" y="478" width="{w:.0f}" height="42" rx="21" fill="#15171E" fill-opacity=".88"/><text x="480" y="506" font-family="Arial" font-size="22" fill="#fff" text-anchor="middle">{escape(say)}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540"><svg width="960" height="540" viewBox="{cx - vw / 2:.1f} {cy - vh / 2:.1f} {vw:.1f} {vh:.1f}">{"".join(o)}</svg>{"".join(over)}</svg>'
def text(res):
    o = [f"zoom {r.get('id')}: {r.get('from')} to {r.get('to')} s, middle {r.get('cx')},{r.get('cy')}, scale {r.get('scale')}" for r in rows(res, "zooms")]
    o += [f"frame {r.get('id')}: \"{r.get('element')}\" {r.get('x')},{r.get('y')},{r.get('w')},{r.get('h')}, {r.get('from')} to {r.get('to')} s, {r.get('style')}" for r in rows(res, "frames")]
    return "\n".join(o + [f"speed {r.get('id')}: {r.get('from')} to {r.get('to')} s, {r.get('factor')} times" for r in rows(res, "speed")])
_Z = [(2, 7.0, 10.6, 420, 444, 2.4), (3, 17.2, 20.8, 1558, 204, 2.65), (4, 22.0, 28.2, 960, 420, 1.7), (5, 29.4, 33.8, 1200, 520, 2.5), (6, 40.3, 45.2, 780, 640, 2.2), (7, 46.6, 50.4, 1190, 780, 2.4), (8, 55.3, 59.4, 400, 728, 2.4)]
_F = [(2, 7.5, 10.2), (3, 17.7, 20.4), (4, 22.6, 27.8), (5, 30.0, 33.4), (6, 40.9, 44.8), (7, 47.1, 49.2), (8, 55.9, 59.0)]
GOOD = {"zooms": [{"id": f"line {n}", "from": a, "to": b, "cx": x, "cy": y, "scale": z} for n, a, b, x, y, z in _Z],
 "frames": [{"id": f"line {n}", "element": NEED[n][1], **dict(zip("xywh", EL[NEED[n][1]])), "from": a, "to": b, "style": "glow" if n == 7 else "line"} for n, a, b in _F],
 "speed": [{"id": "after line 2", "from": 11.1, "to": 15.6, "factor": 4}, {"id": "after line 5", "from": 34.4, "to": 39.6, "factor": 4.5}, {"id": "after line 7", "from": 50.9, "to": 54.4, "factor": 3}]}
def _bad(k, i, **kw):
    r = json.loads(json.dumps(GOOD)); r[k][i].update(kw); return r
_x = json.loads(json.dumps(GOOD)); _x["frames"].pop(5); _y = json.loads(json.dumps(GOOD)); _y["speed"].append({"id": "after line 1", "from": 1, "to": 4.5, "factor": 3})
BAD = [(_bad("zooms", 1, cx=1786, cy=120), "outside the page"), (_bad("zooms", 2, scale=2.6), "percent"), (_bad("zooms", 0, **{"from": 8.6}), "before the click"), (_bad("frames", 5, to=50.3), "gone"), (_x, "missing"), (_y, "must not be there"),
       (_bad("speed", 1, factor=2), "when played"), (_bad("frames", 3, x=1246), "off the box"), (_bad("zooms", 6, cx=960), "not wholly seen"), (_bad("speed", 0, **{"from": 9.5}), "overlaps")]
GOOD_CHOICE = {"moments": [{"line": n, "element": NEED[n][1], "size": s, "style": "dim" if n == 5 else "glow"} for n, s in ((2, "middle"), (3, "middle"), (4, "close"), (5, "wide"), (6, "middle"), (7, "middle"), (8, "middle"))], "speed": [{"after_line": 2, "pace": "fast"}, {"after_line": 5, "pace": "faster"}, {"after_line": 7, "pace": "fast"}]}
