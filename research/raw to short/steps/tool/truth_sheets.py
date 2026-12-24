# Numbered stills every 2 s of a stretch of a raw film, for marking the steps by eye: python truth_sheets.py raw.mp4 out_folder from to [step]
import os, sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit")))
from core import *
f, out, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); st = float(sys.argv[5]) if len(sys.argv) > 5 else 2.; os.makedirs(out, exist_ok=True); P = list(frames(f, 256, 144, start=a, fps=1 / st, n=int((b - a) / st)))
for k in range(0, len(P), 80): sheet([cv2.resize(p, (256, 144)) for p in P[k:k + 80]], [f"{a + (k + i) * st:.0f}" for i in range(len(P[k:k + 80]))], os.path.join(out, f"sheet {k // 80 + 1}.jpg"), 8, 230)
print(len(P), "stills ->", out)
