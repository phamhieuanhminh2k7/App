"""Three kinds of bars, each drawn for any second: Race (lying, change places), Columns (few, standing, states, ghosts), Stack (how many times larger).
    from bars import *
    race = Race(T, ["chn", "usa"], "chn", 1990, [(4, 3, {"year": 2006}), ...]); race.draw(p, t)
All bars begin at zero. A number stands beside a bar only while that bar rests."""
from kit import *
DARK = (30, 22, 18)
def rest(t, spans, gone=.15, into=.25):
    """1 while nothing in spans [(from, to)] moves, 0 while it does: for the numbers"""
    a = 1.0
    for x, y in spans: a = min(a, 1 - lin(t, x - gone, x) if t < y else lin(t, y, y + into))
    return a

class Race:
    """steps: (second, over, {"year": 2006}). Between the table's years the bar only travels (straight line), and no number is shown.
    The scale never changes: `most` (default: the largest value of all years) fills `length` points."""
    def __init__(self, table, ids, hero, year, steps, start=.2, box=(60, 430, 960, 1310), length=750, most=None, unit=1e9, fmt="{:.1f}", names=None, name=42, value=62, year_size=210, year_at=None, swap=.55, colour=ORANGE, other=GREY, rival=None):
        self.rival = rival                                                   # the one bar the hero is held against: a lighter grey
        self.T, self.ids, self.hero, self.box, self.unit, self.fmt, self.start, self.colour, self.other = table, list(ids), hero, box, unit, fmt, start, colour, other
        self.names = {i: (names or {}).get(i) or table.name(i) for i in ids}; self.name, self.value, self.year_size = name, value, year_size
        self.year_at = year_at or (box[2], box[3] - 90); self.tr = Track({"year": year}, steps); self.steps = self.tr.steps; self.first = year
        self.most = most or max(v for i in ids for _, v in table.series(i)); self.k = length / self.most; self.pitch = (box[3] - box[1]) / len(ids)
        self.known = sorted({x for i in ids for x, _ in table.series(i)}); self.swaps = []
        for y in [year] + [s[2]["year"] for s in self.steps]:
            if y not in self.known: raise ValueError(f"the table has no year {y}: a stop needs a real number")
        for at, long, _ in self.steps:                                       # where two bars become equally long, they change places
            n = max(2, round(long * 120)); ts = [at + long * i / n for i in range(n + 1)]; V = [self.values(x) for x in ts]; d = min(swap, long)
            for a in range(len(ids)):
                for b in range(a + 1, len(ids)):
                    i, j = ids[a], ids[b]; s = [(v[i], i) > (v[j], j) for v in V]
                    for q in range(n):
                        if s[q] != s[q + 1]: m = clamp(ts[q], at + d / 2, at + long - d / 2); up, down = (i, j) if s[q + 1] else (j, i); self.swaps.append((m - d / 2, m + d / 2, up, down))
        o = sorted(ids, key=lambda i: (-self.values(0)[i], i)); self.rank0 = {i: float(k) for k, i in enumerate(o)}
    def values(self, t): y = self.tr.at(t)["year"]; return {i: self.T.value(i, y) for i in self.ids}
    def ranks(self, t):
        r = dict(self.rank0)
        for a, b, up, down in self.swaps: q = ease(t, a, b); r[up] -= q; r[down] += q
        return r
    def draw(self, p, t):
        x0, y0, _, _ = self.box; V, R = self.values(t), self.ranks(t); spans = [(a, a + o) for a, o, _ in self.steps]; still = rest(t, spans); h = self.pitch
        self._year(p, t, still); order = sorted(self.ids, key=lambda i: (i == self.hero, V[i])); thick = h * .47
        for n, i in enumerate(order):                                         # the hero is drawn last: it passes in front
            g = out(t, self.start + self.rank0[i] * .07, self.start + self.rank0[i] * .07 + .7); y = y0 + R[i] * h; L = V[i] * self.k * g
            near_ = min([abs(R[i] - R[j]) for j in order[n + 1:]] or [9]); free = min(.98, (self.name * 1.36 + thick + 5) / h); see = lin(near_, free - .1, free) * lin(g, .1, .6)      # who is passed loses its letters until it is free again
            yb = y + self.name * 1.36; c = self.colour if i == self.hero else SOFT if i == self.rival else self.other
            p.box(x0 - 6, yb - 5, x0 + L + 5, yb + thick + 5, p.bg, r=9)
            p.box(x0, yb, x0 + L, yb + thick, c, r=6, what="bar", group="race", id=i, value=V[i] * g, lying=True)
            hero = i == self.hero; p.box(x0 - 6, y, x0 + wide(self.names[i], self.name, "bold") + 10, yb, p.bg, see); p.text(x0, y + self.name * .98, self.names[i], self.name, INK if hero else SOFT, see, weight="bold" if hero else "semi")
            if g > .99: p.text(x0 + L + 16, yb + thick / 2 + self.value * .35, self.fmt.format(V[i] / self.unit), self.value, INK if hero else SOFT, see * still, weight="black" if hero else "bold")
    def _year(self, p, t, still):
        """the large year: the old one goes, the new one comes pale, and is bright once the bars stand. Below it all years at their true distance"""
        x, y = self.year_at; cur, to, a = self.first, None, show(t, self.start)
        for at, long, new in self.steps:
            if t >= at + long * .55: cur, to = new["year"], (at, long)
            elif t >= at: a *= 1 - lin(t, at + long * .3, at + long * .5)
        if to: a *= lin(t, to[0] + to[1] * .55, to[0] + to[1] * .8)
        p.text(x, y, f"{cur:.0f}", self.year_size, mix(GREY, INK, still), a, anchor="rs", weight="black", role="year")
        xa, xb, ya = x - 470, x - 14, y + 48; X = lambda q: xa + (xb - xa) * (q - self.known[0]) / (self.known[-1] - self.known[0]); now = self.tr.at(t)["year"]; b = show(t, self.start)
        p.line([(xa, ya), (xb, ya)], GRID, 6, b); p.line([(xa, ya), (X(now), ya)], SOFT, 6, b)
        for q in self.known: p.dot(X(q), ya, 7, SOFT if q <= now + .01 else GRID, b)
        p.dot(X(now), ya, 13, INK, b, ring=5)

