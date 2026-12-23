"""my own copy of the voice's word times, put on the silences that are really in the sound (the shared file is only read). The sound itself is not touched."""
import json, os, sys, numpy as np
from scipy.io import wavfile
sys.path.insert(0, "research/kinds by skill/screen tutorial/tool"); import tutorial as t
HOME = os.path.join(os.path.expanduser("~"), "kinds-work", "screen tutorial"); O = t.load(sys.argv[1]); name = os.path.basename(t.voice_file(O))
V = json.load(open(os.path.join(HOME, "voices", name), encoding="utf-8")); w = V["words"]; sr, x = wavfile.read(V["file"]); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
h = sr // 100; r = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)]); low = r < np.percentile(r, 95) * .04; Q, s = [], None
for i, l in enumerate(list(low) + [False]):
    if l and s is None: s = i
    if not l and s is not None: Q.append((s / 100, i / 100)) if i - s >= 8 else 0; s = None
for a, b in Q:
    k = min(range(1, len(w)), key=lambda k: max(0, a - w[k]["s"], w[k]["s"] - b)); d = max(0, a - w[k]["s"], w[k]["s"] - b)
    if d < .3: w[k]["s"], w[k - 1]["e"] = b, a
k = 0
for l in t.lines(O)[:-1]:
    k += len(t.words_of(l)); n, p = w[k], w[k - 1]
    if n["s"] - p["e"] < .06:                                   # running speech: cut where it is quietest, and no pause put in
        i = int(n["s"] * 100); j = i - 12 + int(np.argmin(r[i - 12:i + 12])); n["s"] = j / 100 + .05; p["e"] = n["s"] - .32; print("no silence before", n["w"], n["s"], f"loudness there {r[j] / np.percentile(r, 95):.2f}")
    else: c = int((n["s"] - .05) * 100); print(f"{p['w']} | {n['w']}: cut at {n['s'] - .05:.2f}, {'silent' if low[c] else 'NOT SILENT'}")
d = os.path.join(HOME, "calm home", "voices"); os.makedirs(d, exist_ok=True); json.dump(V, open(os.path.join(d, name), "w", encoding="utf-8"))
