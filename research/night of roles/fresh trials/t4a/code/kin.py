# WORDS ON SCREEN: a score (JSON) in, a video out. The spoken words are the picture. Python, Pillow, numpy, ffmpeg; no model, no network, no sound made.
#   python "<this file>" time  script.txt times.json          estimated word times (until a real voice gives real ones)
#   python "<this file>" check score.json                     every check that needs no film
#   python "<this file>" look  score.json out.png [3,4]        one picture per word change of the named screens (or the last picture of every screen)
#   python "<this file>" make  score.json out.mp4 [--draft]    the film, a sheet of one picture a second beside it, and what was measured in the film
# The writer of a score never writes a second: he names a word, the code knows its frame. The format is in CARD.md beside this file.
import json, math, os, re, subprocess, sys, functools, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, LEAD = 1080, 1920, 30, 2
ZONE = [90, 288, 950, 1440]                                                    # where words may stand: outside it lie the buttons and titles of the phone apps
FD = "C:/Windows/Fonts/"
FONTS = {"black": ("seguibl.ttf", None), "wide": ("ariblk.ttf", None), "impact": ("impact.ttf", None), "narrow": ("bahnschrift.ttf", [700, 75]), "plain": ("bahnschrift.ttf", [700, 100]),
         "light": ("bahnschrift.ttf", [400, 100]), "serif": ("georgiab.ttf", None), "serif italic": ("georgiaz.ttf", None), "hand": ("segoeprb.ttf", None), "typewriter": ("courbd.ttf", None)}
SIZES = {"s": 90, "m": 150, "l": 220, "xl": 320, "fill": 0}
LITTLE = set("a an and as at be but by for from he i if in is it its me my no of on or our she so than that the their then they this to was we were with you your".split())
class Wrong(Exception): pass

# ---------- time and movement ----------
def clamp(t): return 0.0 if t < 0 else 1.0 if t > 1 else t
EASE = {"line": lambda t: t, "out": lambda t: 1 - (1 - t) ** 3, "in": lambda t: t ** 3, "soft": lambda t: t * t * (3 - 2 * t), "back": lambda t: 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2, "hard": lambda t: 1 - (1 - t) ** 5,
        "bounce": lambda t: min(1, 7.5625 * t * t) if t < .3636 else 7.5625 * (t - .5454) ** 2 + .75 if t < .7272 else 7.5625 * (t - .8181) ** 2 + .9375 if t < .909 else 7.5625 * (t - .9545) ** 2 + .984375}
def go(f, at, over, ease="out"): return EASE[ease](clamp((f - at) / over)) if over else float(f >= at)
def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)
def S(a, b=None): return np.array([[a, 0, 0], [0, a if b is None else b, 0], [0, 0, 1]], float)
def R(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)

# ---------- letters ----------
@functools.lru_cache(400)
def font(name, px):
    if name not in FONTS: raise Wrong(f"there is no font '{name}'; there is: {', '.join(FONTS)}")
    n, axes = FONTS[name]; f = ImageFont.truetype(FD + n, px)
    if axes: f.set_variation_by_axes(axes)
    return f
@functools.lru_cache(4000)
def places(text, name, track):
    """x of every letter and the whole width, for a letter height of 200 px"""
    f = font(name, 200); xs = [f.getlength(text[:i + 1]) - f.getlength(text[i]) + i * track * 200 for i in range(len(text))]; return xs, f.getlength(text) + max(0, len(text) - 1) * track * 200
@functools.lru_cache(200)
def cap(name): b = font(name, 200).getbbox("H", anchor="ls"); return -b[1] / 200
@functools.lru_cache(4000)
def ink(text, name, track):
    """left, top, right, bottom of the ink against the start of the base line, per px of letter size"""
    xs, _ = places(text, name, track); f = font(name, 200); B = [(x, f.getbbox(c, anchor="ls")) for x, c in zip(xs, text) if c.strip()]
    if not B: return (0, 0, .1, 0)
    return min(x + b[0] for x, b in B) / 200, min(b[1] for _, b in B) / 200, max(x + b[2] for x, b in B) / 200, max(b[3] for _, b in B) / 200
@functools.lru_cache(300)
def sprite(text, name, track, px):
    """the word as a mask, letter size px, with a margin; -> (mask, x and y of the start of the base line in it)"""
    l, t, r, b = (v * px for v in ink(text, name, track)); m = 6; w, h = int(r - l) + 2 * m + 2, int(b - t) + 2 * m + 2; im = Image.new("L", (max(w, 4), max(h, 4))); d = ImageDraw.Draw(im); f = font(name, px); xs, _ = places(text, name, track)
    for x, c in zip(xs, text): d.text((m - l + x * px / 200, m - t), c, font=f, fill=255, anchor="ls")
    return im, m - l, m - t

