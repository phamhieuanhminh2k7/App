"""Words, large numbers, the look of the whole, the subtitles and going closer. Everything draws itself for any second t; nothing depends on the picture before.
    from words import *                       (needs the kit folder on sys.path; brings the kit with it)
    L = LOOKS["night"]; start(p, L, ground=1215)                      the background and the ground the chart stands on
    Head(L, [(0, "What they *guessed*"), (23.1, "The *real* count")]).draw(p, t)      \\n = second line; *hot words*
    Count(L, x, y, 420, [(0, 0), (26.12, 84, .9)]).draw(p, t)        lands on 84 AT second 26.12, begins .9 s before
    note(p, L, ...), source(p, L, "..."), Subs(clock, L).draw(p, t), View([...]).at(t)"""
import kit
from kit import *
from dataclasses import dataclass

# ---------- fonts: the kit takes only plain files; Bahnschrift and Sitka are one file with many cuts, chosen by axes ----------
kit.FONTS.update({"din": ("bahnschrift.ttf", (700, 87)), "dincond": ("bahnschrift.ttf", (700, 75)), "dinsemi": ("bahnschrift.ttf", (600, 87)),
                  "sitka": ("SitkaVF.ttf", (27, 700)), "arialblack": "ariblk.ttf", "georgia": "georgiab.ttf", "cambria": "cambriab.ttf"})
@lru_cache(600)
def _font(size, weight="semi"):
    f = kit.FONTS[weight]; name, axes = (f, None) if isinstance(f, str) else f
    F = ImageFont.truetype("C:/Windows/Fonts/" + name, max(1, round(size * S)))
    if axes: F.set_variation_by_axes(list(axes))
    return F
kit.font = font = _font                                           # Pic.text and wide() find it there

# ---------- the looks ----------
@dataclass(frozen=True)
class Look:
    name: str; bg: tuple; ground: tuple; ink: tuple; soft: tuple; pale: tuple; hot: tuple; on_hot: tuple
    g_ink: tuple; g_soft: tuple; g_hot: tuple                     # letters on the ground
    head: str; num: str; body: str; head_size: int = 88; plate: bool = False      # plate: hot words stand on a plate instead of being coloured
LOOKS = {
 "night": Look("night", (15, 17, 26), (30, 34, 49), (247, 244, 236), (172, 178, 194), (88, 96, 118), (255, 116, 38), (20, 12, 6),
               (247, 244, 236), (172, 178, 194), (255, 140, 70), "din", "din", "dinsemi", 92),
 "paper": Look("paper", (247, 239, 226), (28, 26, 25), (28, 26, 25), (99, 88, 76), (148, 135, 117), (205, 32, 24), (255, 250, 242),
               (250, 244, 234), (190, 180, 168), (255, 128, 112), "sitka", "cambria", "semi", 86),
 "signal": Look("signal", (255, 208, 0), (18, 18, 18), (18, 18, 18), (84, 66, 0), (150, 113, 0), (18, 18, 18), (255, 208, 0),
               (255, 255, 255), (190, 190, 190), (255, 208, 0), "black", "black", "bold", 80, True)}
def lum(c): v = [x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c]; return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
def contrast(a, b): a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)
def contrasts(L):
    """(pair, ratio, needed): letters 4.5, marks 3 (WCAG)"""
    P = [("ink/bg", L.ink, L.bg, 4.5), ("soft/bg", L.soft, L.bg, 4.5), ("hot/bg", L.hot, L.bg, 4.5), ("on_hot/hot", L.on_hot, L.hot, 4.5), ("ink/pale (numbers of 90+)", L.ink, L.pale, 3), ("ground ink", L.g_ink, L.ground, 4.5),
         ("ground soft", L.g_soft, L.ground, 4.5), ("ground hot", L.g_hot, L.ground, 4.5), ("hot/pale marks", L.hot, L.pale, 3), ("pale/bg marks", L.pale, L.bg, 3)]
    return [(n, round(contrast(a, b), 1), need) for n, a, b, need in P]
def start(p, L, ground=1215):
    """background + ground: the chart stands on it, names, subtitles and source lie on it: the lower third is never empty"""
    p.bg = L.bg; p.box(-2, -2, W + 2, H + 2, L.bg)
    if ground: p.box(-2, ground, W + 2, H + 2, L.ground)

def one(p, s, box, size, a, c, **note): p.log.append({"kind": "text", "s": s, "box": box, "size": size, "a": a, "c": tuple(c), **note})

