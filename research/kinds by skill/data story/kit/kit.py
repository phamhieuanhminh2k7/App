"""The base of every data story: one picture at a second t, drawn by code, 1080 x 1920, 30 a second.
Everything that is drawn is also written down (pic.log), so check.py can hold the picture against the numbers.
    from kit import *
    clock = Clock("words.json"); table = Table("numbers.json")
    def draw(p, t): p.text(70, 300, "Hello", 80); p.box(100, 900, 400, 1200, BLUE)
    film(draw, clock.end + 1, "x.mp4", sound=None) ; stills(draw, [1, 5.5], "x.png")
Places are in points of the finished picture, (0, 0) top left. Colours are (r, g, b). a = 0 unseen .. 1 full."""
import json, math, os, re, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, S = 1080, 1920, 30, 2                                  # S: drawn twice as large, then shrunk: smooth edges
BG, INK, SOFT, GRID, GREY = (19, 22, 30), (242, 240, 234), (165, 170, 182), (52, 58, 72), (104, 111, 127)
ORANGE, BLUE, GREEN, YELLOW, RED = (255, 122, 48), (74, 158, 255), (62, 196, 138), (255, 205, 70), (240, 78, 88)
SAFE = (60, 200, 960, 1500)                                       # must-read things stay inside (x0, y0, x1, y1): the phone's own buttons lie outside
SUB = (1330, 1490)                                                # the lines of the subtitles: nothing else lies there
FONTS = {"regular": "segoeui.ttf", "semi": "seguisb.ttf", "bold": "segoeuib.ttf", "black": "seguibl.ttf",
         "din": ("bahnschrift.ttf", (700, 87)), "dincond": ("bahnschrift.ttf", (700, 75)), "dinsemi": ("bahnschrift.ttf", (600, 87))}      # one file with many cuts: (file, (weight, width))

