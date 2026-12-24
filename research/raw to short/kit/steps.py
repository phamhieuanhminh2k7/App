# STEPS TO A RESULT: the list of steps that STAYS under the picture and ticks, the number large at its word, the wait as a clock or a sign. One row of the edit:
#   "lasting": {"show": "steps", "steps": [...2 to 7...], "at": 0 (second it comes, or "on": words), "end": words | "end at": second (all steps close up into one list), "room": [x0, y0, x1, y1] (left out = under the window)}
# A step: "say" (what the hands do, at most 16 letters) | "on": words, or "at": second (it opens) | "done": words, or "done at": second: THE HANDS HAVE FINISHED IT (the tick; left out = when the next opens)
#   "numbers": [{"value": "100 g", "on": word, "start": "91" (counts from it)}] at most 3: large at the word, then it stays small at the end of the step's row (the last one)
#   "wait": {"value": "10 min", "on": word | "at": second, "until": word | "until at": second, "way": "clock" | "sign"}
#       clock: the minutes run down with the picture; only where the plan of the cut SPEEDS the picture of this wait up. sign: "10 min later" beside a still clock: for time that was not filmed. The code refuses a clock over a picture at its own speed.
#   "form": "list" (usual: all steps stand there, the one at work is open) | "counter" (a bar that fills, and only the step at work, large; at the end the whole list stands there if there is room): for a person who writes little and cuts quickly; it needs only 380 lines, so the picture may be 1080 high
# Only what is said or seen in the film is a number. A coming step is shown pale from the start, so the viewer knows how long the way is.
# As a thing laid on the footage, without the list: {"thing": "clock", "from": words, "to": words, "value": "10 min", "way": "clock" | "sign"}
from things_ground import *
import lasting as LA
OPEN = 14
SAID = {"half": .5, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "forty-five": 45, "fifty": 50, "sixty": 60, "ninety": 90, "hundred": 100}
def numbers_in(t): return [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", str(t)) if x.replace(",", "")]
def heard(words, v):
    """are the numbers of this value among the words of the film?"""
    if any(plain(w["w"]) in ("hour", "hours") for w in words): v = re.sub(r"\b1 h\b", "h", str(v))       # "an hour" is one hour
    H_ = {n for w in words for n in numbers_in(w["w"])} | {SAID[plain(w["w"])] for w in words if plain(w["w"]) in SAID}; return all(n in H_ for n in numbers_in(v))
def quick(base, f0, f1):
    """the share of these frames in which the picture runs faster than it was filmed (from the log of the cut)"""
    t = open(base[:-4] + ".cut.txt", encoding="utf-8").read(); R = [(float(a), float(b), float(k)) for a, b, k in re.findall(r"^\s*([\d.]+) to\s+([\d.]+) s\s+=.*?\(([\d.]+) times as fast\)", t, re.M)]
    return sum(max(0, min(f1 / FPS, b) - max(f0 / FPS, a)) for a, b, k in R if k > 1.3) / max(.01, (f1 - f0) / FPS), max([k for a, b, k in R if a < f1 / FPS and b > f0 / FPS] or [1])
def seconds_of(v):
    """"10 min" -> 600; "1 h 30" -> 5400; "5-6 min" -> 360; "40 s" -> 40"""
    t = str(v).lower().replace("–", "-"); h = re.search(r"([\d.]+)\s*(?:h|std)", t); m = re.search(r"([\d.]+)\s*min", t); s = re.search(r"([\d.]+)\s*(?:s|sec)\b", t); x = (float(h[1]) * 3600 if h else 0) + (float(m[1]) * 60 if m else 0) + (float(s[1]) if s else 0)
    if h and not m and (r := re.search(r"h\w*\s+(\d+)", t)): x += float(r[1]) * 60
    if not x: raise Wrong(f"wait \"{v}\": say the time as \"10 min\", \"1 h 30 min\" or \"40 s\"")
    return x
def down(sec): sec = max(0, int(round(sec))); return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60}:{sec % 60:02d}"
def lettering(L, t, size, col, loud=True, rim=None):
    """a line of letters -> RGBA. The look may swell them ("type": {"swell": 0.03}) into fat round ones and give the loud ones a rim ("rim": colour)"""
    T = L["type"]; f = font(T["loud"] if loud else T["font"], size); sw = int(size * T.get("swell", 0)) if loud else 0; e = sw + (max(3, int(size * .055)) if rim else 0); x0, y0, x1, y1 = f.getbbox(t, anchor="ls", stroke_width=e); im = Image.new("RGBA", (x1 - x0 + 8, int(size * 1.02) + 2 * e + 8), (*(colour(L, rim) if rim else col), 0)); d = ImageDraw.Draw(im); at = (4 - x0, 4 + e + size * .78)
    if rim: d.text(at, t, font=f, fill=(*colour(L, rim), 255), anchor="ls", stroke_width=e, stroke_fill=(*colour(L, rim), 255))
    d.text(at, t, font=f, fill=(*col, 255), anchor="ls", stroke_width=sw, stroke_fill=(*col, 255)); return np.array(im)