def crowd(p, L, on=(1,), a=1, xs=(200, 510, 820), y=1622):
    """the hundred people the story is about: 20, 40, 40 of them, standing under their bars. Fills what the phone covers with its own words: nothing there must be read.
    on = the groups that are spoken of (1, 2, 3)"""
    for i, n in enumerate((20, 40, 40), 1):
        cols = n // 5; c = L.g_hot if i in on and i == 1 else L.g_ink if i in on else mix(L.ground, L.g_soft, .42)
        for k in range(n):
            x, h = xs[i - 1] + (k % cols - (cols - 1) / 2) * 34, y + (k // cols) * 50; p.dot(x, h, 7.5, c, a); p.box(x - 11, h + 10, x + 11, h + 33, c, a, r=9)

# ---------- the headline ----------
class Head:
    """beats: [(second, "line one\\nline *two*"), ...]. Lines hang on fixed base lines; a line that stays the same does not move at all; only changed lines change:
    the old one goes in .14 s, then the new one comes from 22 points lower in .3 s. The first beat is complete in the first picture."""
    def __init__(self, L, beats, x=62, y=282, size=None, room=898, leading=1.1):
        self.L, self.x, self.y, self.B = L, x, y, [(s, w.split("\n")) for s, w in sorted(beats)]; size = size or L.head_size
        while max(wide(l.replace("*", ""), size, L.head) for _, b in self.B for l in b) > room: size -= 1      # one size for ALL beats: no jump
        self.size, self.step = size, size * leading
    def line(self, p, s, y, a):
        L, x, z = self.L, self.x, self.size; n = len(p.log); parts = s.split("*"); b = None
        for i, q in enumerate(parts):
            if not q: continue
            w = wide(q, z, L.head)
            if i % 2 and L.plate: p.box(x - 6, y - z * .82, x + w + 10, y + z * .2, L.hot, a, r=8); p.text(x + 2, y, q, z, L.on_hot, a, weight=L.head); x += 4
            else: p.text(x, y, q, z, L.hot if i % 2 else L.ink, a, weight=L.head)
            x += w
        logs = [k for k in p.log[n:] if k["kind"] == "text"]; del p.log[n:]
        if logs: B = [k["box"] for k in logs]; one(p, s.replace("*", ""), (min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)), z, a, L.ink, role="head")
    def draw(self, p, t):
        k = max([i for i, (s, _) in enumerate(self.B) if s <= t] or [0]); s, new = self.B[k]; old = self.B[k - 1][1] if k else new
        for i in range(max(len(new), len(old))):
            n, o = (v[i] if i < len(v) else "" for v in (new, old)); y = self.y + i * self.step
            if n == o: self.line(p, n, y, 1)
            elif t < s + .14: self.line(p, o, y, 1 - ease(t, s, s + .14))
            else: q = out(t, s + .14, s + .44); self.line(p, n, y + 22 * (1 - q), q)

# ---------- the one large number ----------
class Count:
    """steps: [(second it LANDS, value, how long it counts before that)]. It stands still from the landing on. Every digit has a cell of the same width: it does not tremble.
    value(t) moves the mark that belongs to it, so number and mark can never disagree."""
    def __init__(self, L, x, y, size, steps, digits=0, unit="", anchor="l", c=None, weight=None):
        self.L, self.x, self.y, self.size, self.S, self.d, self.unit, self.an, self.c, self.w = L, x, y, size, steps, digits, unit, anchor, c or L.hot, weight or L.num
        self.cell = max(wide(k, size, self.w) for k in "0123456789") * .95
    def value(self, t):
        v = self.S[0][1]
        for s in self.S[1:]:
            land, new, over = (*s, .8)[:3]
            if t >= land - over: v = new if t >= land - 1e-6 else mix(v, new, ease(t, land - over, land))
        return v
    def moving(self, t): return any(s[0] - (*s, .8)[2] < t < s[0] - 1e-6 for s in self.S[1:])
    def width(self, s): return sum(self.cell if k.isdigit() else wide(k, self.size, self.w) for k in s)
    def draw(self, p, t, a=1, x=None, y=None):
        s = f"{self.value(t):.{self.d}f}" + self.unit; x = self.x if x is None else x; y = self.y if y is None else y; w = self.width(s); x0 = x - {"l": 0, "m": w / 2, "r": w}[self.an]; n = len(p.log); X = x0; B = []
        for k in s:
            c = self.cell if k.isdigit() else wide(k, self.size, self.w); B.append(p.text(X + c / 2, y, k, self.size, self.c, a, "ms", self.w)); X += c
        del p.log[n:]; one(p, s, (B[0][0], min(b[1] for b in B), B[-1][2], max(b[3] for b in B)), self.size, a, self.c, moving=self.moving(t), value=self.value(t), role="number"); return B[0][0], B[-1][2]

def note(p, L, x, y, s, a=1, size=44, c=None, anchor="ls", **k): p.text(x, y, s, size, c or L.soft, a, anchor, L.body, **k)
def source(p, L, s, y=1560, a=1, size=34): p.text(62, y, s, size, L.g_soft, a, weight=L.body, role="source")

