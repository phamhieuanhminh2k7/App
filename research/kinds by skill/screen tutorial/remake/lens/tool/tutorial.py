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
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "..")); HOME = os.environ.get("TUTORIAL_HOME") or os.path.join(os.path.expanduser("~"), "kinds-work", "screen tutorial")
W, H, FPS, WIN, TOP, TALL = 1080, 1920, 30, 1016, 330, 1130; X0 = (W - WIN) // 2                     # the page's window in the picture: how wide, its top, its greatest height
DO = "click double right hover type keys scroll drag choose goto look".split(); GAP, REST = .22, .3      # silence between two lines; the pointer rests this long before it presses
STEP = {"say", "do", "at", "see", "look", "mark", "label", "words", "enter", "clear", "keys", "by", "to", "value", "near", "hold", "point", "drop", "spot", "marks", "cam", "secs"}
ORDER = {"title", "start", "stage", "ready", "prepare", "dark", "open", "steps", "voice", "colors", "pointer", "end", "note"}
COLORS = {"ground": [24, 28, 38], "ink": [240, 243, 248], "name": [255, 210, 74], "accent": [255, 122, 60]}
class Wrong(Exception): pass

# ---------- the order ----------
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
    O.setdefault("stage", [520, 578]); O["colors"] = {**COLORS, **O.get("colors", {})}
    if O["stage"][1] / O["stage"][0] > TALL / WIN + .002: raise Wrong(f"the stage {O['stage']} is too tall: at most {int(O['stage'][0] * TALL / WIN)} high when it is {O['stage'][0]} wide")
    for i, s in enumerate(O["steps"], 1):
        w = f"step {i}"; bad = [k for k in s if k not in STEP]
        if bad: raise Wrong(f"{w} has unknown fields: {', '.join(bad)}. Known: {', '.join(sorted(STEP))}")
        if s.get("do") not in DO: raise Wrong(f"{w}: \"do\" must be one of: {', '.join(DO)}")
        need = {"type": ("at", "words"), "keys": ("keys",), "choose": ("at", "value"), "goto": ("to",), "look": ()}.get(s["do"], ("at",)); lack = [k for k in need if not s.get(k)]
        if lack: raise Wrong(f"{w} ({s['do']}) needs {', '.join(lack)}")
        if s["do"] == "scroll" and not (s.get("by") or s.get("to")) or s["do"] == "drag" and not (s.get("by") or s.get("to")): raise Wrong(f"{w} ({s['do']}) needs \"to\" or \"by\"")
        if not words_of(s.get("say", "")): raise Wrong(f"{w} has no \"say\"")
        if s.get("label") and len(s["label"].split()) > 4: raise Wrong(f"{w}: the label has more than 4 words")
        if s["do"] in ("click", "double", "right", "type", "choose", "drag", "goto") and not s.get("see"): raise Wrong(f"{w} ({s['do']}) has no \"see\": say what must be there afterwards and was not there before")
    return O
