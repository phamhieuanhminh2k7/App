import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../../kit", HERE]
from units import *; from check import check, still_time
T = Table(HERE + "/../../remake/numbers.json"); G = T.d["groups"]; C = {"1": ORANGE, "2": SOFT, "3": BLUE}; N = {"1": 20, "2": 40, "3": 40}; X = {"1": 195, "2": 510, "3": 825}
state = lambda s: {str(int(k)): v for k, v in T.series(s)}
folk = People(sum([block(N[g], 10, X[g] - 4.5 * 27, 1152, 27, 56, g, C[g], 52) for g in "123"], []))
STEPS = [(1.2, 1.9, "ideal"), (4.4, 1.6, "guess"), (7.4, 1.7, "real")]; ROUND = "the paper's rounded figures add to 99.3"
coins = Coins({"bank": (510, 640, 5, "heap"), **{g: (X[g], 1040, 6) for g in "123"}}, {"bank": 100}, [(s, o, state(n)) for s, o, n in STEPS], come=(0, .9))
def draw(p, t):
    folk.draw(p, t); p.line([(60, 1044), (960, 1044)], GRID, 4)
    for g in "123": p.text(X[g], 1090, G[g], 44, C[g], 1, "ms", "bold")
    p.text(60, 230, "100 coins: all the wealth", 68, INK, show(t, 0, 1.2), weight="black")
    for (s, o, n), e in zip(STEPS, [4.4, 7.4, None]): p.text(60, 230, T.name(n), 84, YELLOW if n == "real" else INK, show(t, s + .05, e), weight="black")
    a = show(t, 9.3); coins.draw(p, t); coins.numbers(p, t, skip=("3",) if a else ())
    if a: x, y = coins.spot("3", 0); big_coin(p, 825, 720, 110, state("real")["3"], a, (x, y, 20)); p.text(825, 530, say(state("real")["3"]), 96, INK, a, "ms", "black"); p.text(825, 586, "of one coin", 44, INK, a, "ms", "bold")
    p.text(510, 1375, ROUND, 34, GREY, show(t, 9.3), "ms")
if __name__ == "__main__":
    print(check(draw, 12, T, allow=[ROUND]) or "no fault")
    if sys.argv[1:] == ["film"]: film(draw, 12, HERE + "/2 coins.mp4", procs=4); sheet_of(HERE + "/2 coins.mp4", HERE + "/2 coins.png", .5, 8); print(still_time(HERE + "/2 coins.mp4"))
    else: stills(draw, [.5, 1.7, 2.4, 3.5, 4.9, 5.4, 6.8, 7.9, 8.5, 11], HERE + "/look2.png", 5, 380)
