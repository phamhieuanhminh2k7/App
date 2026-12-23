"""One order (a JSON file) -> a finished upright screen tutorial. The order says what is clicked and what is said; this file does the rest.
    python tutorial.py map   <order.json> [n]      what stands on the page (after step n), with the names to use + a picture
    python tutorial.py try   <order.json>          a quick walk through all steps: a sheet (before and after of every step) and the checks
    python tutorial.py make  <order.json> <out.mp4>    the film: 1080x1920, 30 pictures a second; <out>.png = one picture a second; the checks
    python tutorial.py voice <order.json>          the voice for the whole order, once, through the app's engine/voice.py (needs the owner's key)
Work files: C:/Users/<you>/kinds-work/screen tutorial/<name of the order>/ . film.mjs beside this file films the page in a hidden Chrome."""
import bisect, functools, hashlib, json, math, os, re, shutil, subprocess, sys, time
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); HOME = os.environ.get("TUTORIAL_HOME") or os.path.join(os.path.expanduser("~"), "kinds-work", "screen tutorial")
W, H, FPS, WIN, TOP, TALL = 1080, 1920, 30, 1040, 440, 1180; X0 = (W - WIN) // 2                     # the page's window in the picture: how wide, its top, its greatest height
DO = "click double right hover type keys scroll drag choose goto look".split(); GAP, REST = .35, .3      # silence between two lines; the pointer rests this long before it presses
STEP = {"say", "do", "at", "see", "look", "mark", "label", "words", "enter", "clear", "keys", "by", "to", "value", "near", "hold", "point", "drop", "spot", "marks", "good", "secs"}
ORDER = {"title", "start", "stage", "ready", "prepare", "dark", "open", "steps", "voice", "colors", "pointer", "end", "note"}
COLORS = {"ground": [255, 184, 56], "good": [146, 217, 255], "ink": [18, 22, 38], "accent": [226, 36, 58], "good_accent": [16, 92, 255], "halo": [255, 206, 60]}      # ground and accent: before it is solved; good: after
class Wrong(Exception): pass

# ---------- the order ----------
bare = lambda x: re.sub(r"\W", "", str(x)).lower()
def words_of(say):
    """-> [{w: the word as shown, name: it is a name on the screen, hit: the act falls on it}]"""
    out, name = [], False
    for raw in str(say).split():
        hit = raw.startswith("^"); raw = raw.lstrip("^").replace("\\*", "\u2217"); starts = raw.startswith("*"); name = name or starts; body = raw.replace("*", "").replace("\u2217", "*"); n = name
        if raw.count("*") == 2 or (raw.count("*") == 1 and not starts): name = False
        if body: out.append({"w": body, "name": n, "hit": hit})
    return out
def seconds_of(W_):
    """estimated word times, for as long as there is no real voice: about 165 words a minute, longer words longer, a breath after a comma or a full stop"""
    t = 0
    for w in W_: w["s"] = round(t, 3); t += .13 + .042 * max(2, len(re.sub(r"\W", "", w["w"]))); w["e"] = round(t, 3); t += .3 if re.search(r"[.!?:]$", w["w"]) else .16 if w["w"][-1] in ",;" else .02
    return W_
def load(f):
    try: O = json.load(open(f, encoding="utf-8"))
    except json.JSONDecodeError as e: raise Wrong(f"the order is not good JSON: line {e.lineno}: {e.msg}")
    except OSError: raise Wrong(f"there is no order {f}")
    bad = [k for k in O if k not in ORDER]
    if bad: raise Wrong(f"the order has unknown fields: {', '.join(bad)}. Known: {', '.join(sorted(ORDER))}")
    for k in ("title", "start", "steps"):
        if not O.get(k): raise Wrong(f"the order has no \"{k}\"")
    O.setdefault("stage", [520, 580]); O["colors"] = {**COLORS, **O.get("colors", {})}
    if O["stage"][1] / O["stage"][0] > TALL / WIN + .002: raise Wrong(f"the stage {O['stage']} is too tall: at most {int(O['stage'][0] * TALL / WIN)} high when it is {O['stage'][0]} wide")
    for i, s in enumerate(O["steps"], 1):
        w = f"step {i}"; bad = [k for k in s if k not in STEP]
        if bad: raise Wrong(f"{w} has unknown fields: {', '.join(bad)}. Known: {', '.join(sorted(STEP))}")
        if s.get("do") not in DO: raise Wrong(f"{w}: \"do\" must be one of: {', '.join(DO)}")
        need = {"type": ("at", "words"), "keys": ("keys",), "choose": ("at", "value"), "goto": ("to",), "look": ()}.get(s["do"], ("at",)); lack = [k for k in need if not s.get(k)]
        if lack: raise Wrong(f"{w} ({s['do']}) needs {', '.join(lack)}")
        if s["do"] == "scroll" and not (s.get("by") or s.get("to")) or s["do"] == "drag" and not (s.get("by") or s.get("to")): raise Wrong(f"{w} ({s['do']}) needs \"to\" or \"by\"")
        if not words_of(s.get("say", "")): raise Wrong(f"{w} has no \"say\"")
        if s.get("mark"): s["marks"] = [{"at": s.pop("mark"), "label": s.pop("label", None), "spot": s.pop("spot", True)}]
        for m in s.get("marks", []):
            if not isinstance(m, dict) or not m.get("at") or [k for k in m if k not in ("at", "on", "label", "spot", "keep", "side")]: raise Wrong(f"{w}: each of \"marks\" is {{\"at\": name, \"on\": a word of the line, \"label\": up to 4 words, \"keep\": true}}")
            if m.get("label") and len(m["label"].split()) > 4: raise Wrong(f"{w}: the label \"{m['label']}\" has more than 4 words")
            if m.get("on") and not any(bare(x["w"]) == bare(m["on"]) for x in words_of(s["say"])): raise Wrong(f"{w}: \"on\": the line has no word \"{m['on']}\"")
        if s.get("label") and len(s["label"].split()) > 4: raise Wrong(f"{w}: the label has more than 4 words")
        if s["do"] in ("click", "double", "right", "type", "choose", "drag", "goto") and not s.get("see"): raise Wrong(f"{w} ({s['do']}) has no \"see\": say what must be there afterwards and was not there before")
    return O
