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
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 6)); HOME = os.environ.get("TUTORIAL_HOME") or os.path.join(os.path.expanduser("~"), "kinds-work", "screen tutorial")
W, H, FPS, WIN, TOP, TALL = 1080, 1920, 30, 1040, 440, 1210; X0 = (W - WIN) // 2                     # the page's window in the picture: how wide, its top, its greatest height
DO = "click double right hover type keys scroll drag choose goto look".split(); GAP, REST = .22, .3      # silence between two lines; the pointer rests this long before it presses
STEP = {"say", "do", "at", "see", "look", "mark", "label", "words", "enter", "clear", "keys", "by", "to", "value", "near", "hold", "point", "drop", "spot", "mark_from"}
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
    O = load(f); T, V = timed(f, O); d = os.path.join(home(f), mode); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); k = 1 if O.get("open") else 0; G = {**O, "scale": WIN / O["stage"][0], "steps": []}
    for s, t in zip(O["steps"], T[k:]):
        W_ = t["words"]; hit = next((w for w in W_ if w["hit"]), None) or next((w for w in W_ if w["name"]), None); act = hit["s"] + .2 if hit else t["long"] * .5
        G["steps"].append({**s, "act": round(act, 3), "rest": REST, "camera": .7 if s["do"] != "look" and (O["stage"][0] > 580 or any("near" in x for x in O["steps"])) else .1, "hold": s.get("hold", .5), "read": round(t["long"] + GAP, 3)})
    json.dump(G, open(os.path.join(d, "order.json"), "w", encoding="utf-8"), ensure_ascii=False); t0 = time.time()
    r = subprocess.run(["node", os.path.join(HERE, "film.mjs"), mode, os.path.join(d, "order.json"), d] + ([str(after)] if after else []), capture_output=True, text=True, encoding="utf-8", cwd=APP, timeout=900)
    if r.returncode and after is None and "did not come in 12 s" in r.stdout and not again: print("NOTE: one step did not come; the whole film is tried once more"); return film(f, mode, after, True)
    print(r.stdout.strip() + (("\n" + r.stderr.strip()[-600:]) if r.returncode and not r.stdout.strip() else "")); print(f"({mode}: {time.time() - t0:.0f} s)")
    if r.returncode: raise Wrong("the page was not filmed to the end")
    return O, T, V, d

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
            elif near: q = r or e["scroll"]["box"]; go(a, min(a + 22, max(a + 15, act - 5)), self.fit(q, max(1, min(1.8, near, self.SW * .9 / max(1, q["w"])))))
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
        if f < self.pre: n = (self.O["open"].get("show") or len(self.log)) - 1; e = self.log[n]; k = 1 + .03 * f / max(1, self.pre); g = {"x": 0, "y": 0, "w": self.SW, "h": self.SH}; return dict(pic=e["after"], view=self.fit(g, k), ptr=None, step=-1, i=e["end"] - 1, mark=(self.O["steps"][n].get("mark") and D["marks"][e["end"] - 1]), on=1, n=n)
        i = min(f - self.pre, end); n = next((k for k, e in enumerate(self.log) if i < e["end"]), len(self.log) - 1); e = self.log[n]; m = D["marks"][i] if i >= e.get("marked", 1e9) else None
        return dict(pic=D["frames"][i], view=self.view(f), ptr=D["ptr"][i], step=n, i=i, mark=m, on=min(1, (i - e.get("marked", 0) + 1) / 9), n=n)
def chunks(W_, t0):
    """a line cut into pieces of at most 7 words, at its commas and full stops when it can; no piece of one word"""
    out, cur = [], []
    for k, w in enumerate(W_):
        cur.append(w); left = len(W_) - k - 1; mid = left and w["name"] and W_[k + 1]["name"]; long = sum(len(x["w"]) + 1 for x in cur)
        if left == 0 or (left > 1 and not mid and (len(cur) >= 7 or long > 34 or (len(cur) >= 3 and re.search(r"[.,!?:;]$", w["w"])))) : out.append(cur); cur = []
    for p, q in zip(out, out[1:]):
        while len(p) > 2 and p[-1]["w"].lower() in ("the", "and", "a", "to", "when"): q.insert(0, p.pop())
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
from PIL import ImageFilter
INK, WHITE, AMBER, ICE, BLUE, RED, FROST = (21, 23, 43), (255, 255, 255), (255, 184, 56), (150, 218, 255), (11, 92, 255), (232, 38, 60), (168, 222, 255)
SEAM, HALF, Y1, Y2, CARD = 888, 576, 176, 1110, (20, 770, 1060, 1006)            # the picture in two halves: the seam, a half window's height, their tops, the card of the words
def black(size): return _black(int(size))
@functools.lru_cache(64)
def _black(size): return ImageFont.truetype(FF + "seguibl.ttf", size)
ease = lambda u: jerk(min(1, max(0, u)))
@functools.lru_cache(400)
def rmask(w, h, r):
    k = 4; m = Image.new("L", (w * k, h * k)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * k - 1, h * k - 1), r * k, fill=255); return m.resize((w, h), Image.Resampling.BOX)
