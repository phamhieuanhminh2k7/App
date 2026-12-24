import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "kit"), HERE]
from words import *
from check import check, still_time
R = os.path.join(HERE, "..", "..", "remake"); clock = Clock(os.path.join(R, "words.json")); T = Table(os.path.join(R, "numbers.json"))
ID, GU, RE = ({i: T.value(s, i) for i in (1, 2, 3)} for s in ("ideal", "guess", "real")); NAME = T.d["groups"]
N, P_, G = LOOKS["night"], LOOKS["paper"], LOOKS["signal"]; at = clock.at; SRC = "US wealth in 2001 · Norton & Ariely, 2011"
g, notc = at("guess"), at("not even close")
def once(f, _c={}):
    """builds a thing once per process and look"""
    return lambda *a: _c.setdefault((f, *(x.name for x in a)), None) or _c.__setitem__((f, *(x.name for x in a)), f(*a)) or _c[(f, *(x.name for x in a))]
subs = once(lambda L: Subs(clock, L))

# ---- opening 1: a huge number ----
h1 = once(lambda L: Head(L, [(0, "Of 100 coins, the 20\n*richest people* own")]))
def open1(p, t, L=N):
    start(p, L, 1290); h1(L).draw(p, t); q = ease(t, g - .1, g + .75); z = mix(860, 500, q)
    c = Count(L, 0, 0, z, [(0, RE[1])], anchor="l"); c.draw(p, t, x=mix(510 - c.cell, 60, q), y=mix(1130, 810, q))
    a = show(t, g + .45); d = Count(L, 0, 0, 500, [(0, GU[1])], c=L.pale if L.plate else L.soft); X = d.draw(p, t, a, x=60, y=1235 + 40 * (1 - a)) if a > .01 else (60, 600)
    note(p, L, 640, 700, "in fact", a, 56, L.ink); note(p, L, 640, 1125, "their guess", a, 56, L.ink)
    k = out(t, notc, notc + .45)
    if k > .01: p.line([(50, 1120), (50 + 545 * k, 1120 - 90 * k)], L.hot, 26)
    subs(L).draw(p, t); source(p, L, SRC); crowd(p, L)

