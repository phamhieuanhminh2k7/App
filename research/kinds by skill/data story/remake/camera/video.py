"""One world, one camera.   python video.py stills [seconds...] | check | film"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../../kit", HERE]
from look import *; from units import person, say, tally; from check import check, still_time
OUT = "C:/Users/Quan/kinds-work/data story/camera/"
C = Clock(HERE + "/../words.json"); T = Table(HERE + "/../numbers.json"); L = LOOKS["night"]; END = C.end + 2.4
HOT, PALE, DIM, LIT = L.hot, (196, 203, 218), (118, 127, 150), (240, 241, 245)
GROUND, SHEET, LINE_, EDGE = (24, 28, 42), (27, 32, 49), (45, 53, 76), (150, 158, 180)
B, TH, R, EY, PH = 1100, 8.2, 95, 15, 37                                                # ground line, a coin's height, its half width, half the height of its round
XA, XB, TOP = {"poor": 200, "mid": 510, "rich": 820}, 2950, 75.5
XN = {"half": XB - 375, "next40": XB - 30, "next9": XB + 200, "one": XB + 425}
val = lambda s: {g: T.value(s, i) for g, i in (("rich", 1), ("mid", 2), ("poor", 3))}
IDEAL, GUESS, REAL = val("ideal"), val("guess"), val("real"); ALL = T.fact("coins")
NEW = {"half": T.fact("half_now"), "next40": T.fact("next40_now"), "next9": T.fact("next9_now"), "one": T.fact("top1_now")}
a_ = C.at
# ---------- the seconds, all from words ----------
t_guess0, t_close, t_take, t_deal, t_100 = a_("guess", 1), a_("They", 1), a_("Take", 2), a_("deal", 2), a_("hundred", 2, 2)
t_ideal, t_country, t_32, t_p25, t_25 = a_("In", 3), a_("ideal", 3), a_("thirty-two", 3), a_("poorest", 3), a_("twenty-five", 3)
t_guess, t_59, t_and9, t_9 = a_("Their", 4), a_("fifty-nine", 4), a_("and", 4), a_("nine", 4)
t_now, t_rich, t_84, t_mid, t_15, t_poor, t_tog, t_about, t_third = a_("Now", 5), a_("The", 6, 1), a_("eighty-four", 6), a_("middle", 6), a_("fifteen", 6), a_("And", 6), a_("Together", 6), a_("about", 6), a_("third", 6)
t_those, t_new, t_split, t_half, t_two, t_single, t_29 = a_("Those", 7), a_("The newest", 7), a_("splits", 7), a_("The poorer", 8), a_("two", 8), a_("The single", 8), a_("twenty-nine", 8)
t_back = max(a_("The guess", 9) - .05, t_29 + 1.5); t_truth, t_off = max(a_("The truth", 9), a_("truth", 9) - .3), a_("off", 9); t_there = min(t_back + 1.15, t_truth - .5); t_home = (t_back + t_there) / 2

t_go = min(t_off - .7, max(t_truth + .2, t_off - 1.3))
# ---------- the camera ----------
V = View([(0, t_close, (545, 885, 1.05)), (t_close, 1.2, (800, 672, 1.9)), (t_take - .45, 1.0, (510, 1150, 1.3)), (t_deal - .1, t_100 - t_deal - .1, (510, 678, .64)),
          (t_ideal - .1, 1.0, (510, 870, .98)), (t_32 + .4, 2.4, (510, 862, 1.02)),
          (t_guess + .25, t_59 - t_guess - .3, (760, 700, 1.6)), (t_59, 1.6, (770, 690, 1.68)), (t_and9 - .25, .95, (235, 1080, 1.75)), (t_9 + .8, .9, (225, 1090, 1.85)),
          (t_now - .45, .8, (510, 870, 1.0)), (t_rich - .55, .85, (800, 1130, 2.1)), (t_84 - 1.05, 1.1, (790, 452, 2.0)),
          (t_mid - .35, .95, (510, 1010, 1.9)), (t_15 - .1, .8, (510, 1015, 2.0)), (max(t_poor - .1, t_15 + 1.45), 1.2, (149, 1137, 2.5)), (t_tog + .1, 2.2, (149, 1136, 2.58)),
          (t_those - .3, 1.15, (510, 768, .74)), (t_new + .05, .5, (700, 860, .9)), (t_new + .3, 1.75, (XB - 20, 700, .66)), (t_split - .05, 2.0, (XB - 10, 690, .69)),
          (t_half + .05, .95, (XN["half"] + 10, 1050, 1.85)), (t_two + .2, 1.2, (XN["half"], 1055, 1.95)), (t_single - .05, 1.45, (XN["one"] - 60, 915, 1.5)), (t_29, 1.4, (XN["one"] - 70, 918, 1.56)),
          (t_back, t_there - t_back, (510, 860, .95)), (max(t_go - .35, t_there), .6, (740, 760, 1.35)), (t_off - .75, 1.1, (770, 457, 2.4))], mid=(510, 870))

# ---------- the coins of square A: who holds how many, and what flies ----------
FLY = .55
DEALS = [(t_deal - .15, t_100, {"poor": 0, "mid": ALL, "rich": 0}), (t_32 - 1.3, t_32, {"poor": 0, "mid": ALL - IDEAL["rich"], "rich": IDEAL["rich"]}), (t_25 - 1.2, t_25, IDEAL),
         (t_59 - 1.2, t_59, GUESS), (t_84 - 1.75, t_84, {**REAL, "poor": 0}), (t_about, t_about + .5, REAL), (t_home, t_home, GUESS), (t_go, t_off, REAL)]
def flights(A, Z):
    give = [(g, k) for g in ("mid", "poor", "rich") for k in range(int(math.ceil(A[g])) - 1, int(math.ceil(Z[g])) - 1, -1) if k + 1 <= A[g]]; take = [(g, k) for g in ("rich", "mid", "poor") for k in range(int(A[g]), int(Z[g]))]
    return list(zip(give, take))                                                # what stays over (the rounding of the study: 0.7) comes or melts where it lies
STATES = [REAL] + [d[2] for d in DEALS]; MOVES = [flights(x, y) for x, y in zip(STATES, STATES[1:])]
def coins(t):
    """({group: lying}, [flying (x, y, colour, group)], moving?)"""
    k = max([i for i, d in enumerate(DEALS) if t >= d[0]] or [-1])
    if k < 0: return dict(REAL), [], False
    s, e, Z = DEALS[k]; A = STATES[k]
    if t >= e: return dict(Z), [], False
    M = MOVES[k]; n = max(1, len(M) - 1); fly = min(FLY, (e - s) * .6); now = {g: float(int(A[g] + 1e-6)) if M else A[g] for g in A}; air = []
    for i, ((g, u), (h, w)) in enumerate(M):
        a = s + (e - s - fly) * i / n; q = lin(t, a, a + fly)
        if q <= 0: continue
        now[g] -= 1
        if q >= 1: now[h] += 1
        else: z = ease(q, 0, 1); rise = w > u; up = math.sin(math.pi * z) * (14 if rise else 80); air.append((mix(XA[g], XA[h], z), mix(B - TH * u, B - TH * w, math.sin(math.pi / 2 * z) if rise else z) - up, mix(col(g, t), col(h, t), z), h, clamp(q * 3)))
    return now, air, True
NEWDEAL = (("half", t_two, .5), ("next9", t_single + .85, 1.0), ("one", t_29, 1.05))
def newcoins(t):
    """square B: all hundred stand at the 40; the others take theirs from there"""
    now = {"half": 0, "next9": 0, "one": 0}; left = 100.0; air = []
    for g, at, over in NEWDEAL:
        n = NEW[g]; m = math.ceil(n)
        for i in range(m):
            part = min(1, n - i); land = at - over * (1 - (i + 1) / m); q = lin(t, land - .4, land)
            if q <= 0: continue
            left -= part
            if q >= 1: now[g] = round(now[g] + part, 4)
            else: z = ease(q, 0, 1); air.append((mix(XN["next40"], XN[g], z), mix(B - TH * left, B - TH * i, z) - 50 * math.sin(math.pi * z), mix(PALE, col(g, t), z), part))
    return {**now, "next40": round(left, 4)}, air
def col(g, t): return HOT if g in ("rich", "one") else PALE

# ---------- the hundred people, poorest left ----------
t_gather, t_part, t_run, t_four = t_take - .1, t_country - .1, t_new + .05, t_split
def place(name, i):
    c, r = i // 5, i % 5; y = 1157 + 42 * r
    if name == "crowd": return 510 + (c - 9.5) * 33, y
    if name == "far": return XB + (c - 9.5) * 33, y
    if name == "A": return (200 + (c - 3.5) * 33 if c < 8 else 510 + (c - 11.5) * 33 if c < 16 else 820 + (c - 17.5) * 33), y
    if i < 50: return XN["half"] + (c - 4.5) * 33, y
    if i < 90: return XN["next40"] + (c - 13.5) * 33, y
    if i < 99: return XN["next9"] + ((i - 90) // 3 - 1) * 33, 1157 + 42 * ((i - 90) % 3)
    return XN["one"], 1185
WALK = [(0, 0, "A"), (t_gather, .9, "crowd"), (t_part, .9, "A"), (t_run, t_split - t_run - .1, "far"), (t_four, 1.2, "B"), (t_home, 0, "A")]
def spot(i, t):
    k = max(j for j, w in enumerate(WALK) if max(t, 0) >= w[0]); s, o, z = WALK[k]
    if not o: return place(z, i)
    d = .15 * o * ((19 - i // 5) if z == "far" else i // 5) / 19; return mix(place(WALK[k - 1][2], i), place(z, i), ease(t, s + d, s + d + .85 * o))
def in_b(t): return t_four <= t < t_home
def group(i, t): return ("half" if i < 50 else "next40" if i < 90 else "next9" if i < 99 else "one") if in_b(t) else ("poor" if i < 40 else "mid" if i < 80 else "rich")
SPOKEN = [(0, "poor rich"), (t_take, "all"), (a_("richest", 3), "rich"), (t_p25, "poor"), (a_("richest", 4), "rich"), (t_and9, "poor"), (t_now, "rich"), (t_mid, "mid"), (t_poor, "poor"), (t_those, "all"), (t_half, "half"), (t_single, "one"), (t_back, "rich"), (t_off, "poor rich")]
def tint(i, t):
    def c(k, at):
        g = group(i, at); on = SPOKEN[k][1]
        hot = g == "one" or g == "rich" and not (t_take <= at < SPOKEN[2][0]) and not t_run <= at < t_four
        return HOT if hot else LIT if on == "all" or g in on.split() else DIM
    k = max(j for j, s in enumerate(SPOKEN) if t >= s[0]); return mix(c(max(0, k - 1), t), c(k, t), ease(t, SPOKEN[k][0], SPOKEN[k][0] + .4))

# ---------- drawing in the world ----------
def shade(c, f): return tuple(clamp(v * f, 0, 255) for v in c)
def oval(p, x, y, rx, ry, c, a=1): p.d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=p.c(c, a))
def disc(p, v, x, y, c, a=1):
    """one coin, its foot at world (x, y)"""
    k = v.k; X, Y = v.x(x), v.y(y); r, e, h = R * k, EY * k, TH * k; g = max(.9, h * .14)
    if p.dry or X + r < 0 or X - r > W or Y + e < 380 or Y - h - e > H: return
    oval(p, X, Y, r, e, shade(c, .42), a); oval(p, X, Y - g, r, e, shade(c, .86), a); p.d.rectangle([(X - r) * S, (Y - h) * S, (X + r) * S, (Y - g) * S], fill=p.c(shade(c, .86), a)); oval(p, X, Y - h, r, e, c, a)
def piece(p, v, x, y, part, c, a=1):
    """a part of a coin (by its round), lying with the point to the middle, turned to the viewer"""
    k = v.k; X, Y = v.x(x), v.y(y); h = TH * k
    if p.dry or not -200 * k < X < W + 200 * k or a < .01: return
    w = [math.pi / 2 + math.pi * part * (2 * j / 40 - 1) for j in range(41)]; P = lambda f, dy: [((X) * S, (Y - dy) * S)] + [((X + math.cos(q) * R * k * f) * S, (Y - dy + math.sin(q) * EY * k * f) * S) for q in w]
    for j in range(int(h * S) + 1): p.d.polygon(P(1, j / S), fill=p.c(shade(c, .42 if j < 3 else .8), a))
    p.d.polygon(P(1, h), fill=p.c(c, a)); p.d.polygon(P(.86, h), fill=p.c(shade(c, 1.12), a))
def ring(p, v, x, y, c, a=1, w=3, n=36):
    X, Y = v.x(x), v.y(y)
    for j in range(0, n): p.d.arc([(X - R * v.k) * S, (Y - EY * v.k) * S, (X + R * v.k) * S, (Y + EY * v.k) * S], j * 360 / n, (j + .6) * 360 / n, fill=p.c(c, a), width=round(w * S)) if not p.dry and a > .01 else None
def tower(p, v, x, n, c, g, a=1, whole=True):
    full = int(n + 1e-6); rest = n - full; r = R * v.k; y0, y1 = v.y(B), v.y(B - TH * n)
    if n > 0 and a > .5: p.rows.append((max(430, y1), min(y0, 1330))); tally(p, "coins", g, round(n, 4), (v.x(x) - r, y1, v.x(x) + r, y0), a)
    if full and a > .5: p.log.append({"kind": "box", "box": (v.x(x) - r, v.y(B - TH * full), v.x(x) + r, y0), "a": a, "what": "bar", "group": "coins" + g[:0], "id": g, "value": full})
    if p.dry or v.x(x) + r < -5 or v.x(x) - r > W + 5: return
    lo, hi = max(0, int((B - v.w(1960)) / TH) - 3), min(full, int((B - v.w(380)) / TH) + 4)
    for i in range(lo, hi): disc(p, v, x + ((i * 37) % 11 - 5) * .45, B - TH * i, c, a)
    if hi > lo:                                                                 # light from the left, shade on the right, following the round
        for u0, u1, k_, q in [(.2 + .097 * j, .2 + .097 * (j + 1), (0, 0, 0), .045 * (j + 1)) for j in range(8)] + [(-.85 + .07 * j, -.78 + .07 * j, (255, 255, 255), (.05, .1, .15, .1, .05)[j]) for j in range(5)]:
            U = [mix(u0, u1, j / 8) for j in range(9)]; f = lambda u: math.sqrt(1 - u * u) * EY * v.k; ya, yb = v.y(B - TH * hi), v.y(B - TH * lo)
            p.d.polygon([((v.x(x) + u * r) * S, (ya + f(u)) * S) for u in U] + [((v.x(x) + u * r) * S, (yb + f(u)) * S) for u in U[::-1]], fill=p.c(k_, q * a))
    if rest > 1e-3:
        if whole: ring(p, v, x, B - TH * (full + 1), LIT, a * .9, max(1.5, 1.6 * v.k ** .5))
        piece(p, v, x, B - TH * full, rest, c, a)
def label(p, v, x, n, s, name, c, a, moving=False, big=100, extra=0, nc=None):
    """number and name stand on the tower they belong to; they grow less than the picture"""
    z, u = big * v.k ** .62, max(38, 42 * v.k ** .4); X, Y = v.x(x), v.y(B - TH * n) - EY * v.k - 14 - extra
    if a < .02 or X < -160 or X > W + 160: return
    a *= ease(Y, 455 + u + z * .7, 485 + u + z * .7) if Y < 900 else 1                       # never half under the headline
    a *= 1 - ease(Y, 1290, 1330); half = max(wide(name, u, L.body), wide(s, z, "din")) / 2; a *= ease(X - half, 46, 80) * (1 - ease(X + half, 985, 1020))
    if a < .02: return
    p.text(X, Y, name, u, nc or L.soft, a, "ms", L.body); p.text(X, Y - u * 1.02, s, z, c, a, "ms", "din", moving=moving)

def standing(p, v, up, t):
    """the one coin rises towards the viewer until its round is seen; empty at first, then its third (0.3) is put in"""
    ry = mix(EY, R * .62, up); X, Y = v.x(XA["poor"]), v.y(B + EY - ry); rx, ry = R * v.k, ry * v.k; f = ease(t, t_about, t_third)
    part = REAL["poor"] * f; h = TH * v.k * .8
    tally(p, "coins", "poor", REAL["poor"], (X - rx, Y - ry, X + rx, Y + ry), f)
    if p.dry: return
    P = lambda q, a, b, dy: [(X * S, (Y + dy) * S)] + [((X + math.sin(m) * rx * q) * S, (Y + dy - math.cos(m) * ry * q) * S) for m in (math.tau * (a + (b - a) * j / 60) for j in range(61))]
    oval(p, X, Y, rx, ry, (17, 20, 31), show(t, t_poor + .5))
    for j in range(48): p.d.arc([(X - rx) * S, (Y - ry) * S, (X + rx) * S, (Y + ry) * S], j * 7.5, j * 7.5 + 4.6, fill=p.c(LIT, show(t, t_poor + .5)), width=round(3.5 * S))
    if part > .003:
        for j in range(int(h * S), -1, -1): p.d.polygon(P(1, 0, part, j / S), fill=p.c(shade(PALE, .5), 1))
        p.d.polygon(P(1, 0, part, 0), fill=p.c(shade(PALE, .86), 1)); p.d.polygon(P(.86, .0, part, 0), fill=p.c(LIT, 1))
STARS = [((i * 733) % 5200 - 900, (i * 397) % 1150 - 560, 1.4 + (i * 13) % 5 * .35) for i in range(150)]
def sky(p, v):
    p.bg = L.bg; p.d.rectangle([0, 0, W * S, H * S], fill=L.bg)
    if p.dry: return
    for i in range(38):                                                         # lighter towards the ground
        y = 430 + 24 * i; q = clamp(1 - (B - v.w(y + 12)) / 900) * lin(y, 430, 640); p.d.rectangle([0, y * S, W * S, (y + 24) * S], fill=tuple(round(m) for m in mix(L.bg, (38, 45, 72), q)))
    for x, y, r in STARS:
        X, Y = 510 + (x - v.c[0] * .5) * v.k ** .6, 700 + (y - (v.c[1] - 870) * .6) * v.k ** .6
        if 430 < Y < 1300 and 0 < X < W: p.dot(X, Y, r * v.k ** .3, (120, 132, 165), .55 * lin(B - v.w(Y), 100, 500))
def sheet_(p, v, x0, x1, top, tag, a_tag, broken=0):
    X0, X1, Y0, Y1 = v.x(x0), v.x(x1), v.y(B - TH * top), v.y(B)
    if X1 < 0 or X0 > W: return
    if not p.dry:
        p.d.rectangle([X0 * S, Y0 * S, X1 * S, Y1 * S], fill=SHEET)
        for n in range(10, int(top), 10): y = v.y(B - TH * n); p.line([(X0, y), (X1, y)], LINE_, 2, .99)
        w = 5 * v.k ** .4
        if not broken: p.line([(X0, Y0), (X1, Y0)], EDGE, w)
        else:
            for a, b, e in ((X0, v.x(655), v.x(716)), (X1, v.x(944), v.x(922))): p.line([(a, Y0), (b, Y0)], EDGE, w); p.line([(b, Y0), (e, Y0 - abs(e - b) * .8 * broken)], EDGE, w)
    z = max(38, 44 * v.k ** .5); w = wide(tag, z, L.body); X, Y = X0 + 24, Y0 + 24 + z
    if a_tag > .02 and X > 58 and X + w < 1010 and 440 + z < Y < 1300: p.text(X, Y, tag, z, L.soft, a_tag * ease(Y, 440 + z, 500 + z), "ls", L.body, role="year")
def road(p, v):
    for yr in (2010, 2015, 2020):
        x = mix(510, XB, (yr - 2001) / 25); X = v.x(x)
        if -200 < X < W + 200: p.box(X - 4, v.y(B - 175), X + 4, v.y(B), LINE_); p.text(X, v.y(B - 195), str(yr), 110 * v.k, DIM, 1, "ms", "din", free=True) if 170 < X < W - 170 else None
def guess_line(p, v, a, words):
    if a < .02: return
    y = v.y(B - TH * GUESS["rich"]); x0, x1 = v.x(XA["rich"] - 128), v.x(XA["rich"] + 128); z = max(38, 40 * v.k ** .45); p.line([(x0, y), (mix(x0, x1, a), y)], (12, 14, 22), 12 * v.k ** .5, a); p.line([(x0, y), (mix(x0, x1, a), y)], LIT, 6 * v.k ** .5, a)
    w = wide(words, z, L.body); 
    if x0 - 12 - w > 30 and 500 < y < 1280: p.text(x0 - 14, y + z * .33, words, z, LIT, a * lin(y, 500, 540), "rs", L.body)
def onlookers(p, v):
    if p.dry: return
    for i, (x, s) in enumerate(((60, 1.05), (270, .92), (470, 1.1), (690, .95), (890, 1.06), (1080, .9))):
        X = x - ((v.c[0] - 510) * .06) % 210 + 60; y = 1925; c = (33, 38, 56); oval(p, X, y - 205 * s, 58 * s, 68 * s, c); p.d.rounded_rectangle([(X - 118 * s) * S, (y - 125 * s) * S, (X + 118 * s) * S, (y + 200) * S], 80 * s * S, fill=c)

HEAD = Head(L, [(0, "Who owns\nAmerica's wealth?"), (t_close, "The guess was\nnot even close"), (t_take, "100 people,\n100 coins"), (t_ideal, "The ideal:\nwhat people want"), (t_guess, "The guess:\nwhat people believe"),
                (t_now, "The real count,\n2001"), (t_new, "The newest count,\n2026"), (t_back + .3, "The guess\nlooked unfair"), (t_truth, "The truth was\noff the chart")])
SUBS = Subs(C, L); FIRST = "Norton & Ariely 2011"
SRC = [(0, "Numbers: " + FIRST), (t_ideal, FIRST + ", survey of 2005"), (t_now, FIRST + ", wealth of 2001"), (t_new, "Federal Reserve, net worth, 2026 Q3"), (t_back + .3, FIRST + ", survey of 2005"), (t_truth, FIRST + ", wealth of 2001")]
NAMES = {"poor": "poorest 40", "mid": "middle 40", "rich": "richest 20", "half": "poorer 50", "next40": "next 40", "next9": "next 9", "one": "richest 1"}
# numbers of square A: seen from .. to (nothing old under a new title)
ON = {"poor": [(t_25 - .6, t_guess), (t_59 - .3, t_now), (t_those + .55, t_new - .1), (t_there - .5, t_truth), (t_off - .1, 1e9)], "mid": [(t_deal, t_ideal), (t_25 - .5, t_guess), (t_59 - .3, t_now), (t_15 - .32, t_new - .1), (t_there - .5, t_truth), (t_off - .1, 1e9)],
      "rich": [(t_32 - .35, t_guess), (t_59 - .7, t_now), (t_84 - 1.0, t_new - .1), (t_there - .5, t_truth), (t_off - .5, 1e9)]}
def seen(g, t): return max([show(t, a, b + .12, .25, .12) for a, b in ON[g]] + [0])
class Eye:                                                                      # the kit's view and the way back from the picture into the world
    def __init__(self, t): self.v = V.at(t); self.c, self.k = self.v.c, self.v.k; self.x, self.y = self.v.x, self.v.y
    def w(self, y): return self.c[1] + (y - 870) / self.k

def draw(p, t):
    v = Eye(t); sky(p, v); now, air, moving = coins(t); far = v.c[0] > 1300
    tag = "asked in 2005" if t < t_now or t >= t_back and t < t_truth else "wealth of 2001"
    sheet_(p, v, 62, 958, TOP, tag, show(t, t_ideal) if t < t_now else show(t, t_now + .1) if t < t_truth else show(t, t_truth + .1), clamp((now['rich'] - TOP + 1) / 4) if t > t_now else 0)
    sheet_(p, v, XB - 570, XB + 560, TOP, "net worth, 2026", show(t, t_split))
    road(p, v); p.d.rectangle([0, min(H, v.y(B - 14)) * S, W * S, H * S], fill=GROUND) if not p.dry else None
    if not p.dry:
        for x, n in [(x, 1.0) for x in list(XA.values()) + list(XN.values())]: oval(p, v.x(x), v.y(B + 6), R * 1.35 * v.k, EY * 1.7 * v.k, (17, 20, 31))      # what the towers stand on
    # square A
    for g in ("poor", "mid", "rich"):
        if not far and now[g] > 0:
            if not (g == "poor" and t_poor < t < t_those + .5): tower(p, v, XA[g], now[g], col(g, t), g)
    ga = max(1 - ease(t, t_take - .5, t_take - .1), show(t, t_now + .1, t_new + .2, .6), show(t, t_truth - .1, None, .3))
    up = ease(t, t_poor + .7, t_poor + 1.35) * (1 - ease(t, t_those - .3, t_those + .5))
    if up > 0 and not far: standing(p, v, up, t)
    # square B
    if t_new < t < t_home:
        new, fly = newcoins(t)
        for g in XN: tower(p, v, XN[g], new[g], col(g, t), g)
    # people
    P = sorted(((spot(i, t), i) for i in range(100)), key=lambda q: q[0][1])
    for (x, y), i in P:
        x0, y0 = spot(i, t - 1 / FPS); sp = clamp(abs(x - x0) / 5) if abs(x - x0) < 300 else 0; f = math.sin(t * 17 + i * 2.4); X, Y, h = v.x(x), v.y(y), PH * v.k
        if -40 < X < W + 40 and 380 < Y < H + h:
            p.rows.append((Y - h, min(Y, 1330)))
            if not p.dry: oval(p, X, Y, h * .25, h * .06, (14, 16, 25))
            person(p, X, Y - abs(f) * sp * .05 * h, h, tint(i, t), 1, f * sp, group(i, t), i)
    if not far:
        for x, y, c, g, _ in air: disc(p, v, x, y, c)
        guess_line(p, v, ga, "their guess" if t < t_take else "guess: " + say(GUESS["rich"]))
        for g in ("poor", "mid", "rich"):
            n = now[g]; lift = sum(q[4] for q in air if q[3] == g); m = moving
            name = "all the wealth" if t < t_ideal and g == "mid" else NAMES[g]
            label(p, v, XA[g], n + lift, say(n), name, HOT if g == "rich" else INK, seen(g, t), m, extra=0)
        a = 1 - ease(t, t_close, t_close + .2)
        for g in ("poor", "mid"): label(p, v, XA[g], REAL[g], "", NAMES[g], INK, a, nc=INK)
        if a > 0: p.text(v.x(XA["rich"]), v.y(B - 80), "richest", 46 * v.k, L.on_hot, a, "ms", "din"); p.text(v.x(XA["rich"]), v.y(B - 28), "20", 60 * v.k, L.on_hot, a, "ms", "din")
    if t_new < t < t_home:
        for x, y, c, part in fly: disc(p, v, x, y, c) if part == 1 else piece(p, v, x, y, part, c)
        label(p, v, XN["next40"], 100, say(ALL), "all the wealth", INK, show(t, t_split, t_half, .3, .3))
        for g in XN:
            at = {q[0]: q[1] for q in NEWDEAL}.get(g, t_29); a = show(t, {"half": t_two - .15, "one": t_29 - .2}.get(g, t_29 - .1), t_back + .3, .25); n = new[g]
            label(p, v, XN[g], n, say(n), NAMES[g], HOT if g == "one" else INK if g == "half" else L.soft, a, t < at, 100 if g in ("one", "half") else 62)
            if g != "next40" and n == 0: label(p, v, XN[g], 0, "", NAMES[g], INK, show(t, t_split + .7, (t_single if g != "half" else t_two - .4), .3, .2), nc=INK)
    a = show(t, t_third - .2, t_those - .15, .25, .25)
    p.text(66, 690, say(REAL["poor"]), 190, INK, a, weight="din"); p.text(66, 756, "of one coin,", 50, L.soft, a, weight=L.body); p.text(66, 814, "together", 50, L.soft, a, weight=L.body)
    # what lies before the world: mist under the headline, the dark ground of the subtitles
    if not p.dry:
        p.d.rectangle([0, 0, W * S, 425 * S], fill=L.bg)
        for i in range(24): p.d.rectangle([0, (425 + 3 * i) * S, W * S, (428 + 3 * i) * S - 1], fill=p.c(L.bg, (1 - i / 24) ** 1.3))
        for i in range(20): p.d.rectangle([0, (1332 + 3 * i) * S, W * S, (1335 + 3 * i) * S - 1], fill=p.c(GROUND, .96 * (i + 1) / 20))
        p.d.rectangle([0, 1392 * S, W * S, H * S], fill=p.c(GROUND, .96))
    p.log[:] = [k for k in p.log if k["kind"] != "text" or k["box"][3] > 430]
    onlookers(p, v); HEAD.draw(p, t); SUBS.draw(p, t)
    s, w = [q for q in SRC if q[0] <= t][-1]; source(p, L, w, a=1 if s == 0 else show(t, s))

LOOK = [0, 2.6, 4.4, 5.05, 5.7, 6.7, 8.2, 9.6, 11.2, 12.9, 14.3, 16.5, 17.3, 18.1, 19.3, 20.7, 21.8, 23.3, 24.0, 24.9, 25.5, 25.9, 26.8, 27.5, 28.8, 30.0, 31.2, 31.8, 33.0, 34.2, 35.5, 36.3, 37.2, 38.2, 39.5, 40.7, 42.2, 43.3, 43.8, 44.7, 45.6, 46.2, 46.6, 47.3, 48.0, 48.3, 48.6, 50.5]
if __name__ == "__main__":
    job = sys.argv[1]
    if job == "stills": X = [float(x) for x in sys.argv[2:]] or LOOK; stills(draw, X, OUT + "look.png", 8 if len(X) > 8 else len(X), 236 if len(X) > 8 else 460)
    if job == "one": picture(draw, float(sys.argv[2])).save(OUT + "one.png")
    if job == "check": print("\n".join(check(draw, END, T, allow=[w for _, w in SRC])) or "no fault")
    if job == "stand":                                                          # from when to when each number stands, fully seen
        D = {}
        for i in range(0, round(END * FPS), 2):
            p = Pic(i / FPS, dry=True); draw(p, p.t)
            for k in p.log:
                if k["kind"] == "text" and re.fullmatch(r"[\d.]+", k["s"]) and not k.get("moving") and k["a"] > .9:
                    span = D.setdefault(k["s"], []); span[-1].__setitem__(1, p.t) if span and p.t - span[-1][1] < .1 else span.append([p.t, p.t])
        for k, span in D.items(): print(k, [(round(a, 1), round(b, 1), f"{b - a:.1f} s") for a, b in span])
    if job == "film":
        f = film(draw, END, OUT + "film voice.mp4", sound=HERE + "/../voice.wav", procs=4); sheet_of(f, OUT + "sheet voice.png", 1, 8); print(still_time(f))