@functools.lru_cache(200)
def omask(w, h, r, b):
    m = rmask(w, h, r).copy(); m.paste(0, (b, b), rmask(max(1, w - 2 * b), max(1, h - 2 * b), max(1, r - b))); return m
def fade(m, a): return m if a >= 1 else m.point(lambda v: int(v * a))
def rr(im, box, r, fill, a=1.0, line=0):
    x, y, x2, y2 = (round(v) for v in box); w, h = x2 - x, y2 - y
    if w > 2 and h > 2 and a > 0: im.paste(fill, (x, y), fade(omask(w, h, r, line) if line else rmask(w, h, r), a))
@functools.lru_cache(60)
def dashes(w, h, r):
    """a dashed outline of a box"""
    k = 3; m = Image.new("L", (w * k, h * k)); d = ImageDraw.Draw(m); d.rounded_rectangle((k, k, w * k - k, h * k - k), r * k, outline=255, width=5 * k); on, off = 20 * k, 13 * k
    for x in range(on, w * k, on + off): d.rectangle((x, 0, x + off, 6 * k), fill=0); d.rectangle((x, h * k - 7 * k, x + off, h * k), fill=0)
    for y in range(on, h * k, on + off): d.rectangle((0, y, 6 * k, y + off), fill=0); d.rectangle((w * k - 7 * k, y, w * k, y + off), fill=0)
    return m.resize((w, h), Image.Resampling.BOX)
def tint(im, box, c, a):
    box = tuple(round(v) for v in box); box = (max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))
    if box[2] <= box[0] or box[3] <= box[1] or a <= 0: return
    p = im.crop(box); im.paste(Image.blend(p, ImageChops.multiply(p, Image.new("RGB", p.size, c)), min(1, a)), box)
def shadow(im, box, r, a=70, blur=22, dy=14):
    lay = Image.new("L", im.size); ImageDraw.Draw(lay).rounded_rectangle((box[0], box[1] + dy, box[2], box[3] + dy), r, fill=a); im.paste(INK, (0, 0), lay.filter(ImageFilter.GaussianBlur(blur)))
