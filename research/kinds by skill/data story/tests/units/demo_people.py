import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../../kit", HERE]
from units import *; from check import check, still_time
T = Table(HERE + "/../../remake/numbers.json"); G = T.d["groups"]; C = {"1": ORANGE, "2": SOFT, "3": BLUE}; N = {"1": 20, "2": 40, "3": 40}
grid0 = block(20, 2, 132, 520, 84, 92, "1", INK, 82) + block(40, 4, 300, 520, 84, 92, "2", INK, 82) + block(40, 4, 636, 520, 84, 92, "3", INK, 82)
X = {"1": 195, "2": 510, "3": 825}
three = sum([block(N[g], 5, X[g] - 2 * 52, 640, 52, 80, g, C[g], 70) for g in "123"], [])
four = [("one", 1, 1, 100, YELLOW), ("next9", 9, 3, 262, GREY), ("next40", 40, 5, 490, GREY), ("half", 50, 6, 800, GREY)]
split = sum([block(n, c, x - (c - 1) * 26, 640, 52, 80, g, col, 70) for g, n, c, x, col in four], [])
folk = People(grid0, [(2.0, .5, recolour(grid0, C)), (3.0, 1.3, three), (6.2, 1.5, split)], come=(0, 1.5))
def draw(p, t):
    folk.draw(p, t)
    a = show(t, .2, 2.9); p.text(510, 330, "100 people", 110, INK, a, "ms", "black")
    for g in "123":
        a = show(t, 4.2, 6.2); w = G[g].split(); p.text(X[g], 480, w[1], 130, C[g], a, "ms", "black"); p.text(X[g], 540, w[0], 48, C[g], a, "ms", "bold")
    a = show(t, 7.6); p.text(64, 520, "1 of 100", 110, YELLOW, a, weight="black")
if __name__ == "__main__":
    print("closest on the way / standing:", folk.closest()); print(check(draw, 9, T) or "no fault")
    if sys.argv[1:] == ["film"]: film(draw, 9, HERE + "/1 people.mp4", procs=4); sheet_of(HERE + "/1 people.mp4", HERE + "/1 people.png", .5, 9); print(still_time(HERE + "/1 people.mp4"))
    else: stills(draw, [.4, .8, 1.9, 2.3, 3.4, 3.7, 4.0, 5, 6.6, 6.95, 7.2, 8.5], HERE + "/look1.png", 6, 330)