def home(f): d = os.path.join(HOME, os.path.splitext(os.path.basename(f))[0]); os.makedirs(d, exist_ok=True); return d
def spoken(O): return " ".join(w["w"] for l in lines(O) for w in words_of(l))
def voice_file(O): return os.path.join(HOME, "voices", hashlib.md5(spoken(O).encode()).hexdigest()[:12] + ".json")      # found by its words: every order with the same words has the same voice
def lines(O): return ([O["open"]["say"]] if O.get("open") else []) + [s["say"] for s in O["steps"]] + ([O["end"]["say"]] if O.get("end") else [])
def silences(V, counts):
    """the word times come from listening and are up to half a second off: every word next to a real silence is moved to that silence, and a cut between two lines never falls into a word"""
    from scipy.io import wavfile
    w = V["words"]; sr, x = wavfile.read(V["file"]); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1); h = sr // 100; r = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)]); low = r < np.percentile(r, 95) * .04; Q, a = [], None
    for i, l in enumerate(list(low) + [False]):
        if l and a is None: a = i
        if not l and a is not None: Q.append((a / 100, i / 100)) if i - a >= 8 else 0; a = None
    for a, b in Q:
        k = min(range(1, len(w)), key=lambda k: max(0, a - w[k]["s"], w[k]["s"] - b))
        if max(0, a - w[k]["s"], w[k]["s"] - b) < .3: w[k]["s"], w[k - 1]["e"] = b, a
    k = 0; V["rough"] = []
    for c in counts[:-1]:
        k += c; n, p = w[k], w[k - 1]
        if n["s"] - p["e"] < .06: i = int(n["s"] * 100); j = max(0, i - 12) + int(np.argmin(r[max(0, i - 12):i + 12])); n["s"] = j / 100 + .05; p["e"] = min(p["e"], n["s"] - .06); V["rough"].append(n["w"])
def timed(f, O):
    """every line with its words and seconds (from 0 = the start of the line), and how long it lasts; from the real voice when there is one"""
    L = [words_of(x) for x in lines(O)]; vf = voice_file(O); V = json.load(open(vf, encoding="utf-8")) if os.path.isfile(vf) else None
    if not V:
        for l in L: seconds_of(l)
        return [{"words": l, "long": l[-1]["e"]} for l in L], None
    silences(V, [len(l) for l in L]); k, out = 0, []
    for l in L:
        t0 = V["words"][k]["s"] - .05
        for w in l: v = V["words"][k]; w["s"], w["e"] = round(v["s"] - t0, 3), round(v["e"] - t0, 3); k += 1
        out.append({"words": l, "from": max(0, t0), "to": V["words"][k]["s"] - .05 if k < len(V["words"]) else V["length"], "long": l[-1]["e"] + .05})
    return out, V
def voice(f):
    O = load(f); sys.path.insert(0, os.path.join(APP, "engine")); import skills_ui, voice as V
    if not skills_ui.key_state()["there"]: raise Wrong("there is no key for the voice: the film stays silent, with estimated seconds")
    text = spoken(O); out = voice_file(O); os.makedirs(os.path.dirname(out), exist_ok=True); n = len(text.split())
    if os.path.isfile(out): print("the voice is there already"); return
    if not 90 <= n <= 175: raise Wrong(f"the lines have {n} words; a voice is made for 90 to 175")
    v = O.get("voice") or {}
    try: r = V.make(text, v.get("voice", "Charon"), v.get("style", "a calm, friendly teacher, clear and brisk, no selling"), v.get("speed", 1.0))
    except V.VoiceStopped as e: raise Wrong("no voice: " + e.plain()["words"])
    if len(r["words"]) != n: raise Wrong(f"the voice has {len(r['words'])} words, the order {n}")
    json.dump({"text": text, "file": r["file"], "length": r["length"], "words": r["words"], "not_heard": r["not_heard"], "voice": r["voice"], "model": r["model"], "credits": r["credits"]}, open(out, "w", encoding="utf-8")); print(f"voice made: {r['length']} s, {n / r['length'] * 60:.0f} words a minute, not heard back: {r['not_heard'] or 'none'}")

# ---------- filming ----------
def film(f, mode, after=None, again=False):
    O = load(f); T, V = timed(f, O); d = os.path.join(home(f), mode); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); k = 1 if O.get("open") else 0; G = {**O, "scale": round(WIN / O["stage"][0] * 2, 4), "steps": []}
    for s, t in zip(O["steps"], T[k:]):
        W_ = t["words"]; hit = next((w for w in W_ if w["hit"]), None) or next((w for w in W_ if w["name"]), None); act = hit["s"] + .2 if hit else t["long"] * .5
        G["steps"].append({**s, "act": round(act, 3), "rest": REST, "camera": .7 if s["do"] != "look" and (O["stage"][0] > 580 or any("near" in x for x in O["steps"])) else .1, "mark": None, "hold": s.get("hold", .8), "read": round(t["long"] + GAP, 3)})
    json.dump(G, open(os.path.join(d, "order.json"), "w", encoding="utf-8"), ensure_ascii=False); t0 = time.time()
    r = subprocess.run(["node", os.path.join(HERE, "film.mjs"), mode, os.path.join(d, "order.json"), d] + ([str(after)] if after else []), capture_output=True, text=True, encoding="utf-8", cwd=APP, timeout=900)
    if r.returncode and after is None and "did not come in 12 s" in r.stdout and not again: print("NOTE: one step did not come; the whole film is tried once more"); return film(f, mode, after, True)
    print(r.stdout.strip() + (("\n" + r.stderr.strip()[-600:]) if r.returncode and not r.stdout.strip() else "")); print(f"({mode}: {time.time() - t0:.0f} s)")
    if r.returncode: raise Wrong("the page was not filmed to the end")
    json.dump([T, V], open(os.path.join(d, "times.json"), "w", encoding="utf-8")); return O, T, V, d