# ---------- the sheet of paper everything is drawn on ----------
def rgb(c): c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
class Kit:
    """what a paint function may call. Places in points of the 1080 x 1920 picture, x to the right, y down; turn in degrees, clockwise"""
    def __init__(self, look, scale=1.0): self.look, self.k = look, scale; self.w, self.h = int(W * scale), int(H * scale); self.a = np.zeros((self.h, self.w, 3), np.float32); self.M = S(scale); self.alpha = 1.0
    def colour(self, c):
        if isinstance(c, (tuple, list)): return tuple(c)
        c = self.look["colours"].get(c, c)
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(c)): raise Wrong(f"there is no colour '{c}'; there is: {', '.join(self.look['colours'])}, or #rrggbb")
        return rgb(c)
    def fill(self, c): self.a[:] = self.colour(c)
    def _lay(self, x0, y0, mask, c, alpha):
        h, w = mask.shape; a = mask * (alpha * self.alpha); a = a[..., None]; z = self.a[y0:y0 + h, x0:x0 + w]; z += (np.array(self.colour(c), np.float32) - z) * a
    def _area(self, M, x0, y0, x1, y1):
        if not np.isfinite(M).all() or abs(np.linalg.det(M[:2, :2])) < 1e-24: return None
        P = M @ np.array([[x0, x1, x0, x1], [y0, y0, y1, y1], [1, 1, 1, 1]]); a, b = np.floor(P[:2].min(1)).astype(int) - 1, np.ceil(P[:2].max(1)).astype(int) + 2
        a, b = np.maximum(a, 0), np.minimum(b, [self.w, self.h]); return (*a, *b) if (b > a).all() else None
    def word(self, text, size, colour, M, name="black", track=-.01, alpha=1.0):
        """a text whose base line starts at 0,0 of M"""
        A = self.M @ M; k = math.sqrt(abs(np.linalg.det(A[:2, :2]))); px = size * k
        if alpha <= .003 or px < 1 or not text.strip(): return
        big = max(8, min(1400, int(2 ** (math.ceil(math.log2(px) * 4) / 4)))); im, ox, oy = sprite(text, name, track, big); B = A @ S(size / big) @ T(-ox, -oy); r = self._area(B, 0, 0, *im.size)
        if not r: return
        I = np.linalg.inv(B @ T(0, 0)); x0, y0, x1, y1 = r; I = I @ T(x0, y0)
        m = im.transform((int(x1 - x0), int(y1 - y0)), Image.AFFINE, tuple(I[:2].ravel()), Image.BICUBIC); self._lay(x0, y0, np.asarray(m, np.float32) / 255, colour, alpha)
    def text(self, text, x, y, size, colour="ink", font=None, turn=0, alpha=1.0, track=-.01, sx=1.0, sy=1.0):
        """a text with the middle of its ink at x, y"""
        name = font or self.look["font"]; l, t, r, b = ink(text, name, track); self.word(text, size, colour, T(x, y) @ R(turn) @ S(sx, sy) @ T(-(l + r) / 2 * size, -(t + b) / 2 * size), name, track, alpha)
    def _shape(self, M, w, h, far, colour, alpha, grow=0):
        A = self.M @ M; r = self._area(A, -w / 2 - grow, -h / 2 - grow, w / 2 + grow, h / 2 + grow)
        if not r or alpha <= .003: return
        x0, y0, x1, y1 = r; I = np.linalg.inv(A); k = math.sqrt(abs(np.linalg.det(A[:2, :2]))); X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32) + .5, np.arange(y0, y1, dtype=np.float32) + .5)
        u, v = I[0, 0] * X + I[0, 1] * Y + I[0, 2], I[1, 0] * X + I[1, 1] * Y + I[1, 2]; self._lay(x0, y0, np.clip(.5 - far(u, v) * k, 0, 1).astype(np.float32), colour, alpha)
    def rect(self, x, y, w, h, colour="ink", turn=0, alpha=1.0, round=0, M=None):
        """a box with its middle at x, y"""
        if w <= 0 or h <= 0: return
        A = self.M @ (T(x, y) @ R(turn) if M is None else M)
        if not round and abs(A[0, 1]) + abs(A[1, 0]) < 1e-6 and A[0, 0] > 0 and A[1, 1] > 0:      # upright box: only its edges are worked out (large grounds were the slowest part of a film)
            x0, x1, y0, y1 = A[0, 2] - w / 2 * A[0, 0], A[0, 2] + w / 2 * A[0, 0], A[1, 2] - h / 2 * A[1, 1], A[1, 2] + h / 2 * A[1, 1]; a, b, c, d = max(0, math.floor(x0)), min(self.w, math.ceil(x1)), max(0, math.floor(y0)), min(self.h, math.ceil(y1))
            if a >= b or c >= d or alpha <= .003: return
            U, V = (np.clip(np.minimum(np.arange(p, q) + 1, hi) - np.maximum(np.arange(p, q), lo), 0, 1).astype(np.float32) for p, q, lo, hi in ((a, b, x0, x1), (c, d, y0, y1)))
            if alpha * self.alpha >= .999 and U.size > 2 and V.size > 2:
                C = np.array(self.colour(colour), np.float32); z = self.a[c:d, a:b]; e0, e1 = z[[0, -1]].copy(), z[:, [0, -1]].copy(); z[:] = C; z[[0, -1]] = e0 + (C - e0) * (V[[0, -1], None] * U)[..., None]; z[1:-1, [0, -1]] = e1[1:-1] + (C - e1[1:-1]) * (U[[0, -1]])[None, :, None]; return
            self._lay(a, c, V[:, None] * U, colour, alpha); return
        q = min(round, w / 2, h / 2); self._shape(T(x, y) @ R(turn) if M is None else M, w, h, lambda u, v: np.hypot(np.maximum(abs(u) - w / 2 + q, 0), np.maximum(abs(v) - h / 2 + q, 0)) + np.minimum(np.maximum(abs(u) - w / 2 + q, abs(v) - h / 2 + q), 0) - q, colour, alpha, 2)
    def circle(self, x, y, r, colour="ink", alpha=1.0, M=None):
        if r > 0: self._shape(T(x, y) if M is None else M, 2 * r, 2 * r, lambda u, v: np.hypot(u, v) - r, colour, alpha, 2)
    def ring(self, x, y, rx, ry, thick, colour="accent", part=1.0, start=-90, turn=0, alpha=1.0, M=None):
        """an oval line, drawn from `start` degrees on; part 0 to 1 = how much of it is drawn"""
        if part <= 0: return
        def far(u, v):
            q = np.hypot(u / rx, v / ry); d = abs(q - 1) * np.hypot(u, v) / np.maximum(q, 1e-6) / np.maximum(np.hypot(u / rx ** 2, v / ry ** 2) * np.hypot(u, v) / np.maximum(q * q, 1e-6), 1e-6) - thick / 2
            return d if part >= 1 else np.where((np.degrees(np.arctan2(v / ry, u / rx)) - start) % 360 <= 360 * part, d, 9)
        self._shape(T(x, y) @ R(turn) if M is None else M, 2 * rx, 2 * ry, far, colour, alpha, thick)
    def line(self, x1, y1, x2, y2, thick=12, colour="ink", part=1.0, alpha=1.0, round=True, M=None):
        x2, y2 = x1 + (x2 - x1) * part, y1 + (y2 - y1) * part; n = math.hypot(x2 - x1, y2 - y1)
        if n > .5: self.rect(0, 0, n + (thick if round else 0), thick, colour, alpha=alpha, round=thick / 2 if round else 0, M=(np.eye(3) if M is None else M) @ T((x1 + x2) / 2, (y1 + y2) / 2) @ R(math.degrees(math.atan2(y2 - y1, x2 - x1))))
    def arrow(self, x1, y1, x2, y2, thick=14, colour="ink", part=1.0, alpha=1.0):
        self.line(x1, y1, x2, y2, thick, colour, part, alpha); a = math.atan2(y2 - y1, x2 - x1); x, y = x1 + (x2 - x1) * part, y1 + (y2 - y1) * part
        if part > .1:
            for q in (2.45, -2.45): self.line(x, y, x + math.cos(a + q) * thick * 3.6, y + math.sin(a + q) * thick * 3.6, thick, colour, 1, alpha)

# ---------- words and their times ----------
plain = lambda w: re.sub(r"[^\w%]", "", w.lower().replace("’", "").replace("'", ""), flags=re.U)
def spoken(t): return [w for w in t.replace("—", " ").split() if plain(w)]
def estimate(text, wpm=178):
    """a guess of the times, until a voice gives the true ones: letters and signs share the time out"""
    ws = spoken(text); cost = [1.5 + len(plain(w)) + (6 if re.search(r"\d", w) else 0) for w in ws]; stop = [11 if re.search(r"[.!?:]\W*$", w) else 5 if re.search(r"[,;–-]\W*$", w) else 0 for w in ws]
    k = len(ws) / wpm * 60 / (sum(cost) + sum(stop[:-1])); t, out = .1, []
    for w, c, p in zip(ws, cost, stop): out.append({"w": w, "s": round(t, 3), "e": round(t + c * k, 3)}); t += (c + p) * k
    return {"source": "estimated", "audio": None, "length": round(out[-1]["e"] + 1.6, 2), "words": out}

# ---------- the score becomes things with places and frames ----------
TOKEN = re.compile(r"(\[)?(\*)?(\S+?)(\*)?(\])?([^\w\s*\]%]*)$", re.U)
ACTS = "grow shrink dim fade colour lift fall shake punch press stretch lean split strike repeat scatter letters move".split()
INS = "pop cut rise drop slam left right letters grow stretch".split(); ENTERS = "clear cut push turn zoom flood wipe".split(); MARKS = "underline strike ring box".split(); ROWS = "space bar dots circle count".split()
class Thing:
    def __init__(s, **k): s.moves, s.fx, s.gone, s.carried, s.spoken = [], [], None, None, None; s.sx = s.sy = s.scale = 1.0; s.turn = 0; s.alpha = 1.0; s.tall = 1.0; s.star = False; s.text = ""; s.how, s.over = "pop", 7; s.__dict__.update(k)
def keys(o, ok, where):
    for k in o:
        if k not in ok: raise Wrong(f"{where}: there is no '{k}'; there is: {', '.join(ok)}")
class Screen:
    def key(s, w, by=None):
        """a word of this screen by its name: "fold", or "fold#2" for the second one"""
        m = re.fullmatch(r"(.+?)(?:#(\d+))?", str(w).strip()); L = [t for t in s.things if t.id == str(w)] or [t for t in s.things if t.kind == "word" and plain(t.text0) == plain(m[1])]; n = int(m[2] or 1)
        if len(L) < n: raise Wrong(f"screen {s.n}: no word or thing '{w}' on it; there is: {', '.join(t.id for t in s.things)}")
        return L[n - 1]
    def at(s, a, first=None):
        """a moment: "fold" (the word is heard), "fold+6" (frames later), "start", "end" -> frame"""
        if isinstance(a, (int, float)): return s.t0 + a
        if a is None: return first if first is not None else s.t0
        m = re.fullmatch(r"(.*?)\s*([+-]\s*\d+)?", str(a).strip()); n = m[1]; off = int((m[2] or "0").replace(" ", ""))
        if n == "start": return s.t0 + off
        if n == "end": return s.t1 + off
        t = s.key(n); return (t.on if t.on is not None else t.born) + off
    def box(s, w): t = s.key(w); return t.x, t.y, t.w, t.h