def premul(a): al = a[..., 3:].astype(np.uint16); return np.dstack([(a[..., 2::-1] * al // 255).astype(np.uint8), a[..., 3]])       # RGBA -> what things_ground lays (BGR, premultiplied)
def dial(L, d, part, col, face, hand=None, turn=0):
    """a kitchen clock of d pixels: `part` 1 -> 0 of its field is still full"""
    k = 3; S = d * k; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); r = ImageDraw.Draw(im); w = S * .055; r.ellipse((2, 2, S - 3, S - 3), fill=(*(hand or col), 255)); r.ellipse((w, w, S - w, S - w), fill=(*face, 255))
    if part > 0: r.pieslice((w * 1.9, w * 1.9, S - w * 1.9, S - w * 1.9), -90, -90 + 360 * min(1, part), fill=(*col, 255))
    c = S / 2; a = math.radians(-90 + 360 * part + turn)
    for i in range(12): q = math.radians(30 * i); r.line([(c + math.cos(q) * S * .40, c + math.sin(q) * S * .40), (c + math.cos(q) * S * .44, c + math.sin(q) * S * .44)], fill=(*(hand or col), 255), width=int(S * .018))
    r.line([(c, c), (c + math.cos(a) * S * .36, c + math.sin(a) * S * .36)], fill=(*(hand or col), 255), width=int(S * .045)); r.ellipse((c - S * .045, c - S * .045, c + S * .045, c + S * .045), fill=(*(hand or col), 255)); return np.array(im.resize((d, d), Image.LANCZOS))
def box_tick(L, d, state, u, line, good, seed=0):
    """the little box of a row: empty | open (filled in the accent) | done (the tick draws itself, u 0-1). A hand's box and tick when the look has a hand"""
    k = 2; S = d * k; a = np.zeros((S, S, 4), np.uint8); a[..., :3] = line; m = S * .14; P = [(m, m), (S - m, m), (S - m, S - m), (m, S - m)]; LL = {**L, "line": {**L["line"], "wobble": L["line"]["wobble"] * k}}; w = max(3, int(S * .075)); im = Image.fromarray(a); r = ImageDraw.Draw(im)
    if state == "done": r.rounded_rectangle((m, m, S - m, S - m), S * .1, fill=(*good, 255))
    a = np.array(im); stroke(a, hand(P, LL, seed, closed=True), good if state == "done" else line, w)
    if state == "open": q = Image.fromarray(a); ImageDraw.Draw(q).rounded_rectangle((S * .3, S * .3, S * .7, S * .7), S * .06, fill=(*line, 255)); a = np.array(q)
    if state == "done" and u > 0: stroke(a, hand([(S * .2, S * .52), (S * .42, S * .74), (S * .98, S * .06)], LL, seed + 1), (20, 20, 20), int(S * .2), u); stroke(a, hand([(S * .2, S * .52), (S * .42, S * .74), (S * .98, S * .06)], LL, seed + 1), (255, 255, 255), int(S * .12), u)
    return cv2.resize(a, (d, d), interpolation=cv2.INTER_AREA)

class Steps:
    def __init__(s, show, it, still):
        s.show, s.it, s.L = show, it, show.look; T = show.words; wy = show.d.get("window"); s.room = R = it.get("room") or ([50, wy + 150, 1030, 1640] if wy else None); s.C = lambda n: colour(s.L, n); s.kept = {}
        if not R: raise Wrong("lasting: the film fills the whole upright picture; give \"room\": [x0, y0, x1, y1], or cut with \"frame\": \"window\"")
        def frame(q, a, b, n, far=None):
            if q.get(b) is not None: return clampi(q[b] * FPS, 0, show.n)
            if not q.get(a): return far
            i = find(T, q[a], q.get("near"))
            if i is None: raise Wrong(f"lasting step {n}: \"{q[a]}\" is not said in the cut film")
            return show.at(i)
        S = it.get("steps") or []
        if not 2 <= len(S) <= 7: raise Wrong(f"lasting: {len(S)} steps; it stands with 2 to 7")
        s.form = it.get("form", "list")
        if s.form not in ("list", "counter"): raise Wrong("lasting: \"form\" is \"list\" or \"counter\"")
        if s.form == "counter" and R[3] - R[1] < 330: raise Wrong(f"lasting: a counter needs 330 lines, there are {R[3] - R[1]}; \"window\": 1080 or less in the plan")
        if s.form == "list" and (R[3] - R[1]) / len(S) < 78: raise Wrong(f"lasting: {len(S)} steps in {R[3] - R[1]} lines are too small for a phone; fewer steps, or \"window\": 608 or 810 in the plan")
        s.first = frame(it, "on", "at", 0, 0); s.S = []; s.odd = []
        for n, q in enumerate(S, 1):
            f = frame(q, "on", "at", n)
            if f is None: raise Wrong(f"lasting step {n}: when does it open? \"on\": words, or \"at\": second")
            if not q.get("say") or len(q["say"]) > 16: raise Wrong(f"lasting step {n}: \"say\" wants 1 to 16 letters, it is \"{q.get('say', '')}\"")
            s.S.append({"say": q["say"], "f": max(f, s.first), "done": frame(q, "done", "done at", n), "n": [], "w": None})
        for n, (a, b) in enumerate(zip(s.S, s.S[1:]), 1):
            if b["f"] - a["f"] < 24: raise Wrong(f"lasting: step {n + 1} opens {(b['f'] - a['f']) / FPS:.1f} s after step {n}; a step needs 0.8 s, and they stand in the order of the film")
            if a["done"] is None or a["done"] > b["f"]: a["done"] = b["f"]
        s.end = frame(it, "end", "end at", 0, None); z = s.S[-1]; z["done"] = z["done"] if z["done"] is not None else s.end if s.end is not None else show.n - 45; s.end = max(s.end if s.end is not None else z["done"] + 20, z["done"])
        for n, (q, o) in enumerate(zip(S, s.S), 1):
            nx = s.S[n]["f"] if n < len(S) else s.end
            if o["done"] < o["f"] + 15: raise Wrong(f"lasting step {n}: it is done {(o['done'] - o['f']) / FPS:.1f} s after it opens; it needs half a second")
            if len(q.get("numbers") or []) > 3: raise Wrong(f"lasting step {n}: at most 3 numbers")
            for v in q.get("numbers") or []:
                f = frame(v, "on", "at", n, o["f"]); val = str(v["value"])
                if len(val) > 11: raise Wrong(f"lasting step {n}: the number \"{val}\" is longer than 11 letters")
                if not o["f"] <= f < nx: raise Wrong(f"lasting step {n}: the number \"{val}\" comes at {f / FPS:.1f} s, outside its step ({o['f'] / FPS:.1f} to {nx / FPS:.1f} s)")
                if not heard(T, val): s.odd.append(f"the number \"{val}\" is not heard in the cut film: it must stand in the picture, or be said in the raw film")
                o["n"].append({"f": f, "value": val, "start": v.get("start")})
            if w := q.get("wait"):
                a = frame(w, "on", "at", n, o["f"]); b = frame(w, "until", "until at", n, min(o["done"], nx)); sec = seconds_of(w["value"]); way = w.get("way", "clock")
                if way not in ("clock", "sign"): raise Wrong(f"lasting step {n}: a wait goes by \"clock\" or \"sign\"")
                if not o["f"] <= a < b <= nx: raise Wrong(f"lasting step {n}: the wait from {a / FPS:.1f} to {b / FPS:.1f} s is not inside its step ({o['f'] / FPS:.1f} to {nx / FPS:.1f} s)")
                if b - a < 30: raise Wrong(f"lasting step {n}: {(b - a) / FPS:.1f} s are too short for a wait; it needs 1 s")
                honest(show, a, b, way, f"lasting step {n}")
                if not heard(T, w["value"]): s.odd.append(f"the wait \"{w['value']}\" is not heard in the cut film: it must be said in the raw film")
                o["w"] = {"f": a, "b": b, "sec": sec, "value": str(w["value"]), "way": way}
        show.note("lasting", "steps", s.first, show.n, R, mode="lasting", words=" | ".join(o["say"] for o in s.S), **({"odd": s.odd} if s.odd else {}))
        for o in s.S:
            show.note("step", "opens", o["f"], min(show.n, o["f"] + OPEN), None, words=o["say"]); show.note("step", "tick", o["done"], min(show.n, o["done"] + OPEN), None, words=o["say"])
            for v in o["n"]: show.note("step", "number", v["f"], min(show.n, v["f"] + OPEN), None, words=v["value"])
            if o["w"]: show.note("step", "wait by " + o["w"]["way"], o["w"]["f"], o["w"]["b"], None, words=o["w"]["value"])
        if s.odd: print("LOOK AT:", "; ".join(s.odd))
        n = len(s.S); s.h = R[3] - R[1]; s.small = min(96, s.h / n * .98 if n > 5 else 96); s.big = min(max(190, s.h - (n - 1) * min(s.small, 74)), 330); s.small = min(s.small, (s.h - s.big) / (n - 1)); s.z = int(min(58, s.small * .72)); fits = lambda t, z: font(s.L["type"]["loud"], z).getlength(t); s.nz = int(min(96, s.big * .34)); s.nz = int(min([s.nz] + [s.nz * 700 / max(1, fits(o["say"], s.nz)) for o in s.S])); s.vz = int(s.big * .5)
    # ----- one picture kept for each thing that does not change
    def keep(s, key, make):
        if key not in s.kept: s.kept[key] = make()
        return s.kept[key]
    def u(s, f, f0, n=OPEN): return float(f >= f0) if s.L["motion"]["in"] == "none" else ease((f - f0 + 1) / n, "soft")
    def openness(s, f):
        """how far each row is open (0-1), and how far its room for a number"""
        A = []
        for i, o in enumerate(s.S):
            to = s.S[i + 1]["f"] if i + 1 < len(s.S) else s.end; a = s.u(f, o["f"]) * (1 - s.u(f, to)); g = min([v["f"] for v in o["n"]] + ([o["w"]["f"]] if o["w"] else []) or [10 ** 9]); A.append((a, a * s.u(f, g)))
        return A
    def draw(s, a, f):
        if f < s.first: return
        if s.form == "counter" and s.counter(a, f): return
        x0, y0, x1, y1 = s.room; A = s.openness(f); n = len(s.S); come = s.u(f, s.first, 10); shut = s.small; even = min(104, s.h / n); all_shut = s.u(f, s.end); H_ = [shut + (even - shut) * all_shut + (s.big * .46 - shut) * p + s.big * .54 * q for p, q in A]; y = y0 + max(0, s.h - sum(H_)) * .12
        white, ac, good = s.C("text"), s.C("accent"), s.C("good")
        for i, (o, (p, q), h) in enumerate(zip(s.S, A, H_)):
            state = "done" if f >= o["done"] else "open" if f >= o["f"] else "empty"; pale = 1. if state != "empty" else .62; z = round(s.z * (1 + .16 * all_shut) + (s.nz - s.z) * p); hop = 1 + .1 * math.sin(clamp((f - o["f"]) / 10) * math.pi) if s.L["motion"]["in"] == "bounce" else 1; row = min(h, shut + (even - shut) * all_shut + (s.big * .46 - shut) * p); cy = y + row / 2; d = int(row * .74 if row < 84 else min(row * .7, 84)); u = clamp((f - o["done"] + 2) / 7)
            put(a, s.keep(("box", d, state, round(u, 1), i), lambda: box_tick(s.L, d, state, u, ac if state == "open" else white, good, i * 3 + 5)), x0 + 46, cy, 1 + (.22 * math.sin(clamp((f - o["done"]) / 9) * math.pi) if state == "done" else 0), 0, pale * come)
            t = s.keep(("say", i, z, p > .5), lambda: lettering(s.L, o["say"], z, white)); put(a, t, x0 + 104 + t.shape[1] / 2 * hop, cy, hop, 0, pale * come)
            last = [v for v in o["n"] if v["f"] <= f][-1:]; wt = o["w"] if o["w"] and f >= o["w"]["f"] else None; tail = last[0]["value"] if last else None; tail = wt["value"] if wt and (not last or wt["f"] >= last[0]["f"]) else tail
            if tail and q < .98:                                               # closed again: the number stays at the end of the row
                t = s.keep(("tail", i, tail, z if q == 0 else s.z), lambda: lettering(s.L, tail, z if q == 0 else s.z, ac)); w = t.shape[1]; put(a, t, x1 - w / 2, cy, 1, 0, come * clamp(1 - q * 2))
            if q > .02:
                cy2 = y + row + s.big * .25; al = come * clamp(q * 2 - 1) if s.L["motion"]["in"] != "none" else come
                if wt and (not last or wt["f"] >= last[0]["f"]): s.wait(a, f, wt, x0, x1, cy2, al, i)
                elif last: s.number(a, f, last[0], x0, x1, cy2, al, i)
            y += h
    def counter(s, a, f):
        """the bar and the one step at work -> True; False once the end has come and the whole list has room"""
        x0, y0, x1, y1 = s.room; n = len(s.S); roomy = s.h / n >= 68
        if f >= s.end and roomy: s.big = 0; s.small = min(96, s.h / n); s.z = int(min(54, s.small * .62)); return False
        white, ac, good = s.C("text"), s.C("accent"), s.C("good"); gap = 12; w = (x1 - x0 - gap * (n - 1)) / n; come = s.u(f, s.first, 10)
        for i, o in enumerate(s.S):
            x = int(x0 + i * (w + gap)); nx = s.S[i + 1]["f"] if i + 1 < n else s.end; u = 0. if f < o["f"] else 1. if f >= o["done"] else clamp((f - o["f"]) / max(1, o["done"] - o["f"])); q = a[int(y0):int(y0) + 22, x:int(x + w)]; q[:] = (q * .72 + np.array(white[::-1]) * .28).astype(np.uint8)
            if u: q[:, :max(1, int(q.shape[1] * u))] = (good if f >= o["done"] else ac)[::-1]
        now = [i for i, o in enumerate(s.S) if f >= o["f"]][-1:]
        if not now: return True
        i = now[0]; o = s.S[i]; row = 118; cy = y0 + 22 + 34 + row / 2; k = s.keep(("no", i), lambda: lettering(s.L, f"{i + 1}/{n}", 60, ac)); put(a, k, x0 + k.shape[1] / 2, cy + 8, 1, 0, come); z = int(min(92, 92 * 690 / max(1, font(s.L["type"]["loud"], 92).getlength(o["say"])))); t = s.keep(("cs", i, z), lambda: lettering(s.L, o["say"], z, white)); left = x0 + k.shape[1] + 34; put(a, t, left + t.shape[1] / 2, cy, 1, 0, come)
        if f >= o["done"]: d = 84; u = clamp((f - o["done"] + 2) / 7); put(a, s.keep(("cb", i, round(u, 1)), lambda: box_tick(s.L, d, "done", u, white, good, i * 3 + 5)), min(x1 - d / 2, left + t.shape[1] + 34 + d / 2), cy, 1)
        last = [v for v in o["n"] if v["f"] <= f][-1:]; wt = o["w"] if o["w"] and f >= o["w"]["f"] else None; keep_ = s.big, s.vz; s.big = min(330, (y1 - y0 - 22 - 34 - row) / .56 * .9); s.vz = int(s.big * .56); cy2 = cy + row / 2 + s.big * .3
        if wt and (not last or wt["f"] >= last[0]["f"]): s.wait(a, f, wt, x0 - 104, x1, cy2, come, i)
        elif last: s.number(a, f, last[0], x0 - 104, x1, cy2, come, i)
        s.big, s.vz = keep_; return True
    def number(s, a, f, v, x0, x1, cy, al, i):
        e = f - v["f"]; m = s.L["motion"]["in"]; z = {"bounce": lambda: ease((e + 2) / 12, "bounce"), "none": lambda: 1.08 if e < 3 else 1.}.get(m, lambda: 1 + .16 * (1 - ease((e + 1) / 9, "out")))(); t = v["value"]
        if v["start"] is not None and e < 26:
            m_ = re.match(r"^(\D*)([\d.,]+)(.*)$", t); p0, p1 = numbers_in(v["start"]), numbers_in(t)
            if m_ and p0 and p1: x = p0[0] + (p1[0] - p0[0]) * ease(e / 24, "out"); t = f"{m_[1]}{x:.0f}{m_[3]}" if "." not in m_[2] else f"{m_[1]}{x:.1f}{m_[3]}"
        size = int(min(s.vz, s.vz * 860 / max(1, font(s.L["type"]["loud"], s.vz).getlength(v["value"])))); p = s.keep(("num", i, t, size), lambda: lettering(s.L, t, size, s.C("accent"))); put(a, p, x0 + 104 + p.shape[1] / 2, cy, z, 0, al)
    def wait(s, a, f, w, x0, x1, cy, al, i):
        if f >= w["b"] + 6: s.number(a, f, {"f": w["b"] + 6, "value": w["value"], "start": None}, x0, x1, cy, al, i); return      # the wait is over: the plain time stands there, not a clock at zero
        d = int(s.big * .56) // 2 * 2; ac, wh, dk = s.C("accent"), s.C("text"), s.C("edge"); x = x0 + 104 + d / 2
        if w["way"] == "clock": u = 1 - clamp((f - w["f"]) / max(1, w["b"] - w["f"] - 4)); put(a, dial(s.L, d, u, ac, dk, wh), x, cy, 1, 0, al); t, z = down(w["sec"] * u), s.vz
        else: u = clamp((f - w["f"]) / 20); put(a, dial(s.L, d, 0, ac, dk, wh, turn=360 * ease(u, "soft") * (1 if s.L["motion"]["in"] != "none" else 0)), x, cy, 1, 0, al); t, z = f"{w['value']} later", int(s.vz * .8)
        room = x1 - x - d / 2 - 34; wide_ = down(w["sec"]) if w["way"] == "clock" else t; z = int(min(z, z * room / max(1, font(s.L["type"]["loud"], z).getlength(wide_) * 1.06))); p = s.keep(("wait", i, t, z), lambda: lettering(s.L, t, z, wh))
        left = x + d / 2 + 34; put(a, p, left + p.shape[1] / 2, cy, 1, 0, al)
        if len(s.kept) > 500: [s.kept.pop(k) for k in [k for k in s.kept if k[0] in ("wait", "num")][:300]]
def honest(show, a, b, way, who):
    share, k = quick(show.base, a, b)
    if way == "clock" and share < .5: raise Wrong(f"{who}: a clock that runs down stands over a picture that runs at its own speed ({a / FPS:.1f} to {b / FPS:.1f} s): that would be a lie. Speed this stretch up in the plan of the cut (\"speed\"), or \"way\": \"sign\"")
class Clock(Laid):
    """value, way: the wait laid on the footage"""
    def build(s, k):
        it = s.it; way = it.get("way", "clock"); sec = seconds_of(it["value"]); s.f1 = max(s.f1, s.f0 + 36); honest(s.show, s.f0, s.f1, way, f"thing {s.k + 1} (clock)"); d = int(210 * k); z = int((150 if way == "clock" else 96) * k); L = s.L; big = down(sec) if way == "clock" else f"{it['value']} later"; tw = lettering(L, big, z, (0, 0, 0)).shape[1]; air = 34 * k; w, h = d + tw + 3 * air, d + 2 * air; s.ground_under = s.K != "none" or s.ins; s.ground(w, h)
        paper = s.K in ("tape", "sticker"); ink = colour(L, "ink" if paper else "text"); fc = colour(L, "paper" if paper else "edge"); ac = colour(L, "accent"); f0, f1 = s.f0, s.f1
        def now(u, v, f):
            q = 1 - clamp((f - f0) / max(1, f1 - f0 - 8)); im = np.zeros((int(h), int(w), 4), np.uint8); put_rgba = LA.paste_rgba; put_rgba(im, dial(L, d, q if way == "clock" else 0, ac, fc, ink, 0 if way == "clock" else 360 * ease((f - f0) / 20, "soft")), int(air), int(air)); t = lettering(L, down(sec * q) if way == "clock" else big, z, ink, rim=None if paper else L["type"].get("rim")); put_rgba(im, t, int(2 * air + d), int(h / 2 - t.shape[0] / 2)); return premul(im)
        s.parts.append(Part(w / 2, h / 2, f0, make=now, live=True)); return w, h
THINGS = {"clock": Clock}