# ---------- the camera: which part of the page is seen (x, y, w, h in the page's pixels) ----------
jerk = lambda u: u * u * u * (u * (6 * u - 15) + 10)
class Plan:
    def __init__(self, O, T, V, d):
        self.O, self.V, self.d, self.D = O, V, d, json.load(open(os.path.join(d, "film.json"), encoding="utf-8")); D = self.D; self.SW, self.SH = O["stage"]; self.base = WIN / self.SW; self.hh = round(self.SH * self.base); self.log = D["log"]; self.notes = []
        o = 1 if O.get("open") else 0; self.pre = math.ceil((T[0]["long"] + .35) * FPS) if o else 0; self.post = math.ceil(((T[-1]["long"] + .8) if O.get("end") else .6) * FPS); self.n = self.pre + len(D["frames"]) + self.post
        self.cap = []; starts = ([0] if o else []) + [(self.pre + e["from"]) / FPS for e in self.log] + ([(self.pre + len(D["frames"])) / FPS] if O.get("end") else [])
        for t, l in zip(starts, T): self.cap += chunks(l["words"], t)
        self.starts, self.T = starts, T; self.move()
    def fit(self, r, z): w, h = self.SW / z, self.SH / z; return (min(max(r["x"] + r["w"] / 2 - w / 2, 0), self.SW - w), min(max(r["y"] + r["h"] / 2 - h / 2, 0), self.SH - h), w, h)
    def holds(self, v, r, m=.04): a, b = m * v[2], m * v[3]; x1, y1 = max(0, r["x"]), max(0, r["y"]); x2, y2 = min(self.SW, r["x"] + r["w"]), min(self.SH, r["y"] + r["h"]); return x1 >= v[0] + min(a, x1) - .5 and y1 >= v[1] + min(b, y1) - .5 and x2 <= v[0] + v[2] - min(a, self.SW - x2) + .5 and y2 <= v[1] + v[3] - min(b, self.SH - y2) + .5
    def size(self, r, v): return (r.get("font") or 16) * self.base * self.SW / v[2]                      # how high the letters are in the finished picture
    def move(self):
        all_ = (0, 0, self.SW, self.SH); v = all_; self.keys = [(0, v)]; self.moves = []
        def go(a, b, to):
            nonlocal v
            if max(abs(p - q) for p, q in zip(v, to)) < 4: return
            far = max(math.hypot(to[0] + i * to[2] - v[0] - i * v[2], to[1] + j * to[3] - v[1] - j * v[3]) for i in (0, 1) for j in (0, 1)) / min(to[2], v[2]); a = max(a, self.keys[-1][0]); b = max(a + min(36, max(18, math.ceil(far * 1.875 / .06))), b if b - a < 22 else 0); self.keys += [(a, v), (b, to)]; self.moves.append((a, b)); v = to
        for e, s in zip(self.log, self.O["steps"]):
            r, near = e.get("target"), s.get("near"); a = self.pre + e["from"] + 2; act = self.pre + e.get("act", e["done"])
            if near == "all": go(a, a + 21, all_)
            elif near: q = r or e.get("mark") or e.get("look") or (e.get("scroll") or {}).get("box") or {"x": 0, "y": 0, "w": self.SW, "h": self.SH}; go(a, min(a + 22, max(a + 15, act - 5)), self.fit(q, max(1, min(1.8, near, self.SW * .9 / max(1, q["w"])))))
            elif e["do"] == "scroll": b = e["scroll"]["box"]; self.holds(v, b, 0) or go(a, a + 21, self.fit(b, max(1, min(self.SW / b["w"], self.SH / b["h"]))))
            elif r and not (self.holds(v, r) and self.size(r, v) >= 27):
                z = max(1, min(1.8, 34 / ((r.get("font") or 16) * self.base), self.SW * .9 / max(1, r["w"]), self.SH * .8 / max(1, r["h"]))); u = self.fit(r, z)
                if e.get("dragged"): g = e["dragged"]; x, y = min(r["x"], g["x"]), min(r["y"], g["y"]); q = {"x": x, "y": y, "w": max(r["x"] + r["w"], g["x"] + g["w"]) - x, "h": max(r["y"] + r["h"], g["y"] + g["h"]) - y}; u = self.fit(q, max(1, min(z, self.SW * .9 / q["w"], self.SH * .9 / q["h"])))
                go(a, min(a + 22, max(a + 15, act - 5)), u)
            c = self.pre + e["calm"] + 2; g = e.get("look")
            if e.get("lookall") or not g and e["do"] in ("click", "double", "choose", "goto") and near != "all": go(c, c + 22, all_)
            elif g and not (self.holds(v, g) and self.size(g, v) >= 25): z = max(1, min(2.0, 32 / ((g.get("font") or 16) * self.base), self.SW * .86 / g["w"], self.SH * .86 / g["h"])); go(c, c + 22, self.fit(g, z))
        self.kt = [k[0] for k in self.keys]; self.last = v
    def view(self, f):
        i = bisect.bisect_right(self.kt, f) - 1
        if i >= len(self.keys) - 1: return self.keys[-1][1]
        (a, p), (b, q) = self.keys[i], self.keys[i + 1]; u = jerk((f - a) / (b - a)) if b > a else 1; return tuple(x + (y - x) * u for x, y in zip(p, q))
    def at(self, f):
        """everything about picture f"""
        D = self.D; end = len(D["frames"]) - 1
        o = 1 if self.O.get("open") else 0
        if f < self.pre: n = (self.O["open"].get("show") or len(self.log)) - 1; e = self.log[n]; i = min(max(e["from"], e.get("act", e["from"]) - 14) + f, e["end"] - 1); M = self.O["steps"][n].get("marks", []); return dict(pic=D["frames"][i], view=(0, 0, self.SW, self.SH), ptr=None, step=-1, i=i, n=n, good=self.state(n, 1e9), flood=1, marks=self.boxes(n + 1, M, i, e, 99) if i >= e.get("calm", e["done"]) else [])
        i = min(f - self.pre, end); n = next((k for k, e in enumerate(self.log) if i < e["end"]), len(self.log) - 1); e = self.log[n]; g, was = self.state(n, i), self.state(n, -1)
        return dict(pic=D["frames"][i], view=self.view(f), ptr=D["ptr"][i], step=n, i=i, n=n, good=g, flood=min(1, (i - e["done"] + 1) / 16) if g != was else 1, marks=self.boxes(n + o, self.O["steps"][n].get("marks", []), i, e, e["end"] - i if f - self.pre <= end else 9))
    def state(self, n, i):
        """is it solved? the last step that said "good" decides; it turns when that step's act is done"""
        for k in range(n, -1, -1):
            if "good" in self.O["steps"][k] and (k < n or i >= self.log[k]["done"]): return bool(self.O["steps"][k]["good"])
        return False
    def boxes(self, k, marks, i, e, left):
        """the boxes to be drawn now; a new one glides out of the one before it, unless that is kept ("keep" stands on the new one)"""
        out = []; B = self.D["marks"][i] or []
        for k_, (m, b) in enumerate(zip(marks, B)):
            t0 = e["from"] + round(next(w["s"] for w in self.T[k]["words"] if bare(w["w"]) == bare(m["on"])) * FPS) if m.get("on") else e["calm"]
            if i < t0 or not b: continue
            u = jerk(min(1, (i - t0 + 1) / 13)); old = out[-1] if out else None
            if old and not m.get("keep"): out.pop(); b = [p + (q - p) * u for p, q in zip(old["box"], b)]; on = 1
            else: on = u
            out.append({"k": k_, "box": b, "on": on, "label": m.get("label"), "side": m.get("side"), "say": max(0, (u - .7) / .3), "spot": m.get("spot", True)})
        for m in out: m["on"] *= min(1, left / 7)
        return out
