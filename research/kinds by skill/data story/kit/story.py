"""A whole data story from ONE file, story.json: posters one after another, each on the sentence that says it. No drawing code is needed.
    python story.py <folder> check | stills | film          the folder holds story.json, words.json, numbers.json (and voice.wav, if there is a voice)
How story.json is written: CARD.md beside this file. Every number is a REFERENCE into numbers.json ("nor.2025" = series nor, year 2025; "fact.asked"),
every movement hangs on a WORD that is said ("on": "ninety-seven"). What does not fit is told in plain words, all faults at once."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import kit, bars, lines, units, look
from kit import *
from units import person, say
from look import Subs
from said import spoken
from types import SimpleNamespace as NS
HOT = (255, 104, 28); GROUND = 1290; TOP = 440; LEFT, RIGHT = 60, 960
def paper(bg, ground, ink, soft, pale, line, hot=HOT, g_ink=(247, 244, 236), g_soft=(178, 184, 200)): return NS(bg=bg, ground=ground, ink=ink, soft=soft, pale=pale, line=line, hot=hot, g_ink=g_ink, g_soft=g_soft, g_hot=(255, 140, 70), second=(70, 190, 210) if sum(bg) < 380 else (0, 112, 140), body="dinsemi", head="din")
PAPERS = {"night": paper((15, 17, 26), (30, 34, 49), (247, 244, 236), (172, 178, 194), (92, 101, 124), (52, 58, 76)), "black": paper((6, 6, 8), (28, 28, 36), (250, 248, 242), (170, 172, 182), (88, 92, 108), (52, 54, 64)),
          "slate": paper((45, 57, 98), (28, 31, 44), (247, 244, 236), (196, 204, 226), (112, 128, 172), (82, 96, 142), (255, 124, 50)), "cream": paper((244, 232, 212), (28, 31, 44), (34, 38, 52), (98, 90, 78), (158, 148, 128), (212, 198, 174), (222, 74, 8)),
          "ice": paper((220, 231, 238), (28, 31, 44), (22, 26, 38), (76, 88, 102), (138, 152, 168), (188, 202, 212), (222, 74, 8))}
_std = {}
def wear(L):
    """the chart modules take their colours from here: the paper of this moment"""
    dark = sum(L.bg) < 380
    for m in (bars, lines, units, kit): m.INK, m.SOFT, m.GREY, m.GRID = L.ink, L.soft, L.pale, L.line; m.YELLOW = (255, 205, 70) if dark else (176, 96, 0)
class Fault(Exception): pass
def fit(s, room, size, weight, least=30):
    while size > least and wide(s, size, weight) > room: size -= 2
    return size
def big(p, x, y, s, size, c, a=1, an="ms", **k): return p.text(x, y, s, size, c, a, an, "din", **k)
def on_colour(c): return (20, 14, 10) if look.lum(c) > .22 else (247, 244, 236)

# ---------- the pictures: each has .draw(p, t, L) and .moves [(second, what)] ----------
class Shown:
    """what all pictures share: when, references, words"""
    def __init__(self, S, d, a, b): self.S, self.d, self.a, self.b, self.moves = S, d, a, b, []; self.make()
    def on(self, d, what="", first=None):
        if "on" not in d: return self.a if first is None else first
        t = self.S.when(d["on"], self.a, self.b, d.get("line"), d.get("nth"), what); self.moves.append((t, what)); return t
    def num(self, v): return self.S.show(v, self.d.get("digits"))
class Number(Shown):
    def make(self):
        d = self.d; self.v = self.S.ref(d["value"]); self.t = self.on(d, "the number"); self.hundred = d.get("hundred", d.get("unit") in ("%", "of 100") and 0 < self.v <= 100)
        if "on" in d and "say" in d: raise Fault("'number' takes either \"on\" (it comes with the word) or \"say\" (it is there and lights up on the word), not both")
        self.early = "on" in d; self.again = None if self.early or "say" not in d else self.S.when(d["say"], self.a, self.b, d.get("line"), d.get("nth"), "say")
        if self.again is not None: self.moves.append((self.again, "said"))
    def draw(self, p, t, L):
        d = self.d; s = d.get("before", "") + self.num(self.v) + ("%" if d.get("unit") == "%" else ""); y = 800 if self.hundred else 940; hot = L.hot if d.get("hero", True) else L.second; w = 0 if self.again is None else lin(t, self.again - .35, self.again) * (1 - lin(t, self.again, self.again + .45)); z = min(430, fit(s, 880, 430, "din")); pre = .7; q = out(t, self.t - pre, self.t) if self.early else 1
        a = 1 if not self.early else lin(t, self.t - pre * .6, self.t); v = self.v * q; s2 = s if q >= 1 else d.get("before", "") + self.num(v if self.v >= 10 or q > .999 else self.v) + ("%" if d.get("unit") == "%" else "")
        if self.early and t < self.t - pre * .6: big(p, 510, y, "?", 400, L.pale, 1 if self.a <= 0 else show(t, self.a), role="riddle")
        else: big(p, 510, y, s2, z * (1 + .05 * w), hot, a, moving=q < 1, role="number")
        n = d.get("note") or ("of 100" if d.get("unit") == "of 100" else "")
        if n: k = fit(n, 880, 60, "dinsemi"); p.text(510, y + 84, n, k, L.ink, 1, "ms", "dinsemi", role="note")
        if self.hundred: k = self.v if self.again is None or t < self.again - .4 else self.v * out(t, self.again - .35, self.again + .35); crowd(p, L, v if self.early else k, 940 if n else 910, 1268, d.get("thing", "dot"), c=hot)      # said: the things light up once more, one after another
        else: x0, x1 = 60, 960; p.box(x0, 1120, x1, 1150, L.line, r=15); p.box(x0, 1120, x0 + (x1 - x0) * lin(t, self.a, self.b), 1150, L.pale, r=15)
def crowd(p, L, v, y0, y1, thing="person", cols=20, c=None):
    """a hundred things, v of them lit; a part of one is a paler one"""
    rows = 100 // cols; dx = 900 / cols; dy = (y1 - y0) / rows; h = min(dy * .92, dx * 2.25); c = c or L.hot
    for i in range(100):
        k = clamp(v - i); col = mix(L.pale, c, k); x = 60 + dx * (i % cols + .5); y = y0 + dy * (i // cols + 1) - (dy - h) / 2
        if thing == "person": person(p, x, y, h, col)
        else: r = min(dx, dy) * .43; p.dot(x, y - h / 2, r, mix(L.bg, L.pale, .55) if k < 1 else c); k and k < 1 and pie(p, x, y - h / 2, r, k, c)
        if not p.dry or thing != "person": pass
    p.rows.append((y0, y1))
def pie(p, x, y, r, part, c):
    if p.dry: return
    p.d.pieslice([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], -90, -90 + 360 * part, fill=tuple(round(q) for q in c))
class Hundred(Shown):
    """a hundred people (or dots), so many of them lit; the number may change on words"""
    def make(self):
        self.steps = [(self.on(s, f"{s['value']}", self.a), self.S.ref(s["value"]), s.get("note", "")) for s in self.d["steps"]]
        for _, v, _ in self.steps:
            if not 0 <= v <= 100: raise Fault(f"'hundred' shows so many of a hundred; {v} is not between 0 and 100")
    def draw(self, p, t, L):
        cur, old, land, n = None, 0, None, ""
        for s, v, note_ in self.steps:
            if t >= s - .8 or s <= self.a: old = cur or 0; cur, land, n = v, s, note_
        if cur is None: crowd(p, L, 0, 700, 1262, self.d.get("thing", "dot")); big(p, 60, 650, "?", 260, L.pale, 1, "ls", role="riddle"); return
        q = 1 if land <= self.a else ease(t, land - .8, land); v = mix(old, cur, q); s = self.num(cur) + ("%" if self.d.get("unit") == "%" else ""); a = 1 if q >= 1 else lin(q, .75, 1)
        z = 270; x = big(p, 60, 650, s, z, L.hot, a, "ls", moving=q < 1, role="number")[2]; words = lines_of(n or self.d.get("note", "of 100"), 54, max(200, 930 - x), "dinsemi")[:3]
        for i, w in enumerate(words): p.text(x + 34, 650 - 58 * (len(words) - 1 - i), w, 54, L.ink, a, "ls", "dinsemi", role="note")
        crowd(p, L, v, 700, 1262, self.d.get("thing", "dot"))
class Columns(Shown):
    def make(self):
        B = self.d["bars"]
        if not 1 <= len(B) <= 5: raise Fault("'columns' takes 1 to 5 bars")
        self.B = [NS(name=b.get("name", ""), v=self.S.ref(b["value"]), old=self.S.ref(b["was"]) if b.get("was") else None, t=self.on(b, f"the bar {b.get('name', '')}"), said="on" in b, hero=b.get("hero", False), rival=b.get("rival", False)) for b in B]
        if sum(b.hero for b in self.B) > 1: raise Fault("'columns': at most one bar says \"hero\": true, it gets the strong colour")
        self.top = max([b.v for b in self.B] + [b.old or 0 for b in self.B]); self.word = self.d.get("was_word", "before")
    def draw(self, p, t, L):
        n = len(self.B); gap = 36; w = (RIGHT - LEFT - gap * (n - 1)) / n; k = (GROUND - 640) / self.top
        for i, b in enumerate(self.B):
            x = LEFT + i * (w + gap); xm = x + w / 2; g = out(t, b.t - .75, b.t) if b.said else 1; c = L.hot if b.hero else L.second if b.rival else L.pale; y = GROUND - b.v * k * g; s = self.num(b.v) + ("%" if self.d.get("unit") == "%" else ""); z = fit(s, w + gap * .7, 170 if b.hero else 120, "din"); lit = b.hero or t > b.t
            yo = GROUND - b.old * k if b.old is not None else None; up = b.old is not None and b.v > b.old
            if yo and not up: [p.dashed(q, r, L.soft, 4) for q, r in (((x, yo), (x + w, yo)), ((x + 2, GROUND), (x + 2, yo)), ((x + w - 2, GROUND), (x + w - 2, yo)))]
            p.box(x, y, x + w, GROUND, c, what="bar", group="columns", id=b.name, value=b.v * g, moving=g < 1)
            if yo and up: p.dashed((x, yo), (x + w, yo), on_colour(c) if g * b.v > b.old else L.soft, 4)
            lab = f"{self.word} {self.num(b.old)}" if yo else ""; lz = fit(lab, w - 14, 42, "dinsemi")
            if yo: p.text(xm, yo + lz + 8 if up else yo - 16, lab, lz, on_colour(c) if up and g * b.v > b.old + (lz + 12) / k else L.soft, 1, "ms", "dinsemi", role="old")
            a = 1 if g >= 1 else lin(g, .85, 1); yy = y - 24
            if yo and not up and yo - lz - 16 < yy + 4 and yy - z * .75 < yo + 8: yy = y + z * .82 if b.v * k > z * 1.2 else yo - lz - 40
            if g > .85: big(p, xm, yy, s, z, (on_colour(c) if yy > y else L.hot if b.hero else L.ink), a, moving=g < 1, role="number")
            elif b.said and yo is None: h = (GROUND - 560) * (1 - g); p.box(x, GROUND - h, x + w, GROUND, mix(L.bg, L.pale, .16), 1 - g); big(p, xm, GROUND - (GROUND - 640) / 2 + 70, "?", 200, L.pale, 1 - lin(g, 0, .3), role="riddle")      # a plate of the same height for every bar nobody has named yet: it tells nothing
            p.text(xm, GROUND + 50, b.name, fit(b.name, w + gap - 14, 44, "dinsemi"), L.g_ink if lit else L.g_soft, 1, "ms", "dinsemi", role="name")
class Line(Shown):
    def make(self):
        d, S = self.d, self.S; ids = [d["hero"]] + d.get("others", [])
        if len(ids) > 3: raise Fault("'line' takes one hero and at most two others")
        for i in ids: S.series(i)
        div = d.get("divide", S.d.get("divide", 1)); T = S.T if div == 1 else Table({**S.T.d, "series": {i: {**s, "points": {x: None if v is None else v / div for x, v in s["points"].items()}} for i, s in S.T.d["series"].items()}})
        st = d["stops"]; first = st[0]["year"]; allv = [v for i in ids for x, v in T.series(i) if x <= max(s["year"] for s in st)]; self.hi = d.get("top") or max(allv) * 1.08; steps, at = [], self.a
        if max(allv) > self.hi * 1.02: raise Fault(f"the line goes up to {max(allv):g}, but \"top\" is {self.hi:g}: the scale must hold it (is \"divide\" missing?)")
        for s in st[1:]: t = self.on(s, f"the pen at {s['year']}"); b = max(at + .05, t - min(1.6, max(.7, t - at - .2))); steps.append((b, max(.3, t - b), {"x": s["year"]})); at = t
        until = lambda m: S.when(m["until"], self.a, self.b, m.get("until_line"), None, "until") if m.get("until") else self.b; R, B, G, Q = [], [], [], []
        for m in d.get("marks", []):
            t = self.on(m, f"the mark {m['kind']}")
            if m["kind"] == "ring": R.append((t, until(m), m.get("series", ids[0]), m["year"], m.get("text", ""), m.get("dx", -10), m.get("dy", -70)))
            elif m["kind"] == "band": B.append((t, until(m), m["from"], m["to"], m.get("text", "")))
            elif m["kind"] == "gap": G.append((t, until(m), ids[0], m["series"], m["year"], m.get("text", "")))
            elif m["kind"] == "guess": Q.append((t, until(m), ids[0], m["year"]))
            else: raise Fault(f"'line' has no mark '{m['kind']}': ring, band, gap, guess")
        span = d.get("span") or (min(x for i in ids for x, _ in S.T.series(i)), max(x for i in ids for x, _ in S.T.series(i))); ticks = d.get("ticks") or [round(self.hi / 2.16 / 10 ** (e := math.floor(math.log10(self.hi / 2.16)))) * 10 ** e * k for k in (1, 2)]; ticks = tuple(q for q in ticks if q <= self.hi)
        years = sorted({span[0], span[1], *[s["year"] for s in st]}); self.C = lines.Lines(T, {ids[0]: HOT, **{i: (150, 156, 172) for i in ids[1:]}}, {"x": first, "hi": self.hi}, steps, years=years, ticks=ticks, rings=R, bands=B, gaps=G, guesses=Q, keep=[(ids[0], q["year"], q.get("dx", 0), q.get("dy", -34)) for q in st if q.get("keep")], span=span, unit=d.get("unit", ""), step=d.get("step", 1), box=(170, 690, 730, 1212), year_at=(60, 590, 170, "ls"))
        self.year = lambda t: self.C.track.at(t)["x." + ids[0]]
    def draw(self, p, t, L):
        ids = self.C.ids; self.C.col = {i: L.hot if n == 0 else L.soft if n == 1 else L.pale for n, i in enumerate(ids)}; self.C.draw(p, t)
class Race(Shown):
    def make(self):
        d = self.d; st = d["stops"]; [self.S.series(i) for i in d["series"]]
        if not 2 <= len(d["series"]) <= 7: raise Fault("'race' takes 2 to 7 series")
        at, steps = self.a, []
        for s in st[1:]: t = self.on(s, f"the bars at {s['year']}"); b = max(at + .05, t - min(1.8, max(.8, t - at - .2))); steps.append((b, max(.3, t - b), {"year": s["year"]})); at = t
        self.C = bars.Race(self.S.T, d["series"], d["hero"], st[0]["year"], steps, start=-9, box=(60, 430, 960, 1262), unit=d.get("divide", self.S.d.get("divide", 1)), fmt="{:." + str(d.get("digits", 1)) + "f}", year_size=190, rival=d.get("rival"), length=730); self.year = lambda t: self.C.tr.at(t)["year"]
    def draw(self, p, t, L): self.C.colour, self.C.other = L.hot, L.pale; self.C.draw(p, t)
class Times(Shown):
    def make(self):
        d = self.d; self.t = self.on(d, "the stack is complete"); u, v = self.S.ref(d["big"]), self.S.ref(d["small"])
        if u / v > 14: raise Fault(f"'times': {u / v:.0f} copies are too many (at most 14): use 'number' or 'columns'")
        o = min(2.4, max(.8, self.t - self.a - .5)); self.C = bars.Stack(u, v, d["names"], self.t - o, o, unit=d.get("divide", self.S.d.get("divide", 1)), fmt="{:." + str(d.get("digits", 1)) + "f}", start=-9, base=GROUND - 20, height=590)
    def draw(self, p, t, L): self.C.colour, self.C.other, self.C.copy = L.hot, L.pale, mix(L.bg, L.pale, .7); self.C.draw(p, t)
class Part(Shown):
    """a part of ONE thing, huge: 0.3 of a coin"""
    def make(self):
        self.v = self.S.ref(self.d["value"]); self.t = self.on(self.d, "the part")
        if not 0 < self.v <= 1: raise Fault("'part' shows a part of ONE thing (0 to 1)")
    def draw(self, p, t, L):
        r, x, y = 330, 510, 820; q = out(t, self.t - .7, self.t) if "on" in self.d else 1; p.dot(x, y, r, mix(L.bg, L.pale, .6), 1, 8, L.ink); pie(p, x, y, r - 10, self.v * q, L.hot)
        if self.v < .55: big(p, x - 110, y + 60, self.num(self.v), 170, L.ink, lin(q, .7, 1), moving=q < 1, role="number")
        else: big(p, x, y + 60, self.num(self.v), 170, on_colour(L.hot), lin(q, .7, 1), moving=q < 1, role="number")
        p.text(x, 1240, self.d.get("note", "of one"), 60, L.ink, 1, "ms", "dinsemi", role="note")
class Words(Shown):
    """huge words: a year, a question mark, two or three words"""
    def make(self): self.t = self.on(self.d, "the words"); self.L = self.d["text"].split("\n"); self.z = min(fit(l, 880, 440, "din") for l in self.L); self.z = min(self.z, 780 / len(self.L))
    def draw(self, p, t, L):
        a = show(t, self.t - .1) if "on" in self.d else 1
        if a < .02: big(p, 510, 960, "?", 400, L.pale, role="riddle")
        z = self.z; y = 860 - (len(self.L) - 1) * z * .5 + z * .35 - (20 if self.d.get("note") else 0)
        for i, l in enumerate(self.L): big(p, 510, y + i * z, l, z * mix(.9, 1, a), L.hot if self.d.get("hero") else L.ink, a, role="words")
        if self.d.get("note"):
            for i, l in enumerate(lines_of(self.d["note"], 60, 860, "dinsemi")[:3]): p.text(510, y + (len(self.L) - 1) * z + 110 + 70 * i, l, 60, L.ink, 1, "ms", "dinsemi", role="note")
        p.box(60, 1200, 60 + 900 * lin(t, self.a, self.b), 1212, L.pale, r=6)
KINDS = {"number": Number, "hundred": Hundred, "columns": Columns, "line": Line, "race": Race, "times": Times, "part": Part, "words": Words}

class Story:
    def __init__(self, story, clock, table):
        self.d = story if isinstance(story, dict) else json.load(open(story, encoding="utf-8")); self.clock = clock if isinstance(clock, Clock) else Clock(clock); self.T = table if isinstance(table, Table) else Table(table)
        F, self.beats = [], []; B = self.d.get("beats") or []; self.end = self.clock.end + self.d.get("hold", 2.2)
        if not B: raise Fault("story.json has no beats")
        for i, b in enumerate(B, 1):                                       # when each begins
            try:
                ln = b.get("line")
                if not isinstance(ln, int) or not 1 <= ln <= len(self.clock.lines): raise Fault(f"\"line\" must be a sentence line of the script, 1 to {len(self.clock.lines)}")
                b["_a"] = 0.0 if i == 1 else (self.clock.at(b["from"], ln, b.get("nth")) if b.get("from") else self.clock.line(ln)[0]) - .15
                if i > 1 and b["_a"] < self.beats[-1]["_a"] + .8 if self.beats else False: raise Fault(f"begins at {b['_a']:.1f} s, less than 0.8 s after the beat before it ({self.beats[-1]['_a']:.1f} s)")
                self.beats.append(b)
            except (Fault, KeyError) as e: F.append(f"beat {i}: {e.args[0]}")
        if F: raise Fault("\n".join(F))
        for i, b in enumerate(self.beats): b["_b"] = self.beats[i + 1]["_a"] if i + 1 < len(self.beats) else self.end
        for i, b in enumerate(self.beats):                                 # what is on it; "same" goes on with the picture before
            pic = b.get("picture")
            if pic == "same": b["_p"] = self.beats[i - 1].get("_p") if i else None; F += [] if i else ["beat 1: there is no picture before it"]; continue
            j = i + 1
            while j < len(self.beats) and self.beats[j].get("picture") == "same": j += 1
            try:
                if not isinstance(pic, dict) or pic.get("kind") not in KINDS: raise Fault(f"\"picture\" needs a kind: {', '.join(KINDS)} (or \"same\")")
                b["_p"] = KINDS[pic["kind"]](self, pic, b["_a"], self.beats[j - 1]["_b"])
            except KeyError as e: F.append(f"beat {i + 1}: '{pic.get('kind')}' lacks or does not know {e.args[0]!r}")
            except (Fault, ValueError, TypeError, AttributeError) as e: F.append(f"beat {i + 1}: {e}")
        for i, b in enumerate(self.beats, 1):
            if b.get("paper", "night") not in PAPERS: F.append(f"beat {i}: there is no paper '{b['paper']}': {', '.join(PAPERS)}")
            t = b.get("title", ""); L = t.split("\n") if "\n" in t else lines_of(t, 88, 898, "din")
            if len(L) > 2 or any(wide(l.replace("*", ""), 74, "din") > 900 for l in L): F.append(f"beat {i}: the title '{t}' is too long: two lines of about 24 letters")
            b["_t"] = L; b["_z"] = min([fit(l.replace("*", ""), 898, 90 if len(L) > 1 else 120, "din") for l in L] or [90])
        f = self.d.get("foot")
        try: self.foot = None if not f else ("strip", f["strip"], self.series(f["strip"])) if "strip" in f else ("people", f["people"], [self.ref(q["value"]) if isinstance(q, dict) else self.ref(q) for q in ([f["people"]] if not isinstance(f["people"], list) else f["people"])])
        except (Fault, KeyError) as e: F.append(f"foot: {e}")
        if F: raise Fault("\n".join(F))
        self.L = NS(**{**vars(PAPERS["night"])}); self.subs = Subs(self.clock, PAPERS["night"], y=1448, size=64, room=898)
    # ---- references
    def series(self, i):
        if i not in self.T.d.get("series", {}): raise Fault(f"numbers.json has no series '{i}' (there is: {', '.join(self.T.d.get('series', {}))})")
        return self.T.series(i)
    def ref(self, r):
        """"nor.2025" or "fact.asked" -> the number"""
        if not isinstance(r, str) or "." not in r: raise Fault(f"{r!r} is not a reference: write \"series.year\" or \"fact.name\"; a number is never typed")
        a, b = r.split(".", 1)
        if a == "fact":
            if b not in self.T.d.get("facts", {}): raise Fault(f"numbers.json has no fact '{b}' (there is: {', '.join(self.T.d.get('facts', {})) or 'none'})")
            return self.T.fact(b)
        P = dict(self.series(a))
        try: return P[float(b)]
        except (KeyError, ValueError): raise Fault(f"the series '{a}' has no year {b} (it has: {', '.join(f'{x:g}' for x in P)})") from None
    def show(self, v, digits=None):
        k = self.d.get("divide", 1); v = v / k
        if digits is None: digits = 0 if abs(v - round(v)) < 1e-6 or abs(v) >= 20 or abs(v) >= 1 and abs(v - round(v)) < .05 else 1      # 9.04 is said and shown as 9
        if digits == 1 and 0 < v < .05: return "<0.1"
        s = say(v, digits); w, _, f = s.partition("."); return f"{int(w):,}" + (f".{f}" if f else "")
    def when(self, phrase, a, b, line=None, nth=None, what=""):
        """the second of a word inside the time the picture is on the screen"""
        want = [norm(w) for w in phrase.split()]; W_ = [(w, i) for i, l in enumerate(self.clock.lines, 1) if line in (None, i) for w in l["words"]]
        H = [W_[i][0]["s"] for i in range(len(W_) - len(want) + 1) if [norm(w["w"]) for w, _ in W_[i:i + len(want)]] == want]; I = [s for s in H if a - .2 <= s <= b + .1]
        if not I: raise Fault(f"\"on\": '{phrase}' ({what}) is not said while this picture stands ({a:.1f} to {b:.1f} s)" + (f"; it is said at {', '.join(f'{s:.1f}' for s in H)} s" if H else "; it is not said at all: copy the words exactly from the script"))
        if len(I) > 1 and nth is None: raise Fault(f"\"on\": '{phrase}' is said {len(I)} times here: say \"line\" or \"nth\"")
        return max(I[(nth or 1) - 1], a)
    # ---- one picture of the film
    def scene(self, p, t, b):
        L = PAPERS[b.get("paper", "night")]; wear(L); p.bg = L.bg; p.box(-2, -2, W + 2, H + 2, L.bg); ground(p, L)      # the ground first: names of bars stand on it
        b["_p"].draw(p, t, L)
        for i, l in enumerate(b["_t"]):
            x = 60; y = (270 if len(b["_t"]) > 1 else 300) + i * b["_z"] * 1.1; n = len(p.log); z = b["_z"]
            for k, q in enumerate(l.split("*")):
                if q: p.text(x, y, q, z, L.hot if k % 2 else L.ink, 1, "ls", "din"); x += wide(q, z, "din")
            T = [k for k in p.log[n:] if k["kind"] == "text"]; del p.log[n:]
            if T: p.log.append({"kind": "text", "s": l.replace("*", ""), "box": (60, min(k["box"][1] for k in T), x, max(k["box"][3] for k in T)), "size": z, "a": 1, "c": L.ink, "role": "head"})
        for x in p.log:                                                    # names of the chart that lie on the ground are allowed there
            if x.get("role") in ("name", "axis"): x.setdefault("free", False)
    def lower(self, p, t, b):
        L = PAPERS[b.get("paper", "night")]; s = b.get("source") or self.d.get("source", "")
        if s: p.text(60, 1532, s, fit(s, 960, 36, "dinsemi", 34), L.g_soft, 1, "ls", "dinsemi", role="source")
        if self.foot and self.foot[0] == "strip":
            P = self.foot[2]; m = max(v for _, v in P); a, z = P[0][0], P[-1][0]; n = len(P); y = getattr(b["_p"], "year", None); now = y(t) if y else None; w = min((q[0] - r[0] for r, q in zip(P, P[1:])), default=1) / max(1e-9, z - a); w = 900 * w / (1 + w); X = lambda x: 60 + (900 - w) * (x - a) / max(1e-9, z - a)      # years at their true distance
            n_ = f"{self.T.name(self.foot[1])}, {P[0][0]:.0f} to {P[-1][0]:.0f}"; p.text(60, 1610, n_, 36, L.g_soft, 1, "ls", "dinsemi", role="foot", free=True)
            for k, (x, v) in enumerate(P): p.box(X(x) + min(2, w * .1), 1880 - max(4, 225 * v / m), X(x) + w - min(2, w * .1), 1880, mix(L.ground, L.g_hot, .85 if now is not None and x <= now + .01 else .28), r=4)
        elif self.foot:
            c = [q for q in self.foot[2] ]; v = c[min(len(c) - 1, self.beats.index(b))]; crowd(p, NS(bg=L.ground, pale=mix(L.ground, L.g_soft, .35), hot=L.g_hot), v, 1580, 1890, "person", 25)
    def draw(self, p, t):
        i = max([k for k, b in enumerate(self.beats) if t >= b["_a"]] or [0]); b = self.beats[i]; old = self.beats[i - 1] if i else None; q = ease(t, b["_a"], b["_a"] + .4)
        if old and q < 1 and (old["_p"] is not b["_p"] or old.get("paper") != b.get("paper")):       # the new poster comes up over the old one
            n = Pic(t, dry=p.dry); self.scene(p, t, old); self.scene(n, t, b); y = round(mix(GROUND + 70, 0, q)); p.log = [x for x in p.log if x["box"][3] < y] + [x for x in n.log if x["box"][1] > y]; p.rows += n.rows
            if not p.dry: p.im.paste(n.im.crop((0, y * S, W * S, H * S)), (0, y * S)); p.box(-2, y - 5, W + 2, y, PAPERS[b.get("paper", "night")].hot)
        else: self.scene(p, t, b)
        self.lower(p, t, b); self.subs.L = PAPERS[b.get("paper", "night")]; self.subs.draw(p, t)
    # ---- what code can say about it
    def check(self, allow=()):
        F = CHECK.check(self.draw, self.end, self.T, allow=[a for a in [*allow, *self.d.get("allow", [])] if "%" not in str(a)], every=3)
        main = self.d.get("hero")                                          # one colour, one meaning
        for i, b in enumerate(self.beats, 1):
            d = b.get("picture"); own = [] if not main or not isinstance(d, dict) else [d["hero"]] if d["kind"] in ("line", "race") else [q["value"] for q in d["bars"] if q.get("hero")] if d["kind"] == "columns" else [d["value"]] if d["kind"] == "number" and d.get("hero", True) else [q["value"] for q in d["steps"]] if d["kind"] == "hundred" else []
            F += [f"{b['_a']:.1f} s: beat {i} gives the strong colour to '{q}', but it belongs to '{main}': use \"rival\": true for the bar, or \"hero\": false for the number" for q in own if q.split(".")[0] != main]
        for i, b in enumerate(self.beats, 1):                              # digits in titles: in the table or explained
            if b["_b"] - b["_a"] > 7.5 and not [1 for q, _ in b["_p"].moves if b["_a"] + 1 < q < b["_b"]]: F.append(f"{b['_a']:.1f}-{b['_b']:.1f} s: beat {i} stands for {b['_b'] - b['_a']:.1f} s and nothing in it moves on a word: split it or give it an \"on\"")
        for n, l in enumerate(self.clock.lines, 1):                        # a title that stands on while the voice has gone on
            if n > 1 and not any(b["line"] == n for b in self.beats): b = [q for q in self.beats if q["_a"] <= l["s"]][-1]; F.append(f"{l['s']:.1f} s: line {n} has no beat of its own: the title '{b.get('title', '')}' still stands over it. Is it true there? Else a beat with \"picture\": \"same\" and a new title")
        for n, l in enumerate(self.clock.lines, 1):                        # every number that is said stands on the screen within a second of its word
            k = 0
            for words, v in spoken(l["text"]):
                if v < 3 or v in (100, 1000): continue
                first = norm(words.split()[0]); j = next((j for j in range(k, len(l["words"])) if norm(l["words"][j]["w"]).startswith(first)), None)
                if j is None: continue
                k = j + 1; t = l["words"][j]["s"]; seen = []
                if v < 1000 and any(norm(w["w"]) in ("year", "years", "times", "days", "months") for w in l["words"][j + 1:j + 1 + max(1, len(words.split()))]): continue      # a span of time is worked out, not shown
                for u in (t + .1, t + .6, t + 1.1): p = Pic(u, dry=True); self.draw(p, u); seen += [float(q.replace(",", "")) for x in p.log if x["kind"] == "text" and x.get("role") != "sub" and x["a"] > .5 for q in re.findall(r"\d[\d,]*\.?\d*", x["s"]) if q.replace(",", "")]
                if not any(abs(q - v) <= max(.55, v * .03 if v > 2200 else 0) for q in seen): F.append(f"{t:.1f} s: the voice says '{words}' (line {n}) and {v:g} is not on the screen within a second")
        keep = [None, 0]; t = 0.0
        while t < self.end - 2.6:
            p = Pic(t, dry=True); self.draw(p, t); g = str([(x.get("s"), [round(q / 3) for q in x["box"]]) for x in p.log if x.get("role") != "sub" and x["kind"] != "sub"]) + str([(round(a / 3), round(b / 3)) for a, b in p.rows[:40]])
            if g != keep[0]:
                if t - keep[1] > 4 and keep[0]: F.append(f"{keep[1]:.1f}-{t:.1f} s: nothing changes for {t - keep[1]:.1f} s")
                keep = [g, t]
            t += .2
        return F
def ground(p, L): p.box(-2, GROUND, W + 2, H + 2, L.ground)
import check as CHECK
_S = None
def _load(folder): return Story(os.path.join(folder, "story.json"), os.path.join(folder, "words.json"), os.path.join(folder, "numbers.json"))
def draw(p, t):
    global _S
    if _S is None: _S = _load(os.environ["STORY"])
    _S.draw(p, t)
def moments(S):
    """the seconds worth looking at: just after each beat's change, the middle of its largest movement, its end"""
    M = {0.0}
    for b in S.beats: M |= {round(b["_a"] + .6, 2), round(b["_b"] - .15, 2)}; M |= {round(q + d, 2) for q, _ in b["_p"].moves if b["_a"] <= q <= b["_b"] for d in (-.3, .15)}
    R = []
    for m in sorted(x for x in M if x < S.end): R += [m] if not R or m - R[-1] > .3 else []
    return R
