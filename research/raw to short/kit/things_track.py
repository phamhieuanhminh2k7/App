# FOLLOWING A SPOT of the footage through the hand-held camera: where is this point of frame f in every other frame? For label, box, screen (things.py).
from core import *
import hashlib
w2, h2 = W // 2, H // 2
class Spot:
    """x, y: 0-1 of the base picture at frame `at`. way[i] = [x, y, scale] in pixels of the base picture at frame f0 + i, or None when it is out of sight or lost. gone: the first frame from which it is lost for good"""
    def __init__(s, show, x, y, f0, f1, at=None, r=70):
        s.show, s.f0, s.f1 = show, f0, f1; at = clampi(f0 if at is None else at, f0, f1 - 1); key = hashlib.md5(json.dumps([os.path.abspath(show.base), os.path.getmtime(show.base), round(x, 4), round(y, 4), f0, f1, at, r, 7]).encode()).hexdigest()[:16]; c = os.path.join(BIG, "cache", f"spot_{key}.json")
        if os.path.isfile(c): d = load(c)
        else: d = s.follow(x, y, at, r); save(c, d)
        s.way, s.why = d["way"], d["why"]; i = at - f0; s.last = f0 + next((k for k in range(i, len(s.way)) if s.way[k] is None), len(s.way)); s.first = f0 + next((k for k in range(i, -1, -1) if s.way[k] is None), -1) + 1
    def follow(s, x, y, at, r):
        G = [g.copy() for g in frames(s.show.base, w2, h2, start=max(0, s.f0 / FPS - .004), n=s.f1 - s.f0, gray=True)]
        while len(G) < s.f1 - s.f0: G.append(G[-1])
        cuts = {j["f"] - s.f0 for j in s.show.joins}; i0 = at - s.f0; p = np.array([x * w2, y * h2]); ref = s.patch(G[i0], p, 1., r // 2); s.r = r; s.wide = s.patch(G[i0], p, 1., int(r * 1.5)); a, wa = s.run(G, range(i0 + 1, len(G)), 1, p, ref, cuts); b, wb = s.run(G, range(i0 - 1, -1, -1), -1, p, ref, cuts); way = b[::-1] + [[p[0], p[1], 1.]] + a
        P = np.array([q or [np.nan] * 3 for q in way], float); out = []                                    # a little smoothing on both sides: no trembling, no lag; never over a cut
        for k in range(len(P)):
            if np.isnan(P[k, 0]): out.append(None); continue
            lo, hi = k, k
            while lo > 0 and k - lo < 2 and lo not in cuts and not np.isnan(P[lo - 1, 0]): lo -= 1
            while hi < len(P) - 1 and hi - k < 2 and hi + 1 not in cuts and not np.isnan(P[hi + 1, 0]): hi += 1
            m = min(k - lo, hi - k); q = P[k - m:k + m + 1]; g = np.array([1, 2, 3, 2, 1][2 - m:3 + m], float)[:, None]; v = (q * g).sum(0) / g.sum(); out.append([round(float(v[0] * 2), 1), round(float(v[1] * 2), 1), round(float(v[2]), 3)])
        return {"way": out, "why": [w for w in (wb, wa) if w]}
    def patch(s, g, p, k, r): return cv2.getRectSubPix(g, (2 * r + 1,) * 2, (float(p[0]), float(p[1]))) if k == 1 else cv2.resize(cv2.getRectSubPix(g, (int(2 * r * k) + 1,) * 2, (float(p[0]), float(p[1]))), (2 * r + 1,) * 2, interpolation=cv2.INTER_AREA)
    def run(s, G, order, d, p, ref, cuts):
        out, k, r, why, bad = [], 1., s.r // 2, None, 0
        for i in order:
            if why: out.append(None); continue
            a, b = G[i - d], G[i]; cut = (i in cuts if d > 0 else i + 1 in cuts) or cv2.absdiff(cv2.resize(a, (54, 96), interpolation=cv2.INTER_AREA), cv2.resize(b, (54, 96), interpolation=cv2.INTER_AREA)).mean() > 34
            q = s.found(b, ref, k, p) if cut else s.step(a, b, p, k)
            if q is None:
                if cut: why = f"another picture begins at {(s.f0 + i) / FPS:.1f} s and the spot is not in it"
                else: bad += 1; out.append([*p, k]) if bad < 8 else None
                if bad >= 8: why = f"the spot cannot be followed after {(s.f0 + i) / FPS:.1f} s (blurred or covered)"
                if why: out.append(None)
                continue
            bad = 0; p, k = q[0], k * q[1] if not cut else q[1]; k = clamp(k, .25, 4)
            if not cut:                                                        # pulled gently back to how the spot looked at first, so that small errors do not add up
                m = int(r + 8); big = s.patch(b, p, k, m); z = cv2.matchTemplate(big, ref, cv2.TM_CCOEFF_NORMED); _, v, _, at = cv2.minMaxLoc(z); e = (np.array(at) - 8) * k
                if v > .72: p = p + e * (.5 if v > .85 else .25)
            if not (-r < p[0] < w2 + r and -r < p[1] < h2 + r): why = f"the spot leaves the picture at {(s.f0 + i) / FPS:.1f} s"; out.append(None); continue
            out.append([float(p[0]), float(p[1]), float(k)])
        return out, why
    def alike(s, g, p, k):
        """how much the wide surroundings of a place look like the spot did at first, -1 to 1"""
        z = cv2.resize(s.patch(g, p, k, int(s.r * 1.5)), (71, 71), interpolation=cv2.INTER_AREA); return float(cv2.matchTemplate(z, cv2.resize(s.wide, (71, 71), interpolation=cv2.INTER_AREA), cv2.TM_CCOEFF_NORMED)[0, 0])
    def step(s, a, b, p, k0):
        got = []
        for R in (s.r * .75, s.r * 1.6, 250, 900):                             # the nearest ground first: far things move otherwise than near ones
            m = np.zeros(a.shape, np.uint8); cv2.circle(m, (int(p[0]), int(p[1])), int(R), 255, -1); P = cv2.goodFeaturesToTrack(a, 70, .012, 5, mask=m)
            if P is None or len(P) < 9: continue
            Q, o, _ = cv2.calcOpticalFlowPyrLK(a, b, P, None, winSize=(21, 21), maxLevel=4); B, o2, _ = cv2.calcOpticalFlowPyrLK(b, a, Q, None, winSize=(21, 21), maxLevel=4); ok = (o.ravel() == 1) & (o2.ravel() == 1) & (np.hypot(*(B - P).reshape(-1, 2).T) < 1.)
            if ok.sum() < 8: continue
            M, inn = cv2.estimateAffinePartial2D(P[ok], Q[ok], ransacReprojThreshold=1.6)
            if M is None or inn.sum() < 7 or inn.mean() < .45: continue
            k = math.hypot(M[0, 0], M[1, 0])
            if not .8 < k < 1.25: continue
            q = M @ np.array([*p, 1.]); v = s.alike(b, q, k0 * k); got.append((v - .04 * len(got), q, k))
            if v > .8: break                                                   # it still looks like itself: done. If not (a hand comes in front), the wider ground is asked too
        if not got: return None
        v, q, k = max(got, key=lambda g: g[0])
        if v < .72:                                                            # looked for once more round about, by its wide surroundings
            g = 40; n = 71; f = n / (2 * int(s.r * 1.5) + 1); big = s.patch(b, q, k0 * k, int(s.r * 1.5) + g); big = cv2.resize(big, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); z = cv2.matchTemplate(big, cv2.resize(s.wide, (n, n), interpolation=cv2.INTER_AREA), cv2.TM_CCOEFF_NORMED); _, v2, _, at = cv2.minMaxLoc(z)
            if v2 > max(.6, v + .08): q = q + (np.array(at) - (np.array(z.shape[::-1]) - 1) / 2) / f * k0 * k * .5
        return q, k
    def found(s, b, ref, k, p):
        """after a cut: is the spot in the new picture too? Only a clear yes counts"""
        best = None
        for z in (.8, .9, 1., 1.12, 1.25):
            t = cv2.resize(ref, None, fx=z * k, fy=z * k, interpolation=cv2.INTER_AREA if z * k < 1 else cv2.INTER_LINEAR)
            if min(t.shape) < 12 or t.shape[0] >= b.shape[0] or t.shape[1] >= b.shape[1]: continue
            R = cv2.matchTemplate(b, t, cv2.TM_CCOEFF_NORMED); _, v, _, at = cv2.minMaxLoc(R)
            if best is None or v > best[0]: best = (v, np.array([at[0] + t.shape[1] / 2, at[1] + t.shape[0] / 2]), z * k)
        return (best[1], best[2]) if best and best[0] > .74 else None
    def at(s, f):
        """where it is in the FINISHED picture at frame f, with the moves of the camera reckoned in -> (x, y, scale) or None"""
        g = next((m.pick(f) for m in s.show.moves if m.f0 <= f < m.f1 and hasattr(m, "pick")), f); q = s.way[clampi(g - s.f0, 0, len(s.way) - 1)]
        if q is None: return None
        b = s.show.seen_at([q[0], q[1], q[0], q[1]], g); return b[0], b[1], q[2] * s.show.matrix(g)[0]
if __name__ == "__main__":                                                     # python things_track.py base.mp4 x y second long out.jpg : a sheet of the spot followed (with a cross), and how well
    a = sys.argv; S = Show(a[1], look("clean")); f0 = round(float(a[4]) * FPS); f1 = min(S.n, f0 + round(float(a[5]) * FPS)); import time; t = time.time(); q = Spot(S, float(a[2]), float(a[3]), f0, f1); print(f"{time.time() - t:.1f} s; followed {sum(v is not None for v in q.way)} of {f1 - f0} frames; {q.why}")
    P, N = [], []
    for i, g in enumerate(frames(a[1], W, H, start=max(0, f0 / FPS - .004), n=f1 - f0)):
        if i % max(1, (f1 - f0) // 10): continue
        g = g.copy(); v = q.way[i]
        if v: x, y = int(v[0]), int(v[1]); cv2.drawMarker(g, (x, y), (0, 0, 255), cv2.MARKER_CROSS, 90, 6); cv2.circle(g, (x, y), int(60 * v[2]), (0, 255, 255), 5)
        P.append(g); N.append(f"{(f0 + i) / FPS:.2f}" + (f" x{v[2]:.2f}" if v else " lost"))
    print(sheet(P, N, a[6], 11, 210))