def chip(im, x, y, text, on=1.0, solid=True, size=46, ink=INK, paper=WHITE, flake=False):
    """a rounded word; -> its right edge"""
    f = black(size); h = round(size * 1.55); w = round(f.getlength(text)) + 44 + (56 if flake else 0); d = ImageDraw.Draw(im)
    if solid: rr(im, (x, y, x + w, y + h), h // 2, ink, on)
    else: rr(im, (x, y, x + w, y + h), h // 2, ink, on, 5)
    lay = Image.new("L", (w, h)); dl = ImageDraw.Draw(lay); dl.text((w - 22, h / 2 - 2), text, font=f, fill=int(255 * on), anchor="rm")
    if flake:
        cx, cy = 48, h / 2
        for q in range(6): t = q * math.pi / 3; ex, ey = cx + 22 * math.cos(t), cy + 22 * math.sin(t); dl.line((cx, cy, ex, ey), fill=255, width=6); [dl.line((cx + 13 * math.cos(t), cy + 13 * math.sin(t), cx + 21 * math.cos(t + z), cy + 21 * math.sin(t + z)), fill=255, width=5) for z in (.5, -.5)]
    im.paste(paper if solid else ink, (x, y), lay); return x + w
class Draw:
    def __init__(self, P):
        self.P = P; self.hh = P.hh; self.z = WIN / P.SW; self.arrow, self.ak = arrow(None); box = (X0, TOP, X0 + WIN, TOP + self.hh); self.ground = []
        for c in (AMBER, ICE): b = Image.new("RGB", (W, H), c); shadow(b, box, 34); self.ground.append(b)
        b = Image.new("RGB", (W, H), AMBER); b.paste(ICE, (0, SEAM, W, H)); shadow(b, (X0, Y1, X0 + WIN, Y1 + HALF), 30); shadow(b, (X0, Y2, X0 + WIN, Y2 + HALF), 30); self.two = b
        L = P.log; self.nf, self.nu = L[5]["up"], L[10]["up"]             # the press on Freeze panes, on Unfreeze panes: the pictures in which the page changes
    @functools.lru_cache(8)
    def pic(self, f): return Image.open(os.path.join(self.P.d, f)).convert("RGB")
    def wf(self, n, word, nth=1):
        """the picture (counted in the filming) in which this word of step n (from 0) is said"""
        for w in self.P.T[n + 1]["words"]:
            if re.sub(r"[^\w']", "", w["w"]).lower() == word:
                nth -= 1
                if not nth: return self.P.log[n]["from"] + w["s"] * FPS
        raise Wrong(f"step {n + 1} has no word {word}")
    def state(self, i):
        """what is drawn over the page in picture i of the filming"""
        P = self.P; n = next((k for k, e in enumerate(P.log) if i < e["end"]), len(P.log) - 1); e = P.log[n]; s = dict(n=n, q=0, bc=0, br=0, head=0, col=0, lh=0, lv=0, paid=0, open=0, whose=0, ptr=True); up = lambda m, w, k=10: ease((i - self.wf(m, w)) / k + .15)
        if n == 0: s["q"] = up(0, "number"); s["paid"] = up(0, "paid", 6); s["open"] = up(0, "open", 6)
        if n in (1, 2): s["q"] = s["paid"] = s["open"] = 1
        if n == 1: s["whose"] = up(1, "whose", 6)
        if n == 2: s["whose"] = 1
        if n == 3: s["lh"] = up(3, "headers", 14); s["lv"] = up(3, "names", 14)
        if n in (4, 5) and i < self.nf: s["lh"] = s["lv"] = 1; s["pale"] = 1 - ease((i - P.log[4]["from"]) / 14)
        if n == 6: s["head"] = up(6, "above", 14); s["col"] = up(6, "left", 16)
        if n in (7, 8, 9) or n == 10 and i < self.nu: s["head"] = s["col"] = 1
        if n == 7: s["bc"] = up(7, "headers", 12)
        if n in (8, 9): s["bc"] = 1 if n == 8 else ease((e["act"] - i) / 8)
        if n in (8, 9): s["br"] = up(8, "names", 12) if n == 8 else s["bc"]
        return s
    # ---------- the page with what is drawn over it ----------
    def window(self, i, s):
        P, D, z = self.P, self.P.D, self.z; src = self.pic(D["frames"][i]); src = src if src.size == (WIN, self.hh) else src.resize((WIN, self.hh), Image.Resampling.LANCZOS); im = src.copy(); r = D["probes"][i]; e = P.log[s["n"]]
        q = lambda b: [b[0] * z, b[1] * z, (b[0] + b[2]) * z, (b[1] + b[3]) * z]; gy = r["g"][1] * z; rh = r["h"][0][3] * z; nx1, nx2 = 36 * z, 148 * z; d = ImageDraw.Draw(im); sl, st = r["s"]
        # frozen: the headers and the names in ice, with a shadow under them
        if s["head"] > 0:
            tint(im, (0, gy, WIN * s["head"], gy + rh), FROST, 1)
            if st > 2: [tint(im, (0, gy + rh + k * 3, WIN, gy + rh + k * 3 + 3), (150, 160, 185), .5 * (1 - k / 7)) for k in range(7)]
        if s["col"] > 0:
            tint(im, (0, gy + rh, nx2, gy + rh + (self.hh - gy - rh) * s["col"]), FROST, 1)
            if sl > 2: [tint(im, (nx2 + k * 3, gy + rh, nx2 + k * 3 + 3, self.hh), (150, 160, 185), .5 * (1 - k / 7)) for k in range(7)]
        # the two lines from the corner of the chosen cell
        if s["lh"] > 0 or s["lv"] > 0:
            c = q(r["sel"])
            if s["lh"] > 0: x1, x2 = c[0] - c[0] * s["lh"], c[0] + (WIN - c[0]) * s["lh"]; tint(im, (x1, gy, x2, c[1]), FROST, .75 * s.get("pale", 1)); d.rectangle((x1, c[1] - 6, x2, c[1] + 4), fill=BLUE)
            if s["lv"] > 0: y1, y2 = c[1] - (c[1] - gy) * s["lv"], c[1] + (self.hh - c[1]) * s["lv"]; tint(im, (0, max(y1, gy + rh), c[0], y2), FROST, .75 * s.get("pale", 1)); d.rectangle((c[0] - 7, y1, c[0] + 3, y2), fill=BLUE)
        # lost: ghosts where the names and the headers were
        gh = 0 if r["top"] else ease((st - 8) / 70); gn = 0 if r["top"] else ease((sl - 14) / 80); num = q(r["paid"])
        if gn > 0:
            x1, x2 = 8, int(nx2) - 6; y1 = gy + 5; lay = im.crop((0, int(y1), x2, self.hh)); lay = Image.blend(lay, Image.new("RGB", lay.size, WHITE), gn); im.paste(lay, (0, int(y1))); im.paste(RED, (x1, int(y1)), fade(dashes(x2 - x1, self.hh - int(y1) - 8, 16), gn)); y = (num[1] + num[3]) / 2
            for k in range(-9, 10):
                yy = y + k * rh
                if k and y1 + 20 < yy < self.hh - 30: d.text(((x1 + x2) / 2, yy), "?", font=black(44), fill=tuple(int(255 + (c - 255) * .55 * gn) for c in RED), anchor="mm")
            if s["whose"] > 0: rr(im, (x1 + 6, num[1] - 4, x2 - 4, num[3] + 4), 18, RED, gn); d.text(((x1 + x2) / 2, y - 3), "Whose?", font=black(56), fill=WHITE, anchor="mm") if gn > .5 else None
            else: d.text(((x1 + x2) / 2, y), "?", font=black(44), fill=tuple(int(255 + (c - 255) * .55 * gn) for c in RED), anchor="mm")
        if gh > 0:
            for k, b in enumerate(r["h"]):
                x1, x2 = b[0] * z + 4, (b[0] + b[2]) * z - 4
                if k == 0 or x2 < 40 or x1 > WIN - 20 or gn > 0 and k < 4: continue
                x1, x2 = int(x1), int(x2); y1, y2 = int(gy) + 4, int(gy + rh) - 2; big = {4: s["paid"], 5: s["open"]}.get(k, 0); a = gh
                lay = im.crop((x1, y1, x2, y2)); im.paste(Image.blend(lay, Image.new("RGB", lay.size, WHITE), a), (x1, y1))
                if big > .5: g = 3; rr(im, (x1 - g, y1 - g, x2 + g, y2 + g), 16, RED, gh); d.text(((x1 + x2) / 2, (y1 + y2) / 2 - 3), {4: "Paid?", 5: "Open?"}[k], font=black(50), fill=WHITE, anchor="mm") if gh > .5 else None
                else: im.paste(RED, (x1, y1), fade(dashes(x2 - x1, y2 - y1, 14), gh)); d.text(((x1 + x2) / 2, (y1 + y2) / 2 - 2), "?", font=black(48), fill=tuple(int(255 + (c - 255) * gh) for c in RED), anchor="mm")
        if s["q"] > 0 and gh > 0: a = s["q"] * gh; g = 6 + (1 - s["q"]) * 30; rr(im, (num[0] - g, num[1] - g, num[2] + g, num[3] + g), 20, RED, a, 9)
        # found: from the header down, from the name across, to the number
        if s["bc"] > 0:
            b = q(r["h"][4]); y2 = b[3] + (num[1] - b[3]) * s["bc"]; tint(im, (b[0], b[3], b[2], y2), (120, 185, 255), 1); rr(im, (b[0] - 6, gy + 1, b[2] + 6, gy + rh - 1), 14, BLUE, min(1, s["bc"] * 2)); d.text((b[2] - 9 * z, gy + rh / 2 - 2), "Paid", font=black(44), fill=WHITE, anchor="rm") if s["bc"] > .3 else None
        if s["br"] > 0:
            b = q(r["name"]); x2 = b[2] + (num[0] - b[2]) * s["br"]; tint(im, (b[2], b[1], x2, b[3]), (120, 185, 255), 1); rr(im, (b[0] - 10, b[1] - 3, b[2] - 2, b[3] + 1), 14, BLUE, min(1, s["br"] * 2)); d.text((b[0] + 3 * z, (b[1] + b[3]) / 2 - 3), "Harbor Fish", font=black(38), fill=WHITE, anchor="lm") if s["br"] > .3 else None
        if s["bc"] > .6: a = (s["bc"] - .6) / .4; rr(im, (num[0] - 6, num[1] - 6, num[2] + 6, num[3] + 6), 20, BLUE, a, 9)
        if r["menu"]: b = [round(v) for v in q(r["menu"])]; im.paste(src.crop(b), b[:2], rmask(b[2] - b[0], b[3] - b[1], 26))
        # the thing to press grows before the press
        if e.get("target") and e["do"] == "click" and i < e["up"] and s["ptr"]:
            t = q([e["target"][k] for k in "xywh"]); on = ease((i - max(e["from"], e["act"] - 42)) / 12); down = i >= e["act"]; k = 1 + (.05 if down else .16) * on; b = [round(v) for v in t]; w, h = b[2] - b[0], b[3] - b[1]; w2, h2 = round(w * k), round(h * k); x, y = max(6, min(WIN - w2 - 6, b[0] - (w2 - w) // 2)), max(6, b[1] - (h2 - h) // 2)
            if on > .02:
                p = src.crop(b).resize((w2, h2), Image.Resampling.BICUBIC); tint(im, (x - 6, y + 8, x + w2 + 6, y + h2 + 18), (120, 124, 145), .5 * on); im.paste(p, (x, y), rmask(w2, h2, 16)); rr(im, (x - 6, y - 6, x + w2 + 6, y + h2 + 6), 20, INK, on, 9)
        if s["ptr"]:
            x, y = (v * z for v in D["ptr"][i]); act = e.get("act", -99) if e["do"] == "click" else -99; down = act <= i < act + 6
            if act <= i < act + 16: u = (i - act) / 16; R = int(26 + 120 * (1 - (1 - u) ** 3)); rr(im, (x - R, y - R, x + R, y + R), R, INK, 1 - u * u, 12)
            k = .15 * (.84 if down else 1); w, h = int(self.arrow.width * k) + 3, int(self.arrow.height * k) + 3; tip = 3 * 8 * 1.9; ax, ay = x - tip * k, y - tip * k; fx, fy = ax - math.floor(ax), ay - math.floor(ay); a = self.arrow.reduce(4).transform((w, h), Image.Transform.AFFINE, (1 / k / 4, 0, -fx / k / 4, 0, 1 / k / 4, -fy / k / 4), Image.Resampling.BICUBIC); im.paste(a, (math.floor(ax), math.floor(ay)), a)
        return im, (gy, rh, nx2)
    def clamps(self, im, y, s, geo, high):
        """what is frozen is held from outside the window"""
        gy, rh, nx = geo
        if s["head"] > 0: a = s["head"]; rr(im, (X0 - 14, y + gy - 3, X0 + (WIN + 14) * a, y + gy + rh + 3), 14, BLUE)
        if s["col"] >= .9: rr(im, (X0 + 4, y + high - 60, X0 + nx, y + high + 14), 14, BLUE)
    # ---------- the words ----------
    @functools.lru_cache(16)
    def words(self, k, said, wide, high, top, ink, paper):
        C = self.P.cap[k]["words"]; lay = Image.new("RGBA", (wide, high), ink + (0,)); d = ImageDraw.Draw(lay); size = top; ws = [w["w"] for w in C]
        while len(wrap(ws, black(size), wide - 90)) > 2 or size * 2.4 > high: size -= 2
        f = black(size); L = wrap(ws, f, wide - 90); i = 0; y = high / 2 - (len(L) - 1) * size * 1.2 / 2
        for l in L:
            x = wide / 2 - f.getlength(" ".join(l)) / 2; n = 0
            while n < len(l):
                m = n
                if C[i + n]["name"]:
                    while m + 1 < len(l) and C[i + m + 1]["name"]: m += 1
                txt = " ".join(l[n:m + 1]); a = 255 if i + n < said else 70
                if C[i + n]["name"]: core = txt.rstrip(",.:"); w = f.getlength(core); p = Image.new("RGBA", lay.size, ink + (0,)); ImageDraw.Draw(p).rounded_rectangle((x - 12, y - size * .56, x + w + 12, y + size * .58), 20, fill=ink + (a,)); lay = Image.alpha_composite(lay, p); d = ImageDraw.Draw(lay); d.text((x, y), core, font=f, fill=paper + (255 if a == 255 else 200,), anchor="lm"); d.text((x + w + 14, y), txt[len(core):], font=f, fill=ink + (a,), anchor="lm")
                else: d.text((x, y), txt, font=f, fill=ink + (a,), anchor="lm")
                x += f.getlength(txt + " "); n = m + 1
            i += len(l); y += size * 1.2
        return lay
    def caption(self, f, lo=0, hi=1e9):
        P = self.P; t = f / FPS; k = bisect.bisect_right([c["s"] - .1 for c in P.cap], t) - 1; k = max(k, 0)
        return (k, sum(w["s"] - .06 <= t for w in P.cap[k]["words"])) if t < (P.cap[k + 1]["s"] if k + 1 < len(P.cap) else P.cap[k]["e"] + 9) + (9 if k == len(P.cap) - 1 else 0) else None
    # ---------- the two layouts ----------
    def halves(self, i1, s1, i2, s2, cap, last=False):
        im = self.two.copy(); a, g1 = self.window(i1, s1); b, g2 = self.window(i2, s2); m = rmask(WIN, HALF, 30); gy = round(g1[0]); self.clamps(im, Y2 - gy, s2, g2, gy + HALF)
        im.paste(a.crop((0, gy, WIN, gy + HALF)), (X0, Y1), m); im.paste(b.crop((0, gy, WIN, gy + HALF)), (X0, Y2), m)
        x = chip(im, X0, Y1 - 88, "Not frozen"); x2 = chip(im, X0, Y2 - 88, "Frozen", flake=True, ink=BLUE)
        if last: chip(im, x + 16, Y1 - 88, "View > Unfreeze panes", solid=False); chip(im, x2 + 16, Y2 - 88, "View > Freeze panes", solid=False)
        return im
    def card(self, im, cap, dy=0):
        x, y, x2, y2 = CARD; rr(im, (x, y + dy, x2, y2 + dy), 40, INK)
        if cap: l = self.words(*cap, x2 - x, y2 - y - 6, 84, WHITE, INK); im.paste(l, (x, y + dy), l)
    def normal(self, f, i):
        P = self.P; s = self.state(i); n = s["n"]; w, geo = self.window(i, s); a, b, u, at = 0, 0, 1, None
        if i >= self.nf: a = 0; b = 1; u = 1 - (1 - min(1, (i - self.nf + 1) / 20)) ** 2.2; at = P.D["ptr"][self.nf]
        if i >= self.nu: a = 1; b = 0; u = 1 - (1 - min(1, (i - self.nu + 1) / 20)) ** 2.2; at = P.D["ptr"][self.nu]
        im = self.ground[b].copy()
        if u < 1: R = int(2050 * u); x, y = X0 + at[0] * self.z, TOP + at[1] * self.z; m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse((x - R, y - R, x + R, y + R), fill=0); im.paste(self.ground[a], (0, 0), m)
        self.clamps(im, TOP, s, geo, self.hh); im.paste(w, (X0, TOP), rmask(WIN, self.hh, 34))
        # the row at the top: the state, or the presses one after the other
        rec = [(3, "1 Cell"), (4, "2 View"), (5, "3 Freeze panes")] if n in (3, 4, 5, 6) else [(9, "1 View"), (10, "2 Unfreeze panes")] if n in (9, 10) else None
        if rec:
            wide = sum(black(46).getlength(t) + 44 for _, t in rec) + 16 * (len(rec) - 1); x = round(W / 2 - wide / 2)
            for k, t in rec: done = i >= P.log[k].get("act", 1e9); x = chip(im, x, 82, t, 1 if done or n == k else .35, solid=done, ink=BLUE if done and k in (5,) else INK) + 16
        else:
            fz = P.D["probes"][i]["top"]; t = "Frozen" if fz else "Not frozen"; wide = black(46).getlength(t) + 44 + (56 if fz else 0); chip(im, round(W / 2 - wide / 2), 82, t, flake=fz, ink=BLUE if fz else INK)
        c = self.caption(f)
        if c: l = self.words(*c, W, 262, 96, INK, WHITE); im.paste(l, (0, 168), l)
        return im
    def opening(self, f):
        """both lists scroll at the same time: the trouble above, the cure below"""
        P = self.P; L = P.log; T_ = {re.sub(r"[^\w']", "", w["w"]).lower(): w["s"] * FPS for w in P.T[0]["words"]}; k = f + 14; n1 = L[0]["done"] - L[0]["act"]; go = max(n1 - 14 + 6, T_["names"] - 14); base = dict(q=0, bc=0, br=0, head=0, col=0, lh=0, lv=0, paid=0, open=0, whose=0, ptr=False)
        if f < go: i1, i2 = L[0]["act"] + min(k, n1), L[7]["act"] + min(k, n1)
        else: j = min(f - go, L[1]["done"] - L[1]["act"]); i1, i2 = L[1]["act"] + j, L[8]["act"] + j
        i1, i2 = int(i1), int(i2); on = ease((f - n1 + 12) / 10); hd = ease((f - T_["headers"]) / 12 + .1); nm = ease((f - go - 22) / 10)
        return self.halves(i1, {**base, "n": 0, "q": on, "whose": nm}, i2, {**base, "n": 7, "head": 1, "col": 1, "bc": min(on, hd), "br": nm}, None)
    def frame(self, f):
        P = self.P; f = int(f); end = len(P.D["frames"]) - 1; L = P.log
        if f < P.pre: im = self.opening(f); self.card(im, self.caption(f)); return im
        i = min(f - P.pre, end); open_ = 16; c0 = L[11]["from"] + 3
        if i < open_ or i >= c0:
            if i < open_: u = ease((i + 1) / open_); h = self.opening(P.pre - 1); cap = self.caption(P.pre - 1) if u < .12 else None
            else: u = 1 - ease((i - c0 + 1) / open_); lastb = L[8]["end"] - 1; h = self.halves(L[10]["end"] - 1, {**self.state(L[10]["end"] - 1), "q": 1, "whose": 1, "paid": 0, "ptr": False}, lastb, {**self.state(lastb), "ptr": False}, None, True); cap = self.caption(f) if u < .5 else None
            if u <= 0: self.card(h, cap); return h
            im = self.normal(f, i); a, b = round(u * SEAM), round(u * (H - SEAM)); im.paste(h.crop((0, 0, W, SEAM)), (0, -a)); im.paste(h.crop((0, SEAM, W, H)), (0, SEAM + b)); self.card(im, cap, b); return im
        return self.normal(f, i)

# ---------- the checks, all by numbers ----------
def check(P):
    out, say = [], lambda ok, t: out.append(("ok     " if ok else "FAULT  ") + t); D = P.D; full = D["mode"] == "film"
    say(40 <= P.n / FPS <= 65, f"length {P.n / FPS:.1f} s"); dr = Draw(P)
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
            a = P.at(f); now = (a["pic"], a["view"], tuple(a["ptr"]), a["mark"] and tuple(a["mark"]), a["on"]); still = still + 1 if now == was else 0; was = now
            if still > worst: worst, at = still, f
        say(worst < 4 * FPS, f"longest time in which nothing on the page moves: {worst / FPS:.1f} s, until {at / FPS:.1f} s"); p = np.array(D["ptr"]); j = np.hypot(*np.diff(p, axis=0).T).max(); say(j < P.SW * .09, f"fastest pointer: {j / P.SW * 100:.1f}% of the page's width from one picture to the next")
    return out

# ---------- the sheets and the film ----------
def sheet(pics, out, cols, wide=300):
    hh = round(pics[0].height * wide / pics[0].width); im = Image.new("RGB", (cols * (wide + 6), -(-len(pics) // cols) * (hh + 6)), (90, 90, 90))
    for i, p in enumerate(pics): im.paste(p.resize((wide, hh), Image.Resampling.LANCZOS), (i % cols * (wide + 6) + 3, i // cols * (hh + 6) + 3))
    im.save(out)
def try_(f):
    O, T, V, d = film(f, "quick"); P = Plan(O, T, V, d); D = Draw(P); pics = [D.frame(int(P.pre * k)) for k in (0, .1, .3, .6, .8, .99)]
    pics[6:6] = []
    for e in P.log: pics += [D.frame(P.pre + e.get("act", e["from"]) + (4 if e["do"] not in ("scroll", "goto", "look") else 0)), D.frame(P.pre + e["end"] - 1)]
    s = os.path.join(home(f), "try.png"); sheet(pics, s, 6, 330); print("\n".join(check(P))); print("LOOK at the sheet (for each step: the press, then the end of the step):", s)
def part(a):
    f, d, i, n0, n1 = a; O = load(f); T, V = timed(f, O); P = Plan(O, T, V, d); D = Draw(P); out = os.path.join(d, f"part{i:02d}.mp4")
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
