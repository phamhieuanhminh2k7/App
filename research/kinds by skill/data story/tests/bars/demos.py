"""python demos.py check | stills | film   (the four clips of the test 'bars')"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../../kit"]
from bars import *; from subtitles import subtitles; from check import check, still_time
C = Table(HERE + "/../numbers/co2 race.json"); N = Table(HERE + "/../../remake/numbers.json")
def head(p, t, s, a, b=None, y=268, size=70, c=INK, x=60): p.text(x, y, s, size, c, show(t, a, b), weight="black")
def source(p, s): p.text(60, 1590, s, 34, GREY, weight="regular")
# 1 the race
k1 = Clock(estimate(["In 1990, America put out twice as much CO2 as China.", "2005: almost level.", "2006: China is in front.", "And 2024: two and a half times America."], 150))
s = k1.at; race = Race(C, ["chn", "usa", "ind", "rus", "jpn", "deu"], "chn", 1990, [(s("2005:") - .7, 1.3, {"year": 2005}), (s("2006:"), .9, {"year": 2006}), (s("And") - .1, 1.9, {"year": 2024})], start=-.25, rival="usa")
def d1(p, t): p.text(60, 268, "CO₂ in one year", 76, weight="black"); p.text(60, 335, "billion tonnes, six countries", 42, SOFT); race.draw(p, t); subtitles(p, t, k1); source(p, "Our World in Data, Global Carbon Budget 2026")
# 2 belief, then reality
k2 = Clock(estimate(["Their guess: fifty-nine coins for the richest twenty.", "The poorest forty? Not nine. A third of one coin.", "And the richest? Off the chart. Eighty-four."], 150)); g, r = ({i: N.value(q, x) for i, x in (("rich", 1), ("mid", 2), ("poor", 3))} for q in ("guess", "real"))
s = k2.at; t0, t1 = s("Not nine."), s("Off the")
cols = Columns([("rich", "richest 20"), ("mid", "middle 40"), ("poor", "poorest 40")], g, [(t0, .9, {"poor": r["poor"]}), (t0 + 1.0, .9, {"mid": r["mid"]}), (t1 - .5, 1.1, {"rich": r["rich"]}), (t1 + .75, .8, {"scale": 10.4})], "rich", 15, ghost=(t0 - .1, "guess"), start={"rich": -.3, "mid": 1.9, "poor": s("The poorest") - .2})
def d2(p, t):
    cols.draw(p, t); a = t0 - .1
    for w, x, y in (("Their guess", 0, a), ("The real count", a + .3, None)): p.text(960, 290, w, 72, INK, show(t, x, y), anchor="rs", weight="black", halo=12)
    p.text(960, 350, "100 people, 100 coins", 42, SOFT, anchor="rs", halo=10); subtitles(p, t, k2); source(p, "Norton & Ariely 2011; wealth of 2001")
# 3 and 4 how many times
co = Stack(C.value("chn", 2024), C.value("usa", 2024), ("China", "United States"), 1.8, 1.6, unit=1e9, start=-.2)
def d3(p, t): p.text(60, 268, "One China =", 76, weight="black"); p.text(60, 335, "CO₂ in 2024, billion tonnes", 42, SOFT); co.draw(p, t); source(p, "Our World in Data, Global Carbon Budget 2026")
we = Stack(N.fact("top1_now"), N.fact("half_now"), ("1 person", "50 people"), 1.8, 2.8, fmt="{:g}", start=-.2)
def d4(p, t): p.text(60, 268, "Richest 1, poorest 50", 72, weight="black"); p.text(60, 335, "of 100 people sharing 100 coins", 42, SOFT); we.draw(p, t); source(p, "Federal Reserve, 2026 Q3")
ALL = {"race": (d1, k1.end + 1.2, C, ()), "belief": (d2, k2.end + 1.4, N, ()), "stack co2": (d3, 5.5, C, ("2.5×", "1×", "2×")), "stack wealth": (d4, 6.8, N, ("11.6×", "Federal Reserve, 2026 Q3"))}
if __name__ == "__main__":
    big = "C:/Users/Quan/kinds-work/data story/bars/"; os.makedirs(big, exist_ok=True); do = sys.argv[1]
    for n, (d, sec, T, al) in ALL.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        print("==", n, round(sec, 1), "s")
        if do == "check": print("\n".join(check(d, sec, T, al)) or "no fault")
        if do == "stills": stills(d, [sec * (i + .5) / 15 for i in range(15)], big + n + " stills.png", 5, 360)
        if do == "film": f = film(d, sec, n + ".mp4", procs=4); print(still_time(f)); sheet_of(f, n + ".png", .5, 6, 300)
