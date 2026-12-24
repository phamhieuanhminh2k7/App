"""How long must a picture wait after `tick step 1`? The same fall, several waits: how many pictures show an old tick?"""
from lib import *
from t3_clip import S, F, real
def go(w, n=28):
    fr = [{"cmd": ["tick freeze"], "settle": 10}]
    fr += [{"cmd": ([S] if i == 0 else []) + ["tick step 1"], "settle": w, "file": F(i + 1)} for i in range(n)]
    l, o = film(f"settle-{w}", [], fr)
    got = [red(pic(o, i + 1)) for i in range(n)]
    got = [None if not q else G + 7 + (640 - q[1]) / 68.2 - .5 for q in got]
    # which tick does each picture show? (nearest height on the real curve)
    tick = [None if g is None else min(range(32), key=lambda k: abs(real(k) - g)) for g in got]
    print(f"settle {w}: tick shown", tick)
    print('  pictures that show the wrong tick:', sum(t != min(i + 1, 28) for i, t in enumerate(tick) if t is not None and i < 26))
if __name__ == "__main__":
    go(int(sys.argv[1]))