# ---------- subtitles ----------
OPENERS = {"and", "who", "as", "for", "from", "in", "at", "of", "to", "splits", "holds", "shared", "had", "get", "were", "are", "was"}
STICKY = {"the", "a", "an", "their", "one", "of", "to", "about", "this", "richest", "poorest", "middle", "single", "is", "not", "even", "two", "or", "in", "for", "at", "from", "and", "were", "are", "was", "all"}
NUMS = re.compile(r"^(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|half|third|hundred|thousand|(twen|thir|for|fif|six|seven|eigh|nine)ty(-\w+)?|\d[\d,.]*)$")
class Subs:
    """The kit's cuts at five words, wherever that falls. Here the cheapest cut of each sentence is worked out: pieces of sense, none shorter than .7 s, a number stays with its noun.
    Said words are full, the coming ones are a solid softer colour (contrast known), every piece begins at the same place (left, under the headline):
    the eye does not have to look for it."""
    def __init__(self, clock, L, x=62, y=1436, size=64, room=890, numbers=False):
        self.L, self.x, self.y, self.size, self.numbers = L, x, y, size, numbers; self.P = []
        for l in clock.lines: self.P += self.cut(l["words"], room)
        self.P[0][0] = {**self.P[0][0], "first": True}; self.end = clock.end
    def cut(self, w, room):
        n = len(w); best = [(0, 0)] + [(1e9, 0)] * n; low = [re.sub(r"[^a-z0-9-]", "", k["w"].lower()) for k in w]
        for j in range(1, n + 1):
            for i in range(max(0, j - 6), j):
                if j - i > 1 and wide(" ".join(k["w"] for k in w[i:j]), self.size, self.L.body) > room: continue
                if any(k["w"][-1] in ".?!" for k in w[i:j - 1]): continue
                d = (w[j]["s"] if j < n else w[-1]["e"]) - w[i]["s"]; c = 1 + max(0, .9 - d) * 6 + (1.5 if j - i == 1 else 0)
                if j < n:
                    last = w[j - 1]["w"][-1]
                    if last not in ",.?!:;": c += 1.2 - (.7 if low[j] in OPENERS else 0) + (2.5 if low[j - 1] in STICKY else 0) + (2.5 if NUMS.match(low[j - 1]) else 0)
                c += 2 * sum(k["w"][-1] in ",:;" for k in w[i:j - 1])
                if best[i][0] + c < best[j][0]: best[j] = (best[i][0] + c, i)
        R, j = [], n
        while j: i = best[j][1]; R.append(list(w[i:j])); j = i
        return R[::-1]
    def draw(self, p, t, a=1):
        L, z = self.L, self.size
        for i, q in enumerate(self.P):
            s = 0 if q[0].get("first") else q[0]["s"] - .06; e = min(self.P[i + 1][0]["s"] - .06 if i + 1 < len(self.P) else self.end + .5, q[-1]["e"] + .6)
            if not s <= t < e: continue
            S_ = " ".join(k["w"] for k in q); x = self.x; p.log.append({"kind": "sub", "s": S_, "box": (x, self.y - z, x + wide(S_, z, L.body), self.y + z * .3), "a": 1})
            for k in q:
                said = k["s"] - .04 <= t; num = self.numbers and NUMS.match(re.sub(r"[^a-z0-9-]", "", k["w"].lower()))
                p.text(x, self.y, k["w"], z, (L.g_hot if num else L.g_ink) if said else mix(L.ground, L.g_soft, .85), a, weight=L.body, role="sub"); x += wide(k["w"] + " ", z, L.body)

# ---------- going closer ----------
class View:
    """steps: [(second, over, (x, y, k))]: the place (x, y) of the chart comes to the middle of the window, k times as large. All is drawn anew at that size: sharp.
    v = view.at(t); v.x(..), v.y(..), v.k; v.size(44) = letters grow only a little, never below 40"""
    def __init__(self, steps=(), mid=(510, 800)): self.mid, self.S = mid, sorted(steps, key=lambda s: s[0])
    def at(self, t):
        c = (*self.mid, 1.0)
        for s, over, to in self.S:
            if t < s: break
            q = ease(t, s, s + over); k = math.exp(mix(math.log(c[2]), math.log(to[2]), q)); m = q if abs(c[2] - to[2]) < 1e-6 else (1 / c[2] - 1 / k) / (1 / c[2] - 1 / to[2])      # along with the size: one straight fall, no swing
            c = (mix(c[0], to[0], m), mix(c[1], to[1], m), k)
        return _V(self.mid, c)
class _V:
    def __init__(self, mid, c): self.m, self.c, self.k = mid, c, c[2]
    def x(self, x): return self.m[0] + (x - self.c[0]) * self.k
    def y(self, y): return self.m[1] + (y - self.c[1]) * self.k
    def size(self, s, most=2.0): return max(40, s * min(most, self.k ** .4))
def window(p, L, top, ground, soft=1):
    """after a chart that was drawn closer: covers what runs out over the headline and the ground, and strikes marks and letters that cannot be seen from the log"""
    p.log[:] = [k for k in p.log if k["box"][3] > top and k["box"][1] < ground]
    p.box(-2, -2, W + 2, top, L.bg)
    for i in range(12): p.box(-2, top + 5 * i, W + 2, top + 5 * i + 5, L.bg, soft * (1 - i / 12))      # a soft edge, not a cut; soft = lin(v.k, 1, 1.5): none while the whole is seen
    p.box(-2, ground, W + 2, H + 2, L.ground)
