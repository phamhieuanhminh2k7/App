"""The clips of this test. python demos.py <name> still t1 t2 ... | film | check"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../../kit", HERE]
from kit import *; from check import check, still_time; from lines import *
N, C = Table(HERE + "/../numbers/norway cars.json"), Table(HERE + "/../numbers/coal uk.json")
def head(p, t, L):
    for a, b, s in L:
        if a <= t < b:
            k = show(t, a, b, .3, .2)
            for n, l in enumerate(lines_of(s, 76, 860, "black")): p.text(60, 270 + 88 * n, l, 76, INK, k, weight="black")
def src(p, s): p.text(60, 1535, "Our World in Data. " + s, 34, SOFT, role="source")

A = Lines(N, {"nor": ORANGE}, {"x": 2011, "hi": 10}, [(.5, 1.7, {"x": 2013}), (4, 1.4, {"hi": 100}), (6.2, 1.9, {"x": 2020}), (9, 1.1, {"x": 2025})], years=[2011, 2013, 2020, 2025], ticks=(5, 10, 50, 100), keep=[("nor", 2020, -80, -22)])
def scale(p, t): head(p, t, [(0, 3.4, "Norway's electric cars took off?"), (3.4, 6.1, "Not yet. Same line, true size:"), (6.1, 20, "THIS is taking off.")]); A.draw(p, t); src(p, "With plug-in hybrids.")
B = Lines(N, {"nor": ORANGE, "chn": SOFT, "wrl": GREY}, {"x": 2011}, [(.4, 1.5, {"x": 2015}), (2.8, 1.5, {"x": 2020}), (5.0, 1.4, {"x": 2025}), (7.3, .5, {"focus": "nor"}), (9.0, .5, {"focus": None}), (9.0, .5, {"f.wrl": .28})], years=[2011, 2015, 2020, 2025], ticks=(50, 100), rings=[(7.3, 9.0, "nor", 2020, "3 of every 4", -170, -50)], gaps=[(9.3, 99, "nor", "chn", 2025, "points apart")])
def race(p, t): head(p, t, [(0, 7.1, "New cars that are electric"), (7.1, 9.1, "Norway in 2020:"), (9.1, 20, "China is still far behind")]); B.draw(p, t); src(p, "With plug-in hybrids.")
G = Lines(C, {"coal": ORANGE}, {"x": 1990, "hi": 70}, [(.6, 1.6, {"x": 2000}), (3.0, 1.6, {"x": 2012}), (8.0, 1.6, {"x": 2025})], years=[1990, 2000, 2012, 2025], ticks=(25, 50), guesses=[(4.9, 7.9, "coal", 2025)], keep=[("coal", 1990, 70, -30), ("coal", 2012, -62, -22)], bands=[(10.2, 99, 2012, 2016, "39% to 9% in 4 years")], box=(160, 690, 745, 1210))
def guess(p, t): head(p, t, [(0, 4.8, "Britain's electricity from coal"), (4.8, 7.9, "Now guess: where is it in 2025?"), (9.5, 20, "Almost nothing.")]); G.draw(p, t); src(p, "Dots: the years we have.")
K = Lines(C, {"coal": ORANGE, "gas": SOFT, "wind": BLUE}, {"x": 1990, "hi": 70}, [(.5, 1.6, {"x": 2000}), (2.9, 1.6, {"x": 2012}), (5.3, 1.3, {"x": 2016}), (7.4, 1.5, {"x": 2025})], years=[1990, 2000, 2012, 2025], ticks=(25, 50), box=(160, 690, 745, 1210))
def cross(p, t): head(p, t, [(0, 1.9, "Where Britain's power comes from"), (1.9, 4.3, "2000: gas is ahead of coal"), (4.3, 6.4, "2012: coal is ahead again"), (6.4, 8.8, "2016: even wind beats coal"), (8.8, 20, "2025: coal is almost gone")]); K.draw(p, t); src(p, "Dots: the years we have.")
D = {"scale": (scale, 11.5), "race": (race, 11.8), "guess": (guess, 12), "cross": (cross, 11)}
if __name__ == "__main__":
    n, how, *ts = sys.argv[1:]; f, sec = D[n]; big = "C:/Users/Quan/kinds-work/data story/lines/"
    if how == "still": stills(f, [float(x) for x in ts], big + n + ".png", 6, 330)
    if how == "one": picture(f, float(ts[0])).save(big + n + " one.png")
    if how == "check": print(n, "\n".join(check(f, sec, C if n in ("guess", "cross") else N, allow=ts)) or "no fault")
    if how == "film": film(f, sec, HERE + f"/{n}.mp4", procs=4); sheet_of(HERE + f"/{n}.mp4", HERE + f"/{n} sheet.png", 1, 6, 300); print(n, still_time(HERE + f"/{n}.mp4"))
