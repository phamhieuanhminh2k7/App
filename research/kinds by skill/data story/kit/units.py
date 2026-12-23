"""Things you can count: people, coins, dots. What is drawn is counted: every thing lies in p.log as {"kind": "unit", "what", "group", "value"}.
    from units import *
    grid  = block(20, 2, 150, 560, 80, 90, "1", ORANGE, 84) + block(40, 4, 310, 560, 80, 90, "2", SOFT, 84) + ...      a layout: who stands where (h = how tall)
    folk  = People(grid, [(3.6, 1.4, other_layout)], come=(0, 1.5)) ; folk.draw(p, t)
    coins = Coins({"bank": (510, 640, 5, "heap"), "1": (195, 1040, 6), ...}, {"bank": 100}, [(1, 1.8, {"1": 32, "2": 43, "3": 25})]) ; coins.draw(p, t); coins.numbers(p, t)
    dots  = Dots(140, 480, 82, 42.8, [(2, .5, 42), ...]) ; dots.draw(p, t)
    counted(p) -> {("coin", "1"): 84, ...} from the log ; seen_in_picture(im, box) -> how many separate bright things the finished picture has"""
from kit import *
GOLD, GOLD_RIM, FRESH, DARK = (255, 200, 62), (196, 138, 24), (255, 243, 196), (43, 49, 62)
def say(v, d=None):
    """84.0 -> '84', 0.3 -> '0.3', 9.35 -> '9.4' (Python's own f"{9.35:.1f}" gives 9.3). d = that many decimals always"""
    from decimal import Decimal, ROUND_HALF_UP
    if d is None: d = 0 if abs(v - round(v)) < 1e-6 else 1
    return str(Decimal(repr(round(v, 6))).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP))
def tally(p, what, group, value, box, a=1, **n): p.log.append({"kind": "unit", "what": what, "group": group, "value": value, "box": box, "a": a, **n})

# ---------- people ----------
def person(p, x, y, h, c, a=1, swing=0.0, group=None, id=None):
    """a little person, h tall, the feet at (x, y). swing 0..1: how far the legs are apart in a step. Good from 40 to 200 high"""
    if a > .02: tally(p, "person", group, 1, (x - .2 * h, y - h, x + .2 * h, y), a, id=id)
    if p.dry or a < .004 or x < -h or x > W + h: return
    q, k = p.d, S; f = p.c(c, a) if a < .99 else tuple(round(v) for v in c)
    def limb(x0, y0, x1, y1, w):
        r = w / 2 * h * k; X0, Y0, X1, Y1 = (x + x0 * h) * k, (y - y0 * h) * k, (x + x1 * h) * k, (y - y1 * h) * k
        n = math.hypot(X1 - X0, Y1 - Y0) or 1; nx, ny = -(Y1 - Y0) / n * r, (X1 - X0) / n * r
        q.polygon([(X0 + nx, Y0 + ny), (X1 + nx, Y1 + ny), (X1 - nx, Y1 - ny), (X0 - nx, Y0 - ny)], fill=f)
        for X, Y in ((X0, Y0), (X1, Y1)): q.ellipse([X - r, Y - r, X + r, Y + r], fill=f)
    r = .125 * h; q.ellipse([(x - r) * k, (y - h) * k, (x + r) * k, (y - h + 2 * r) * k], fill=f)
    s = abs(swing) * .13; limb(-.06, .36, -.065 - s, .055, .11); limb(.06, .36, .065 + s, .055, .11)                                   # legs
    limb(-.15, .645, -.165 - s * .45, .42, .075); limb(.15, .645, .165 + s * .45, .42, .075)                                          # arms
    q.rounded_rectangle([(x - .15 * h) * k, (y - .715 * h) * k, (x + .15 * h) * k, (y - .32 * h) * k], .075 * h * k, fill=f)         # body
