"""Movement of the finished films, every picture, by code: python motion.py w1 ...  Numbers of pictures from 1. Looks at 360 x 640 (cat 640 x 360)."""
import sys, json
sys.path[:0] = ["research/inside the app/watched", "research/inside the app/one time"]
import numpy as np, films as F
from strips import frames
def runs(q, least):
    o, s = [], None
    for i, v in enumerate(list(q) + [False]):
        if v and s is None: s = i
        if not v and s is not None:
            if i - s >= least: o.append((s, i))
            s = None
    return o
T = 64; WIN = np.outer(np.hanning(T), np.hanning(T))
def shift(a, b):
    """how the picture slid between two gray pictures: tiles of 64, the middle one -> (dy, dx) and how many tiles agree"""
    out = []
    for y in range(16, a.shape[0] - T, 96):
        for x in range(8, a.shape[1] - T, 90):
            p, q = a[y:y+T, x:x+T], b[y:y+T, x:x+T]
            if p.std() < 5 or q.std() < 5: continue
            f = np.fft.rfft2((p - p.mean()) * WIN) * np.conj(np.fft.rfft2((q - q.mean()) * WIN)); r = np.fft.irfft2(f / (np.abs(f) + 1e-6), (T, T)); j = np.unravel_index(r.argmax(), r.shape); out.append([k if k < T // 2 else k - T for k in j])
    if len(out) < 5: return 0., 0., 0.
    o = np.array(out, float); m = np.median(o, 0); return m[0], m[1], float((np.abs(o - m).max(1) <= 2).mean())
def look(n):
    V = frames(F.film(n), *((360, 640) if n != "cat" else (640, 360))); G = V.mean(3).astype(np.float32); N, H, W = G.shape
    d = np.array([0] + [float(np.abs(a - b).mean()) for a, b in zip(G, G[1:])]); cuts = [i for i in range(1, N) if d[i] > 13 and d[i] > 2.5 * np.median(np.r_[d[max(0, i - 6):i], d[i + 1:i + 7]])]
    band = slice(int(.70 * H), int(.82 * H)); keep = np.ones(H, bool)
    if n[0] == "w": keep[band] = False                                      # the subtitles' own row does not count as movement
    if n[0] == "o": keep[int(.55 * H):int(.66 * H)] = False
    e = np.array([0] + [float((np.abs(a - b)[keep] > 6).mean()) for a, b in zip(G, G[1:])])   # share of the picture that changed at all
    still = [(a, b) for a, b in runs(e < .004, 12)]
    lone = [i + 1 for i in range(2, N - 2) if e[i] < .0005 and min(e[i - 1], e[i + 1]) > .03]     # a picture shown twice while everything else moves
    blink = [i + 1 for i in range(1, N - 1) if d[i] > 6 and d[i + 1] > 6 and float(np.abs(G[i + 1] - G[i - 1]).mean()) < .35 * min(d[i], d[i + 1])]
    S = np.array([(0, 0, 0)] + [shift(a, b) for a, b in zip(G, G[1:])]); jerk = []
    for i in range(3, N - 3):
        if any(abs(i - c) < 2 for c in cuts): continue
        s = S[i]; r = np.median(np.r_[S[i - 3:i, :2], S[i + 1:i + 4, :2]], 0); q = float(np.hypot(*(s[:2] - r)))
        if s[2] > .5 and q > 5: jerk.append((i + 1, round(q / W * 100, 1)))
    ed = [0] + cuts + [N]; pops = []
    for i in range(3, N - 3):                                               # one place changes at once and hard, while it stood quiet before and after
        if any(abs(i - c) < 3 for c in cuts): continue
        D = [np.abs(G[k] - G[k - 1]) for k in range(i - 2, i + 3)]; t = [x[:H // 20 * 20, :W // 20 * 20].reshape(H // 20, 20, W // 20, 20).mean((1, 3)) for x in D]; hit = (t[2] > 28) & (np.maximum.reduce([t[0], t[1], t[3], t[4]]) < 8)
        rows = np.arange(hit.shape[0]) * 20 / H
        if n[0] == "w": hit[(rows > .69) & (rows < .82)] = False
        if n[0] == "o": hit[(rows > .54) & (rows < .66)] = False
        if hit.sum() >= 6: y, x = np.nonzero(hit); pops.append((i + 1, round(float(hit.mean()) * 100, 1), f"x{int(x.min() * 2000 / W)}-{int((x.max() + 1) * 2000 / W)} y{int(y.min() * 2000 / H)}-{int((y.max() + 1) * 2000 / H)}"))
    L = np.diff(ed) / 30; same = []
    for c in cuts:                                                         # the two sides of a cut look nearly alike
        a, b = V[c - 1][::8, ::8].astype(float), V[c][::8, ::8].astype(float); cc = float(np.corrcoef(a.ravel(), b.ravel())[0, 1])
        if cc > .8: same.append((c + 1, round(cc, 2)))
    sp = np.hypot(S[:, 0], S[:, 1]) / W * 100 * 30
    return dict(film=F.film(n), pictures=N, cuts=[c + 1 for c in cuts], shot_middle_s=round(float(np.median(L)), 2), shortest_s=round(float(L.min()), 2), still_runs=[(a + 1, b, round((b - a) / 30, 2)) for a, b in still], still_total_s=round(sum(b - a for a, b in still) / 30, 1), doubled_pictures=lone, one_picture_flash=blink, camera_jerks=jerk, pops=pops, cuts_to_the_same_view=same, camera_pct_width_a_s=round(float(np.median(sp[S[:, 2] > .3])), 1))
if __name__ == "__main__":
    for n in sys.argv[1:]: r = look(n); json.dump(r, open(f"research/inside the app/watched/data/motion {n}.json", "w"), indent=1); print(n, json.dumps(r), flush=True)