class Film:
    def __init__(s, file):
        s.file = file; s.dir = os.path.dirname(os.path.abspath(file)); s.d = d = json.load(open(file, encoding="utf-8")); keys(d, "title times look screens code note".split(), "the score"); L = d.get("look", {}); keys(L, "colours font text accent ground case zone gap track lead blur".split(), "look"); s.said = []
        s.look = {"font": "impact", "text": "ink", "accent": "accent", "ground": "paper", "case": "upper", "gap": 34, "track": -.01, "lead": LEAD, "blur": True, "zone": ZONE, **L}; s.look["colours"] = {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", **L.get("colours", {})}
        t = json.load(open(s._path(d["times"]), encoding="utf-8")); s.times = t; s.words = t["words"]; s.frames = max(1, math.ceil(t["length"] * FPS)); s.audio = os.path.join(os.path.dirname(os.path.abspath(s._path(d["times"]))), t["audio"]) if t.get("audio") else None; s.code = None; own = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paints.py")
        if d.get("code"): sp = importlib.util.spec_from_file_location("score_code", s._path(d["code"])); s.code = importlib.util.module_from_spec(sp); sp.loader.exec_module(s.code)
        if os.path.isfile(own):                                                # the ready paint functions; the score's own come first
            sp = importlib.util.spec_from_file_location("ready_paints", own); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
            for k, v in vars(s.code).items() if s.code else (): setattr(m, k, v)
            s.code = m
        s.screens = []; s.next = 0
        for i, q in enumerate(d["screens"]): s._screen(i + 1, q)
        if s.next < len(s.words): raise Wrong(f"the screens end too early: from the word '{s.words[s.next]['w']}' (number {s.next + 1} of {len(s.words)}) on nothing is shown")
        s._frames(); [s._more(x) for x in s.screens]
    def _path(s, p): q = os.path.join(s.dir, p); return q if os.path.exists(q) else p
    def _case(s, w, line): c = line.get("case", s.look["case"]); return w.upper() if c == "upper" else w.lower() if c == "lower" else w
    def _screen(s, n, q):
        keys(q, "lines enter ground text align zone gap acts marks shapes camera creep paint over note place poster".split(), f"screen {n}"); x = Screen(); x.n, x.q, x.things, x.rows = n, q, [], []; x.zone = q.get("zone", s.look["zone"]); x.ground = q.get("ground", s.look["ground"]); x.text = q.get("text", s.look["text"]); x.first = s.next; free = []
        for ln in q["lines"]:
            ln = {"say": ln} if isinstance(ln, str) else ln; keys(ln, "say show row size font colour align in xy turn gap case at id track h w n lit cols over from to format until r ease crop painted weight".split(), f"screen {n}, a line"); name = ln.get("font", s.look["font"]); tr = ln.get("track", s.look["track"]); T_ = []
            if "row" in ln:
                if ln["row"] not in ROWS: raise Wrong(f"screen {n}: there is no row '{ln['row']}'; there is: {', '.join(ROWS)}")
                T_ = [Thing(kind=ln["row"], id=ln.get("id") or f"{ln['row']}{len(x.things) + 1}", ln=ln, colour=ln.get("colour", "accent"), on=None, born=None, text0="", font=name, track=tr, how="cut")]
            else:
                words = ln.get("say", ln.get("show")); 
                if not words: raise Wrong(f"screen {n}: a line has neither say, show nor row")
                for tok in words.split():
                    both = tok.startswith("{"); tok = tok.replace("{", "[").replace("}", "]"); m = TOKEN.match(tok); carried = tok.startswith("["); star = "*" in tok; raw, _, shown = re.sub(r"[\[\]*]", "", tok).partition("="); th = Thing(kind="word", text0=raw, text=s._case(shown or raw, ln), id=plain(raw) or raw, ln=ln, font=name, track=tr, star=star, on=None, born=None, how=ln.get("in", "pop"), over=ln.get("over", 7), colour=ln.get("colour") or (s.look["accent"] if star and s.look["accent"] != x.ground else x.text))
                    if th.how not in INS: raise Wrong(f"screen {n}: a word cannot come by '{th.how}'; there is: {', '.join(INS)}")
                    if carried: th.carried = True
                    if carried and not both: pass
                    elif "say" in ln and plain(raw):
                        want = s.words[s.next]["w"] if s.next < len(s.words) else None
                        if want is None or plain(want) != plain(raw): raise Wrong(f"screen {n}: '{raw}' stands where the voice says '{want}' (word {s.next + 1}). Every spoken word has to stand on a screen once, in order; words nobody speaks go into a line with \"show\"")
                        th.spoken = s.next; w = s.words[s.next]; th.on = round(w["s"] * FPS); th.end = round(w["e"] * FPS); s.next += 1
                    elif "say" in ln: th.glue = True
                    T_.append(th)
            row = {"ln": ln, "T": T_, "name": name, "tr": tr}; (free if "xy" in ln else x.rows).append(row); x.things += T_
        L = [t.on for t in x.things if t.on is not None]
        if not L: raise Wrong(f"screen {n} has no spoken word: its time cannot be known")
        x.on, x.last = min(L), max(L); s._lay(x, free); s.screens.append(x)
    # places: rows one under the other, each as wide as the zone when it says "fill"
    def _lay(s, x, free):
        zx0, zy0, zx1, zy1 = x.zone; zw = zx1 - zx0; gap = x.q.get("gap", s.look["gap"])
        def measure(r):
            ln = r["ln"]
            if "row" in ln: r["w"], r["h"] = ln.get("w", zw), ln.get("h", 40 if ln["row"] == "bar" else 200); r["px"] = 0; return
            sz = ln.get("size", "fill" if any(t.star for t in r["T"]) or x.q.get("poster") else "m"); px = SIZES.get(sz, sz)
            if not isinstance(px, (int, float)): raise Wrong(f"screen {x.n}: there is no size '{sz}'; there is: {', '.join(SIZES)} or a number of points")
            line = " ".join(t.text for t in r["T"]); l, t_, rr, b = ink(line, r["name"], r["tr"]); most = zw / (rr - l); limit = 1000 if px == 0 else px
            if "xy" in ln and px and px < 1200: most = 1e9
            r["px"] = min(limit, most); r["small"] = px and most < px; r["line"] = line; r["ink"] = (l, t_, rr, b); r["w"], r["h"] = (rr - l) * r["px"], (b - t_) * r["px"]
        for r in x.rows + free: measure(r)
        G = [r["ln"].get("gap", gap) for r in x.rows]; tall = sum(r["h"] for r in x.rows) + sum(G[1:]); k = min(1, (zy1 - zy0) / tall) if tall else 1; x.squeezed = k
        if k < 1 and not x.q.get("poster"):
            for r in x.rows: r["px"] *= k; r["w"] *= k; r["h"] *= k
            G = [g * k for g in G]; tall *= k
        where = x.q.get("place", "middle"); y = {"middle": (zy0 + zy1 - tall) / 2, "top": zy0, "bottom": zy1 - tall}[where]
        for r, g in zip(x.rows, G):
            if r is not x.rows[0]: y += g
            al = r["ln"].get("align", x.q.get("align", "center")); cx = {"center": (zx0 + zx1) / 2, "left": zx0 + r["w"] / 2, "right": zx1 - r["w"] / 2}[al]; s._put(r, cx, y + r["h"] / 2); y += r["h"]
        for r in free: s._put(r, *r["ln"]["xy"])
    def _put(s, r, cx, cy):
        ln, turn = r["ln"], r["ln"].get("turn", 0)
        if "row" in ln: t = r["T"][0]; t.x, t.y, t.w, t.h, t.turn, t.px = cx, cy, r["w"], r["h"], turn, r["h"]; return
        px, (l, t_, rr, b), at = r["px"], r["ink"], 0; X, _ = places(r["line"], r["name"], r["tr"]); a = math.radians(turn)
        for t in r["T"]:
            wl, wt, wr, wb = ink(t.text, r["name"], r["tr"]); x0 = X[at] * px / 200 - l * px; dx, dy = x0 + (wl + wr) / 2 * px - (rr - l) * px / 2, ((wt + wb) / 2 - (t_ + b) / 2) * px; at += len(t.text) + 1
            t.px, t.x, t.y, t.w, t.h, t.turn = px, cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a), (wr - wl) * px, (wb - wt) * px, turn
    def _frames(s):
        lead = s.look["lead"]; S_ = s.screens
        for i, x in enumerate(S_):
            e = x.q.get("enter", "cut" if i == 0 else "clear"); e = {"how": e} if isinstance(e, str) else dict(e); keys(e, "how to over from colour ease".split(), f"screen {x.n}, enter")
            if e["how"] not in ENTERS: raise Wrong(f"screen {x.n}: no way in '{e['how']}'; there is: {', '.join(ENTERS)}")
            x.enter = e; e.setdefault("over", {"clear": 6, "cut": 0}.get(e["how"], 11)); e.setdefault("to", "up"); before = {"clear": 3, "cut": 0}.get(e["how"], round(e["over"] * .6))
            x.t0 = 0 if i == 0 else max(S_[i - 1].last + 6, x.on - lead - before); x.t0 = min(x.t0, max(0, x.on - lead)) if i else 0
        for x, y in zip(S_, S_[1:] + [None]): x.t1 = y.t0 if y else s.frames; x.stay = x.t1 + (y.enter["over"] if y else 0)
        def open_full(x):                                                      # COPY of kinetic.py, words D: no screen opens with one lone small word
            W_ = sorted((t for t in x.things if t.kind == "word" and t.on is not None and not t.ln.get("painted")), key=lambda t: t.born)
            if not W_: return
            have = []
            for t in W_:
                there = [u for u in have]
                if there and t.born > x.t0 + 8 and (any(u.star for u in there) or (len(there) >= 2 and sum(len(plain(u.text0)) for u in there) >= 7)): break
                t.born = min(t.born, x.t0); t.how = "cut"; have.append(t)
                if any(u.star and len(plain(u.text0)) >= 3 for u in have) or (len(have) >= 2 and sum(len(plain(u.text0)) for u in have) >= 7): break
        for i, x in enumerate(S_):
            near = x.t0
            for t in x.things:
                a = t.ln.get("at") if t.ln else None
                if t.on is not None: near = t.on; t.born = max(x.t0, t.on - lead - (3 if t.how in ("drop", "slam", "rise", "left", "right") else 0)) if not (i == 0 and t.spoken == 0) else 0
            seen = x.t0; first = min((t for t in x.things if t.on is not None), key=lambda t: t.on)
            if x.enter["how"] in ("push", "turn") and i and not first.carried: first.born, first.how = x.t0, "cut"      # its first word rides in with it: an empty screen never comes
            for t in x.things:                                                 # what nobody speaks comes with the word before it, or at its "at"
                a = t.ln.get("at") if t.ln else None
                if t.on is not None and not t.carried: seen = t.born; continue
                if t.carried:
                    old = [o for o in (S_[i - 1].things if i else []) if o.kind == "word" and plain(o.text0) == plain(t.text0)]
                    if not old: raise Wrong(f"screen {x.n}: [{t.text0}] is not on the screen before")
                    t.carried = old[-1]; t.born = x.t0; old[-1].gone = x.t0
                    if t.on is not None: t.fx.append({"do": "punch", "at": t.on - 1, "over": 10})
                    continue
                t.born = round(x.at(a)) if a is not None else seen
        for x in S_: open_full(x)
    def _more(s, x):
        q = x.q
        for t in x.things: t.painted = bool(t.ln.get("painted"))
        x.late = []
        if q.get("poster"): s._poster(x)
        for a in q.get("acts", []):
            keys(a, "do of at over ease by to n colour scale sx sy dx dy turn alpha x y anchor every".split(), f"screen {x.n}, acts")
            if a.get("do") not in ACTS: raise Wrong(f"screen {x.n}: no act '{a.get('do')}'; there is: {', '.join(ACTS)}")
            of = a.get("of"); L = [t for t in x.things if t.kind == "word"] if of == "all" else [x.key(o) for o in (of if isinstance(of, list) else [of])]
            for i, t in enumerate(L):
                b = {**a, "at": round(x.at(a.get("at"), t.on if t.on is not None else t.born)) + i * a.get("every", 0)}; t.fx.append(s._act(b, x)); x.late.append((b["do"], t.text0, b["at"] + b["over"])); b["do"] in ("fall", "scatter") and setattr(t, "gone", b["at"] + b["over"])
        x.marks = []
        for m in q.get("marks", []):
            keys(m, "do of at over colour thick pad under".split(), f"screen {x.n}, marks")
            if m.get("do") not in MARKS: raise Wrong(f"screen {x.n}: no mark '{m.get('do')}'; there is: {', '.join(MARKS)}")
            L = [x.key(o) for o in (m["of"] if isinstance(m["of"], list) else [m["of"]])]; x.marks.append({**m, "T": L, "at": round(x.at(m.get("at"), max((t.on if t.on is not None else t.born) for t in L) + 3))})
        x.shapes = []
        for m in q.get("shapes", []):
            keys(m, "kind id x y w h r thick colour at until moves in turn alpha round over x2 y2 back part text size font".split(), f"screen {x.n}, shapes")
            t = Thing(kind="shape", id=m.get("id", f"shape{len(x.shapes) + 1}"), m=m, x=m.get("x", W / 2), y=m.get("y", H / 2), w=m.get("w", 2 * m.get("r", 0)), h=m.get("h", 2 * m.get("r", 0)), colour=m.get("colour", "accent"), alpha=m.get("alpha", 1), turn=m.get("turn", 0), on=None, how=m.get("in", "grow"), over=m.get("over", 8), text0="", px=0)
            if m.get("kind") not in ("rect", "circle", "ring", "line", "arrow"): raise Wrong(f"screen {x.n}: no shape '{m.get('kind')}'; there is: rect, circle, ring, line, arrow")
            t.born = round(x.at(m.get("at"))); t.gone = round(x.at(m["until"])) if m.get("until") else None; t.fx = [s._act({"do": "move", **v, "at": round(x.at(v.get("at")))}, x) for v in m.get("moves", [])]; x.shapes.append(t)
        x.cam = [{**c, "f": round(x.at(c.get("at")))} for c in q.get("camera", [])]
        for c in x.cam: keys(c, "f at zoom on turn over ease do power".split(), f"screen {x.n}, camera")
        if q.get("paint") and not hasattr(s.code, q["paint"]): raise Wrong(f"screen {x.n}: the code has no function '{q['paint']}'")
    def _poster(s, x):
        """the lines share the whole zone out among themselves at every moment: a line alone stands as tall as it can, and makes room when the next one comes"""
        x0, y0, x1, y1 = x.zone; gap = x.q.get("gap", 24); Q = sorted(x.rows, key=lambda r: min(t.born for t in r["T"])); born = [min(t.born for t in r["T"]) for r in Q]; steps = sorted(set(born)); steps = [b for i, b in enumerate(steps) if i == len(steps) - 1 or steps[i + 1] - b > 4]
        def share(R):
            fixed = [r["h"] if "row" in r["ln"] else None for r in R]; room = y1 - y0 - gap * (len(R) - 1) - sum(h or 0 for h in fixed); wt = [r["ln"].get("weight", 2.3 if any(t.star for t in r["T"]) else .5 if len(r["T"]) == 1 and plain(r["T"][0].text0) in LITTLE else 1) for r in R]; H = [h or 0 for h in fixed]; open_ = [i for i, h in enumerate(fixed) if h is None]
            for _ in range(len(R) + 1):                                        # letters are stretched to at most 2.3 times and pressed to at least half their height
                k = room / max(1e-6, sum(wt[i] for i in open_)); top = lambda i: (1 if wt[i] <= .5 else 2.3) * R[i]["h"]; low = lambda i: (.3 if wt[i] <= .5 else .5) * R[i]["h"]; stuck = [i for i in open_ if not low(i) <= wt[i] * k <= top(i)]
                if not stuck:
                    for i in open_: H[i] = wt[i] * k
                    break
                i = max(stuck, key=lambda i: abs(math.log(max(1e-6, wt[i] * k) / R[i]["h"]))); H[i] = min(top(i), max(low(i), wt[i] * k)); room -= H[i]; open_.remove(i)
                if not open_: break
            over = (y1 - y0 - gap * (len(R) - 1)) / max(1e-6, sum(H)); H = [h * min(1, over) for h in H]   # COPY, words D: lines never run out of their room
            y = y0 + max(0, (y1 - y0 - gap * (len(R) - 1) - sum(H)) / 2); out = {}
            for r, h in zip(R, H): out[id(r)] = (y + h / 2, h); y += h + gap
            return out
        L = [share([r for r in x.rows if min(t.born for t in r["T"]) <= b + (4 if i == len(steps) - 1 else 0) or any(b <= w <= b + 4 for w in [min(t.born for t in r["T"])])]) for i, b in enumerate(steps)]; end = share(x.rows); L[-1] = end
        for r in x.rows:
            cy, h = end[id(r)]; k = h / r["h"]; mid = (min(t.y - t.h / 2 for t in r["T"]) + max(t.y + t.h / 2 for t in r["T"])) / 2
            for t in r["T"]:
                off = t.y - mid; t.y = cy + off * k; t.h *= k; t.tall = k if t.kind == "word" else 1
                mine = [(b, l[id(r)]) for b, l in zip(steps, L) if id(r) in l]
                for i, (b, (c, g)) in enumerate(mine):
                    if len(mine) > 1: t.fx.append({"do": "room", "at": b - 1 if i == 0 else b - 1, "over": 1 if i == 0 else 6, "ease": "line" if i == 0 else "hard", "to": {"y": c + off * k * g / h, "sy": g / h}, "first": i == 0})
    def _act(s, a, x):
        d = a["do"]; base = {"grow": ({"scale": 1.35}, 8, "back"), "shrink": ({"scale": .45}, 10, "soft"), "dim": ({"alpha": .25}, 8, "soft"), "fade": ({"alpha": 0}, 14, "soft"), "colour": ({"colour": "accent"}, 4, "soft"), "lift": ({"dy": -120}, 9, "back"), "fall": ({"dy": 1900, "turn": 24}, 20, "in"),
                "press": ({"sy": .4, "sx": 1.12}, 6, "back"), "stretch": ({"sx": 1.5}, 9, "out"), "lean": ({"turn": -9}, 7, "back"), "move": ({}, 10, "soft")}.get(d)
        if base: to = dict(base[0]); a.setdefault("over", base[1]); a.setdefault("ease", base[2]); to.update({k: a[k] for k in ("scale", "sx", "sy", "dx", "dy", "turn", "alpha", "colour", "x", "y") if k in a}); a["to"] = {**to, **(a.get("to") if isinstance(a.get("to"), dict) else {})}
        else: a.setdefault("over", {"shake": 12, "punch": 10, "split": 8, "strike": 5, "repeat": 4, "scatter": 22, "letters": 10}[d])
        a["over"] = max(1, a["over"])
        if a.get("ease", "out") not in EASE: raise Wrong(f"screen {x.n}: no easing '{a['ease']}'; there is: {', '.join(EASE)}")
        return a

    # ---------- one moment of one thing ----------
    def state(s, t, f, kit):
        """where and how a thing is at frame f (a fraction is fine)"""
        z = {"x": t.x, "y": t.y, "scale": 1.0, "sx": 1.0, "sy": 1.0, "turn": t.turn, "alpha": t.alpha, "colour": kit.colour(t.colour), "anchor": None}; age = f - t.born
        if age < 0: return None
        if t.gone is not None and f >= t.gone: return None
        if t.carried and t.carried is not True:
            o = s.state(t.carried, t.born - .01, kit) if t.born - .01 >= t.carried.born else None; p = go(f, t.born, 9, "soft")
            if o: k0 = t.carried.px * o["scale"] / t.px; o["sy"] *= t.carried.tall / t.tall; z["x"], z["y"], z["turn"] = (o["x"] + (z["x"] - o["x"]) * p), (o["y"] + (z["y"] - o["y"]) * p), o["turn"] + (z["turn"] - o["turn"]) * p; z["scale"] = k0 + (1 - k0) * p; z["sx"], z["sy"] = o["sx"] + (1 - o["sx"]) * p, o["sy"] + (1 - o["sy"]) * p; z["colour"] = tuple(a + (b - a) * p for a, b in zip(o["colour"], z["colour"])); z["alpha"] = o["alpha"] + (z["alpha"] - o["alpha"]) * p
        elif age < t.over and t.how != "cut" and not (t.spoken == 0):
            p = age / t.over; h = t.how
            if h == "pop": z["scale"] *= .72 + .28 * EASE["back"](p); z["alpha"] *= clamp(p * 4)
            elif h == "rise": z["y"] += (1 - EASE["out"](p)) * t.h * .9; z["alpha"] *= clamp(p * 2.5)
            elif h == "drop": z["y"] -= (1 - EASE["bounce"](p)) * 420; z["alpha"] *= clamp(p * 4)
            elif h == "slam": z["scale"] *= 1 + 1.6 * (1 - EASE["hard"](p)); z["alpha"] *= clamp(p * 2.5)
            elif h in ("left", "right"): z["x"] += (-1 if h == "left" else 1) * (1 - EASE["out"](p)) * 620; z["alpha"] *= clamp(p * 3)
            elif h == "grow": z["scale"] *= max(.001, EASE["back"](p))
            elif h == "stretch": z["sx"] *= max(.01, EASE["out"](p))
        for a in t.fx:
            if "to" not in a or not isinstance(a["to"], dict): continue
            p = 1.0 if a.get("first") else go(f, a["at"], a["over"], a.get("ease", "out"))
            if p == 0 and f <= a["at"]: continue
            for k, v in a["to"].items():
                if k == "colour": c = kit.colour(v); z["colour"] = tuple(i + (j - i) * clamp(p) for i, j in zip(z["colour"], c))
                elif k in ("dx", "dy"): z[k[1]] += v * p
                else: z[k] += (v - z[k]) * p
            if a.get("anchor"): z["anchor"] = a["anchor"]
        for a in t.fx:
            q = (f - a["at"]) / a["over"]
            if 0 <= q < 1 and a["do"] == "shake": n = a.get("by", 16) * (1 - q); z["x"] += n * math.sin(f * 2.6); z["y"] += n * .6 * math.cos(f * 3.3)
            if 0 <= q < 1 and a["do"] == "punch": z["scale"] *= 1 + a.get("by", .16) * (1 - q) ** 2
        return z
    def matrix(s, t, z):
        w, h = t.w, t.h; a = {None: (0, 0), "center": (0, 0), "bottom": (0, h / 2), "top": (0, -h / 2), "left": (-w / 2, 0), "right": (w / 2, 0)}[z["anchor"]]
        if any(k["do"] == "press" for k in t.fx) and z["anchor"] is None: a = (0, h / 2)
        return T(z["x"], z["y"]) @ T(*a) @ R(z["turn"]) @ S(z["scale"] * z["sx"], z["scale"] * z["sy"]) @ T(-a[0], -a[1]) if z["anchor"] and not t.turn else T(z["x"], z["y"]) @ R(z["turn"]) @ T(*a) @ S(z["scale"] * z["sx"], z["scale"] * z["sy"]) @ T(-a[0], -a[1])
    def draw_word(s, kit, t, f):
        z = s.state(t, f, kit)
        if not z or t.painted: return
        M = s.matrix(t, z); l, tp, r, b = ink(t.text, t.font, t.track); O = S(1, t.tall) @ T(-(l + r) / 2 * t.px, -(tp + b) / 2 * t.px); put = lambda M, c=None, al=1.0, txt=None: kit.word(txt or t.text, t.px, c or z["colour"], M @ O, t.font, t.track, z["alpha"] * al); fx = {a["do"]: a for a in t.fx if f >= a["at"]}
        for a in [a for a in t.fx if a["do"] == "repeat" and f >= a["at"]]:
            n = a.get("n", 4); every = a.get("every") or 3; dy = a.get("dy", t.h * 1.12); dx = a.get("dx", 0)
            for i in range(n, 0, -1):
                p = go(f, a["at"] + (i - 1) * every, a["over"], "out")
                if p > 0: put(T(dx * (i - 1 + p), dy * (i - 1 + p)) @ M, al=clamp(p * 2) * (1 if a.get("colour") == "same" else max(.12, .8 - .6 * i / n)))
        if "split" in fx:
            a = fx["split"]; p = go(f, a["at"], a["over"], "back"); g = a.get("by", 46) * p / 2; save = kit.a.copy()
            for sgn in (-1, 1):                                                # each half is drawn whole and only its side is taken
                part = Kit(kit.look, kit.k); part.M, part.alpha = kit.M, kit.alpha; part.a = np.zeros_like(kit.a); N = T(sgn * g * .35, sgn * g) @ M @ R(sgn * 2.5 * p); part.word(t.text, t.px, (255, 255, 255), N @ O, t.font, t.track, z["alpha"])
                cutm = np.zeros((kit.h, kit.w), np.float32); tmp = Kit(kit.look, kit.k); tmp.M = kit.M; tmp.rect(0, 0, t.w * 3, t.h * 1.5, (255, 255, 255), M=N @ T(0, sgn * t.h * .75)); m = part.a[..., :1] / 255 * (tmp.a[..., :1] / 255); kit.a += (np.array(z["colour"], np.float32) - kit.a) * m
            return
        if "scatter" in fx or t.how == "letters" or "letters" in fx:
            xs, _ = places(t.text, t.font, t.track); rnd = np.random.RandomState(len(t.text) * 7 + int(t.x)); a = fx.get("scatter")
            for i, c in enumerate(t.text):
                v = rnd.uniform(-1, 1, 3); N = np.eye(3); al = 1.0
                if t.how == "letters" or "letters" in fx:
                    b0 = fx["letters"]["at"] if "letters" in fx else t.born; n = max(1, (t.end - t.on) * .8 / len(t.text)) if t.on is not None else 2; p = clamp((f - b0 - i * min(n, 2.5)) / 4); al = clamp(p * 2); N = T(0, (1 - EASE["out"](p)) * t.px * .35)
                if a: q = clamp((f - a["at"]) / a["over"]); N = T(v[0] * 620 * q, v[1] * 420 * q + 1500 * q * q) @ N; al *= 1 - clamp(q * 1.6 - .6)
                cx = (xs[i] / 200 * t.px); C = M @ O @ T(cx, 0); C = N @ C @ (R(v[2] * 140 * clamp((f - a["at"]) / a["over"])) if a else np.eye(3)); kit.word(c, t.px, z["colour"], C, t.font, t.track, z["alpha"] * al)
        else: put(M)
        if "strike" in fx: a = fx["strike"]; kit.line(-t.w / 2 - 18, 0, t.w / 2 + 18, 0, a.get("by", max(12, t.h * .14)), a.get("colour", "accent"), go(f, a["at"], a["over"], "out"), z["alpha"], M=M)
    def draw_row(s, kit, t, f, x):
        ln = t.ln; z = s.state(t, f, kit)
        if not z or t.kind == "space": return
        M = s.matrix(t, z); al = z["alpha"]; c = z["colour"]; at = round(x.at(ln.get("at"), t.born)); over = ln.get("over", 12)
        if t.kind == "bar":                                                    # a bar that fills from the left: from, to = shares of its width
            p = go(f, at, over, ln.get("ease", "out")); v = ln.get("from", 0) + (ln.get("to", 1) - ln.get("from", 0)) * p; kit.rect(0, 0, t.w, t.h, "ink" if x.text == "ink" else x.text, alpha=.14 * al, M=M); kit.rect(0, 0, t.w * v, t.h, c, alpha=al, M=M @ T(-t.w / 2 + t.w * v / 2, 0))
        elif t.kind == "circle": p = go(f, at, over, "back"); kit.circle(0, 0, min(t.w, t.h) / 2 * max(0, p), c, al, M=M)
        elif t.kind == "dots":                                                 # n dots, `lit` of them take the colour from the moment "until" (or at) on
            n = ln.get("n", 10); L = ln.get("lit", 0); u = round(x.at(ln.get("until"), at)); cols = ln.get("cols") or max(1, min(n, round(math.sqrt(n * t.w / t.h)))); rows = math.ceil(n / cols); d = min(t.w / cols, t.h / rows)
            for i in range(n):
                p = go(f, at + i * over / n, 5, "back"); q = go(f, u + (i * over / max(1, L)), 5, "soft") if i < L else 0; X, Y = (i % cols - (cols - 1) / 2) * d, (i // cols - (rows - 1) / 2) * d; base = kit.colour(x.text); g = kit.colour(x.ground); soft = tuple(a + (b - a) * .28 for a, b in zip(g, base)); kit.circle(0, 0, d * .37 * max(0, p) * (1 + .18 * math.sin(math.pi * q)), tuple(a + (b - a) * q for a, b in zip(soft, c)), al, M=M @ T(X, Y))
        elif t.kind == "count":                                                # a number that runs from -> to and ends on its word
            u = round(x.at(ln.get("until"), at + over)); st = u - over; p = go(f, st, over, ln.get("ease", "soft")); a, b = ln.get("from", 0), ln.get("to", 10); v = a * (b / a) ** p if a > 0 and b / a > 50 else a + (b - a) * p; fm = ln.get("format", "{:,.0f}"); txt = fm.format(v); big = fm.format(b); l, tp, r, bt = ink(big, t.font, t.track); px = min(t.h / max(.1, bt - tp), t.w / (r - l))
            l, _, r, _ = ink(txt, t.font, t.track); kit.word(txt, px, c, M @ T(-(l + r) / 2 * px, -(tp + bt) / 2 * px), t.font, t.track, al)
    def draw_shape(s, kit, t, f):
        z = s.state(t, f, kit)
        if not z: return
        m, p = t.m, 1.0
        if m.get("in", "grow") == "grow" and m["kind"] in ("line", "arrow", "ring"): z["scale"] = 1.0; p = go(f, t.born, t.over, "out")
        elif m.get("in") == "fade": z["alpha"] *= go(f, t.born, t.over, "soft")
        M = s.matrix(t, z); k = m["kind"]; th = m.get("thick", 14); part = p * m.get("part", 1)
        if k == "rect": kit.rect(0, 0, t.w, t.h, z["colour"], alpha=z["alpha"], round=m.get("round", 0), M=M)
        elif k == "circle": kit.circle(0, 0, t.w / 2, z["colour"], z["alpha"], M=M)
        elif k == "ring": kit.ring(0, 0, t.w / 2, t.h / 2, th, z["colour"], part, alpha=z["alpha"], M=M)
        else: (kit.line if k == "line" else kit.arrow)(z["x"], z["y"], z["x"] + m.get("x2", t.x + 200) - t.x, z["y"] + m.get("y2", t.y) - t.y, th, z["colour"], p, z["alpha"])
    def draw_mark(s, kit, m, f):
        Z = [(t, s.state(t, f, kit)) for t in m["T"]]; Z = [(t, z) for t, z in Z if z]
        if not Z or f < m["at"]: return
        p = go(f, m["at"], m.get("over", 8), "out"); c = m.get("colour", "accent"); al = min(z["alpha"] for _, z in Z); B = [(z["x"] - t.w * z["scale"] * z["sx"] / 2, z["y"] - t.h * z["scale"] * z["sy"] / 2, z["x"] + t.w * z["scale"] * z["sx"] / 2, z["y"] + t.h * z["scale"] * z["sy"] / 2) for t, z in Z]
        x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B); h = y1 - y0; th = m.get("thick", max(10, h * .1)); pad = m.get("pad", h * .18)
        if m["do"] == "underline": kit.line(x0, y1 + pad * .7 + th / 2, x1, y1 + pad * .7 + th / 2, th, c, p, al, round=False)
        elif m["do"] == "strike": kit.line(x0 - 20, (y0 + y1) / 2, x1 + 20, (y0 + y1) / 2, th, c, p, al)
        elif m["do"] == "ring": kit.ring((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + pad * 1.6, h / 2 + pad * 1.3, th, c, p, start=-120, turn=-2, alpha=al)
        elif m["do"] == "box": w = x1 - x0 + 2 * pad; kit.rect(x0 - pad + w * p / 2, (y0 + y1) / 2, w * p, h + 2 * pad, c, alpha=al)
    def camera(s, x, f):
        k, tx, ty, tn = 1.0 + x.q.get("creep", 0) * (f - x.t0) / max(1, x.t1 - x.t0), W / 2, H / 2, 0; sh = [0, 0]
        for c in x.cam:
            if c.get("do") == "shake" or c.get("do") == "punch":
                q = (f - c["f"]) / c.get("over", 12)
                if 0 <= q < 1:
                    if c["do"] == "punch": k *= 1 + c.get("power", .07) * (1 - q) ** 2
                    else: n = c.get("power", 22) * (1 - q) ** 2; sh = [n * math.sin(f * 2.4), n * math.cos(f * 3.1)]
                continue
            p = go(f, c["f"], c.get("over", 14), c.get("ease", "soft")); on = c.get("on")
            if on is not None: X, Y = (x.box(on)[:2] if not isinstance(on, list) else on); tx += (X - tx) * p; ty += (Y - ty) * p
            k += (c.get("zoom", 1) - k) * p; tn += (c.get("turn", tn) - tn) * p
        return T(W / 2 + sh[0], H / 2 + sh[1]) @ S(k) @ R(tn) @ T(-tx, -ty)
    def draw_screen(s, kit, x, f, M, alpha=1.0):
        keep = kit.M; kit.M = keep @ M @ s.camera(x, f); kit.alpha = alpha
        P = getattr(s.code, x.q["paint"]) if x.q.get("paint") else None
        for m in x.shapes:
            if m.m.get("back", True): s.draw_shape(kit, m, f)
        if P and x.q.get("over") != True: P(kit, f, x)
        for m in x.marks:
            if m["do"] == "box": s.draw_mark(kit, m, f)
        for t in x.things: s.draw_word(kit, t, f) if t.kind == "word" else s.draw_row(kit, t, f, x)
        for m in x.marks:
            if m["do"] != "box": s.draw_mark(kit, m, f)
        for m in x.shapes:
            if not m.m.get("back", True): s.draw_shape(kit, m, f)
        if P and x.q.get("over") == True: P(kit, f, x)
        kit.M = keep; kit.alpha = 1.0
    def moment(s, f, scale=1.0):
        """the picture at frame f (a fraction is fine) -> float array"""
        kit = Kit(s.look, scale); i = max(k for k, x in enumerate(s.screens) if x.t0 <= f or k == 0); x = s.screens[i]; e = x.enter; o = s.screens[i - 1] if i else None; I = np.eye(3)
        if not o or e["how"] == "cut" or f >= x.t0 + e["over"]: kit.fill(x.ground); s.draw_screen(kit, x, f, I); return kit.a
        q = (f - x.t0) / e["over"]; h = e["how"]; p = EASE[e.get("ease", "soft")](q)
        if h == "clear":
            a, b = kit.colour(o.ground), kit.colour(x.ground); kit.fill(tuple(u + (v - u) * p for u, v in zip(a, b))); s.draw_screen(kit, o, f, T(W / 2, H / 2) @ S(1 - .06 * q) @ T(-W / 2, -H / 2), 1 - clamp(q * 2)); s.draw_screen(kit, x, f, I); return kit.a
        if h in ("push", "turn", "zoom"):
            dx, dy = {"up": (0, -H), "down": (0, H), "left": (-W, 0), "right": (W, 0)}[e["to"]]
            if h == "push": A, B = T(dx * p, dy * p), T(dx * (p - 1), dy * (p - 1))
            elif h == "turn": P = T(0, H) if e["to"] in ("left", "up") else T(W, H); g = -1 if e["to"] in ("left", "up") else 1; Pi = np.linalg.inv(P); A, B = P @ R(g * 90 * p) @ Pi, P @ R(g * 90 * (p - 1)) @ Pi
            else: X, Y = o.box(e["from"])[:2] if e.get("from") else (W / 2, H / 2); A, B = T(X + (W / 2 - X) * p, Y + (H / 2 - Y) * p) @ S(1 + 13 * p ** 3) @ T(-X, -Y), T(W / 2, H / 2) @ S(.55 + .45 * p) @ T(-W / 2, -H / 2)
            kit.fill(o.ground if h == "zoom" else x.ground)
            if h == "zoom":
                a, b = kit.colour(o.ground), kit.colour(x.ground); kit.fill(tuple(u + (v - u) * p for u, v in zip(a, b))); s.draw_screen(kit, o, f, A, 1 - clamp(p * 1.7 - .7)); s.draw_screen(kit, x, f, B, clamp(p * 2 - 1)); return kit.a
            for y, N in ((o, A), (x, B)):
                if o.ground != x.ground: kit.rect(0, 0, W + 2, H + 2, y.ground, M=N @ T(W / 2, H / 2))
            s.draw_screen(kit, o, f, A); s.draw_screen(kit, x, f, B); return kit.a
        kit.fill(o.ground); s.draw_screen(kit, o, f, I); new = Kit(s.look, scale); new.fill(x.ground); s.draw_screen(new, x, f, I); m = Kit(s.look, scale)
        if h == "flood": X, Y = o.box(e["from"])[:2] if e.get("from") else (W / 2, H / 2); m.circle(X, Y, 2250 * EASE["in"](q) ** .8 + 1, (255, 255, 255))
        else: {"up": lambda: m.rect(W / 2, H - H * p / 2, W, H * p, (255,) * 3), "down": lambda: m.rect(W / 2, H * p / 2, W, H * p, (255,) * 3), "left": lambda: m.rect(W - W * p / 2, H / 2, W * p, H, (255,) * 3), "right": lambda: m.rect(W * p / 2, H / 2, W * p, H, (255,) * 3)}[e["to"]]()
        return kit.a + (new.a - kit.a) * (m.a / 255)
    def busy(s, f):
        """something moves fast near this frame: several moments are laid over each other (the blur of a real camera)"""
        if s.code and hasattr(s.code, "fast") and s.code.fast(f, s): return True
        for x in s.screens:
            if x.enter["how"] in ("push", "turn", "zoom") and x.t0 <= f <= x.t0 + x.enter["over"]: return 2
            if any(c["f"] <= f <= c["f"] + c.get("over", 14) and not c.get("do") for c in x.cam): return True
            if x.t0 <= f <= x.stay and any((t.how in ("drop", "slam", "left", "right") and t.born <= f <= t.born + t.over) or any(a["do"] in ("fall", "scatter", "lift", "move") and a["at"] <= f <= a["at"] + a["over"] for a in t.fx) for t in x.things + x.shapes): return True
        return False
    def picture(s, f, scale=1.0, blur=True):
        if blur and s.look["blur"] and (b := s.busy(f)): n = 12 if b == 2 else 6; a = sum(s.moment(f + .5 * k / n, scale) for k in range(n)) / n
        else: a = s.moment(f, scale)
        return np.clip(a + .5, 0, 255).astype(np.uint8)

    # ---------- the checks that need no film ----------
    def check(s):
        bad, tell = [], []; kit = Kit(s.look, .1); L = lambda c: sum(k * (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), [q / 255 for q in c])); con = lambda a, b: (max(L(a), L(b)) + .05) / (min(L(a), L(b)) + .05); cuts = []
        for x in s.screens:
            n = f"screen {x.n}"; wo = [t for t in x.things if t.kind == "word"]; e = x.t1 - 1; g = kit.colour(x.ground); boxes = [m for m in x.marks if m["do"] == "box"]
            if x.squeezed < .97 and not x.q.get("poster"): (bad if x.squeezed < .7 else tell).append(f"{n}: the lines are too tall for the picture, all were made {x.squeezed:.2f} times as big")
            late = {}
            for do, w, end in x.late:
                if end > x.t1 + 2 and x is not s.screens[-1]: tell.append(f"{n}: the act {do} on '{w}' ends {end - x.t1} frames after the screen: it is not seen whole")
            pw = [t.text0 for t in wo if t.painted]
            if pw: tell.append(f"{n}: drawn by the paint function, so checked by nobody but your eyes: {', '.join(pw)}")
            behind = Kit(s.look, .15); behind.fill(x.ground); behind.M = behind.M @ s.camera(x, e); [s.draw_shape(behind, m, e) for m in x.shapes if m.m.get("back", True)]
            if x.q.get("paint") and not x.q.get("over"): getattr(s.code, x.q["paint"])(behind, e, x)
            for t in wo:
                if t.painted: continue
                if t.px < 60: bad.append(f"{n}: '{t.text}' is {t.px:.0f} points tall; under 60 a phone does not show it")
                last = t.gone if t.gone is not None else x.t1 if x is s.screens[-1] else x.t1 + 2
                if any(o.carried is t for y in s.screens for o in y.things): last = 1e9
                if t.spoken is not None and last - t.on < 14: (bad if last - t.on < 10 else tell).append(f"{n}: '{t.text}' is gone {last - t.on} frames after it is heard; 14 or more are good (put it on the next screen, or the next word with it)")
                if t.spoken is not None and t.born > t.on + 3: bad.append(f"{n}: '{t.text}' comes {t.born - t.on} frames after it is heard")
                on = next((kit.colour(m.get("colour", "accent")) for m in boxes if t in m["T"]), None)
                if on is None:
                    z = s.state(t, e, kit); P = behind.M @ np.array([z["x"], z["y"], 1]) if z else [-9, -9]; u, v, du, dv = int(P[0]), int(P[1]), max(1, int(t.w * .05)), max(1, int(t.h * .05)); q = behind.a[max(0, v - dv):max(0, v + dv), max(0, u - du):max(0, u + du)]; on = tuple(np.median(q.reshape(-1, 3), 0)) if q.size else g
                c = con(kit.colour(t.colour), on)
                if (z := s.state(t, e, kit)) and z["alpha"] < .3: c = 9
                if c < 3: (tell if x.q.get("paint") else bad).append(f"{n}: '{t.text}' can hardly be read on its ground (contrast {c:.1f}; 4.5 is good)")
                elif c < 4.5 and t.px < 110: tell.append(f"{n}: '{t.text}' is small and weak on its ground (contrast {c:.1f})")
            for q in x.rows if x.q.get("poster") else []:
                if len(q["T"]) == 1 and plain(q["T"][0].text0) in LITTLE and not q["T"][0].star: tell.append(f"{n}: the line '{q['T'][0].text}' is only a little word and stands giant: put it on the line of the next word")
            if len({plain(t.text0) for t in wo}) > 12: tell.append(f"{n}: {len(wo)} words at once are many")
            B = []
            for t in wo:
                z = s.state(t, e, kit) if not t.painted else None
                if not z or z["alpha"] < .3: continue
                r = math.radians(z["turn"]); k = z["scale"]; w, h = t.w * k * z["sx"], t.h * k * z["sy"]; bw, bh = abs(w * math.cos(r)) + abs(h * math.sin(r)), abs(w * math.sin(r)) + abs(h * math.cos(r)); b = (z["x"] - bw / 2, z["y"] - bh / 2, z["x"] + bw / 2, z["y"] + bh / 2); B.append((t, b))
                if x.cam: C = s.camera(x, e) @ np.array([[b[0], b[2], b[0], b[2]], [b[1], b[1], b[3], b[3]], [1, 1, 1, 1]]); b = (C[0].min(), C[1].min(), C[0].max(), C[1].max())
                if b[2] < 0 or b[0] > W or b[3] < 0 or b[1] > H: continue
                if b[0] < 30 or b[2] > W - 30 or b[1] < 120 or b[3] > H - 200: (tell if x.cam or t.ln.get("crop") else bad).append(f"{n}: '{t.text}' ends outside the picture or at its edge (x {b[0]:.0f} to {b[2]:.0f}, y {b[1]:.0f} to {b[3]:.0f}; inside x 90-950, y 288-1440 is safe)")
            for i, (t, a) in enumerate(B):
                for u, b in B[i + 1:]:
                    ox, oy = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
                    if ox > 6 and oy > 6 and ox * oy > .06 * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])) and t.turn % 90 == u.turn % 90 == 0: bad.append(f"{n}: '{t.text}' and '{u.text}' lie on each other at its end")
            if x.t1 - x.t0 > 150: tell.append(f"{n}: stands {(x.t1 - x.t0) / FPS:.1f} s; something large should change every 1 to 3 s")
            for y in s.screens[x.n:x.n + 1]:
                if y.ground != x.ground: cuts.append(y.t0)
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 15: bad.append(f"the ground changes twice within {b - a} frames (at {a} and {b}): it flickers")
        sig = [(x.enter["how"], x.enter.get("to")) for x in s.screens[1:]]
        for i in range(len(sig) - 3):
            if len(set(sig[i:i + 4])) == 1 and sig[i][0] != "clear": tell.append(f"screens {i + 2} to {i + 5} all come the same way ({sig[i][0]})")
        poor = [x.n for x in s.screens if not (x.q.get("acts") or x.q.get("marks") or x.q.get("shapes") or x.q.get("paint") or any(t.kind != "word" and t.kind != "space" for t in x.things))]
        if len(s.screens) - len(poor) < 6 and len(s.screens) > 9: tell.append(f"only {len(s.screens) - len(poor)} screens act their meaning (acts, marks, rows, shapes, a ready paint); at least 6 should. Screens that only stand there: {', '.join(map(str, poor))}")
        A = [a["do"] for x in s.screens for t in x.things for a in t.fx]; tell.append(f"{len(s.screens)} screens, {s.frames / FPS:.1f} s, {len(s.words)} words ({s.times.get('source')} times), acts: {', '.join(sorted(set(A) - {'room'})) or 'none'}")
        return bad, tell