def block(n, cols, x, y, dx, dy, g=None, c=SOFT, h=54):
    """n people in rows of cols; (x, y) = the feet of the first one"""
    return [{"x": x + dx * (i % cols), "y": y + dy * (i // cols), "h": h, "g": g, "c": c} for i in range(n)]
def recolour(layout, colours): return [{**q, "c": colours.get(q["g"], q["c"])} for q in layout]
class People:
    """layouts one after another; who goes where is worked out once: the shortest ways together, so nobody crosses. ordered=True: the groups are ranks
    (richest first), so 20/40/40 -> 1/9/40/50 takes the 1 and the 9 out of the 20, never out of the poor. wave: share of the time by which the last start later"""
    def __init__(self, first, steps=(), come=None, ordered=True, wave=.12):
        import numpy as np; from scipy.optimize import linear_sum_assignment
        self.come, self.wave, self.steps = come, wave, sorted(steps, key=lambda s: s[0]); n = len(first); L = [first]
        for (a, o, _), (b, _, _) in zip(self.steps, self.steps[1:]): assert a + o <= b + 1e-9, f"the step at {b} begins before the one at {a} has ended"
        def ranks(l):
            k = 0; at = {}
            for i in dict.fromkeys(q["g"] for q in l): m = sum(q["g"] == i for q in l); at[i] = (k, k + m); k += m
            return [at[q["g"]] for q in l]
        for _, _, new in self.steps:
            assert len(new) == n, f"{len(new)} places for {n} people"
            old = L[-1]; C = np.array([[(a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2 for b in new] for a in old], float)
            if ordered:
                # ranks come from the layouts as they were WRITTEN (their blocks in order), not from who happens to stand there
                size_old = {q["g"]: r for q, r in zip(self._last, ranks(self._last))} if len(L) > 1 else {q["g"]: r for q, r in zip(first, ranks(first))}
                ra, rb = [size_old[q["g"]] for q in old], ranks(new); C += np.array([[0 if min(u[1], v[1]) > max(u[0], v[0]) else 1e9 for v in rb] for u in ra])
            self._last = new; L.append([new[j] for j in linear_sum_assignment(C)[1]])
        self.L = L
    def at(self, t):
        k = -1
        for i, s in enumerate(self.steps):
            if t >= s[0]: k = i
        if k < 0: P = [dict(q) for q in self.L[0]]
        else:
            s, o, _ = self.steps[k]; A, B = self.L[k], self.L[k + 1]; xs = [q["x"] for q in B]; lo, hi = min(xs), max(xs); P = []
            for a, b in zip(A, B):
                d = self.wave * o * (b["x"] - lo) / (hi - lo or 1); p = ease(t, s + d, s + d + o * (1 - self.wave))
                P.append({"x": mix(a["x"], b["x"], p), "y": mix(a["y"], b["y"], p), "h": mix(a["h"], b["h"], p), "c": mix(a["c"], b["c"], p), "g": b["g"]})
        if self.come:                                                          # rows walk in, by turns from the left and from the right
            s, o = self.come; rows = sorted({q["y"] for q in self.L[0]})
            for q, z in zip(P, self.L[0]):
                r = rows.index(z["y"]); d = .35 * o * r / max(1, len(rows) - 1); k = lin(t, s + d, s + d + .65 * o); q["x"] += (1 - k) ** 2 * 260 * (1 if r % 2 else -1); q["a"] = clamp(k * 2.5)      # a short way: at 1100 points a whole gap goes by per picture and the eye loses them
        return P
    def draw(self, p, t, a=1):
        now, was = self.at(t), self.at(t - 1 / FPS)
        for i in sorted(range(len(now)), key=lambda i: now[i]["y"]):
            q, v = now[i], math.dist((now[i]["x"], now[i]["y"]), (was[i]["x"], was[i]["y"])); go = clamp(v / 4); f = math.sin(t * 17 + i * 2.4)
            person(p, q["x"], q["y"] - abs(f) * go * .03 * q["h"], q["h"], q["c"], a * q.get("a", 1), f * go, q["g"], i)
    def closest(self, every=1 / 30):
        """per step: the smallest distance between two people on the way, and the smallest one while they stand (before, after)"""
        import numpy as np; from scipy.spatial.distance import pdist
        near = lambda P: float(pdist(np.array([(q["x"], q["y"]) for q in P])).min())
        return [(round(min(near(self.at(s + i * every)) for i in range(int(o / every) + 1)), 1), round(min(near(self.L[k]), near(self.L[k + 1])), 1)) for k, (s, o, _) in enumerate(self.steps)]

# ---------- coins ----------
def slice_(p, x, y, r, c, a, u, v):
    """a piece of a disc, from share u to share v of the round, clockwise from the top"""
    if p.dry or a < .004 or r < .3 or v - u < 1e-4: return
    b = [(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S]
    if v - u > .9999: p.d.ellipse(b, fill=p.c(c, a))
    else: p.d.pieslice(b, -90 + 360 * u, -90 + 360 * v, fill=p.c(c, a))
def coin(p, x, y, r, a=1, u=0.0, v=1.0, fresh=0.0, group=None, flying=False):
    """a coin, or the piece of it from u to v"""
    if a > .02: tally(p, "coin", group, v - u, (x - r, y - r, x + r, y + r), a, flying=flying)
    slice_(p, x, y, r, mix(GOLD_RIM, GOLD, fresh * .7), a, u, v); slice_(p, x, y, r * .8, mix(GOLD, FRESH, fresh), a, u, v)
def hollow(p, x, y, r, c=GREY, a=.6, w=2):
    if not p.dry and a > .004: p.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=p.c(c, a), width=round(w * S))
class Coins:
    """places: {id: (middle x, base y, coins in a row)}, or (middle x, base y, how high, "heap"): the heap to deal from, it empties from the left. first and each step: {id: how many}. The total never changes: what a step does not give to
    anybody (84 + 15 + 0.3 = 99.3) melts away where it lay and leaves its outline; coins.missing(t) tells how much. A pile gives from its top."""
    def __init__(self, places, first, steps=(), pitch=45, r=20, fly=.65, ghosts=True, come=None, size=96):
        self.places, self.pitch, self.r, self.fly, self.ghosts, self.come, self.size = places, pitch, r, fly, ghosts, come, size; self.heaps = {g for g, q in places.items() if len(q) > 3}
        self.steps = sorted(steps, key=lambda s: s[0]); self.total = sum(first.values()); self.states = [self._full(first)] + [self._full(s[2]) for s in self.steps]
        for (a, o, _), (b, _, _) in zip(self.steps, self.steps[1:]): assert a + o <= b + 1e-9, f"the step at {b} begins before the one at {a} has ended"
        self.moves = [self._moves(a, b) for a, b in zip(self.states, self.states[1:])]
    def _full(self, s):
        assert set(s) <= set(self.places), f"no place for {set(s) - set(self.places)}"
        rest = round(self.total - sum(s.values()), 6); assert rest >= 0, f"{sum(s.values())} coins given, only {self.total} there"
        return {**{g: round(s.get(g, 0), 6) for g in self.places}, None: rest}
    def _moves(self, A, B):
        """[(from group, from, to group, to, how much)]; from and to = where the piece lies in its pile, counted in coins from the bottom"""
        def cut(lo, hi):                                                       # a stretch of a pile, cut into its coins
            R = []
            while hi - lo > 1e-6: e = min(hi, math.floor(lo + 1e-6) + 1); R.append((lo, e)); lo = e
            return R
        give = [(g, u, v) for g in A for u, v in reversed(cut(B[g], A[g]))]; take = [(g, u, v) for g in A for u, v in cut(A[g], B[g])]
        whole = lambda q: q[2] - q[1] > 1 - 1e-6
        gw, gp, tw, tp = [q for q in give if whole(q)], [q for q in give if not whole(q)], [q for q in take if whole(q)], [q for q in take if not whole(q)]
        n = min(len(gw), len(tw)); M = [(g, u, h, x, 1.0) for (g, u, _), (h, x, _) in zip(gw, tw)]; G, T = [list(q) for q in gp + gw[n:]], [list(q) for q in tp + tw[n:]]
        while G and T:                                                         # what is left does not fit coin to coin: it is cut
            d = min(G[0][2] - G[0][1], T[0][2] - T[0][1]); M.append((G[0][0], G[0][1], T[0][0], T[0][1], d)); G[0][1] += d; T[0][1] += d
            if G[0][2] - G[0][1] < 1e-6: G.pop(0)
            if T[0][2] - T[0][1] < 1e-6: T.pop(0)
        return M
    def spot(self, g, k):
        x, y, w = self.places[g][:3]; k = int(k + 1e-6)
        if g in self.heaps: n = math.ceil(self.total / w); return x + self.pitch * ((n - 1) / 2 - k // w), y - self.pitch * (w - 1 - k % w + .5)
        return x + self.pitch * (k % w - (w - 1) / 2), y - self.pitch * (k // w + .5)
    def _now(self, t):
        k = -1
        for i, s in enumerate(self.steps):
            if t >= s[0]: k = i
        if k < 0: return self.states[0], None, [], 0, 0
        s, o, _ = self.steps[k]; M = self.moves[k]; fly = min(self.fly, o); n = max(1, len(M) - 1)
        return self.states[k], self.states[k + 1], [(m, lin(t + 1e-6, s + (o - fly) * i / n, s + (o - fly) * i / n + fly)) for i, m in enumerate(M)], s, o
    def amount(self, g, t):
        """how much LIES at g now: what is in the air belongs to nobody"""
        A, B, M, _, _ = self._now(t)
        return round(A[g] - sum(m[4] for m, q in M if m[0] == g and q > 0) + sum(m[4] for m, q in M if m[2] == g and q >= 1), 6)
    def moving(self, t): return any(s <= t < s + o - 1e-6 for s, o, _ in self.steps)
    def missing(self, t): return self.amount(None, t)
    def draw(self, p, t, a=1):
        A, B, M, s, o = self._now(t); r = self.r; base = {g: min(A[g], B[g]) if B else A[g] for g in self.places}
        for g, n in base.items():                                              # what stays
            for k in range(math.ceil(n - 1e-6)):
                x, y = self.spot(g, k); z = pop(t, self.come[0] + self.come[1] * .7 * k / n, self.come[0] + self.come[1] * (.7 * k / n + .3)) if self.come else 1
                if z > 0: coin(p, x, y, r * z, a, 0, min(1, n - k), group=g)
        if self.ghosts and B:
            for m, q in M:
                if q > 0 and m[0] is not None and m[0] not in self.heaps:         # an outline where a coin lay, but none behind the number
                    x, y = self.spot(m[0], m[1]); g = m[0]; low = self.top(g, t) - 16; lab = self.amount(g, t) > 0 and abs(x - self.places[g][0]) < wide(say(self.amount(g, t)), self.size, "black") / 2 + r + 4 and low - self.size * .75 - r < y < low + r + 4
                    if not lab: hollow(p, x, y, r - 1, a=.85 * a * min(1, q * 3), w=2.5)
        if self.ghosts and not self.moving(t):
            for g in self.places:                                              # a coin that is not whole shows its outline: so it reads as a part of one
                n = self.amount(g, t)
                if n - int(n + 1e-6) > 1e-6: hollow(p, *self.spot(g, n), r - 1, SOFT, a * .9, 2.5)
        old = 1 - ease(t, s + o + .5, s + o + 1.1); air = []
        for m, q in M:
            g, u, h, v, d = m; u0, v0 = u - int(u + 1e-6), v - int(v + 1e-6)
            if q <= 0:
                if g is not None: coin(p, *self.spot(g, u), r, a, u0, u0 + d, group=g)
            elif q >= 1:
                if h is not None: coin(p, *self.spot(h, v), r, a, v0, v0 + d, fresh=0 if g in self.heaps else old, group=h)
            else: air.append((m, q, u0, v0))
        for (g, u, h, v, d), q, u0, v0 in air:                                 # in the air: always on top
            if h is None: coin(p, *self.spot(g, u), r, a * (1 - q), u0, u0 + d, flying=True); continue
            if g is None: coin(p, *self.spot(h, v), r, a * q, v0, v0 + d, flying=True); continue
            e = ease(q, 0, 1); (x0, y0), (x1, y1) = self.spot(g, u), self.spot(h, v); f = mix(u0, v0, e); up = math.sin(math.pi * e) * (0 if g in self.heaps else 40 + .1 * abs(x1 - x0))
            coin(p, mix(x0, x1, e), mix(y0, y1, e) - up, r * (1 + .15 * math.sin(math.pi * e)), a, f, f + d, fresh=0 if g in self.heaps else min(1, q * 5), flying=True)
    def top(self, g, t): return self.places[g][1] - self.pitch * (self.amount(g, t) + self.places[g][2] - 1) / self.places[g][2]
    def numbers(self, p, t, c=INK, a=1, skip=()):
        """over every pile how many coins lie in it at this moment (a pile that is being dealt counts along)"""
        for g in self.places:
            n = self.amount(g, t)
            if g not in skip and g not in self.heaps and n > 0: p.text(self.places[g][0], self.top(g, t) - 16, say(n), self.size, c.get(g, INK) if isinstance(c, dict) else c, a, "ms", "black", halo=6, moving=self.moving(t), what="count", group=g)
def big_coin(p, x, y, r, part, a=1, frm=None):
    """a piece of one coin seen large: its outline whole, the piece filled. frm = (x, y, r) of the small one: thin lines join them, so it reads as a magnifier"""
    if frm:
        for k in (-1, 1): p.line([(frm[0] + k * frm[2], frm[1]), (x + k * r * .94, y + r * .34)], GREY, 3, a * .8)
    p.dot(x, y, r, p.bg, a); slice_(p, x, y, r, GOLD_RIM, a, 0, part); slice_(p, x, y, r * .86, GOLD, a, 0, part); hollow(p, x, y, r, SOFT, a, 4)

# ---------- dots ----------
class Dots:
    """n dots in rows of cols, the lower ones dark: exactly `value` of them, a part of a dot as a part of its round. steps: (second, over, value).
    A dot that was dark at the beginning and is not any more shines in `back`: so one sees how many came back."""
    def __init__(self, x, y, pitch, first, steps=(), n=100, cols=10, r=None, on=(206, 209, 216), dark=DARK, back=YELLOW, come=None):
        self.x, self.y, self.pitch, self.n, self.cols, self.r, self.on, self.dark, self.back, self.first, self.come = x, y, pitch, n, cols, r or pitch * .4, on, dark, back, first, come
        self.track = Track({"v": first}, [(s, o, {"v": v}) for s, o, v in steps])
    def value(self, t): return self.track.at(t)["v"]
    def spot(self, i): return self.x + self.pitch * (i % self.cols + .5), self.y + self.pitch * (math.ceil(self.n / self.cols) - 1 - i // self.cols + .5)      # 0 = bottom left
    def draw(self, p, t, a=1):
        v = self.value(t)
        for i in range(self.n):
            x, y = self.spot(i); z = pop(t, self.come[0] + self.come[1] * .7 * i / self.n, self.come[0] + self.come[1] * (.7 * i / self.n + .3)) if self.come else 1; r = self.r * z
            if z <= 0: continue
            d, was = clamp(v - i), clamp(self.first - i)                       # the dark share now, and at the beginning
            slice_(p, x, y, r, self.on, a, was, 1); slice_(p, x, y, r, self.back, a, d, was); slice_(p, x, y, r, self.dark, a, 0, d)
            if d > 0: hollow(p, x, y, r, GREY, a * .9, 2.5)
            for g, k in (("dark", d), ("back", was - d), ("on", 1 - max(was, d))):
                if k > 1e-9: tally(p, "dot", g, k, (x - r, y - r, x + r, y + r), a)
class Years:
    """a line of time TO SCALE with a tick for every year the table really has, and a marker at the year of now"""
    def __init__(self, x0, x1, y, years): self.x0, self.x1, self.y, self.years = x0, x1, y, years
    def at(self, year): return mix(self.x0, self.x1, (year - self.years[0]) / (self.years[-1] - self.years[0]))
    def draw(self, p, year, c=YELLOW, a=1):
        p.line([(self.x0, self.y), (self.x1, self.y)], GRID, 6, a); p.line([(self.x0, self.y), (self.at(year), self.y)], c, 6, a)
        for v in self.years: p.dot(self.at(v), self.y, 7, c if v <= year + 1e-6 else GREY, a)
        p.dot(self.at(year), self.y, 15, c, a, 5)

# ---------- counting what is there ----------
def counted(p, what=None):
    """{(what, group): how many}: added up from the log of the picture"""
    R = {}
    for x in p.log:
        if x["kind"] == "unit" and x["a"] > .5 and what in (None, x["what"]): R[x["what"], x["group"]] = round(R.get((x["what"], x["group"]), 0) + x["value"], 4)
    return R
def light(im, box, channel=0, bg=BG):
    """how much light over the ground lies inside box: soft edges count by their share, so a slice can be measured (divide by the light of one whole thing)"""
    import numpy as np; return float((np.asarray(im.crop(tuple(round(v) for v in box))).astype(float)[..., channel] - bg[channel]).clip(0).sum())
def seen_in_picture(im, box, bright=120, smallest=12, colour=None, near=60):
    """(how many separate things, how many picture points they cover) inside box of the FINISHED picture: brighter than `bright`, or near to one colour. It knows nothing of the log"""
    import numpy as np; from scipy import ndimage
    X = np.asarray(im.crop(tuple(round(v) for v in box))).astype(int); m = (np.abs(X - np.array(colour)).max(2) < near) if colour else X.max(2) > bright
    L, n = ndimage.label(m, np.ones((3, 3))); z = ndimage.sum(m, L, range(1, n + 1)) if n else np.array([]); return int((z >= smallest).sum()), int(z[z >= smallest].sum()) if n else 0
