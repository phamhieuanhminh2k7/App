# Two shorts of the same raw take beside each other, at the SAME WORDS:  python pairs.py a.mp4 base_a.mp4 b.mp4 base_b.mp4 out.jpg [how many]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from core import *
a, ba, b, bb, out = sys.argv[1:6]; n = int(sys.argv[6]) if len(sys.argv) > 6 else 24; A, B = load(ba[:-4] + ".json")["words"], load(bb[:-4] + ".json")["words"]; M = {w["src"]: w for w in B}; same = [(w, M[w["src"]]) for w in A if w["src"] in M]; same = [same[round(i * (len(same) - 1) / (n - 1))] for i in range(n)]; P, N = [], []
for x, y in same:
    p = [next(frames(f, 360, 640, start=max(0, w["s"] + .25), n=1)) for f, w in ((a, x), (b, y))]; P.append(np.hstack([p[0], np.full((640, 6, 3), 255, np.uint8), p[1]])); N.append(f"{x['s']:.0f} s / {y['s']:.0f} s: {x['w']}".encode("ascii", "replace").decode())
print(sheet(P, N, out, 6, 340))
