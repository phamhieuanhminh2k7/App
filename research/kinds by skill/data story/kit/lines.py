"""Lines over time, drawn by a moving pen that stops at the years that matter. Needs the kit (kit.py) on the path.
    ch = Lines(Table("norway cars.json"), {"nor": ORANGE, "chn": SOFT, "wrl": GREY},      # the first one is the bright one
               first={"x": 2011, "hi": 100, "focus": None},
               steps=[(1, 1.5, {"x": 2015}), (4, 2, {"x": 2025}), (7, .5, {"focus": "nor"})],
               years=[2011, 2025], ticks=(50,), rings=[...], bands=[...], gaps=[...], guesses=[...], keep=[...])
    ch.draw(p, t)
What a step can change
    x        the year the pens stand at (x.<id>: one pen alone). A stop must be a year of the table: anything else raises.
    lo, hi   the scale. A change of hi is shown: the old scale stays as a lit sheet that shrinks or grows with its numbers.
    focus    an id: the others go dark. None: all are bright again.      a.<id>   0 = that line is not there, 1 = there
    year     0..1 the big year
Pointers (all of them: seen from second a to second b)
    rings    (a, b, id, year, text, dx, dy)      a ring round one point, its words dx, dy away from it
    bands    (a, b, year0, year1, text)          what lies outside the two years goes dark
    gaps     (a, b, id1, id2, year, words)       a bracket between two lines; the number is worked out here. words: "points apart"
    guesses  (a, b, id, year)                    the pen waits, a question mark swings at that year. Move the pen again at b or later.
    keep     (id, year, dx, dy)                  a number that stays behind when the pen has gone on
Honest by itself: years lie to scale; between two years that do not follow each other the line is DASHED, every known year has a
dot, and no number is shown on the way; a number that stands is the table's, a number that runs is the height of the dot."""
from kit import *

def show_number(v, unit="%"): return "<0.1" + unit if 0 < v < .05 else (f"{v:.0f}" if abs(v) >= 9.95 or abs(v) >= 1 and abs(v - round(v)) < .05 else f"{v:.1f}") + unit
def off_the_source(full, chosen):
    """how far a line through only the chosen years lies from the full series: (the largest error, its year). Ask this before leaving years out."""
    full = dict(full); c = sorted(chosen); worst = (0, None)
    for a, b in zip(c, c[1:]):
        for x, v in full.items():
            if a < x < b: worst = max(worst, (abs(full[a] + (full[b] - full[a]) * (x - a) / (b - a) - v), x), key=lambda q: q[0])
    return worst

