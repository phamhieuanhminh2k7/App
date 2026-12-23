"""Why is a stepped fall sometimes one tick off, and what cures it? And: may a thing be moved by tp on pictures with no step?"""
from lib import *
from t3_clip import S, F, real, H
def tick_of(g): return None if g is None else min(range(34), key=lambda k: abs(real(k) - g))
def high(o, n):
    q = [red(pic(o, i + 1)) for i in range(n)]
    return [None if not r else G + 7 + (640 - r[1]) / 68.2 - .5 for r in q]
def fall(rate, settle, n=26):          # the block summoned first, in a frame of its own; the server slowed or not
    fr = [{"cmd": [f"tick rate {rate}", "tick freeze"], "settle": 10}, {"cmd": [S], "settle": 25}]
    fr += [{"cmd": ["tick step 1"], "settle": settle, "file": F(i + 1)} for i in range(n)]
    l, o = film(f"race-{rate}-{settle}", [], fr)
    t = [tick_of(g) for g in high(o, n)]
    print("tick shown minus tick wanted:", [None if a is None else a - i - 1 for i, a in enumerate(t)])
def moved(kind):                       # clock at the right share (1,1,0) AND the thing put in place on every picture
    y = lambda i: real(i * 2 / 3)
    s = S.replace("Time:1", "Time:1,NoGravity:1b") if kind == "entity" else f"summon block_display {X} {G+H} 0 {{Tags:[\"clock_ck\"],block_state:{{id:\"minecraft:red_concrete\"}}}}"
    at = (X + .5, .5) if kind == "entity" else (X, 0)
    fr = [{"cmd": ["tick freeze"], "settle": 10}, {"cmd": [s, "tick step 1"], "settle": 10}]
    for i in range(38):
        fr.append({"cmd": [f"tp @e[tag=clock_ck,limit=1] {at[0]} {y(i):.4f} {at[1]}"] + (["tick step 1"] if i % 3 else []), "settle": 3, "file": F(i + 1)})
    l, o = film(f"moved-{kind}", [], fr)
    g = high(o, 38)
    print("off from the wanted height:", [None if a is None else round(a - y(i), 2) for i, a in enumerate(g)])
    mc_film.video(o, f"{HERE}/fall {kind} right share.mp4"); mc_film.sheet(o, f"{HERE}/fall {kind} right share sheet.png", [1, 8, 15, 22, 30, 38], 240)
if __name__ == "__main__":
    a = sys.argv[1:]
    moved(a[1]) if a[0] == "moved" else fall(int(a[1]), int(a[2]))