class Columns:
    """Few standing bars. groups: [(id, name)]; first: {id: value}; steps: (second, over, {id: value, "scale": points per unit}).
    ghost = (second, word): what stood at that second stays behind as a dashed outline, once its bar has left it.
    start: a second, or {id: second} to let the bars come one by one. The grid lines carry no numbers: they only show that the scale moves.
    A bar may grow out of the top of the picture; a later step of "scale" shows it whole, and the grid lines move with it."""
    def __init__(self, groups, first, steps, hero, scale, ghost=None, start=.2, base=1240, x=(60, 960), gap=48, fmt=None, value=120, name=42, grid=(20, 40, 60, 80), grid_from=None, grid_top=390, colour=ORANGE, other=GREY):
        self.grid_top = grid_top; self.groups, self.hero, self.ghost, self.start, self.base, self.x, self.gap, self.value, self.name, self.grid, self.colour, self.other = groups, hero, ghost, start, base, x, gap, value, name, grid, colour, other
        self.fmt = fmt or (lambda v: f"{v:.0f}" if v >= 1 else f"{v:.1f}"); self.tr = Track({**first, "scale": scale}, steps); self.steps = self.tr.steps
        self.grid_from = grid_from if grid_from is not None else next((s[0] - .4 for s in self.steps if "scale" in s[2]), None); self.w = (x[1] - x[0] - gap * (len(groups) - 1)) / len(groups)
    def draw(self, p, t):
        v = self.tr.at(t); k = v["scale"]; Y = lambda q: self.base - q * k; old = self.tr.at(self.ghost[0]) if self.ghost else {}
        if self.grid_from is not None:
            a = show(t, self.grid_from, into=.4)
            for q in self.grid:
                p.line([(self.x[0], Y(q)), (self.x[1], Y(q))], GRID, 3, a * lin(Y(q), self.grid_top, self.grid_top + 40))
        for n, (i, name) in enumerate(self.groups):
            x0 = self.x[0] + n * (self.w + self.gap); x1, xm = x0 + self.w, x0 + self.w / 2; s0 = self.start[i] if isinstance(self.start, dict) else self.start + n * .12; g = out(t, s0, s0 + .7); top = Y(v[i] * g); hero = i == self.hero
            p.box(x0, top, x1, self.base, self.colour if hero else self.other, what="bar", group="columns", id=i, value=v[i] * g)
            spans = [(a, a + o) for a, o, new in self.steps if i in new]; still = rest(t, spans) * lin(g, .97, 1); size = self.value * (1.15 if hero else .72); ly = top - 18
            if self.ghost and t >= self.ghost[0]:                             # from now on an old number is called old, also in a bar that has not moved yet
                G = self.ghost[0]; left, to = next(((a, new[i]) for a, o, new in self.steps if i in new and a >= G), (1e9, old[i])); gt = Y(old[i]); inside = to > old[i]; c = DARK if inside else SOFT
                if t > left:
                    a = lin(t, left, left + .3); p.dashed((x0, gt), (x1, gt), c, 5, a)
                    if not inside: [p.dashed((q, self.base), (q, gt), c, 5, a) for q in (x0 + 2, x1 - 2)]
                else: still *= 1 - lin(t, G, G + .15)
                # a bar that shrinks: its old value over the outline, the new one inside it. A bar that grows: the old value under the line in the bar
                p.text(xm, gt + 50 if inside else gt - 16, f"{self.ghost[1]} {self.fmt(old[i])}", 40, c, lin(t, G + .2, G + .45), anchor="ms", weight="bold")
                if t > left and not inside and top - gt < size * .72 + 24: ly = gt - 72      # no room inside the outline
            p.text(xm, ly, self.fmt(v[i]), size, INK, still * lin(ly - size * .72, 165, 200), anchor="ms", weight="black", halo=6)
            p.text(xm, self.base + 54, name, self.name, INK if hero else SOFT, 1, anchor="ms", weight="bold" if hero else "semi")
        p.line([(self.x[0], self.base), (self.x[1], self.base)], SOFT, 4)

