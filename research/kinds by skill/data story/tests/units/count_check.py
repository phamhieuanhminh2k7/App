"""Counts what is drawn, twice: out of the log of every picture, and out of the finished pictures at rest by their points alone (which know nothing of the log)."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../../kit", HERE]
from units import *; import demo_people as A, demo_coins as B, demo_children as C, demo_newest as D
bad = 0
def same(what, got, want, tol=1e-6):
    global bad; ok = abs(got - want) <= tol; bad += not ok
    if not ok or what[0] != ".": print("ok " if ok else "BAD", what, got, "should be", want)
def log(m, t): p = Pic(t, dry=True); m.draw(p, t); return p
for i in range(9 * FPS): same(".people", sum(v for v in counted(log(A, i / FPS), "person").values()), 100)
for m, end in ((B, 12), (D, 6)):                                              # every picture: no coin lost or made; the number over a pile = the coins in it
    for i in range(30, end * FPS):
        t = i / FPS; p = log(m, t); u = [x for x in p.log if x["kind"] == "unit" and x["what"] == "coin"]; gone = [k for k in u if k["flying"] and k["a"] < 1]
        same(f".{m.__name__} {t:.2f} all", sum(x["value"] for x in u if x not in gone), 100 - max(m.coins.missing(t), 0) - sum(x["value"] for x in gone if m.coins.missing(t) == 0), .001)
        n = counted(p, "coin")
        for x in p.log:
            if x.get("what") == "count": same(f".{m.__name__} {t:.2f} pile {x['group']}", float(x["s"]), n.get(("coin", x["group"]), 0), .001)
for i in range(30, 14 * FPS): t = i / FPS; p = log(C, t); n = counted(p, "dot"); same(f".dots {t:.2f}", n["dot", "dark"], C.dots.value(t), .001); same(".dots all", sum(n.values()), 100, .001)
print("every picture's log counted; faults:", bad)
def coins_seen(m, t, table, wide_):
    m.coins.ghosts = False; im = picture(m.draw, t); m.coins.ghosts = True; one = None      # the outlines are not coins: off for the measuring
    for g, want in table.items():
        x = m.coins.places[g][0]; h = m.coins.top(g, t); n, pts = seen_in_picture(im, (x - wide_ / 2, h - 4 if want >= 1 else 995, x + wide_ / 2, 1041), colour=GOLD, near=70); full = math.floor(want + 1e-6)
        top = h - 4 if want >= 1 else 995; z = light(im, (x - wide_ / 2, top, x + wide_ / 2, 1041)); one = one or z / want; same(f"{m.__name__} {t} s, pile {g}: separate coins seen", n, math.ceil(want - 1e-6)); same(f"   gold measured, in coins", round(z / one, 3), want, .004 * want + .02)
coins_seen(B, 4.3, B.state("ideal"), 268); coins_seen(B, 7.35, B.state("guess"), 268); coins_seen(B, 11.5, B.state("real"), 268); coins_seen(D, 5.5, {g: T_ for g, T_ in ((w[0], D.T.fact(w[0])) for w in D.WHO)}, 180)
im = picture(A.draw, 5.5)
for g in "123": same(f"people {g}: heads and bodies seen", seen_in_picture(im, (A.X[g] - 140, 560, A.X[g] + 140, 1220), 90)[0] / 2, A.N[g])
im = picture(A.draw, 1.9); same("people in the first picture", seen_in_picture(im, (60, 430, 1000, 1360), 90)[0] / 2, 100)
im = picture(A.draw, 8.5); same("yellow people alone", seen_in_picture(im, (60, 560, 1000, 1330), colour=YELLOW)[0] / 2, 1)
for t, (y, v) in ((1.5, C.P[0]), (C.LAST + .2, C.P[-1])):
    im = picture(C.draw, t); box = (130, 500, 890, 1262); cell = lambda k: tuple(z + w * 38 for z, w in zip(C.dots.spot(k) * 2, (-1, -1, 1, 1))); on, off = light(im, cell(99), 1), light(im, cell(0), 1); on2 = light(im, cell(12), 1) if y > 2000 else on
    k = int(v); part = (light(im, cell(k), 1) - on2) / (off - on2); dark = sum(light(im, cell(j), 1) < (on2 + off) / 2 for j in range(100) if j != k); same(f"children {y:.0f}: dark dots seen, with the measured part of one", round(dark + part, 2), v, .06)
print("faults:", bad)
