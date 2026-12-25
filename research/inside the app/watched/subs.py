"""Do the subtitles change on the picture their word begins, stay on one place, and stay long enough? By the white letters with a dark edge in the finished picture."""
import sys, json
sys.path.insert(0, "research/inside the app/watched")
import numpy as np, films as F
from strips import frames
def mask(V, a, b):
    g = V[:, a:b].astype(np.int16); white = (g.min(3) > 215) | ((g[..., 0] > 225) & (g[..., 1] > 190) & (g[..., 2] < 130)); dark = g.max(3) < 60; near = np.zeros_like(dark)
    for d in (1, 2, 3): near[:, :, d:] |= dark[:, :, :-d]; near[:, :, :-d] |= dark[:, :, d:]
    return white & near
for n in sys.argv[1:]:
    V = frames(F.film(n), 360, 640); W = F.words(n); starts = np.array([k for _, k in W])
    lo, hi = (466, 508) if n[0] == "w" else (0, 0)
    if n[0] == "o":                                                      # find the row first
        best = [mask(V[::15], y, y + 40).sum((1, 2)).mean() for y in range(300, 560, 8)]; y = 300 + 8 * int(np.argmax(best)); lo, hi = y - 6, y + 46
    M = mask(V, lo, hi); ch = []
    for i in range(1, len(M)):
        a, b = M[i - 1], M[i]; u = (a | b).sum()
        if u > 60 and (a ^ b).sum() / u > .45: ch.append(i + 1)
    ch = [c for k, c in enumerate(ch) if not k or c - ch[k - 1] > 2]
    out = dict(rows=[round(lo / 6.4), round(hi / 6.4)], changes=len(ch))
    if n[0] == "w":
        T = [s[1] for s in F.subs(n)]; off = [int(min((c - t for c in ch), key=abs)) for t in T]; out.update(subtitles=len(T), exactly_or_one_off=sum(abs(o) <= 1 for o in off), others=[(s[0], t, o) for s, t, o in zip(F.subs(n), T, off) if abs(o) > 1]); L = np.diff(T + [len(V) + 1]); out["shortest"] = sorted((int(l), s[0]) for l, s in zip(L, F.subs(n)))[:6]; out["under_8_pictures"] = int((L < 8).sum())
    else:
        off = [int((lambda d: d[np.argmin(abs(d))])(c - starts)) for c in ch]; out.update(within_one=sum(abs(o) <= 1 for o in off), others=[(c, o) for c, o in zip(ch, off) if abs(o) > 1])
    json.dump(out, open(f"research/inside the app/watched/data/subs {n}.json", "w"), indent=1); print(n, json.dumps(out))
