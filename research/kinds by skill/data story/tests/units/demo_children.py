import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../../kit", HERE]
from units import *; from check import check, still_time
T = Table(HERE + "/../numbers/child deaths.json"); P = T.series("wrl"); GO, REST = .36, .27      # a move, then a rest on every year the table has
STEPS = [(1.7 + i * (GO + REST) + (.8 if y > 1950 else 0), GO, y, v) for i, (y, v) in enumerate(P[1:])]; LAST = STEPS[-1][0] + GO
dots = Dots(130, 500, 76, P[0][1], [(s, o, v) for s, o, _, v in STEPS], come=(0, .8)); year = Track({"y": P[0][0]}, [(s, o, {"y": y}) for s, o, y, _ in STEPS]); line = Years(140, 880, 1296, [y for y, _ in P])
saved = P[0][1] - P[-1][1]; MORE = f"{saved:.0f} more of every 100 live"; DIED = "of 100 children died before age five"
def draw(p, t):
    y, v = year.at(t)["y"], dots.value(t); m = any(s < t < s + o for s, o, _, _ in STEPS)
    p.text(130, 300, f"{y:.0f}", 150, SOFT, 1, weight="black", moving=m); p.text(890, 300, say(v, 1), 150, INK, 1, "rs", "black", moving=m)
    p.text(130, 372, DIED, 44, INK, 1, weight="bold")
    dots.draw(p, t); line.draw(p, y)
    a = show(t, LAST + .5); p.text(130, 460, MORE, 56, YELLOW, a, weight="black")
if __name__ == "__main__":
    print(f"saved {saved:.2f}, end {LAST:.2f}", check(draw, 12, T, allow=[MORE, DIED, "9.4"]) or "no fault")
    if sys.argv[1:] == ["film"]: film(draw, 12, HERE + "/3 children.mp4", procs=4); sheet_of(HERE + "/3 children.mp4", HERE + "/3 children.png", .75, 7); print(still_time(HERE + "/3 children.mp4"))
    else: stills(draw, [.4, 1.5, 2.4, 3.6, 4.0, 4.9, 6.4, 8, 10, 11.8], HERE + "/look3.png", 5, 380)