class Lines:
    def __init__(self, table, colours, first, steps, box=(160, 620, 745, 1210), years=(), ticks=(50, 100), rings=(), bands=(), gaps=(), guesses=(), keep=(),
                 span=None, year_at=(60, 566, 160, "ls"), dim=.28, unit="%", sizes=(92, 46), step=1):
        self.T, self.ids, self.col, self.box, self.years, self.ticks = table, list(colours), colours, box, years, ticks
        self.rings, self.bands, self.gaps, self.guesses, self.keep = rings, bands, gaps, guesses, keep
        self.year_at, self.unit, self.sizes, self.step, self.main = year_at, unit, sizes, step, self.ids[0]
        self.P = {i: table.series(i) for i in self.ids}; xs = [x for P in self.P.values() for x, _ in P]; self.span = span or (min(xs), max(xs))
        def wide_step(d):
            o = {}
            for k, v in d.items():
                if k == "x": o.update({"x." + i: v for i in self.ids if "x." + i not in d})
                elif k == "focus": o.update({"f." + i: 1.0 if v in (None, i) else dim for i in self.ids})
                else: o[k] = v
            for k, v in o.items():
                if k.startswith("x.") and v not in dict(self.P[k[2:]]): raise ValueError(f"{k[2:]}: the pen cannot stop at {v}, the table has no number there")
            return o
        base = {**{"a." + i: 1.0 for i in self.ids}, **{"f." + i: 1.0 for i in self.ids}, "lo": 0, "hi": 100, "year": 1.0}
        self.first = {**base, **wide_step(first)}; self.steps = sorted([(a, o, wide_step(n)) for a, o, n in steps], key=lambda s: s[0]); self.track = Track(self.first, self.steps)
        for i in self.ids:
            if self.first["x." + i] not in dict(self.P[i]): raise ValueError(i)
        for a_, b_, i, x in guesses:
            if any(a_ < s + o and s < b_ - .01 for s, o, n in self.steps if "x." + i in n): raise ValueError("the pen moves while the viewer is asked to guess")
        self.scales = []; hi = self.first["hi"]                                                 # (begin, over, old hi, new hi)
        for a, o, n in self.steps:
            if "hi" in n and n["hi"] != hi: self.scales.append((a, o, hi, n["hi"])); hi = n["hi"]
        self._orders()
    # ---- places
    def X(self, x): a, b = self.span; return self.box[0] + (self.box[2] - self.box[0]) * (x - a) / (b - a)
    def Y(self, y, v): return self.box[3] - (self.box[3] - self.box[1]) * (y - v["lo"]) / (v["hi"] - v["lo"])
    def gap_at(self, i, x):
        """is x on the way between two known years that do not follow each other?"""
        for (a, _), (b, _) in zip(self.P[i], self.P[i][1:]):
            if a < x < b: return b - a > self.step
        return False
    def there(self, v): return [i for i in self.ids if v["a." + i] > .02]
    # ---- the names at the pens: never over each other, also when lines cross
    def _tall(self, i): return self.sizes[0] * 1.42 if i == self.main else self.sizes[1] * 1.22
    def _orders(self):
        """who is above whom at every picture, and when two change places. Worked out once from the steps, so any second can be drawn alone."""
        n = round((max([a + o for a, o, _ in self.steps] + [0]) + 1) * FPS); self.order, self.swaps = [], {}; prev = []
        for k in range(n + 1):
            v = self.track.at(k / FPS); y = {i: self.Y(self.T.value(i, v["x." + i]), v) for i in self.there(v)}
            now = [i for i in prev if i in y] + [i for i in y if i not in prev]
            if not prev: now.sort(key=y.get)
            for _ in now:                                                                      # change places only when clearly past each other
                for j in range(len(now) - 1):
                    a, b = now[j], now[j + 1]
                    if y[a] > y[b] + (4 if a in prev and b in prev else 0):
                        now[j], now[j + 1] = b, a
                        if a in prev and b in prev: self.swaps.setdefault(max(a, b, key=self.ids.index), []).append(k / FPS)      # the less important one steps out
            self.order.append(now); prev = now
    def _places(self, t):
        v = self.track.at(t); ids = [i for i in self.order[int(clamp(round(t * FPS), 0, len(self.order) - 1))] if v["a." + i] > .02]
        res = {}; groups = []
        for i in ids:                                                                          # pens that stand far apart do not disturb each other
            g = next((g for g in groups if any(abs(self.X(v["x." + i]) - self.X(v["x." + j])) < 240 for j in g)), None)
            g.append(i) if g else groups.append([i])
        for g in groups:
            h = [self._tall(i) for i in g]; o = [0]
            for a, b in zip(h, h[1:]): o.append(o[-1] + (a + b) / 2)
            B = [[self.Y(self.T.value(i, v["x." + i]), v) - k, 9 if i == self.main else 1, 1] for i, k in zip(g, o)]; Q = []
            for b in B:                                                                        # push apart as little as possible, the bright one least
                Q.append(b)
                while len(Q) > 1 and Q[-2][0] > Q[-1][0]: b2, b1 = Q.pop(), Q.pop(); w = b1[1] + b2[1]; Q.append([(b1[0] * b1[1] + b2[0] * b2[1]) / w, w, b1[2] + b2[2]])
            z = [q[0] for q in Q for _ in range(q[2])]; low = self.box[3] - 6 - h[-1] / 2 - o[-1]
            for i, k, c in zip(g, o, z): res[i] = min(c, low) + k
        return res
    def places(self, t):
        R = [self._places(max(0, t + d / FPS)) for d in range(-4, 5)]; return {i: sum(r.get(i, R[4][i]) for r in R) / 9 for i in R[4]}
    def _seen(self, i, t):
        """a name goes out for a moment while it changes places"""
        return min([1.0] + [lin(abs(t - s), .17, .36) for s in self.swaps.get(i, [])])
    # ---- the picture
    def _line(self, p, i, v, x_end, c, w):
        P = [(x, y) for x, y in self.P[i] if x <= x_end]; at = lambda x, y: (self.X(x), self.Y(y, v))
        if x_end > P[-1][0]: P.append((x_end, self.T.value(i, x_end)))
        known = {x for x, _ in self.P[i]}; run = [P[0]]; full = [x for x, _ in self.P[i]]
        def flush():
            if len(run) > 1: p.line([at(*q) for q in run], c, w)
        for a, b in zip(P, P[1:]):
            nxt = next(x for x in full if x > a[0])
            if nxt - a[0] > self.step:
                flush(); run = [b]; A, Z = at(*a), at(nxt, self.T.value(i, nxt)); L = math.dist(A, Z); far = L * (b[0] - a[0]) / (nxt - a[0]); n = max(1, round(L / 30)); u = L / n; k = 0      # dashes that fit the way exactly, and stand still while the pen moves
                while k * u < far: p.line([mix(A, Z, (k * u + u * .24) / L), mix(A, Z, min(far, k * u + u * .76) / L)], c, w * .72) if k * u + u * .24 < far else None; k += 1
            else: run.append(b)
        flush()
        if any(b - a > self.step for a, b in zip(full, full[1:])):
            for x, y in P:
                if x in known: p.dot(*at(x, y), w * .95, c)
    def draw(self, p, t):
        v = self.track.at(t); x0, y0, x1, y1 = self.box; bg = p.bg; Yv = lambda y: self.Y(y, v); ids = self.there(v)
        pens = {i: v["x." + i] for i in ids}; val = {i: self.T.value(i, pens[i]) for i in ids}; now = max(pens.values()) if pens else self.span[0]
        before, after = self.track.at(max(0, t - .04)), self.track.at(t + .04)
        speed = {i: abs(self.X(after["x." + i]) - self.X(before["x." + i])) / .08 for i in ids}
        bands = [(show(t, a, b), u, w, s) for a, b, u, w, s in self.bands if a <= t < b]; guess = next((g for g in self.guesses if g[0] <= t < g[1]), None)
        # the big year
        if self.year_at and v["year"] > .02:
            X, Y_, z, an = self.year_at; still = max(speed.values(), default=0) < 2; p.text(X, Y_, f"{now:.0f}", z, mix(bg, INK, .34 + .3 * (1 - clamp(max(speed.values(), default=0) / 120))), v["year"], an, "black", role="year", moving=not still)
        # the old scale, lit, while the scale changes
        for a, o, h0, h1 in self.scales:
            k = show(t, a - .45, a + o + 1.1, .4, .6)
            if a - .45 <= t < a + o + 1.1:
                q = min(h0, h1) if h0 < h1 else h1; top = max(y0, Yv(q)); p.box(x0, top, x1, y1, YELLOW, .13 * k); p.line([(x0, top), (x1, top)], mix(bg, YELLOW, k), 5)
                p.text(x0 - 14, clamp(top, y0, y1 - 62), f"{q:g}{self.unit}", 40, YELLOW, k, "rm", "bold", role="scale")
        # the lines across: each keeps its number through a change of scale
        top_step = max(self.ticks)
        for q in sorted({0, *self.ticks}):
            y = Yv(q); room = min([abs(Yv(q) - Yv(r)) for r in {0, *self.ticks} if r > q] + [abs(Yv(0) - Yv(q)) if q else 999]); a = 1 if q == 0 else lin(room, 62, 110) * lin(y, y0 - 28, y0 - 2)
            if q and any(abs(q - (min(h0, h1))) < 1e-9 and a_ - .45 <= t < a_ + o + 1.1 for a_, o, h0, h1 in self.scales): a = 0
            if a > .02: p.line([(x0, y), (x1, y)], mix(bg, GRID if q else SOFT, a), 3 if q else 4); p.text(x0 - 14, y, f"{q:g}{self.unit}", 38, SOFT, a, "rm", role="axis")
        for x in sorted({x for i in self.ids for x, _ in self.P[i]}): p.line([(self.X(x), y1 + 4), (self.X(x), y1 + (18 if x in self.years else 11))], mix(bg, SOFT, .9 if x <= now + .01 else .35), 4)
        used = []
        for x in sorted(self.years, key=lambda x: x not in (min(self.years), max(self.years))):      # the first and the last always; one that has no room keeps only its mark
            if any(abs(self.X(x) - u) < 112 for u in used): continue
            used.append(self.X(x)); p.text(self.X(x), y1 + 62, f"{x:.0f}", 42, INK if abs(x - now) < .5 else SOFT, 1, "ms", role="axis")
        # the lines
        col = {i: mix(bg, self.col[i], v["a." + i] * v["f." + i]) for i in ids}
        if self.main in ids and v["lo"] == 0:
            P = [(self.X(x), Yv(y)) for x, y in self.P[self.main] if x <= pens[self.main]] + [(self.X(pens[self.main]), Yv(val[self.main]))]
            if len(P) > 1: p.area(P + [(P[-1][0], y1), (P[0][0], y1)], self.col[self.main], .10 * v["a." + self.main] * v["f." + self.main])
        for i in reversed(ids): self._line(p, i, v, pens[i], col[i], 13 if i == self.main else 8)
        # the band: outside it is dark
        for k, u, w, s in bands:
            a, b = self.X(u), self.X(w); p.box(x0 - 6, y0 - 10, a, y1 - 3, bg, .74 * k); p.box(b, y0 - 10, x1 + 20, y1 - 3, bg, .74 * k)
            for x in (a, b): p.line([(x, y0 - 10), (x, y1)], mix(bg, INK, .75 * k), 4)
            p.box(a, y1 + 2, b, y1 + 12, INK, k, 4)
            z = 52; r = clamp((a + b) / 2, x0 + wide(s, z, "bold") / 2, 960 - wide(s, z, "bold") / 2); p.text(r, y0 - 32, s, z, INK, k, "ms", "bold", halo=6, role="band")
        # what stays behind
        for i, x, dx, dy in self.keep:
            if i in ids: a = lin(self.X(pens[i]) - self.X(x), 90, 150) * v["a." + i] * v["f." + i] * min([1] + [1 - .7 * k for k, u, w, _ in bands if not u <= x <= w]); y = dict(self.P[i])[x]; X, Y_ = self.X(x), Yv(y); p.dot(X, Y_, 12 * min(1, a * 1.2), col[i], 1 if a > .02 else 0, 4); p.text(X + dx, Y_ + dy, show_number(y, self.unit), 50, mix(bg, self.col[i], a), a, "ms", "bold", halo=6, role="kept")
        # the guess: the pen waits, a question mark swings at the end
        lift = max([out(t, a, a + .4) * (1 - ease(t, b, b + .7)) for a, b, i, _ in self.guesses if i == self.main] + [0])      # the name makes room and comes back with the pen
        if guess:
            a, b, i, x = guess; k = show(t, a, b, .4, .25); u = t - a; hx, hy = self.X(pens[i]), Yv(val[i]); sway = math.sin(u * 2.1) * lin(u, .2, .9); mid = (y0 + y1) / 2; ey = mix(mid, y1 - 60 if sway > 0 else y0 + 60, abs(sway)); ex = self.X(x)
            p.box(hx + 22, y0, ex + 62, y1 - 3, INK, .06 * k, 18); p.dashed(mix((hx, hy), (ex, ey), .09), mix((hx, hy), (ex, ey), .84), mix(bg, INK, .8 * k), 7, 1, 20, 18)
            p.dot(ex, ey, 56 * out(t, a, a + .4), INK, k); p.text(ex, ey + 2, "?", 84, bg, k, "mm", "black", role="guess")
            p.box(hx + 22, y1 - 14, mix(ex + 62, hx + 22, lin(t, a + .3, b)), y1 - 4, YELLOW, k, 5)                                    # the time left to guess
        # pens and names
        place = self.places(t)
        for i in reversed(ids):
            hx, hy, big, f = self.X(pens[i]), Yv(val[i]), i == self.main, v["a." + i] * v["f." + i]; far = min(abs(self.X(x) - hx) for x, _ in self.P[i]); moving = far > .01 or speed[i] > 2
            p.dot(hx, hy, 21 if big else 13, col[i], 1, 5, what="head", id=i, at_y=hy)
            if big: p.dot(hx, hy, 9, mix(bg, INK, f), 1)
            a = self._seen(i, t); near = min(self.P[i], key=lambda q: abs(q[0] - pens[i])); in_gap = any(b[0] - c[0] > self.step for c, b in zip(self.P[i], self.P[i][1:]))      # a series with holes shows its number only where the pen rests
            num = show_number(near[1] if in_gap or not moving else val[i], self.unit); run = lin(speed[i], 10, 90); na = (1 - run) * (1 - lin(far, .7, 2)) if in_gap else 1 - .4 * run      # a running number is paler than one that stands
            lx, y = hx + (36 if big else 28), place[i]; ink = mix(bg, mix(self.col[i], INK, 0 if big else .35), max(f, .42) if f > .1 else f); nm = self.T.name(i)
            if big:
                Z, z = self.sizes; lx, y = mix(lx, hx - wide(num, Z, "black") / 2, lift), mix(y, hy - 116, lift)
                p.text(lx, y + 14, num, Z, ink, a * (lin(na, .55, 1) if in_gap else na), "ls", "black", halo=7, moving=moving, role="value", id=i)
                p.text(lx + 3, y + mix(16, 58, lin(na, 0, .5)) if in_gap else y + 58, nm, z, ink, a, "ls", "bold", halo=6, role="name", id=i)
            else:
                z = self.sizes[1]; p.text(lx, y + z * .35, nm, z, ink, a, "ls", "semi", halo=6, role="name", id=i); p.text(lx + wide(nm + " ", z), y + z * .35, num, z, ink, a * na, "ls", "bold", halo=6, moving=moving, role="value", id=i)
        if self.main in ids:                                                                    # a pen under the bright pen would be hidden just where the lines meet: it comes on top, smaller
            mx, my = self.X(pens[self.main]), Yv(val[self.main])
            for i in ids[1:]:
                hx, hy = self.X(pens[i]), Yv(val[i]); k = 1 - lin(math.dist((hx, hy), (mx, my)), 22, 34)
                if k > 0: p.dot(hx, hy, 11 * k, col[i], 1, 4 * k)
        # one point ringed
        for a, b, i, x, s, dx, dy in self.rings:
            if a <= t < b: k = show(t, a, b); X, Y_ = self.X(x), Yv(dict(self.P[i])[x]); r = mix(110, 40, out(t, a, a + .45)); p.box(X - r, Y_ - r, X + r, Y_ + r, None, k, r, INK, 7); p.text(X + dx, Y_ + dy, s, 52, INK, k, "ms", "bold", halo=8, role="ring")
        # the bracket between two lines
        for a, b, i, j, x, s in self.gaps:
            if not a <= t < b: continue
            u, w = dict(self.P[i])[x], dict(self.P[j])[x]; shown = [float(show_number(q, "")) for q in (u, w)]; d = abs(u - w); n = f"{d:.0f}"
            if abs(abs(shown[0] - shown[1]) - float(n)) > .051: raise ValueError(f"the numbers on the screen, {shown}, do not give {n}: choose another year or other words")
            k = show(t, a, b); g = ease(t, a, a + .5); X = self.X(x); ya, yb = sorted((Yv(u), Yv(w))); ya, yb = ya + 30, yb - 24; m = (ya + yb) / 2; ya, yb = mix(m, ya, g), mix(m, yb, g); c = mix(bg, YELLOW, k)
            p.line([(X - 22, ya), (X, ya), (X, yb), (X - 22, yb)], c, 7); p.text(X - 34, m + 4, n, 100, YELLOW, k, "rs", "black", halo=6, role="gap"); [p.text(X - 36, m + 50 + 44 * q, l, 42, YELLOW, k, "rs", "bold", halo=6, role="gap") for q, l in enumerate(s.split())]
