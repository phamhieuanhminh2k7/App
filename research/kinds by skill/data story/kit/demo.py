from kit import *; from subtitles import subtitles; from check import check, still_time
HERE = os.path.dirname(os.path.abspath(__file__)); clock = Clock(HERE + "/../remake/words.json"); T = Table(HERE + "/../remake/numbers.json")
tr = Track({"r": 32, "p": 25}, [(clock.at("Their guess"), 1, {"r": 59, "p": 9}), (clock.at("eighty-four"), 1, {"r": 84, "p": .3})])
def draw(p, t):
    v = tr.at(t); p.text(70, 280, "Who owns the wealth?", 76, weight="black")
    for i, k in enumerate("rp"): p.box(150 + 380 * i, 1200, 430 + 380 * i, 1200 - v[k] * 9, [ORANGE, BLUE][i], what="bar", group="g", id=k, value=v[k], r=8); p.text(290 + 380 * i, 1180 - v[k] * 9, f"{v[k]:.0f}" if v[k] >= 1 else "0.3", 80, anchor="ms", moving=v[k] not in (32, 25, 59, 9, 84, .3))
    p.line([(100, 1200), (900, 1200)], SOFT, 4); subtitles(p, t, clock)
if __name__ == "__main__":
    import time; a = time.time(); print("\n".join(check(draw, clock.end, T)) or "no fault", time.time() - a); a = time.time()
    film(draw, 20, sys.argv[1]); print(time.time() - a, still_time(sys.argv[1])); sheet_of(sys.argv[1], sys.argv[1] + ".png", 2, 5)