def chunks(W_, t0):
    """a line cut into pieces of at most 7 words, at its commas and full stops when it can; no piece of one word"""
    out, cur = [], []
    for k, w in enumerate(W_):
        cur.append(w); left = len(W_) - k - 1; mid = left and w["name"] and W_[k + 1]["name"]; long = sum(len(x["w"]) + 1 for x in cur)
        if left == 0 or (left > 1 and not mid and (len(cur) >= 7 or long > 38 or (len(cur) >= 3 and re.search(r"[.,!?:;]$", w["w"])))) : out.append(cur); cur = []
    if len(out) > 1 and len(out[-1]) == 1: out[-1].insert(0, out[-2].pop())
    return [{"s": t0 + c[0]["s"], "e": t0 + c[-1]["e"], "words": [{**w, "s": t0 + w["s"]} for w in c]} for c in out]

# ---------- drawing ----------
FF = "C:/Windows/Fonts/"
@functools.lru_cache(64)
def font(size, bold=True): return ImageFont.truetype(FF + ("seguibl.ttf" if bold and os.path.isfile(FF + "seguibl.ttf") else "segoeuib.ttf" if bold else "segoeui.ttf"), size)
def wrap(ws, f, wide):
    L, cur = [], []
    for w in ws:
        if cur and f.getlength(" ".join(cur + [w])) > wide: L.append(cur); cur = [w]
        else: cur.append(w)
    L.append(cur)
    if len(L) == 2:                                                # two lines of about the same length
        best = min(range(1, len(ws)), key=lambda k: abs(f.getlength(" ".join(ws[:k])) - f.getlength(" ".join(ws[k:])))); L = [ws[:best], ws[best:]]
    return L
def arrow(c, s=8):
    P = [(0, 0), (0, 33), (8, 26), (13, 39), (19, 36), (14, 24), (25, 24)]; k = s * 1.9; im = Image.new("RGBA", (int(34 * k), int(48 * k))); d = ImageDraw.Draw(im); q = [((x + 3) * k, (y + 3) * k) for x, y in P]; d.line(q + [q[0], q[1]], fill=(255, 255, 255, 255), width=int(5 * k), joint="curve"); d.polygon(q, fill=(20, 22, 28, 255)); return im, k / s
