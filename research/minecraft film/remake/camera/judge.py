"""The numbers of the finished pictures: repeated pictures, jumps that are no cut, and sheets to look at."""
from shots import *
import smooth as sm
from collections import Counter
starts = [a for a, b, _, _ in SHOTS.values()]
have = sorted(int(f[1:6]) for f in os.listdir(OUT) if f.startswith("f") and f.endswith(".png")); print("pictures", len(have), "missing", [f for f in range(1, 1354) if f not in set(have)][:10])
r = sm.check(OUT, tuple(starts[1:])); c = Counter(k for _, k, _ in r["bad"]); print("faults", dict(c)); print([b for b in r["bad"] if b[1] in ("repeat", "half step")][:60])
for name, (a, b, _, _) in SHOTS.items():
    ch = r["change"][a-1:b-1]; print(f"{name:18} change {ch.min():.2f}..{ch.max():.2f}  still pictures {int((ch < .25).sum())}")
