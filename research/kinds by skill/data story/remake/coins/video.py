"""A hundred people, a hundred coins, one picture. python video.py stills [seconds...] | big second | check | count | film"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../../kit"]
from look import *; from units import Coins, People, block, person, slice_, tally, counted, say
from check import check, still_time
OUT = "C:/Users/Quan/kinds-work/data story/coins/"
K = Clock(HERE + "/../words.json"); T = Table(HERE + "/../numbers.json"); L = LOOKS["night"]; at = K.at; F = T.fact
ORG, PALE, SILVER, LIT, WHITE = L.hot, (255, 186, 138), (134, 143, 163), (232, 234, 240), (255, 255, 255)
FOOT, PITCH, BACK, NEWP = 1290, 66, 47, 52
CX = {"1": 828, "2": 511, "3": 194, "a": 852, "b": 620, "c": 392, "d": 164}
NAME = {**T.d["groups"], "a": "richest 1", "b": "next 9", "c": "next 40", "d": "poorer 50"}
val = lambda id: {str(int(k)): v for k, v in T.series(id)}
IDEAL, GUESS, REAL = val("ideal"), val("guess"), val("real"); NOW = {"a": F("top1_now"), "b": F("next9_now"), "c": F("next40_now"), "d": F("half_now")}

# ---------- the seconds, all from the words ----------
s_take, s_ideal, s_guess = at("Take", 2), at("In their ideal", 3), at("Their guess", 4)
w32, w25, w59, w9 = at("thirty-two"), at("twenty-five"), at("fifty-nine"), at("nine", 4)
s_now, s_real, w84, s_mid, w15, s_poor, s_tog, w03 = at("Now", 5), at("real count", 5), at("eighty-four"), at("The middle"), at("fifteen"), at("And the poorest"), at("Together"), at("third")
s_those, w2001, e2001, s_new, w_year, s_split = at("Those"), at("two thousand one"), at("two thousand one", end=True), at("newest"), at("this year"), at("splits")
s_half, w25h, e25h, s_one, w29 = at("The poorer half"), at("two and a half"), at("half coins", end=True), at("The single"), at("twenty-nine")
s_back, s_truth, w_off, w_chart = at("The guess", 9), at("truth", 9), at("off", 9), at("chart")
END = K.end + 2.4

# ---------- the coins ----------
FLY, RET = .62, 1.15                       # one coin's flight; the whole return from 2026 to the guess
STEPS = [  # (the new state, {who gets: (the first one leaves, the last one lands)})
    (IDEAL, {"1": (s_ideal + 1.05, w32), "2": (w32 + .25, w25 - 1.0), "3": (w25 - 1.35, w25)}),
    (GUESS, {"1": (s_guess + .1, w59)}),
    (REAL, {"1": (s_real - .1, w84), None: (w84 - .9, w84)}),
    ({"bank": 100}, {"bank": (e2001 + .2, s_new + .45)}),
    (NOW, {"d": (s_half + .1, w25h), "c": (s_half + .5, s_one - .3), "b": (s_half + .9, s_one), "a": (s_one + .3, w29)}),
    (GUESS, {"1": (s_back, s_back + RET), "2": (s_back, s_back + RET), "3": (s_back, s_back + RET)}),
    (REAL, {"1": (s_truth + .05, w_chart), None: (w_chart - .6, w_chart)})]
_c = Coins({"bank": (0, 0, 5, "heap"), **{g: (0, 0, 4) for g in ("a", "b", "c", "d", "1", "2", "3")}}, {"bank": 100}, [(min(q[0] for q in w.values()), .01, s) for s, w in STEPS])
MOVES = []
for (s, w), M in zip(STEPS, _c.moves):
    if "bank" in s: M = [(g, u, h, 99 - int(v + 1e-6) + (v - int(v + 1e-6)), d) for g, u, h, v, d in M]      # gathered as it will be dealt: the rich at the right
    R = []
    for dest in {m[2]: 0 for m in M}:
        Q = [m for m in M if m[2] == dest]; a, b = w[dest]; fly = min(FLY, b - a); n = max(1, len(Q) - 1)
        R += [(m, a + (b - a - fly) * i / n, a + (b - a - fly) * i / n + fly) for i, m in enumerate(Q)]
    MOVES.append(R)
def home():
    """2026 -> the guess: whole blocks slide straight to their new piles, each coin keeps its place in its block. [(move, leaves, lands)]"""
    W_ = lambda g, i, j, h, k, a, b: [((g, i + n, h, k + n, 1.0), s_back + a, s_back + b) for n in range(j - i)]
    R = W_("a", 0, 29, "1", 0, 0, .7) + W_("b", 8, 38, "1", 29, .1, .9) + W_("c", 5, 29, "2", 0, .1, .8) + W_("b", 0, 8, "2", 24, .45, RET) + W_("d", 0, 2, "3", 0, 0, .6) + W_("c", 0, 5, "3", 2, 0, .7)
    R += [((g, u, h, v, d), s_back + .2, s_back + .9) for g, u, h, v, d in (("b", 38, "3", 7, .6), ("c", 29, "3", 7.6, .4), ("c", 29.4, "3", 8, .5), ("d", 2, "3", 8.5, .5))]
    for g, n in {**NOW}.items(): assert abs(sum(m[4] for m, _, _ in R if m[0] == g) - n) < 1e-6, g
    for g, n in GUESS.items(): assert abs(sum(m[4] for m, _, _ in R if m[2] == g) - n) < 1e-6, g
    return R
MOVES[5] = home()
BEGIN = [min(q[1] for q in R) for R in MOVES]; DONE = [max(q[2] for q in R) for R in MOVES]
for d, b in zip(DONE, BEGIN[1:]): assert d <= b, (d, b)
VIEW = Track({"p": PITCH}, [(w84 - 1.2, .85, {"p": BACK}), (s_half, .5, {"p": PITCH})])          # stepping back once the pile has left the picture; back again while nothing lies there
def pitch(g, t): return VIEW.at(t)["p"] if g in "123" else NEWP
HEAP = (s_take - .15, 1.1)
def cell(k): col, row = k // 5, k % 5; return col // 2, row * 2 + col % 2          # column and row in the block of the cover: neighbours stay neighbours when it shrinks
def bank(k, t):
    """where coin k of the undealt hundred lies: the large block of the cover, then the heap on top. -> x, y, pitch"""
    row, col = k % 5, k // 5; z = ease(t, HEAP[0], HEAP[0] + HEAP[1]); x1, y1 = 511 + 46 * (col - 9.5), 482 + 46 * row
    c, r = cell(k); shake = 26 * math.sin((t - w_not) * 17) * (1 - lin(t, w_not + .5, w_not + 1.1)) if t > w_not else 0
    return mix(511 + 86 * (c - 4.5) + shake, x1, z), mix(478 + 86 * r, y1, z), mix(86, 46, z)
w_not = at("not even")
QUEST = ["...####...", "..######..", ".###..###.", ".......##.", "......###.", ".....###..", "....###...", "....##....", "..........", "....##...."]
def spot(g, k, t):
    k = int(k + 1e-6)
    if g == "bank": return bank(k, t)
    q = pitch(g, t); return CX[g] + q * (k % 4 - 1.5), FOOT - q * (k // 4 + .5), q
def disc(p, x, y, r, c, a=1, u=0.0, v=1.0, group=None, flying=False):
    """a coin: rim, face, a dollar sign; or the piece of it from u to v"""
    if a < .02 or r < 1: return
    tally(p, "coin", group, v - u, (x - r, y - r, x + r, y + r), a, flying=flying); p.rows.append((y - r, y + r))
    if p.dry or y < -r: return
    slice_(p, x, y, r, mix(c, L.bg, .42), a, u, v); slice_(p, x, y, r * .84, c, a, u, v)
    if v - u > .99 and r > 9: p.d.text((x * S, y * S), "$", font=font(round(r * 1.12), "bold"), fill=p.c(mix(c, L.bg, .5), a * .8), anchor="mm")
def ring(p, x, y, r, a, c=(98, 107, 130), w=2.5):
    if not p.dry and a > .01: p.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=p.c(c, a), width=round(w * S))
def step(t):
    k = -1
    for i, b in enumerate(BEGIN):
        if t >= b: k = i
    return k
def amount(g, t):
    k = step(t); A = _c.states[max(k, 0)] if k < 0 else _c.states[k]
    return A[g] if k < 0 else round(A[g] - sum(m[4] for m, a, b in MOVES[k] if m[0] == g and t > a) + sum(m[4] for m, a, b in MOVES[k] if m[2] == g and t >= b - 1e-6), 6)
LIGHT = [("2", w25 - 2.1, w25 - 1.1), ("3", w25 - 1.0, s_guess), ("3", w9 - .1, s_now), ("2", s_mid, s_poor), ("3", s_poor, s_those), ("d", s_half, s_one), ("3", w_chart + .2, 1e9)]
def lit(g, t): return max([show(t, a, b, .25, .25) for h, a, b in LIGHT if h == g] or [0])
def tone(g, k, t):
    if g in ("1", "a"): return ORG
    if g == "bank":
        c, r = cell(k); q = 0
        if QUEST[r][c] == "#": q = 1 - ease(t, at("They were") + .02 * (c + r), at("They were") + .02 * (c + r) + .3)
        w = at("one hundred coins"); s = math.exp(-((t - (w - .1 + .035 * (k // 5))) / .16) ** 2); return mix(mix(SILVER, ORG, q), LIT, max(s, .45 * lin(t, w, w + .8)))
    return mix(SILVER, LIT, lit(g, t))
def swell(g, k, t):
    if g != "bank": return 1
    w = at("guess", 1); c, r = cell(k); z = .16 * math.exp(-((t - w - .05 * r) / .14) ** 2) if QUEST[r][c] == "#" else 0
    w = at("deal out"); w2 = at("one hundred coins"); return 1 + z + .16 * math.exp(-((t - w - .03 * (k // 5)) / .12) ** 2) + .2 * math.exp(-((t - (w2 - .1 + .035 * (k // 5))) / .14) ** 2)
def coins(p, t):
    k = step(t); A = _c.states[0] if k < 0 else _c.states[k]; B = _c.states[k + 1] if k >= 0 else None; M = MOVES[k] if k >= 0 else []; R = .445
    parts = {}
    def put(g, u, d=1.0, c=None, a=1):
        x, y, q = spot(g, u, t); f = u - int(u + 1e-6); i = int(u + 1e-6); disc(p, x, y, R * q * swell(g, i, t), c or tone(g, i, t), a, f, f + d, g)
        if d < .99:                                                                      # pieces that have come together again are a coin: they get their sign back
            parts[g, i] = parts.get((g, i), 0) + d
            if parts[g, i] > .999 and not p.dry: p.d.text((x * S, y * S), "$", font=font(round(R * q * 1.12), "bold"), fill=p.c(mix(c or tone(g, i, t), L.bg, .5), .8), anchor="mm")
    for g in _c.places:
        n = min(A[g], B[g]) if B else A[g]
        for i in range(math.ceil(n - 1e-6)): put(g, i, min(1, n - i))
    keep = 1 if k + 1 >= len(BEGIN) else 1 - ease(t, BEGIN[k + 1] - .4, BEGIN[k + 1]); ghosts = k in (1, 2, 6)
    for g in "123dcb":                                                                   # a coin that is not whole shows its outline
        n = amount(g, t)
        if n % 1 > 1e-6 and k >= 0 and t >= DONE[k]: x, y, q = spot(g, n, t); ring(p, x, y, R * q, 1, L.soft, 2.5)
    air = []
    for m, a, b in M:
        g, u, h, v, d = m
        if ghosts and g is not None and t > a: x, y, q = spot(g, u, t); n = (_c.states[k + 1][g]); seen = 1 if k == 1 else show(t, s_mid + .1) if k == 2 else show(t, w_chart); hide = seen * (top(n, q) - 98 - R * q < y < top(n, q) + R * q); ring(p, x, y, R * q - 1, .9 * lin(t, a, a + .3) * keep * (1 - hide))
        if t <= a:
            if g is not None: put(g, u, d)
        elif t >= b:
            if h is not None: put(h, v, d, mix(ORG, PALE, keep) if h == "1" and g != "bank" and k in (1, 2, 6) else None)
        else: air.append((m, lin(t, a, b)))
    return air
def flying(p, t, air):
    # to a pile higher than the guess the way bends under the headline, else over the other piles
    for (g, u, h, v, d), q in air:
        u0, v0 = u - int(u + 1e-6), v - int(v + 1e-6)
        if h is None or g is None:
            w, k = (g, u) if h is None else (h, v); x, y, z = spot(w, k, t); f = u0 if h is None else v0; disc(p, x, y, .445 * z, SILVER, 1 - q if h is None else q, f, f + d, None, True); continue
        e = ease(q, 0, 1); x0, y0, z0 = spot(g, u, t); x1, y1, z1 = spot(h, v, t); up = math.sin(math.pi * e) * (0 if g in "abcd" else 20 if "bank" in (g, h) else -130 if h == "1" and v >= GUESS["1"] else 60 + .12 * abs(x1 - x0)); f = mix(u0, v0, e)
        c0, c1 = tone(g, int(u), t), tone(h, int(v), t) if h != "bank" else SILVER; hot = "bank" not in (g, h) and g not in "abcd"
        disc(p, mix(x0, x1, e), mix(y0, y1, e) - up, .445 * mix(z0, z1, e) * (1 + .12 * math.sin(math.pi * e)), mix(mix(c0, c1, e), WHITE, .85 * min(1, 5 * q, 5 * (1 - q)) if hot else 0), 1, f, f + d, h, True)

# ---------- the people ----------
def groups(n, h=60): return sum([block(m, c, CX[g] - dx * (c - 1) / 2, 1606, dx, 84, g, k, h) for g, m, c, dx, k in n], [])
G3 = groups([("1", 20, 5, 54, L.g_hot), ("2", 40, 10, 27.5, SILVER), ("3", 40, 10, 27.5, SILVER)])
CROWD = [{"x": 511 + 47 * (i % 20 - 9.5), "y": [915, 1070, 1225, 1680, 1835][i // 20], "h": 112, "g": "all", "c": SILVER} for i in range(100)]
def four(one): return [one] + sum([block(m, c, CX[g] - dx * (c - 1) / 2, 1592, dx, 72, g, SILVER, 47) for g, m, c, dx in (("b", 9, 3, 44), ("c", 40, 10, 21.5), ("d", 50, 10, 21.5))], [])
SMALL1, BIG1 = {"x": CX["a"], "y": 1592, "h": 47, "g": "a", "c": L.g_hot}, {"x": CX["a"] + 28, "y": FOOT, "h": 270, "g": "a", "c": ORG}
s_up = s_one + .05
FOLK = People(G3, [(s_take - .05, 1.15, CROWD), (s_ideal - .1, 1.35, G3), (s_split - .15, 1.2, four(SMALL1)), (s_up, .75, four(BIG1)), (s_back + .05, 1.15, G3)], wave=.15)
HOPS = [("1", at("who owns"), .5), ("1", at("richest", 4), .5), ("3", at("poorest", 4), .7), ("3", s_poor + .3, .8), ("1", at("richest", 6), .5), ("2", at("middle", 6), .6), ("d", at("poorer", 8), .7)]
def people(p, t, large=False):
    now, was = FOLK.at(t), FOLK.at(t - 1 / FPS); lift = NEWP * 7 * ease(t, s_one + .7, w29) * (1 - ease(t, s_back + .05, s_back + .5)); w = at("one hundred people")
    xs = sorted({q["x"] for q in now}); lo, hi = xs[0], xs[-1]
    for i in sorted(range(100), key=lambda i: now[i]["y"]):
        q = now[i]
        if (q["h"] > 140) != large: continue
        v = math.dist((q["x"], q["y"]), (was[i]["x"], was[i]["y"])); go = clamp(v / 4); f = math.sin(t * 17 + i * 2.4); y = q["y"] - (lift if q["g"] == "a" else 0); c = q["c"]; jump = 0
        for g, s, o in HOPS:
            if q["g"] == g and t > s: z = (t - s - .3 * o * (q["x"] - CX[g] + 135) / 270) / (.7 * o); jump = max(jump, math.sin(math.pi * clamp(z)) * .24 * q["h"])
        if q["g"] == "all": z = w - .1 + .8 * (q["x"] - lo) / (hi - lo); c = mix(c, LIT, lin(t, z, z + .2)); jump = max(jump, math.sin(math.pi * lin(t, z, z + .3)) * .16 * q["h"])
        elif q["g"] in "23bcd": c = mix(c, LIT, lit(q["g"], t))
        if large:                                                                        # a dark rim, so that orange coins behind him do not melt into him
            n = len(p.log)
            for z in range(8): person(p, q["x"] + 6 * math.cos(z * math.pi / 4), y + 6 * math.sin(z * math.pi / 4), q["h"], L.bg, 1, f * go)
            del p.log[n:]
        person(p, q["x"], y - jump - abs(f) * go * .03 * q["h"], q["h"], c, 1, f * go, q["g"], i); p.rows.append((y - q["h"], y))

# ---------- letters ----------
WIDE = Head(L, [(0, "Of 100 coins, how many\ndo the *richest 20* own?"), (w_not - .3, "They were\nnot even close."), (at("one hundred people") - .25, "100 people\n"), (at("deal out") - .1, "100 people\n100 coins: all the wealth"), (s_ideal - .1, "\n")], y=276, leading=1.08)
NARROW = Head(L, [(0, "\n"), (s_ideal, "Their ideal\ncountry"), (s_guess - .05, "Their guess\nat the real one"), (s_real - .1, "Now, the\nreal count"), (w84 - .5, "The real count\nof 2001"), (s_new + .3, "The newest\ncount: 2026"), (s_back, "\n"), (s_back + RET - .4, "Their guess,\nonce more"), (s_truth + .45, "The truth:\noff the chart")], y=276, room=612, leading=1.08)
def number(p, g, t, s, y, size=130, a=1, x=None, moving=False, c=None, anchor="ms"):
    p.text(CX[g] if x is None else x, y, s, size, c or (ORG if g in "1a" else mix(L.soft, L.ink, lit(g, t))), a, anchor, "din", halo=7, moving=moving, role="number", group=g)
def top(n, q): return FOOT - q * math.ceil(n / 4 - 1e-6) - 18
def over(p, t, g, a0, a1, steps, into=.2, size=130):
    """the number on its pile: steps [(begins, lands, value)]; it counts what LIES there and goes to its place on the pile"""
    a = show(t, a0, a1, into, .25)
    if a <= 0: return
    y = top(steps[0][2], pitch(g, t))
    for b, l, v in steps[1:]: y = mix(y, top(v, pitch(g, t)), ease(t, b, l))
    n = amount(g, t); mv = any(b < t < l - 1e-6 for b, l, v in steps); z = 1 + .16 * sum(math.exp(-((t - w) / .16) ** 2) for h, w in PULSE if h == g)
    number(p, g, t, say(n) if not mv or n < 1 else str(int(n)), y, size * z, a, moving=mv)
PULSE = [("1", w32 + .15), ("3", w25 + .15), ("1", w59 + .15), ("3", w9 + .1), ("2", w15 + .1), ("d", w25h + .15)]
def names(p, t):
    for gs, a, b in (("123", s_ideal + 1.2, s_new - .1), ("abcd", s_split + .9, s_back), ("123", s_back + RET - .4, None)):
        for g in gs: p.text(CX[g], 1352, NAME[g], 46 if gs == "123" else 43, L.g_hot if g in "1a" else mix(L.g_soft, L.g_ink, lit(g, t)), show(t, a, b), "ms", "din")
def huge(p, t, a0, a1, land):
    """the 84 in the empty space beside its pile"""
    a = show(t, a0, a1, .25, .25)
    if a <= 0: return
    n = amount("1", t); mv = t < land - 1e-6
    frm = amount("1", a0)
    if t < land: n = frm + (REAL["1"] - frm) * ease(t, a0, land)
    number(p, "1", t, say(n) if not mv else str(int(n)), 757, 410, a, x=262, moving=mv)
def letters(p, t):
    WIDE.draw(p, t) if t < s_ideal - .0 else NARROW.draw(p, t)
    asked = f"{F('asked'):,}+ Americans asked"
    for s, a, b in ((asked, s_ideal + .3, s_real - .1), ("US wealth, 2001 (rounded)", w84 - .4, e2001 + .4), ("Now split 50 / 40 / 9 / 1", s_split, s_back), (asked, s_back + RET - .3, s_truth + .45), ("US wealth, 2001 (rounded)", s_truth + .6, None)): p.text(62, 434, s, 40, L.soft, show(t, a, b), weight="dinsemi")
    names(p, t)
    for g, w in (("1", w32), ("2", STEPS[0][1]["2"][1]), ("3", w25)): over(p, t, g, w - .12, s_guess, [(0, 0, IDEAL[g])])                    # a number comes when its coins lie there: none flies through it
    for g in "123": over(p, t, g, w59 - .12, s_now, [(0, 0, GUESS[g])])
    huge(p, t, w84 - .6, s_poor + .75, w84); over(p, t, "1", s_poor + .6, e2001 + .25, [(0, 0, REAL["1"])])
    over(p, t, "2", s_mid + .3, e2001 + .25, [(0, 0, REAL["2"])])
    a = show(t, w84 + .3, s_those + .2); yg = FOOT - GUESS["1"] / 4 * pitch("1", t); xl = CX["1"] - 2 * pitch("1", t)                        # how high the guess was
    p.line([(xl - 34, yg), (xl - 8, yg)], L.ink, 5, a); p.text(xl - 46, yg + 14, f"guess {say(GUESS['1'])}", 46, L.ink, a, "rs", "din")
    third(p, t)
    p.text(62, 850, "2001", 330, L.ink, show(t, w2001 - .05, e2001 + .3), "ls", "din"); p.text(511, 1085, "2026", 420, L.ink, show(t, s_new + .42, s_half + .8), "ms", "din", halo=8)
    over(p, t, "d", w25h - .12, s_back, [(0, 0, NOW["d"])])
    for g in "cb": over(p, t, g, s_one + .1, s_back, [(0, 0, NOW[g])], size=96)
    if t > s_one: a = show(t, w29 - .12, s_back, .2, .25); n = amount("a", t); number(p, "a", t, say(n) if t >= w29 else str(int(n)), FOOT - 7 * NEWP - 270 - 24, 170, a, x=BIG1["x"] - 10, moving=t < w29)
    for g in "123": over(p, t, g, s_back + RET + .02, s_truth, [(0, 0, GUESS[g])])
    huge(p, t, w_off + .1, None, w_chart); p.text(66, 860, f"guess: {say(GUESS['1'])}", 76, L.ink, show(t, w_chart + .1), weight="din")
    over(p, t, "2", w_chart + .1, None, [(0, 0, REAL["2"])]); over(p, t, "3", w_chart + .1, None, [(0, 0, REAL["3"])])
def third(p, t):
    """the last piece of a coin comes up large: its outline whole, the piece filled"""
    s0 = s_tog - .35; z = ease(t, s0, w03 - .15) * (1 - ease(t, s_those - .1, s_those + .5))
    if z <= .001: return
    x0, y0, q = spot("3", 0, t); x, y, r = mix(x0, 285, z), mix(y0, 800, z), mix(.445 * q, 205, z); d = REAL["3"]
    for k in (-1, 1): p.line([(x0 + k * .445 * q, y0), (x + k * r * .94, y + r * .34)], (98, 107, 130), 3, z * .9)
    p.dot(x, y, r, L.bg, 1); slice_(p, x, y, r, mix(LIT, L.bg, .42), 1, 0, d); slice_(p, x, y, r * .86, LIT, 1, 0, d); ring(p, x, y, r, 1, L.soft, 4); p.rows.append((y - r, y + r))
    a = show(t, w03 - .3, s_those); p.text(188, 838, say(d), 140, L.ink, a, "ms", "din", role="number", group="3"); p.text(285, 926, "of one coin", 46, L.ink, a, "ms", "din")
def draw(p, t):
    start(p, L, FOOT + 4); p.line([(0, FOOT + 4), (W, FOOT + 4)], (70, 78, 102), 4); air = coins(p, t); people(p, t); flying(p, t, air); people(p, t, True)
    p.box(-2, 1384, W + 2, 1462, L.ground, .86); letters(p, t); SUBS.draw(p, t)
    for s, a, b in (("Source: Norton & Ariely, 2011", 0, s_new + .3), ("Source: Federal Reserve, 2026 Q3", s_new + .35, s_back), ("Source: Norton & Ariely, 2011", s_back + RET - .4, None)): p.text(62, 1502, s, 34, L.g_soft, (1 if a == 0 else show(t, a)) * (1 if b is None else 1 - ease(t, b - .1, b)) * (1 - show(t, s_take, s_ideal + 1)), weight=L.body, role="source")
SUBS = Subs(K, L)
def cross():
    """every letter that a flying coin touches: [(from, to, letters)]"""
    F_ = {}
    for i in range(round(END * FPS)):
        t = i / FPS
        if not any(a <= t <= b for a, b in zip(BEGIN, DONE)): continue
        p = Pic(t, dry=True); draw(p, t); C = [x["box"] for x in p.log if x["kind"] == "unit" and x["what"] == "coin" and x.get("flying")]
        for x in p.log:
            if x["kind"] == "text" and x["a"] > .3 and x.get("role") != "sub":
                b = x["box"]; n = sum(min(b[2], c[2]) - max(b[0], c[0]) > 6 and min(b[3], c[3]) - max(b[1], c[1]) > 6 for c in C)
                if n: q = F_.setdefault(re.sub(r"^\d+$", "#" + str(x.get("group")), x["s"]), [t, t, 0]); q[1] = t; q[2] += 1
    print("\n".join(f"{a:.2f}-{b:.2f} s: '{s}' in {n} pictures" for s, (a, b, n) in F_.items()) or "no coin crosses a letter")
def count():
    """what lies there at every rest, counted in the log, against the table"""
    for n, t, w in (("ideal", w25 + .4, IDEAL), ("guess", w59 + .4, GUESS), ("real", w84 + .4, REAL), ("now", w29 + .4, NOW), ("guess again", s_truth - .05, GUESS), ("last", END - .1, REAL)):
        p = Pic(t, dry=True); draw(p, t); c = {g: v for (k, g), v in counted(p, "coin").items() if g in w}; f = {g: v for (k, g), v in counted(p, "person").items()}
        print(n, "right" if all(abs(c[g] - w[g]) < 1e-3 for g in w) and len(c) == len(w) else "WRONG", c, f)
if __name__ == "__main__":
    a = sys.argv[1:] or ["stills"]
    if a[0] == "stills": n = [float(x) for x in a[1:]] or [0, 2.0, 4.6, 6.2, 7, 9.5]; stills(draw, n, OUT + "stills.png", 5, 380)
    if a[0] == "big": picture(draw, float(a[1])).save(OUT + "big.png")
    if a[0] == "count": count()
    if a[0] == "cross": cross()
    if a[0] == "check": print("\n".join(check(draw, END, T, allow=["Source: Federal Reserve, 2026 Q3"])) or "no fault")
    if a[0] == "film":
        count(); V = HERE + "/film voice.mp4"; film(draw, END, V, sound=HERE + "/../voice.wav", procs=4); sheet_of(V, HERE + "/sheet voice.png", 1, 8); print(still_time(V))