def home(f): d = os.path.join(HOME, os.path.splitext(os.path.basename(f))[0]); os.makedirs(d, exist_ok=True); return d
def spoken(O): return " ".join(w["w"] for l in lines(O) for w in words_of(l))
def voice_file(O): return os.path.join(HOME, "voices", hashlib.md5(spoken(O).encode()).hexdigest()[:12] + ".json")      # found by its words: every order with the same words has the same voice
def lines(O): return ([O["open"]["say"]] if O.get("open") else []) + [s["say"] for s in O["steps"]] + ([O["end"]["say"]] if O.get("end") else [])
def timed(f, O):
    """every line with its words and seconds (from 0 = the start of the line), and how long it lasts; from the real voice when there is one"""
    L = [words_of(x) for x in lines(O)]; vf = voice_file(O); V = json.load(open(vf, encoding="utf-8")) if os.path.isfile(vf) else None
    if not V:
        for l in L: seconds_of(l)
        return [{"words": l, "long": l[-1]["e"]} for l in L], None
    k, out = 0, []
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
        G["steps"].append({**s, "act": round(act, 3), "rest": REST, "camera": .1, "hold": s.get("hold", .5), "read": round(t["long"] + GAP, 3)})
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
    def word(self, k, on):
        """seconds from the start of line k to the word `on` (a number is seconds)"""
        if not isinstance(on, str): return on or 0
        w = next((w for w in self.T[k]["words"] if re.sub(r"\W", "", w["w"]).lower() == on.lower()), None)
        if not w: raise Wrong(f"line {k + 1} has no word \"{on}\"")
        return w["s"]
    def move(self):
        """the camera goes only where the order sends it: cam = {"to": [x, y, wide] or "all", "on": word, "s": seconds}"""
        v = (0, 0, self.SW, self.SH); self.keys = [(0, v)]; self.moves = []; o = 1 if self.O.get("open") else 0
        for i, (e, s) in enumerate(zip(self.log, self.O["steps"])):
            for c in s.get("cam", []):
                to = (0, 0, self.SW, self.SH) if c["to"] == "all" else (c["to"][0], c["to"][1], c["to"][2], c["to"][2] * self.SH / self.SW)
                a = max(self.pre + e["from"] + round(self.word(i + o, c.get("on", 0)) * FPS), self.keys[-1][0]); b = a + round(c.get("s", 1.5) * FPS); self.keys += [(a, v), (b, to)]; self.moves.append((a, b)); v = to
        self.kt = [k[0] for k in self.keys]; self.last = v
    def drawn(self, marks, times, boxes, t, left):
        """the boxes to be drawn now: a new one glides out of the one before it, unless that one is kept"""
        out = []
        for m, w, b in zip(marks, times, boxes):
            if t < w or not b: continue
            u = jerk(min(1, (t - w) * FPS / 13 + .04)); old = out[-1] if out else None
            if old and not m.get("keep"): out.pop(); b = [p + (q - p) * u for p, q in zip(old["box"], b)]; on = 1
            else: on = u
            out.append({"box": b, "on": on, "label": m.get("label"), "side": m.get("side"), "say": max(0, (u - .7) / .3), "spot": m.get("spot", True)})
        for m in out: m["on"] *= min(1, left / 7)
        return out
    def view(self, f):
        i = bisect.bisect_right(self.kt, f) - 1
        if i >= len(self.keys) - 1: return self.keys[-1][1]
        (a, p), (b, q) = self.keys[i], self.keys[i + 1]; u = jerk((f - a) / (b - a)) if b > a else 1; return tuple(x + (y - x) * u for x, y in zip(p, q))
    def at(self, f):
        """everything about picture f"""
        D = self.D; end = len(D["frames"]) - 1
        if f < self.pre:                                          # the opening is a moving piece of the proof itself
            op = self.O["open"]; t = f / FPS; i = None; n = 0
            for p in op["play"]:
                e = self.log[p["step"] - 1]; j = f - round(self.word(0, p.get("on", 0)) * FPS)
                if i is None or j >= 0: n = p["step"] - 1; i = min(e["act"] + max(0, j), e["done"])
            M = op.get("marks", []); return dict(pic=D["frames"][i], view=self.view(0), ptr=None, step=-1, i=i, n=n, marks=self.drawn(M, [self.word(0, m["on"]) for m in M], [m["box"] for m in M], t, 99))
        i = min(f - self.pre, end); n = next((k for k, e in enumerate(self.log) if i < e["end"]), len(self.log) - 1); e = self.log[n]; M = self.O["steps"][n].get("marks", []); k = n + (1 if self.O.get("open") else 0)
        return dict(pic=D["frames"][i], view=self.view(f), ptr=D["ptr"][i], step=n, i=i, n=n, marks=self.drawn(M, [self.word(k, m.get("on", 0)) for m in M], D["marks"][i] or [], (i - e["from"]) / FPS, e["end"] - i if f - self.pre <= end else 7))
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
def font(size, bold=True): return ImageFont.truetype(FF + ("segoeuib.ttf" if bold else "segoeui.ttf"), size)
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
        self.P, c = P, {k: tuple(v) for k, v in P.O["colors"].items()}; self.c = c; self.hh = P.hh; self.base = Image.new("RGB", (W, H), c["ground"]); d = ImageDraw.Draw(self.base); d.rounded_rectangle((X0 - 3, TOP - 3, X0 + WIN + 2, TOP + self.hh + 2), 25, fill=tuple(int(a + (b - a) * .3) for a, b in zip(c["ground"], c["ink"])))
        t = P.O["title"].split(); s = next((s for s in range(82, 40, -2) if len(wrap(t, font(s), 960)) <= (1 if s > 74 else 2)), 42); L = wrap(t, font(s), 960); y = 232 - (len(L) - 1) * s * 1.14 / 2; self.title = (s, len(L))
        for i, l in enumerate(L): d.text((W / 2, y + i * s * 1.14), " ".join(l), font=font(s), fill=c["ink"], anchor="mm")
        self.mask = Image.new("L", (WIN * 2, self.hh * 2)); ImageDraw.Draw(self.mask).rounded_rectangle((0, 0, WIN * 2 - 1, self.hh * 2 - 1), 44, fill=255); self.mask = self.mask.resize((WIN, self.hh)); self.arrow, self.ak = arrow(c)
    @functools.lru_cache(6)
    def pic(self, f): return Image.open(os.path.join(self.P.d, f)).convert("RGB")
    @functools.lru_cache(3)
    def screen(self, f, v): im = self.pic(f); k = im.width / self.P.SW; return im.resize((WIN, self.hh), Image.Resampling.BICUBIC, box=tuple(max(0, min(m, q)) for q, m in zip((v[0] * k, v[1] * k, (v[0] + v[2]) * k, (v[1] + v[3]) * k), (im.width, im.height) * 2)))
    def free(self, a, box, w, side=None):
        """where the label hides least: right of the box, below, above or left of it, judged on the page's own picture without marks"""
        m = min(max(14, (box[0] + box[2]) / 2 - w / 2), WIN - w - 14); y = min(max(8, (box[1] + box[3]) / 2 - 39), self.hh - 86); g = np.asarray(self.screen(a["pic"], tuple(round(x, 3) for x in a["view"])).convert("L"), np.float32); best = None
        for n, (x, y) in enumerate([(box[2] + 18, y), (m, box[3] + 16), (m, box[1] - 94), (box[0] - w - 18, y)]):
            if side and side != ("right", "below", "above", "left")[n]: continue          # a side named in the order keeps the label from jumping while the camera moves
            if x < 8 or y < 8 or x + w > WIN - 8 or y + 78 > self.hh - 8: continue
            p = g[int(y):int(y + 78), int(x):int(x + w)]; c = float((np.abs(np.diff(p, axis=1)) > 24).mean()) + n * .002
            if best is None or c < best[0]: best = (c, x, y)
        return best[1:] if best else (m, box[3] - 96)
    def window(self, a):
        """the page as it is seen, with pointer, ring, box and label"""
        P, v = self.P, a["view"]; im = self.screen(a["pic"], tuple(round(x, 3) for x in v)).copy(); z = WIN / v[2]; s = P.O["steps"][a["n"]]; e = P.log[a["n"]]; q = lambda x, y: ((x - v[0]) * z, (y - v[1]) * z); acc = self.c["accent"]
        B = []
        for m in a["marks"]:
            x, y, w, h = m["box"]; x1, y1 = q(x, y); x2, y2 = q(x + w, y + h); p = 6; b = [max(5, x1 - p), max(5, y1 - p), min(WIN - 6, x2 + p), min(self.hh - 6, y2 + p)]
            if b[2] - b[0] > 12 and b[3] - b[1] > 12: B.append((m, b))
        dim = max([m["on"] for m, b in B if m["spot"]], default=0)
        if dim:
            dark = Image.new("L", im.size, int(84 * dim)); d = ImageDraw.Draw(dark)
            for m, b in B: d.rounded_rectangle(b, 14, fill=int(84 * dim * (1 - m["on"])))
            im.paste((12, 14, 20), (0, 0), dark)
        for m, b in B:
            on = m["on"]; g = (1 - on) * 22; lay = Image.new("L", im.size); ImageDraw.Draw(lay).rounded_rectangle([b[0] - g, b[1] - g, b[2] + g, b[3] + g], 14, outline=int(255 * on), width=8); im.paste(acc, (0, 0), lay)
        for m, b in B:
            on = m["on"] * m["say"]
            if m["label"] and on > .02:
                f = font(50); tw = f.getlength(m["label"]); bx, by = self.free(a, b, tw + 44, m["side"]); lay = Image.new("RGB", (int(tw + 44), 78), acc); ImageDraw.Draw(lay).text((tw / 2 + 22, 38), m["label"], font=f, fill=(255, 255, 255), anchor="mm"); k = Image.new("L", lay.size); ImageDraw.Draw(k).rounded_rectangle((0, 0, k.width - 1, 77), 16, fill=int(255 * on)); im.paste(lay, (int(bx), int(by)), k)
        if a["ptr"]:
            x, y = q(*a["ptr"]); i = a["i"]; act = e.get("act", -99) if e["do"] in ("click", "double", "right", "drag", "type", "choose") else -99; down = act <= i < act + 6 or e["do"] == "drag" and act <= i < e.get("up", 0)
            lay = Image.new("L", (260, 260)); d = ImageDraw.Draw(lay); d.ellipse((65, 65, 195, 195), fill=78); im.paste(self.c["name"], (int(x) - 130, int(y) - 130), lay)
            if act <= i < act + 15:
                u = (i - act) / 15; R = 26 + 92 * (1 - (1 - u) ** 3); lay = Image.new("L", (260, 260)); ImageDraw.Draw(lay).ellipse((130 - R, 130 - R, 130 + R, 130 + R), outline=int(255 * (1 - u * u)), width=12); im.paste(acc, (int(x) - 130, int(y) - 130), lay)
            k = 1 / 8 / 1.0 * (.86 if down else 1); w, h = int(self.arrow.width * k) + 3, int(self.arrow.height * k) + 3; tip = 3 * 8 * 1.9; ax, ay = x - tip * k, y - tip * k; fx, fy = ax - math.floor(ax), ay - math.floor(ay); r = self.arrow.reduce(4).transform((w, h), Image.Transform.AFFINE, (1 / k / 4, 0, -fx / k / 4, 0, 1 / k / 4, -fy / k / 4), Image.Resampling.BICUBIC); im.paste(r, (math.floor(ax), math.floor(ay)), r)
        if s["do"] == "keys" and a["step"] >= 0 and e.get("act", 1e9) - 14 <= a["i"] < e.get("act", 0) + 42:
            on = min(1, (a["i"] - e["act"] + 14) / 7); f = font(66); ks = [k.strip() for k in s["keys"].split("+")]; ws = [max(110, f.getlength(k) + 56) for k in ks]; x = WIN / 2 - (sum(ws) + 24 * (len(ks) - 1)) / 2; y = self.hh - 40 - 150 * jerk(on); d = ImageDraw.Draw(im); low = 8 if 0 <= a["i"] - e["act"] < 9 else 0
            for k, w in zip(ks, ws): d.rounded_rectangle((x, y + 10, x + w, y + 124), 20, fill=(150, 155, 168)); d.rounded_rectangle((x, y + low, x + w, y + 110 + low), 20, fill=(250, 250, 252), outline=(90, 95, 108), width=3); d.text((x + w / 2, y + 52 + low), k, font=f, fill=(24, 28, 38), anchor="mm"); x += w + 24
        return im
    @functools.lru_cache(8)
    def words(self, k, said):
        C = self.P.cap[k]["words"]; lay = Image.new("RGB", (W, 230), self.c["ground"]); d = ImageDraw.Draw(lay); size = 66
        while len(wrap([w["w"] for w in C], font(size), 980)) > 2 and size > 44: size -= 2
        f = font(size); L = wrap([w["w"] for w in C], f, 980); i = 0; y = 115 - (len(L) - 1) * size * 1.22 / 2
        for l in L:
            x = W / 2 - f.getlength(" ".join(l)) / 2
            for t in l: w = C[i]; c = self.c["name"] if w["name"] else self.c["ink"]; c = c if i < said else tuple(int(g + (a - g) * .42) for a, g in zip(c, self.c["ground"])); d.text((x, y), t, font=f, fill=c, anchor="lm"); x += f.getlength(t + " "); i += 1
            y += size * 1.22
        return lay
    def frame(self, f):
        P = self.P; a = P.at(f); im = self.base.copy(); w_ = self.window(a); im.paste(w_ if not 0 < P.pre - f <= 9 else Image.blend(self.window(P.at(P.pre)), w_, (P.pre - f) / 10), (X0, TOP), self.mask); t = f / FPS; k = bisect.bisect_right([c["s"] - .1 for c in P.cap], t) - 1
        if k >= 0 and t < max(P.cap[k]["e"] + .45, P.cap[k]["s"] + 1.0) + (1 if k == len(P.cap) - 1 else 0): im.paste(self.words(k, sum(w["s"] - .06 <= t for w in P.cap[k]["words"])), (0, TOP + P.hh + 26))
        d = ImageDraw.Draw(im); n = len(P.log); w = min(90, 700 / n); x = W / 2 - (w * n - 10) / 2
        for j in range(n): done = a["step"] >= j; d.rounded_rectangle((x + j * w, TOP - 28, x + j * w + w - 10, TOP - 20), 4, fill=self.c["accent"] if done else tuple(int(g + (q - g) * .22) for q, g in zip(self.c["ink"], self.c["ground"])))
        return im