class Draw:
    def __init__(self, P):
        self.P, c = P, {k: tuple(v) for k, v in P.O["colors"].items()}; self.c = c; self.hh = P.hh; f = next(font(s) for s in range(46, 28, -2) if font(s).getlength(P.O["title"]) < 900); tw = f.getlength(P.O["title"]); self.title = (f.size, 1); self.bases = []
        for g in (c["ground"], c["good"]):
            b = Image.new("RGB", (W, H), g); d = ImageDraw.Draw(b); d.rounded_rectangle((W / 2 - tw / 2 - 34, 56, W / 2 + tw / 2 + 34, 136), 40, fill=c["ink"]); d.text((W / 2, 95), P.O["title"], font=f, fill=(255, 255, 255), anchor="mm")
            for k in range(3): m = tuple(int(q * (.94 - .03 * k)) for q in g); d.rounded_rectangle((X0 - 6 + k * 2, TOP + 8, X0 + WIN + 5 - k * 2, TOP + self.hh + 14 - k * 3), 30, fill=m)
            self.bases.append(b)
        self.mask = Image.new("L", (WIN * 2, self.hh * 2)); ImageDraw.Draw(self.mask).rounded_rectangle((0, 0, WIN * 2 - 1, self.hh * 2 - 1), 44, fill=255); self.mask = self.mask.resize((WIN, self.hh)); self.arrow, self.ak = arrow(c)
    @functools.lru_cache(6)
    def pic(self, f): return Image.open(os.path.join(self.P.d, f)).convert("RGB")
    @functools.lru_cache(3)
    def screen(self, f, v): im = self.pic(f); k = im.width / self.P.SW; return im.resize((WIN, self.hh), Image.Resampling.BICUBIC, box=tuple(max(0, min(m, q)) for q, m in zip((v[0] * k, v[1] * k, (v[0] + v[2]) * k, (v[1] + v[3]) * k), (im.width, im.height) * 2)))
    def free(self, a, box, w, side=None):
        """where the label hides least: right of the box, below, above or left of it, judged on the page's own picture without marks"""
        m = min(max(14, (box[0] + box[2]) / 2 - w / 2), WIN - w - 14); y = min(max(8, (box[1] + box[3]) / 2 - 39), self.hh - 86); g = np.asarray(self.screen(a["pic"], tuple(round(x, 3) for x in a["view"])).convert("L"), np.float32); best = None
        for n, (x, y) in enumerate([(box[2] + 18, y), (m, box[3] + 16), (m, box[1] - 94), (box[0] - w - 18, y)]):
            if side and side != ("right", "below", "above", "left")[n]: continue
            if x < 8 or y < 8 or x + w > WIN - 8 or y + 78 > self.hh - 8: continue
            p = g[int(y):int(y + 78), int(x):int(x + w)]; c = float((np.abs(np.diff(p, axis=1)) > 24).mean()) + n * .002
            if best is None or c < best[0]: best = (c, x, y)
        return best[1:] if best else (m, box[3] - 96)
    def window(self, a):
        """the page as it is seen, with pointer, ring, box and label"""
        P, v = self.P, a["view"]; im = self.screen(a["pic"], tuple(round(x, 3) for x in v)).copy(); z = WIN / v[2]; s = P.O["steps"][a["n"]]; e = P.log[a["n"]]; q = lambda x, y: ((x - v[0]) * z, (y - v[1]) * z); acc = self.c["good_accent" if a["good"] else "accent"]
        B = []
        for m in a["marks"]:
            x, y, w, h = m["box"]; x1, y1 = q(x, y); x2, y2 = q(x + w, y + h); p = 6; b = [max(5, x1 - p), max(5, y1 - p), min(WIN - 6, x2 + p), min(self.hh - 6, y2 + p)]
            if b[2] - b[0] > 12 and b[3] - b[1] > 12: B.append((m, b))
        dim = max([m["on"] for m, b in B if m["spot"]], default=0)
        if dim and a["step"] >= 0:
            dark = Image.new("L", im.size, int(66 * dim)); d = ImageDraw.Draw(dark)
            for m, b in B: d.rounded_rectangle(b, 14, fill=int(66 * dim * (1 - m["on"])))
            im.paste((12, 14, 20), (0, 0), dark)
        for m, b in B: on = m["on"]; g = (1 - on) * 22; lay = Image.new("L", im.size); ImageDraw.Draw(lay).rounded_rectangle([b[0] - g, b[1] - g, b[2] + g, b[3] + g], 14, outline=int(255 * on), width=9); im.paste(acc, (0, 0), lay)
        for m, b in B:
            on = m["on"] * m["say"]
            if m["label"] and on > .02: f = font(52); tw = f.getlength(m["label"]); bx, by = self.free(a, b, tw + 44, m["side"]); lay = Image.new("RGB", (int(tw + 44), 78), acc); ImageDraw.Draw(lay).text((tw / 2 + 22, 36), m["label"], font=f, fill=(255, 255, 255), anchor="mm"); k = Image.new("L", lay.size); ImageDraw.Draw(k).rounded_rectangle((0, 0, k.width - 1, 77), 16, fill=int(255 * on)); im.paste(lay, (int(bx), int(by)), k)
        if a["ptr"]:
            x, y = q(*a["ptr"]); i = a["i"]; act = e.get("act", -99) if e["do"] in ("click", "double", "right", "drag", "type", "choose") else -99; down = act <= i < act + 6 or e["do"] == "drag" and act <= i < e.get("up", 0)
            lay = Image.new("L", (260, 260)); d = ImageDraw.Draw(lay); d.ellipse((65, 65, 195, 195), fill=78); im.paste(self.c["halo"], (int(x) - 130, int(y) - 130), lay)
            if act <= i < act + 15:
                u = (i - act) / 15; R = 26 + 92 * (1 - (1 - u) ** 3); lay = Image.new("L", (260, 260)); ImageDraw.Draw(lay).ellipse((130 - R, 130 - R, 130 + R, 130 + R), outline=int(255 * (1 - u * u)), width=12); im.paste(acc, (int(x) - 130, int(y) - 130), lay)
            k = 1 / 8 / 1.0 * (.86 if down else 1); w, h = int(self.arrow.width * k) + 3, int(self.arrow.height * k) + 3; tip = 3 * 8 * 1.9; ax, ay = x - tip * k, y - tip * k; fx, fy = ax - math.floor(ax), ay - math.floor(ay); r = self.arrow.reduce(4).transform((w, h), Image.Transform.AFFINE, (1 / k / 4, 0, -fx / k / 4, 0, 1 / k / 4, -fy / k / 4), Image.Resampling.BICUBIC); im.paste(r, (math.floor(ax), math.floor(ay)), r)
        if s["do"] == "keys" and a["step"] >= 0 and e.get("act", 1e9) - 14 <= a["i"] < e.get("act", 0) + 42:
            on = min(1, (a["i"] - e["act"] + 14) / 7); f = font(66); ks = [k.strip() for k in s["keys"].split("+")]; ws = [max(110, f.getlength(k) + 56) for k in ks]; x = WIN / 2 - (sum(ws) + 24 * (len(ks) - 1)) / 2; y = self.hh - 40 - 150 * jerk(on); d = ImageDraw.Draw(im); low = 8 if 0 <= a["i"] - e["act"] < 9 else 0
            for k, w in zip(ks, ws): d.rounded_rectangle((x, y + 10, x + w, y + 124), 20, fill=(150, 155, 168)); d.rounded_rectangle((x, y + low, x + w, y + 110 + low), 20, fill=(250, 250, 252), outline=(90, 95, 108), width=3); d.text((x + w / 2, y + 52 + low), k, font=f, fill=(24, 28, 38), anchor="mm"); x += w + 24
        return im
    @functools.lru_cache(8)
    def words(self, k, said, good):
        """the caption, over the page: names of the screen stand on dark plates, words not said yet are pale"""
        C = self.P.cap[k]["words"]; g = self.c["good" if good else "ground"]; ink = self.c["ink"]; lay = Image.new("RGB", (W, 270), g); d = ImageDraw.Draw(lay); size = 94
        while (len(wrap([w["w"] for w in C], font(size), 1000)) > 2 or max(font(size).getlength(" ".join(l)) for l in wrap([w["w"] for w in C], font(size), 1000)) > 1000) and size > 52: size -= 2
        f = font(size); L = wrap([w["w"] for w in C], f, 1000); i = 0; y = 135 - (len(L) - 1) * size * 1.2 / 2; pale = lambda c, u=.36: tuple(int(q + (p - q) * u) for p, q in zip(c, g))
        for l in L:
            x = W / 2 - f.getlength(" ".join(l)) / 2; k0 = i
            for j, t in enumerate(l):                                    # the plates first, one for a whole name
                if C[k0 + j]["name"] and (j == 0 or not C[k0 + j - 1]["name"]):
                    m = j
                    while m + 1 < len(l) and C[k0 + m + 1]["name"]: m += 1
                    a = x + f.getlength(" ".join(l[:j]) + (" " if j else "")); b = a + f.getlength(re.sub(r"[.,:;!?]+$", "", " ".join(l[j:m + 1]))); d.rounded_rectangle((a - 14, y - size * .56, b + 14, y + size * .62), 18, fill=ink if k0 + j < said else pale(ink))
            for t in l:
                w = C[i]; m = re.match(r"(.*?)([.,:;!?]*)$", t); on = i < said
                d.text((x, y), m[1], font=f, fill=(255, 255, 255) if w["name"] else ink if on else pale(ink), anchor="lm")
                if m[2]: d.text((x + f.getlength(m[1]) + (19 if w["name"] else 0), y), m[2], font=f, fill=ink if on else pale(ink), anchor="lm")
                x += f.getlength(t + " "); i += 1
            y += size * 1.2
        return lay
    def frame(self, f):
        P = self.P; a = P.at(f); win = self.window(a); left = P.pre - f
        if 0 < left <= 9: win = Image.blend(self.window(P.at(P.pre)), win, left / 10)
        t = f / FPS; k = max(0, bisect.bisect_right([c["s"] - .1 for c in P.cap], t) - 1); said = sum(w["s"] - .06 <= t for w in P.cap[k]["words"])
        def ground(good): im = self.bases[int(good)].copy(); im.paste(self.words(k, said, good), (0, 152)); return im
        im = ground(a["good"])
        if a["flood"] < 1 and a["ptr"]:                                  # the colour of "solved" floods out from the press
            v = a["view"]; z = WIN / v[2]; x, y = X0 + (a["ptr"][0] - v[0]) * z, TOP + (a["ptr"][1] - v[1]) * z; R = 2100 * jerk(a["flood"]) + 1; m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse((x - R, y - R, x + R, y + R), fill=255); im = Image.composite(im, ground(not a["good"]), m)
        im.paste(win, (X0, TOP), self.mask); d = ImageDraw.Draw(im); n = len(P.log); w = min(90, 900 / n); x = W / 2 - (w * n - 10) / 2; g = self.c["good" if a["good"] else "ground"]
        for j in range(n): d.rounded_rectangle((x + j * w, TOP - 22, x + j * w + w - 10, TOP - 14), 4, fill=self.c["ink"] if a["step"] >= j else tuple(int(q + (p - q) * .2) for p, q in zip(self.c["ink"], g)))
        return im