# ---------- work ----------
_F = {}
def _one(a):
    file, f, scale = a
    if file not in _F: _F[file] = Film(file)
    return _F[file].picture(f, scale).tobytes()
def sheet(pics, cols, png, w=216):
    h = w * H // W; im = Image.new("RGB", (cols * (w + 6), math.ceil(len(pics) / cols) * (h + 6)), (120, 120, 120)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FD + "arialbd.ttf", 17)
    for i, (p, n) in enumerate(pics): x, y = i % cols * (w + 6), i // cols * (h + 6); im.paste(Image.fromarray(p).resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 5, y + 4), str(n), font=f, fill=(255, 230, 0), stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(png)
def look(F, png, only=None):
    """the pictures of a score without a film. Named screens: at every new word; else the end of each screen"""
    P = []
    for x in F.screens:
        if only and x.n not in only: continue
        N = sorted({min(x.t1 - 1, t.born + 9) for t in x.things if t.born is not None} | {x.t1 - 1}) if only else [x.t1 - 1]
        P += [(F.picture(f, .4), f"{x.n}: {f}") for f in N]
    sheet(P, 6 if only else 8, png, 250 if only else 216); return len(P)
def make(F, out, draft=False, procs=None, tell=None):
    """the film. -> what was measured: words that are not seen when they are heard, long stretches without any change"""
    from multiprocessing import Pool
    scale = .5 if draft else 1.0; w, h = int(W * scale), int(H * scale); snd = ["-i", F.audio, "-c:a", "aac", "-b:a", "192k"] if F.audio else []; part = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", *snd, "-t", f"{F.frames / FPS:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-threads", "6", part], stdin=subprocess.PIPE); small, sec = [], []
    with Pool(procs or max(2, min(6, (os.cpu_count() or 4) // 2))) as pool:
        for f, b in enumerate(pool.imap(_one, [(F.file, f, scale) for f in range(F.frames)], 6)):
            p.stdin.write(b); a = np.frombuffer(b, np.uint8).reshape(h, w, 3); small.append(np.asarray(Image.fromarray(a).convert("L").resize((270, 480), Image.BOX), np.float32))
            if f % FPS == FPS // 2: sec.append((np.asarray(Image.fromarray(a).resize((216, 384), Image.LANCZOS)), f"{f / FPS:.1f}"))
            if tell and f % 60 == 0: tell(f / F.frames)
    p.stdin.close()
    if p.wait(): raise Wrong("ffmpeg could not write the film")
    os.replace(part, out); sheet(sec, 9, os.path.splitext(out)[0] + " sheet.png"); return measured(F, small)
def measured(F, small):
    kit = Kit(F.look, .1); L = []; still, run = [], 0
    for x in F.screens:
        if x.cam or x.q.get("creep"): pass
        for t in x.things:
            if t.spoken is None or t.spoken == 0 or t.painted or (t.carried and t.on is not None): continue
            z = F.state(t, t.born + t.over + 1, kit) or (F.state(t, t.gone - .01, kit) if t.gone and t.gone > t.on else None)
            if not z: L.append(f"screen {x.n}: '{t.text}' is not there when it is heard"); continue
            C = F.camera(x, t.on); q = C @ np.array([z["x"], z["y"], 1]); k = math.hypot(C[0, 0], C[1, 0]); w, h = t.w * k, t.h * k; w, h = (h, w) if t.turn % 180 == 90 else (w, h); a, b = int((q[0] - w / 2) / 4), int((q[1] - h / 2) / 4); c, d = int((q[0] + w / 2) / 4) + 1, int((q[1] + h / 2) / 4) + 1; a, b = max(a, 0), max(b, 0); f0, f1 = max(0, t.born - 1), min(len(small) - 1, t.on + 6); u, v = small[f0][b:d, a:c], small[f1][b:d, a:c]
            if not u.size or float(np.abs(u - v).mean()) < 4: L.append(f"screen {x.n}: '{t.text}' is heard at frame {t.on}, but the picture at its place does not change")
    empty = [f for f, a in enumerate(small) if a.std() < 2.5]; runs = []
    for f in empty: runs[-1].append(f) if runs and runs[-1][-1] == f - 1 else runs.append([f])
    L += [f"the picture is empty from frame {q[0]} to {q[-1]}" for q in runs if len(q) > 1]
    for f in range(1, len(small)):
        if float(np.abs(small[f] - small[f - 1]).mean()) < .02: run += 1
        else:
            if run > 60: still.append((f - run, f))
            run = 0
    return L + [f"nothing moves from frame {a} to {b} ({(b - a) / FPS:.1f} s)" for a, b in still]
def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        if a[0] == "time": t = estimate(open(a[1], encoding="utf-8").read()); json.dump(t, open(a[2], "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(t["words"]), "words,", t["length"], "s, estimated"); return 0
        F = Film(a[1]); bad, tell = F.check(); print("\n".join(["WRONG: " + b for b in bad] + ["note: " + t for t in tell]) + ("" if bad else "\nno fault found by the checks"))
        if a[0] == "look": print(look(F, a[2], [int(v) for v in a[3].split(",")] if len(a) > 3 else None), "pictures ->", a[2])
        if a[0] == "make":
            m = make(F, a[2], "--draft" in a); print("\n".join("MEASURED: " + v for v in m) or "measured: every word is seen when it is heard"); print("film ->", a[2])
        return 1 if bad else 0
    except (Wrong, KeyError, json.JSONDecodeError) as e: print("WRONG:", e if not isinstance(e, KeyError) else f"the score lacks {e}"); return 2
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
