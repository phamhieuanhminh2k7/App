"""python review.py sheets   : 6 pictures of every shot, 4 shots a sheet     python review.py smooth : which steps look wrong"""
from shots import *
sys.path.insert(0, "research/minecraft film/tests/camera")
if sys.argv[1] == "sheets":
    nos = [int(a) for a in sys.argv[2:]] or sorted(SHOTS)
    for i in range(0, len(nos), 4):
        fs = []
        for no in nos[i:i + 4]:
            a, b = SHOTS[no][:2]; fs += [OUT + f"\\f{a + round((b - a) * q):05d}.png" for q in (0, .14, .28, .42, .56, .7, .85, 1)]
        grid(fs, f"r{i // 4}.png", 8, 320)
else:
    import smooth
    r = smooth.check(OUT, tuple(SHOTS[n][0] for n in SHOTS))
    for no, x in sorted(SHOTS.items()): print(no, [b for b in r["bad"] if x[0] <= b[0] <= x[1]])
