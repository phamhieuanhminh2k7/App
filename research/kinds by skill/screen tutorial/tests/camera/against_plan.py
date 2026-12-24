"""Is smooth.py itself right? Its numbers from the mp4 against the camera the tool planned (known only here).  python against_plan.py <order.json> <film.mp4>"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tool")); import tutorial as T, smooth as S
f, m = sys.argv[1:3]; O = T.load(f); t, V = T.timed(f, O); P = T.Plan(O, t, V, os.path.join(T.home(f), "film")); R = json.load(open(os.path.splitext(m)[0] + ".move.json")); got = np.array(R["camera_speed_px"]); true = []; cam = np.array(R["camera"]); two = []
for k in range(P.n - 1):
    a, b = P.at(k)["view"], P.at(k + 1)["view"]; z = P.SW / a[2] * P.base; e = b[2] / a[2] - 1; c = lambda v: (v[0] + v[2] / 2, v[1] + v[3] / 2); (x, y), (u, w) = c(a), c(b); true.append(S.corners((e, (u - x) * z, (w - y) * z), T.WIN, P.hh))
true = np.array(true); mv = true > .35; cut = P.pre - 1; true[cut] = got[cut] = 0; d = np.abs(got - true)
print(f"{os.path.basename(m)}: pictures {len(got)+1}/{P.n}; planned to move: {mv.sum()}; error while moving: median {np.median(d[mv]) if mv.any() else 0:.2f} px, 95% {np.percentile(d[mv],95) if mv.any() else 0:.2f} px; planned still but measured moving: {int(((true<.05)&(got>.35)).sum())} pictures; worst: {[(round((i+1)/30,2),round(float(got[i]),1),round(float(true[i]),1)) for i in np.argsort(-d)[:6]]}")