# ---------- movement ----------
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lin(t, a, b):
    if b < a: raise ValueError(f"lin / ease / out / pop from {a} to {b}: the first second must be the smaller one; for something that goes away use 1 - ease(t, a, b)")
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a, b): p = lin(t, a, b); return p * p * p * (p * (6 * p - 15) + 10)          # slow, fast, slow: every move of a chart
def out(t, a, b): return 1 - (1 - lin(t, a, b)) ** 3                                      # fast, then slow: things that come in
def pop(t, a, b, over=1.4): p = lin(t, a, b) - 1; return 0.0 if t < a else 1 + (over + 1) * p ** 3 + over * p * p     # a little too large, then right
def mix(a, b, p): return tuple(mix(x, y, p) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * p
def show(t, a, b=None, into=.35, gone=.3): return out(t, a, a + into) * (1 if b is None else 1 - ease(t, b - gone, b))      # seen from a to b
class Track:
    """a state that changes: Track({"year": 1990}, [(3.2, 1.0, {"year": 2008}), ...]) = at second 3.2, over 1.0 s, to 2008. track.at(t)["year"]"""
    def __init__(self, first, steps=()): self.first, self.steps = dict(first), sorted(steps, key=lambda s: s[0])
    def at(self, t, how=ease):
        v = dict(self.first)
        for at, over, new in self.steps:
            if t < at: break
            p = how(t, at, at + over)
            for k, x in new.items(): v[k] = mix(v[k], x, p) if isinstance(x, (int, float, tuple)) and not isinstance(x, bool) and k in v else x
        return v

# ---------- the words and their seconds ----------
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
class Clock:
    """words.json: {"from": "estimated" | "voice", "end": s, "lines": [{"text", "s", "e", "words": [{"w", "s", "e"}]}]}"""
    def __init__(self, file):
        d = json.load(open(file, encoding="utf-8")) if isinstance(file, (str, os.PathLike)) else file
        self.source, self.end, self.lines = d["from"], d["end"], d["lines"]
    def at(self, phrase, line=None, nth=None, end=False):
        """the second the phrase begins (end=True: ends). line = the number of the sentence line, from 1"""
        want = [norm(w) for w in phrase.split()]; W_ = [w for i, l in enumerate(self.lines, 1) if line in (None, i) for w in l["words"]]
        F = [i for i in range(len(W_) - len(want) + 1) if [norm(w["w"]) for w in W_[i:i + len(want)]] == want]; where = f" in line {line}" if line else ""
        if len(F) < (nth or 1): raise KeyError(f"the words '{phrase}' are not said{where}" + (f" {nth} times" if (nth or 1) > 1 else ""))
        if nth is None and len(F) > 1: raise KeyError(f"the words '{phrase}' are said {len(F)} times{where} (at {', '.join(str(W_[i]['s']) for i in F)} s): say line= or nth=")
        i = F[(nth or 1) - 1]; return W_[i + len(want) - 1]["e"] if end else W_[i]["s"]
    def line(self, i): return self.lines[i - 1]["s"], self.lines[i - 1]["e"]
def syllables(w):
    w = norm(w)
    if w.isdigit(): return max(1, len(w) * 1.4)
    n = len(re.findall(r"[aeiouy]+", w)); return max(1, n - (w.endswith("e") and not w.endswith("le") and n > 1))
def estimate(lines, wpm=160, start=.3, gap=.35):
    """seconds for words nobody has said yet: by syllables, breaks at commas and full stops. The whole comes to about wpm words a minute."""
    n = sum(len(l.split()) for l in lines); cost = lambda w: .09 + .15 * syllables(w) + (.16 if w[-1] in ",:;" else .28 if w[-1] in ".?!" else 0)
    k = (n / wpm * 60 - gap * (len(lines) - 1)) / sum(cost(w) for l in lines for w in l.split()); t = start; L = []
    for l in lines:
        ws = []
        for w in l.split(): c = cost(w) * k; rest = (.16 if w[-1] in ",:;" else .28 if w[-1] in ".?!" else 0) * k; ws.append({"w": w, "s": round(t, 3), "e": round(t + c - rest, 3)}); t += c
        L.append({"text": l, "s": ws[0]["s"], "e": ws[-1]["e"], "words": ws}); t += gap
    return {"from": "estimated", "end": round(t - gap, 3), "lines": L}
def from_voice(lines, take, out_file, start=.3):
    """ONE real take of the whole script (what engine/voice.py gave: "file", "words"; one call = one of the day's few) -> the same shape, and the sound file"""
    import numpy as np; from scipy.io import wavfile
    sr, x = wavfile.read(take["file"]); ws = take["words"]; n = [len(l.split()) for l in lines]
    if sum(n) != len(ws): raise ValueError(f"the script has {sum(n)} words, the take {len(ws)}")
    L, i = [], 0
    for l, k in zip(lines, n): q = [{"w": w, "s": round(m["s"] + start, 3), "e": round(m["e"] + start, 3)} for w, m in zip(l.split(), ws[i:i + k])]; i += k; L.append({"text": l, "s": q[0]["s"], "e": q[-1]["e"], "words": q})
    wavfile.write(out_file, sr, np.concatenate([np.zeros((int(start * sr),) + x.shape[1:], x.dtype), x])); return {"from": "voice", "end": L[-1]["e"], "lines": L}

# ---------- the numbers ----------
class Table:
    """numbers.json: {"sources": {id: {name, address}}, "series": {id: {name, unit, source, points: {"1990": 65.1}}}, "facts": {id: {value, unit, what, source}}}.
    No number is typed into a drawing: take it from here."""
    def __init__(self, file): self.d = json.load(open(file, encoding="utf-8")) if isinstance(file, (str, os.PathLike)) else file
    def series(self, id): return sorted((float(k), v) for k, v in self.d["series"][id]["points"].items() if v is not None)
    def name(self, id): return self.d["series"][id]["name"]
    def value(self, id, x):
        """the value at x; between two points on the straight line between them"""
        P = self.series(id)
        if x <= P[0][0]: return P[0][1]
        for (a, u), (b, v) in zip(P, P[1:]):
            if x <= b: return u + (v - u) * (x - a) / (b - a)
        return P[-1][1]
    def fact(self, id): return self.d["facts"][id]["value"]
    def all(self): return [v for s in self.d.get("series", {}).values() for v in s["points"].values() if v is not None] + [f["value"] for f in self.d.get("facts", {}).values()]

# ---------- the picture ----------
@lru_cache(600)
def font(size, weight="semi"):
    f = FONTS[weight]; name, axes = (f, None) if isinstance(f, str) else f; F = ImageFont.truetype("C:/Windows/Fonts/" + name, max(1, round(size * S)))
    if axes: F.set_variation_by_axes(list(axes))
    return F
def wide(s, size, weight="semi"): return font(size, weight).getlength(s) / S
class Pic:
    """draws in points of the finished picture and keeps a log of it"""
    def __init__(self, t=0, bg=BG, dry=False): self.t, self.bg, self.dry, self.log, self.rows = t, bg, dry, [], []; self.im = Image.new("RGB", (8, 8) if dry else (W * S, H * S), bg); self.d = ImageDraw.Draw(self.im, "RGBA")
    def c(self, c, a): return tuple(round(v) for v in c) + (round(255 * clamp(a)),)
    def box(self, x0, y0, x1, y1, c, a=1, r=0, line=None, w=3, **note):
        """a rectangle; r = round corners. note, for the check: value=, id=, what="bar" """
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
        if note: self.log.append({"kind": "box", "box": (x0, y0, x1, y1), "a": a, **note})
        if a > .2 and x1 - x0 < W * .98: self.rows.append((y0, y1))
        if self.dry or a < .004 or x1 - x0 < .3 or y1 - y0 < .3: return
        q = [round(v * S) for v in (x0, y0, x1 - .5, y1 - .5)]
        if q[2] < q[0] or q[3] < q[1]: return
        self.d.rounded_rectangle(q, min(r, (x1 - x0) / 2, (y1 - y0) / 2) * S, fill=self.c(c, a) if c else None, outline=self.c(line, a) if line else None, width=round(w * S))
    def dot(self, x, y, r, c, a=1, ring=0, ringc=None, **note):
        if note: self.log.append({"kind": "dot", "box": (x - r, y - r, x + r, y + r), "a": a, **note})
        if a > .2: self.rows.append((y - r, y + r))
        if self.dry or a < .004 or r < .2: return
        if ring: self.d.ellipse([(x - r - ring) * S, (y - r - ring) * S, (x + r + ring) * S, (y + r + ring) * S], fill=self.c(ringc or self.bg, a))
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=self.c(c, a))
    def line(self, pts, c, w=6, a=1):
        if a > .2 and len(pts) > 1: self.rows.append((min(q[1] for q in pts), max(q[1] for q in pts)))
        if self.dry or a < .004 or len(pts) < 2: return
        q = [(x * S, y * S) for x, y in pts]; self.d.line(q, fill=self.c(c, a), width=round(w * S), joint="curve")
        if a > .99:
            for x, y in (q[0], q[-1]): self.d.ellipse([x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2], fill=self.c(c, a))      # round ends
    def dashed(self, a_, b_, c, w=3, a=1, on=14, off=12):
        L = math.dist(a_, b_); k = 0
        while k < L: self.line([mix(a_, b_, k / L), mix(a_, b_, min(L, k + on) / L)], c, w, a); k += on + off
    def area(self, pts, c, a=1):
        if not self.dry and a >= .004 and len(pts) > 2: self.d.polygon([(x * S, y * S) for x, y in pts], fill=self.c(c, a))
    def text(self, x, y, s, size, c=INK, a=1, anchor="ls", weight="semi", scale=1, halo=0, **note):
        """one line. anchor: l/m/r + s (on the base line) / m (middle) / t (top). note: value= (the number it stands for), moving=True (still counting), role= """
        s = str(s); f = font(size * scale, weight); an = anchor.replace("t", "a") if anchor[1] == "t" else anchor
        b = [v / S for v in f.getbbox(s or " ", anchor=an)]; box = (x + b[0], y + b[1], x + b[2], y + b[3])
        if a > .02 and s.strip(): self.log.append({"kind": "text", "s": s, "box": box, "size": size * scale, "a": a, "c": tuple(c), **note})
        if a > .2 and s.strip() and note.get("role") != "sub": self.rows.append((box[1], box[3]))
        if self.dry or a < .004 or not s.strip(): return box
        pad = round((halo + 2) * S); w, h = math.ceil((b[2] - b[0]) * S) + 2 * pad, math.ceil((b[3] - b[1]) * S) + 2 * pad; at = (round(box[0] * S) - pad, round(box[1] * S) - pad)
        for col, st in ([(self.bg, round(halo * S))] if halo else []) + [(c, 0)]:
            m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((pad - b[0] * S, pad - b[1] * S), s, font=f, fill=round(255 * clamp(a)), anchor=an, stroke_width=st); self.im.paste(tuple(round(v) for v in col), at, m)
        return box
    def done(self): return self.im.reduce(S)