# ---------- the checks, all by numbers ----------
def check(P):
    out, say = [], lambda ok, t: out.append(("ok     " if ok else "FAULT  ") + t); D = P.D; full = D["mode"] == "film"
    say(40 <= P.n / FPS <= 65, f"length {P.n / FPS:.1f} s"); dr = Draw(P); say(dr.title[0] >= 56, f"title: letters {dr.title[0]} px, {dr.title[1]} line(s)")
    for i, (e, s) in enumerate(zip(P.log, P.O["steps"])):
        T_ = P.T[i + (1 if P.O.get("open") else 0)]; w = f"step {i + 1}: "; r = e.get("target"); act = e.get("act")
        if r and act is not None:
            v = P.view(P.pre + act); say(P.holds(v, r, 0), w + ("the thing clicked is in the picture" if P.holds(v, r, 0) else "the thing clicked is partly outside the picture")); z = P.size(r, v); say(z >= 26, w + f"letters of {s['at']} are {z:.0f} px high in the picture" + ("" if z >= 26 else " (at least 26: a narrower stage, or \"near\")"))
        g = e.get("look") or e.get("mark"); v = P.view(P.pre + e["end"] - 1)
        if g: z = P.size(g, v); say(P.holds(v, g, 0) or g["w"] > P.SW * .95 or g["h"] > P.SH * .95, w + "what changed is " + ("in the picture" if P.holds(v, g, 0) else "partly outside the picture at the end of the step")); z >= 26 or say(False, w + f"letters of what is looked at are {z:.0f} px high")
        if e["do"] not in ("look", "hover"):
            b = e.get("before") or (P.log[i - 1]["after"] if i else D["frames"][e["from"]]); x = np.asarray(ImageChops.difference(dr.pic(b), dr.pic(e["after"])).convert("L")) > 24; k = x.mean() * 100; c = x.sum(); q = x.shape[1] / P.SW; seen = x[int(v[1] * q):int((v[1] + v[3]) * q) + 1, int(v[0] * q):int((v[0] + v[2]) * q) + 1].sum() / max(1, c); seen > .5 or k <= .05 or say(False, w + f"only {seen * 100:.0f}% of what changed is in the picture at the end of the step: give \"look\""); say(k > .05, w + f"{k:.1f}% of the page changed" + ("" if k > .05 else ": nobody will see that anything happened"))
        if act is not None: late = act / FPS - e["from"] / FPS; hit = next((x for x in T_["words"] if x["hit"]), None) or next((x for x in T_["words"] if x["name"]), None); d = late - (hit["s"] if hit else late); say(-.3 <= d <= .9, w + f"the act comes {d:+.1f} s from its word" + (f" \"{hit['w']}\"" if hit else ""))
        idle = (e["end"] - e["from"]) / FPS - T_["long"]; say(idle < 1.6, w + f"{(e['end'] - e['from']) / FPS:.1f} s, the line {T_['long']:.1f} s" + ("" if idle < 1.6 else ": too long without words; say more, or do less in this step"))
    for c, nx in zip(P.cap, P.cap[1:] + [None]):
        wps = len(c["words"]) / max(.1, c["e"] - c["s"])
        if wps > 4.2: say(False, f"the words \"{' '.join(w['w'] for w in c['words'])}\" go by too fast ({wps:.1f} a second)")
    m = P.moves; say(len(m) <= P.n / FPS / 3.5, f"{len(m)} camera moves"); 
    for (a, b), (c, d) in zip(m, m[1:]):
        if c - b < 18: say(False, f"two camera moves nearly without a rest at {c / FPS:.1f} s")
    if full:
        still, worst, at, was = 0, 0, 0, None
        for f in range(P.pre, P.pre + len(D["frames"])):
            a = P.at(f); now = (a["pic"], a["view"], tuple(a["ptr"]), json.dumps(a["marks"])); still = still + 1 if now == was else 0; was = now
            if still > worst: worst, at = still, f
        say(worst < 4 * FPS, f"longest time in which nothing on the page moves: {worst / FPS:.1f} s, until {at / FPS:.1f} s"); p = np.array(D["ptr"]); j = np.hypot(*np.diff(p, axis=0).T).max(); say(j < P.SW * .09, f"fastest pointer: {j / P.SW * 100:.1f}% of the page's width from one picture to the next")
    return out