def main(folder, do):
    sys.stdout.reconfigure(encoding="utf-8"); folder = os.path.abspath(folder); os.environ["STORY"] = folder
    try: S_ = _load(folder)
    except (Fault, KeyError, ValueError) as e: print("STORY.JSON DOES NOT WORK YET:\n" + str(e.args[0] if e.args else e)); return 1
    out_ = os.path.join(folder, "out"); os.makedirs(out_, exist_ok=True)
    F = S_.check(); print("\n".join(F) or "no fault found by code", f"\n{len(S_.beats)} beats, {S_.end:.1f} s, seconds {S_.clock.source}")
    if do == "stills":
        M = moments(S_)
        for n in range(0, len(M), 12): f = f"stills {n // 12 + 1}.png"; stills(S_.draw, M[n:n + 12], os.path.join(out_, f), 6, 300); print("out/" + f)
    if do == "film":
        v = os.path.join(folder, "voice.wav"); f = film(draw, S_.end, os.path.join(out_, "film.mp4"), v if S_.clock.source == "voice" and os.path.isfile(v) else None, procs=int(os.environ.get("PROCS", 4))); print("out/film.mp4", CHECK.still_time(f)); sheet_of(f, os.path.join(out_, "sheet.png"), 1, 8, 230); print("out/sheet.png")
    return 0
if __name__ == "__main__": sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "check"))
