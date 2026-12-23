import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../../kit", HERE]
from units import *; from check import check, still_time
T = Table(HERE + "/../../remake/numbers.json")
WHO = [("top1_now", 1, "richest 1", 155, YELLOW), ("next9_now", 9, "next 9", 392, SOFT), ("next40_now", 40, "next 40", 628, SOFT), ("half_now", 50, "poorest 50", 862, BLUE)]
folk = People(sum([block(n, 10 if n > 9 else n, x - (min(n, 10) - 1) * 10.5, 1140, 21, 42, g, c, 40) for g, n, _, x, c in WHO], []))
coins = Coins({"bank": (510, 560, 5, "heap"), **{g: (x, 1040, 4) for g, _, _, x, _ in WHO}}, {"bank": 100}, [(1.2, 2.4, {g: T.fact(g) for g, *_ in WHO})], come=(0, .9), size=84)
def draw(p, t):
    folk.draw(p, t); p.line([(60, 1044), (960, 1044)], GRID, 4); p.text(60, 230, "The newest count, 2026", 76, INK, weight="black")
    for g, n, w, x, c in WHO: p.text(x, 1088, w, 42, c, 1, "ms", "bold")
    coins.draw(p, t); coins.numbers(p, t, {"top1_now": YELLOW})
if __name__ == "__main__":
    print(check(draw, 6, T) or "no fault")
    if sys.argv[1:] == ["film"]: film(draw, 6, HERE + "/4 newest.mp4", procs=4); sheet_of(HERE + "/4 newest.mp4", HERE + "/4 newest.png", .4, 8); print(still_time(HERE + "/4 newest.mp4"))
    else: stills(draw, [.5, 1.6, 2.2, 3.0, 5], HERE + "/look4.png", 5, 380)