# ---------- the checks, all by numbers ----------
def check(P):
    out, say = [], lambda ok, t: out.append(("ok     " if ok else "FAULT  ") + t); D = P.D; full = D["mode"] == "film"
    say(40 <= P.n / FPS <= 65, f"length {P.n / FPS:.1f} s"); dr = Draw(P); say(dr.title[0] >= 36, f"title: letters {dr.title[0]} px")
    for i, (e, s) in enumerate(zip(P.log, P.O["steps"])):
        T_ = P.T[i + (1 if P.O.get("open") else 0)]; w = f"step {i + 1}: "; r = e.get("target"); act = e.get("act")
        if r and act is not None:
            v = P.view(P.pre + act); say(P.holds(v, r, 0), w + ("the thing clicked is in the picture" if P.holds(v, r, 0) else "the thing clicked is partly outside the picture")); z = P.size(r, v); say(z >= 26, w + f"letters of {s['at']} are {z:.0f} px high in the picture" + ("" if z >= 26 else " (at least 26: a narrower stage, or \"near\")"))
        g = e.get("look") or e.get("mark"); v = P.view(P.pre + e["end"] - 1)
        if g: z = P.size(g, v); say(P.holds(v, g, 0) or g["w"] > P.SW * .95 or g["h"] > P.SH * .95, w + "what changed is " + ("in the picture" if P.holds(v, g, 0) else "partly outside the picture at the end of the step")); z >= 26 or say(False, w + f"letters of what is looked at are {z:.0f} px high")
        if e["do"] not in ("look", "hover"):
            b = e.get("before") or (P.log[i - 1]["after"] if i else D["frames"][e["from"]]); x = np.asarray(ImageChops.difference(dr.pic(b), dr.pic(e["after"])).convert("L")) > 24; k = x.mean() * 100; c = x.sum(); q = x.shape[1] / P.SW; seen = x[int(v[1] * q):int((v[1] + v[3]) * q) + 1, int(v[0] * q):int((v[0] + v[2]) * q) + 1].sum() / max(1, c); seen > .5 or k <= .05 or say(False, w + f"only {seen * 100:.0f}% of what changed is in the picture at the end of the step: give \"look\""); say(k > .05, w + f"{k:.1f}% of the page changed" + ("" if k > .05 else ": nobody will see that anything happened"))
        if act is not None: late = act / FPS - e["from"] / FPS; hit = next((x for x in T_["words"] if x["hit"]), None) or next((x for x in T_["words"] if x["name"]), None); d = late - (hit["s"] if hit else late); say(-.3 <= d <= .9, w + f"the act comes {d:+.1f} s from its word" + (f" \"{hit['w']}\"" if hit else ""))
        if e.get("letters"): z = e["letters"] * P.base * P.SW / P.view(P.pre + e["end"] - 1)[2]; z >= 25 or say(False, w + f"most letters of the page are {z:.0f} px high in the picture (at least 26): a narrower stage, or larger letters on a page of your own")
        for j, m in enumerate(s.get("marks", [])):
            on = [f for f in range(P.pre + e["from"], P.pre + e["end"]) if any(b.get("label") == m.get("label") and b["on"] > .5 and b["k"] == j for b in P.at(f)["marks"])]; len(on) >= 27 or say(False, w + f"the box {json.dumps(m.get('label') or m['at'], ensure_ascii=False)} stands only {len(on) / FPS:.1f} s: put it on an earlier word, or give a longer \"hold\"")
        idle = (e["end"] - e["from"]) / FPS - T_["long"]; say(idle < 1.6, w + f"{(e['end'] - e['from']) / FPS:.1f} s, the line {T_['long']:.1f} s" + ("" if idle < 1.6 else ": too long without words; say more, or do less in this step"))
    for c, nx in zip(P.cap, P.cap[1:] + [None]):
        wps = len(c["words"]) / max(.1, c["e"] - c["s"])
        if wps > 4.2 and not P.V: say(False, f"the words \"{' '.join(w['w'] for w in c['words'])}\" go by too fast ({wps:.1f} a second)")
    m = P.moves; say(len(m) <= P.n / FPS / 3.5, f"{len(m)} camera moves"); 
    for (a, b), (c, d) in zip(m, m[1:]):
        if c - b < 18: say(False, f"two camera moves nearly without a rest at {c / FPS:.1f} s")
    if P.pre:
        k = len({P.at(f)["pic"] for f in range(P.pre)}); k > 1 or say(False, "the opening stands still: \"show\" a step whose act changes the page (it plays that step from just before its act)")
    still, worst, at, was = 0, 0, 0, None; grey, gw, ga = 0, 0, 0
    for f in range(P.pre, P.pre + len(D["frames"])):
        a = P.at(f); now = (a["pic"], a["view"], tuple(a["ptr"]), json.dumps(a["marks"]), a["flood"]); still = still + 1 if now == was else 0; was = now; grey = grey + 1 if any(m["spot"] and m["on"] > .5 for m in a["marks"]) else 0
        if grey > gw: gw, ga = grey, f
        if still > worst: worst, at = still, f
    gw < 3.5 * FPS or say(False, f"step {P.at(ga)['n'] + 1}: the page is darkened for {gw / FPS:.1f} s: \"spot\": false on that box")
    if full or worst > 6 * FPS: say(worst < 4 * FPS, f"longest time in which nothing on the page moves: {worst / FPS:.1f} s, until {at / FPS:.1f} s" + ("" if worst < 4 * FPS else f" (step {P.at(at)['n'] + 1}): take words out of that line, give it a box on a later word, or do something there"))
    if full: p = np.array(D["ptr"]); j = np.hypot(*np.diff(p, axis=0).T).max(); say(j < P.SW * .09, f"fastest pointer: {j / P.SW * 100:.1f}% of the page's width from one picture to the next")
    return out