# ---- the coins: 100, ten in a row ----
CELL, X0, Y0, RAD = 85, 97, 472, 37
def coin(p, v, L, i, share, c, a=1, scale=1):
    x, y, r = v.x(X0 + CELL * (i % 10)), v.y(Y0 + CELL * (i // 10)), RAD * v.k * scale
    if y < -r or y > H + r or x < -r or x > W + r: return
    if share >= 1: p.dot(x, y, r, c, a)
    else:
        w = max(4, 3 * v.k ** .6); p.dot(x, y, RAD * v.k, L.pale); p.dot(x, y, RAD * v.k - w, L.bg)
        if share > 0: b = [(x, y)] + [(x + r * math.sin(z * 2 * math.pi * share / 40), y - r * math.cos(z * 2 * math.pi * share / 40)) for z in range(41)]; p.area(b, c, a)
h2 = once(lambda L: Head(L, [(0, "20 of 100 people own\n*84 of 100 coins*"), (g - .1, "20 of 100 people own\n*59*, people guessed"), (notc, "They missed\n*25 of the coins*")]))
def open2(p, t, L=N):
    start(p, L, 1300); h2(L).draw(p, t); v = View().at(0)
    for i in range(100):
        if i < 59: coin(p, v, L, i, 1, L.hot)
        elif i < 84:
            gone = ease(t, g + .012 * (83 - i), g + .3 + .012 * (83 - i)); back = pop(t, notc + .018 * (i - 59), notc + .3 + .018 * (i - 59))
            if gone > 0: coin(p, v, L, i, 0, L.hot)
            sc = 1 - gone if t < notc else back
            if sc > .02: coin(p, v, L, i, 1, L.hot, 1, sc)
        elif i < 99: coin(p, v, L, i, 1, L.pale)
        else: coin(p, v, L, i, RE[3], L.ink)
    subs(L).draw(p, t); source(p, L, SRC); crowd(p, L)

# ---- opening 3: a question, the answer hidden ----
h3 = once(lambda L: Head(L, [(0, "How many of 100 coins\ndo the *richest 20* own?")]))
def open3(p, t, L=N):
    start(p, L, 1290); h3(L).draw(p, t); x0, x1, y = 60, 960, lambda v: 1290 - v * 8.4; up = ease(t, notc - .1, notc + .8); edge = mix(0, 66, up)
    if up > 0: p.box(x0, y(RE[1]), x1, 1290, L.hot, what="bar", group="q", id="real", value=RE[1])
    p.box(x0, y(100), x1, y(edge), L.pale)
    for k in range(int(edge // 6) + 1, 17): p.box(x0, y(k * 6) - 2, x1, y(k * 6) + 2, L.bg, .35)      # a shutter
    p.box(x0, y(edge) - 16, x1, y(edge), L.ink)
    p.text(mix(690, 510, up), mix(1010, 690, up), "?", mix(620, 300, up), L.ink, anchor="ms", weight=L.num)
    a = show(t, g + .1); q = out(t, g + .1, g + .6)
    if a > .01: c = L.on_hot if edge > 55 else L.ink; p.line([(x0, y(59)), (mix(x0, x1, q), y(59))], c, 8, a); note(p, L, 90, y(59) + 62, "they guessed 59", a, 56, c)
    subs(L).draw(p, t); source(p, L, SRC); crowd(p, L)
def openings(p, t): i = min(2, int(t / 5.4 + 1e-6)); (open1, open2, open3)[i](p, max(0, t - 5.4 * i))

# ---- bars: guess, then the real count ----
now, land1, land2, land3 = at("real count."), at("eighty-four"), at("fifteen."), at("a third")
hb = once(lambda L: Head(L, [(0, "Their *ideal* country"), (at("Their guess") , "What people *guessed*"), (now, "The *real* count")], size=L.head_size + 12))
BX = {1: (60, 340), 2: (370, 650), 3: (680, 960)}; K = 8.6
fill = {1: Track({"v": ID[1]}, [(17.4, .9, {"v": GU[1]}), (now, .5, {"v": 0}), (land1 - .95, .45, {"v": GU[1]}), (land1 - .42, .42, {"v": RE[1]})]),
        2: Track({"v": ID[2]}, [(17.4, .9, {"v": GU[2]}), (now, .5, {"v": 0}), (land2 - .6, .6, {"v": RE[2]})]), 3: Track({"v": ID[3]}, [(17.4, .9, {"v": GU[3]}), (now, .5, {"v": 0}), (land3 - .5, .5, {"v": RE[3]})])}
def bars(p, t, L=N):
    g0 = 1215; start(p, L, g0); real = t >= now + .5
    for i, (a, b) in BX.items():
        v = fill[i].at(t)["v"]; rest = any(abs(v - q[i]) < 1e-6 for q in (ID, GU, RE)); w = "bar"
        p.box(a, g0 - v * K, b, g0, L.hot if i == 1 else L.pale, what=w, group="b", id=i, value=v, r=0)
        if t > now: s = show(t, now, into=.4); y = g0 - GU[i] * K; c = L.on_hot if v > GU[i] + 6 else L.soft; p.dashed((a, y), (b, y), c, 5, s, 18, 12); note(p, L, (a + b) / 2, y + (50 if i == 1 else -20), f"guess {GU[i]:.0f}", s, 42, c, "ms") if i != 1 or v < 40 or v > 66 else None
        if i > 1 and rest and v > 0: aa = show(t, {2: land2, 3: land3}[i] if t > now else 0, into=.15); high = v * K > 120; p.text((a + b) / 2, g0 - v * K + (100 if high else -22 if not (t > now and i == 3) else -22), f"{v:.0f}" if v >= 1 else f"{v:.1f}", 96 if v >= 1 else 62, L.ink, aa, "ms", L.num)
        p.text((a + b) / 2, g0 + 68, NAME[str(i)], 46, L.g_ink if i == 1 else L.g_soft, 1, "ms", L.body)
    z = show(t, now + .3, land1 - .8)
    if t > now + .3 and z > .01: p.text(560, 715, "?", 440, L.soft, z, "ms", L.num)
    hb(L).draw(p, t); who = (1,) if t < at('The middle') else (2,) if t < at('And the poorest') else (3,); v = fill[1].at(t)["v"]; a = 1 if t < now else 1 - ease(t, now, now + .2) if t < now + .3 else show(t, land1 - .95)
    c = Count(L, 0, 0, 440, [(0, v)]); mv = not any(abs(v - q[1]) < 1e-6 for q in (ID, GU, RE)) or (t < land1 and real)
    if a > .02: c.draw(p, t, a, x=390, y=715); p.log[-1]["moving"] = mv; note(p, L, 402, 790, "of 100 coins", a, 54, L.ink)
    subs(L).draw(p, t); source(p, L, SRC); crowd(p, L, who)

# ---- the last picture ----
u, tr = at("unfair."), at("truth")
he = once(lambda L: Head(L, [(0, "The richest 20 of 100\nown *how much*?"), (at("off the"), "The richest 20 of 100\nown *84 of 100 coins*")]))
def last(p, t, L=N):
    g0 = 1215; start(p, L, g0); he(L).draw(p, t); k = 8.6; r = Track({"v": 0}, [(tr - .1, .45, {"v": GU[1]}), (at("off the") - .1, .55, {"v": RE[1]})]).at(t)["v"]
    for a, b, v, c, i, on, name in ((60, 495, GU[1], L.pale, "guess", L.ink, "their guess"), (525, 960, r, L.hot, "real", L.on_hot, "the real count")):
        p.box(a, g0 - v * k, b, g0, c, what="bar", group="e", id=i, value=v); m = i == "real" and v != RE[1]
        if v > 45: Count(L, (a + b) / 2, g0 - v * k + 285, 330, [(0, v)], anchor="m", c=on).draw(p, t); p.log[-1]["moving"] = m
        p.text((a + b) / 2, g0 + 70, name, 52, L.g_ink, 1, "ms", L.body)
    z = show(t, 0, tr + .05)
    if z > .01: p.text(742, 1130, "?", 440, L.soft, z, "ms", L.num)
    subs(L).draw(p, t); source(p, L, SRC); crowd(p, L)
def beats(p, t): bars(p, t + 23.0) if t < 6.2 else last(p, t - 6.2 + 46.6)
def looks(p, t): i = min(2, int(t // 4)); bars(p, t % 4 + 24.4, (N, P_, G)[i])

# ---- closer: the hundredth coin ----
cam = View([(at("poorest forty?", line=6) - .3, 1.7, (X0 + CELL * 9, Y0 + CELL * 9, 7.4)), (33.6, 1.5, (510, 860, 1))], mid=(510, 860))
hc = once(lambda L: Head(L, [(0, "The richest 20 own *84*,\nthe middle 40 own 15"), (at("And the poorest"), "And the poorest 40\nof 100 people?"), (at("about a third"), "They share a third\nof one coin"), (34.4, "They share a third\nof one coin")]))
def closer(p, t, L=N):
    t += 27.2; start(p, L, 1300); v = cam.at(t)
    for i in range(100): coin(p, v, L, i, *((1, L.hot) if i < 84 else (1, L.pale) if i < 99 else (RE[3], L.ink)))
    a = show(t, at("about a third"), 33.55); x, y = v.x(X0 + CELL * 9), v.y(Y0 + CELL * 9)
    if a > .01: p.text(x - 60, y + 135, "0.3", v.size(75), L.ink, a, "ms", L.num); note(p, L, x - 60, y + 192, "of a coin", a, 48, L.soft, "ms")
    window(p, L, 408, 1300, lin(v.k, 1, 1.5)); hc(L).draw(p, t); subs(L).draw(p, t); source(p, L, SRC); crowd(p, L, (2,) if t < at("And the poorest") else (3,) if t < 34.4 else (1,))

def oldsubs(p, t):
    import subtitles as K; global subs; keep = subs; subs = lambda L: type("X", (), {"draw": staticmethod(lambda p, t: K.subtitles(p, t, clock))}); bars(p, t); subs = keep

if __name__ == "__main__":
    import time; OUT = "C:/Users/Quan/kinds-work/data story/words/"; os.makedirs(OUT, exist_ok=True); J = {"openings": (openings, 16.2), "beats": (beats, 12), "closer": (closer, 8.4), "looks": (looks, 12)}
    if sys.argv[1] == "contrast":
        for L in LOOKS.values(): print(L.name, [(n, r, "ok" if r >= m else f"BELOW {m}") for n, r, m in contrasts(L)])
    if sys.argv[1] == "subs":
        import subtitles as K
        for name, P in (("kit", K.pieces(clock)), ("mine", subs(N).P)):
            d = [(P[i + 1][0]["s"] if i + 1 < len(P) else clock.end + .5) - q[0]["s"] for i, q in enumerate(P)]; print(name, len(P), "pieces, shortest", round(min(d), 2), "s, under .8 s:", sum(x < .8 for x in d), ", most letters a second", round(max(len(" ".join(w["w"] for w in q)) / x for q, x in zip(P, d)), 1)); print("  " + " | ".join(" ".join(w["w"] for w in q) for q in P))
    if sys.argv[1] == "still":      # still <function> <look or -> seconds...
        f = globals()[sys.argv[2]]; D = (lambda p, t: f(p, t)) if sys.argv[3] == "-" else (lambda p, t: f(p, t, LOOKS[sys.argv[3]])); ts = [float(x) for x in sys.argv[4:]]
        file = f"{OUT}{sys.argv[2]}-{sys.argv[3].strip('-')}.png"; stills(D, ts, file, 4 if len(ts) > 3 else len(ts), 1080 if len(ts) == 1 else 480); print(file)
    if sys.argv[1] == "film":
        for k in sys.argv[2:] or J: f, s = J[k]; a = time.time(); print(k, check(f, s, T, allow=[]) or "no fault"); film(f, s, k + ".mp4", procs=4); print(round(time.time() - a), "s", still_time(k + ".mp4")); sheet_of(k + ".mp4", k + ".png", .75 if s < 11 else 1, 6 if s < 11 else 6, 300)