# ---------- the sheets and the film ----------
def sheet(pics, out, cols, wide=300):
    hh = round(pics[0].height * wide / pics[0].width); im = Image.new("RGB", (cols * (wide + 6), -(-len(pics) // cols) * (hh + 6)), (90, 90, 90))
    for i, p in enumerate(pics): im.paste(p.resize((wide, hh), Image.Resampling.LANCZOS), (i % cols * (wide + 6) + 3, i // cols * (hh + 6) + 3))
    im.save(out)
def try_(f):
    O, T, V, d = film(f, "quick"); P = Plan(O, T, V, d); D = Draw(P); pics = []
    for e in P.log: pics += [D.frame(P.pre + e.get("act", e["from"]) + (4 if e["do"] not in ("scroll", "goto", "look") else 0)), D.frame(P.pre + e["end"] - 1)]
    s = os.path.join(home(f), "try.png"); sheet(pics, s, 6, 330); print("\n".join(check(P))); print("LOOK at the sheet (for each step: the press, then the end of the step):", s)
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
    print("\n".join(check(P))); print(("ok     " if int(got) == P.n else "FAULT  ") + f"{got} pictures in the file, {P.n} planned; {'with the voice' if V else 'silent, seconds estimated'}; drawn in {time.time() - t0:.0f} s"); eye = os.path.join(home(f), "film.png"); shutil.copy(pn, eye); print("the film:", out, "| LOOK at its sheet:", eye)      # a plain path: the app's folder has accents some tools cannot open
def map_(f, after=None):
    O, T, V, d = film(f, "map", after); m = json.load(open(os.path.join(d, "map.json"), encoding="utf-8")); print("page:", m["title"], "| picture:", os.path.join(d, m["picture"]))
    for t in m["things"]: print(f"{'CLICK ' if t['clickable'] else '      '}{t['find'][0]}" + (f"   or {t['find'][1]}" if len(t["find"]) > 1 else "") + f"   [{t['kind']}] at {t['x']},{t['y']} {t['w']}x{t['h']}" + (f" letters {t['letters']:.0f}" if t["letters"] else ""))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); A = sys.argv[1:]
    try:
        if len(A) < 2 or A[0] not in ("map", "try", "make", "voice") or A[0] == "make" and len(A) < 3: raise Wrong("use: map <order> [n] | try <order> | make <order> <out.mp4> | voice <order>")
        {"map": lambda: map_(A[1], *A[2:3]), "try": lambda: try_(A[1]), "make": lambda: make(A[1], A[2]), "voice": lambda: voice(A[1])}[A[0]]()
    except Wrong as e: print("STOPPED:", e); sys.exit(2)