# ---------- the sheets and the film ----------
def sheet(pics, out, cols, wide=300):
    hh = round(pics[0].height * wide / pics[0].width); im = Image.new("RGB", (cols * (wide + 6), -(-len(pics) // cols) * (hh + 6)), (90, 90, 90))
    for i, p in enumerate(pics): im.paste(p.resize((wide, hh), Image.Resampling.LANCZOS), (i % cols * (wide + 6) + 3, i // cols * (hh + 6) + 3))
    im.save(out)
def try_(f):
    O, T, V, d = film(f, "quick"); P = Plan(O, T, V, d); D = Draw(P); pics = []
    for e in P.log: pics += [D.frame(P.pre + e.get("act", e["from"]) + (4 if e["do"] not in ("scroll", "goto", "look") else 0)), D.frame(P.pre + max(e["end"] - 9, e.get("calm", 0)))]
    for k in range(0, len(P.log), 4):                                          # for eyes that see only small pictures: four steps a sheet, with their words
        part_ = pics[2 * k:2 * k + 8]; im = Image.new("RGB", (4 * 344, -(-len(part_) // 4) * 660), (30, 30, 30)); q = ImageDraw.Draw(im)
        for i, x in enumerate(part_): im.paste(x.resize((338, 601), Image.Resampling.LANCZOS), (i % 4 * 344 + 3, i // 4 * 660 + 54)); q.text((i % 4 * 344 + 8, i // 4 * 660 + 14), f"step {k + i // 2 + 1}: " + ("the act" if i % 2 == 0 else "its end"), font=font(24), fill=(255, 230, 0))
        im.save(os.path.join(home(f), f"steps {k + 1:02d}.png"))
    s = os.path.join(home(f), "try.png"); sheet(pics, s, 6, 330); C = check(P); print("\n".join([x for x in C if x[0] == "F"] + [f"{sum(x[0] == 'o' for x in C)} other checks are fine"])); print("LOOK at the sheet (for each step: the press, then the end of the step):", s)
def part(a):
    f, d, i, n0, n1 = a; O = load(f); T, V = json.load(open(os.path.join(d, "times.json"), encoding="utf-8")); P = Plan(O, T, V, d); D = Draw(P); out = os.path.join(d, f"part{i:02d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "2", out], stdin=subprocess.PIPE)
    for k in range(n0, n1): p.stdin.write(D.frame(k).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError("ffmpeg could not write " + out)
    return out
def sound(P, dest):
    """the real voice, its lines laid at the starts of the steps (cut in the silences between two lines; nothing is made)"""
    from scipy.io import wavfile
    sr, x = wavfile.read(P.V["file"]); x = x if x.ndim == 1 else x.mean(axis=1).astype(x.dtype); y = np.zeros(int(P.n / FPS * sr) + 1, x.dtype)
    for t, l in zip(P.starts, P.T): c = x[int(l["from"] * sr):int(l["to"] * sr)].copy(); a = int(t * sr); c = c[:len(y) - a]; k = min(len(c) // 2, int(.006 * sr)); c[:k] = c[:k] * np.linspace(0, 1, k); c[len(c) - k:] = c[len(c) - k:] * np.linspace(1, 0, k); y[a:a + len(c)] = np.where(c != 0, c, y[a:a + len(c)])
    wavfile.write(dest, sr, y)
def make(f, out):
    sys.path.insert(0, os.path.join(APP, "engine")); import safe
    O, T, V, d = film(f, "film"); P = Plan(O, T, V, d); n = 6; cuts = [P.n * i // n for i in range(n + 1)]; os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True); t0 = time.time()
    with safe.heavy("screen tutorial render"):
        with Pool(n) as pool: parts = pool.map(part, [(f, d, i, a, b) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))])
        lst = os.path.join(d, "parts.txt"); open(lst, "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts)); snd = []
        if V: sound(P, os.path.join(d, "voice.wav")); snd = ["-i", os.path.join(d, "voice.wav"), "-c:a", "aac", "-b:a", "160k"]
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "concat", "-i", lst, *snd[:2], "-c:v", "copy", *snd[2:], "-movflags", "+faststart", out], check=True)
    got = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=codec_type,nb_read_packets", "-of", "json", out], capture_output=True, text=True).stdout)["streams"][0]["nb_read_packets"]
    pn = os.path.splitext(out)[0] + ".png"; tmp = os.path.join(d, "sec"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", out, "-vf", "fps=1:start_time=0.5,scale=300:-1", os.path.join(tmp, "%03d.png")], check=True); sheet([Image.open(os.path.join(tmp, x)) for x in sorted(os.listdir(tmp))], pn, 10, 210)
    C = check(P); print("\n".join([x for x in C if x[0] == "F"] + [f"{sum(x[0] == 'o' for x in C)} other checks are fine"])); print(("ok     " if int(got) == P.n else "FAULT  ") + f"{got} pictures in the file, {P.n} planned; {'with the voice' if V else 'silent, seconds estimated'}; drawn in {time.time() - t0:.0f} s"); eye = os.path.join(home(f), "film.png"); shutil.copy(pn, eye); print("the film:", out, "| LOOK at its sheet:", eye)      # a plain path: the app's folder has accents some tools cannot open
def map_(f, after=None):
    O, T, V, d = film(f, "map", after); m = json.load(open(os.path.join(d, "map.json"), encoding="utf-8")); print("page:", m["title"], "| picture:", os.path.join(d, m["picture"]))
    for t in m["things"]: print(f"{'CLICK ' if t['clickable'] else '      '}{t['find'][0]}" + (f"   or {t['find'][1]}" if len(t["find"]) > 1 else "") + f"   [{t['kind']}] at {t['x']},{t['y']} {t['w']}x{t['h']}" + (f" letters {t['letters']:.0f}" if t["letters"] else "") + (" OUTSIDE the visible part: scroll to it first" if t.get("out") else ""))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); A = sys.argv[1:]
    try:
        if len(A) < 2 or A[0] not in ("map", "try", "make", "voice") or A[0] == "make" and len(A) < 3: raise Wrong("use: map <order> [n] | try <order> | make <order> <out.mp4> | voice <order>")
        {"map": lambda: map_(A[1], *A[2:3]), "try": lambda: try_(A[1]), "make": lambda: make(A[1], A[2]), "voice": lambda: voice(A[1])}[A[0]]()
    except Wrong as e: print("STOPPED:", e); sys.exit(2)