class Stack:
    """How many times larger: copies of the small bar are laid on it until it is as high as the large one. The last copy is filled only as far as is true.
    at = the second the first copy comes, over = the time for all of them (the more copies, the faster)."""
    def __init__(self, big, small, names, at, over=2.0, unit=1, fmt="{:.1f}", start=.2, base=1240, x=(60, 960), gap=70, height=720, colour=ORANGE, other=GREY, copy=(74, 81, 98), value=84, name=44, times="{:.1f}"):
        self.big, self.small, self.names, self.at, self.over, self.unit, self.fmt, self.start, self.base, self.x, self.gap = big, small, names, at, over, unit, fmt, start, base, x, gap
        self.n = big / small; self.whole = math.ceil(self.n - 1e-9); self.k = height / (small * self.whole); self.w = (x[1] - x[0] - gap) / 2
        self.colour, self.other, self.copy, self.value, self.name, self.times = colour, other, copy, value, name, times
        self.each = over / max(1, self.whole - 1); self.end = at + over
    def draw(self, p, t):
        xa, xb = self.x[0], self.x[0] + self.w + self.gap; B = self.base; top = B - self.big * self.k; hs = self.small * self.k; done = 1.0
        for x, v, i, c, g in ((xa, self.big, "big", self.colour, out(t, self.start, self.start + .8)), (xb, self.small, "small", self.other, out(t, self.start + .25, self.start + .95))):
            p.box(x, B - v * self.k * g, x + self.w, B, c, what="bar", group="stack", id=i, value=v * g)
            lines = self.names[i == "small"].split("\n")
            for m, s in enumerate(lines): p.text(x + self.w / 2, B + 52 + m * 40, s, self.name if m == 0 else 36, INK if i == "big" or m == 0 else SOFT, show(t, self.start), anchor="ms", weight="bold")
            size = self.value if i == "big" else min(self.value, hs * .72); ink = DARK if i == "big" else INK; seen = lin(g, .97, 1)
            if size >= 36: p.text(x + self.w / 2, B - v * self.k + (size * 1.05 if hs > size * 1.5 or i == "big" else hs / 2 + size * .36), self.fmt.format(v / self.unit), size, ink, seen, anchor="ms", weight="black")
            else: p.text(x + self.w / 2, B - hs - 20, self.fmt.format(v / self.unit), self.value, ink, seen * (1 - lin(t, self.at - .3, self.at - .05)), anchor="ms", weight="black")
        units = 1.0                                                           # each copy slides up out of the one below it, so the stack never has a hole
        for m in range(1, self.whole):
            s = self.at + (m - 1) * self.each; q = ease(t, s, s + min(.6, self.each * .9))
            if q <= 0: break
            part = min(1, self.n - m); y0 = B - (m + part * q) * hs; y1 = B - m * hs; units = m + part * q
            p.box(xb, y0, xb + self.w, y1, self.copy, what="copy"); p.line([(xb, y1), (xb + self.w, y1)], p.bg, 4)
        rest_ = self.whole - self.n; up = 0
        if rest_ > .03:                                                      # what the last copy has too much: only its outline
            up = ease(t, self.end, self.end + .3); y = B - self.whole * hs
            for u, v in (((xb + 2, top), (xb + 2, y)), ((xb, y), (xb + self.w, y)), ((xb + self.w - 2, y), (xb + self.w - 2, top))): p.dashed(u, v, GREY, 4, lin(up, .5, 1))
        if t >= self.at:
            e = self.end + .3; rests = t > e + .4; p.dashed((xa + self.w, top), (mix(xa + self.w, xb + self.w, ease(t, self.end, e)), top), INK, 5, float(t > self.end + .05))
            s = self.times.format(self.n) + "×" if t >= e else f"{math.floor(units + .02)}×"
            p.text(xb + self.w / 2, B - (units + rest_ * up) * hs - 28, s, 100 + 60 * pop(t, e, e + .4), INK, lin(t, self.at, self.at + .2), anchor="ms", weight="black", moving=not rests, role="times")