def lines_of(s, size, room, weight="semi"):
    """breaks a text into lines that fit into room"""
    L = [""]
    for w in s.split():
        n = (L[-1] + " " + w).strip()
        if L[-1] and wide(n, size, weight) > room: L.append(w)
        else: L[-1] = n
    return L

# ---------- from a draw function to a film ----------
_D = None
def _one(i): p = Pic(i / FPS, dry=False); _D(p, p.t); return p.done().tobytes()
def _set(mod, name): global _D; sys.path[:0] = [os.path.dirname(mod)]; import importlib; _D = getattr(importlib.import_module(os.path.splitext(os.path.basename(mod))[0]), name)
def picture(draw, t): p = Pic(t); draw(p, t); return p.done()
def film(draw, seconds, file, sound=None, procs=5):
    """draw must be a function at the top level of the script that is run (guard the call with if __name__ == "__main__")"""
    mod = os.path.abspath(sys.modules[draw.__module__].__file__); n = round(seconds * FPS)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + (["-i", str(sound), "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", str(n / FPS)] if sound else [])
    ff = subprocess.Popen(cmd + ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(file)], stdin=subprocess.PIPE)
    with Pool(procs, _set, (mod, draw.__name__)) as pool:
        for b in pool.imap(_one, range(n), chunksize=6): ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait(): raise SystemExit("ffmpeg failed")
    return file
def sheet(pictures, file, cols=5, w=360):
    """[(picture, title)] side by side"""
    h = round(w * H / W); rows = math.ceil(len(pictures) / cols); im = Image.new("RGB", (cols * (w + 8), rows * (h + 8)), (120, 120, 120))
    for i, (p, title) in enumerate(pictures):
        q = p.resize((w, h), Image.LANCZOS); ImageDraw.Draw(q).text((8, 4), str(title), font=ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 22), fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0)); im.paste(q, (i % cols * (w + 8), i // cols * (h + 8)))
    im.save(file); return file
def stills(draw, times, file, cols=5, w=360): return sheet([(picture(draw, t), f"{t:.2f} s") for t in times], file, cols, w)
def sheet_of(video, file, every=1.0, cols=8, w=240, first=0, last=1e9):
    """one picture every so many seconds, taken out of the FINISHED film"""
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout); P = []; t = first
    while t < min(d, last) - .02:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(r) == W * H * 3: P.append((Image.frombytes("RGB", (W, H), r), f"{t:.1f} s"))
        t += every
    return sheet(P, file, cols, w)
