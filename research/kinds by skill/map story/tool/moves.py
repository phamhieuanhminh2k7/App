"""Does a finished video move evenly? Reads the mp4, says it in numbers (nobody here can watch a clip move).
    python "research/kinds by skill/map story/tool/moves.py" <video.mp4>
change = mean difference between a picture and the one before (0..255, small and blurred); pace = change against the 3 steps before and after.
Named: standing pictures (3 seconds or more nearly without change), steps (one picture that changes far more than its neighbours: a jump, or something
that appears at once), stutters (one picture that hardly changes between two that do)."""
import subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter
W, H, FPS = 180, 320, 30
def read(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-vf", f"crop=iw:ih*0.60:0:0,scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
def look(f):
    a = np.stack([gaussian_filter(x, 1.2) for x in read(f)]); ch = np.abs(np.diff(a, axis=0)).mean((1, 2)); n = len(ch); steps, stut = [], []
    for k in range(3, n - 3):
        b, c = np.median(ch[k - 3:k]), np.median(ch[k + 1:k + 4]); hi, lo = max(b, c), min(b, c)
        if ch[k] > 1.2 and ch[k] > 3 * max(hi, .2): steps.append((round((k + 1) / FPS, 2), round(float(ch[k]), 1)))
        if lo > .4 and ch[k] < .35 * lo: stut.append((round((k + 1) / FPS, 2), round(float(ch[k] / lo), 2)))
    still, a0 = [], None
    for k in range(n + 1):
        q = k < n and ch[k] < .06
        if q and a0 is None: a0 = k
        if not q and a0 is not None:
            if k - a0 >= 3 * FPS: still.append((round(a0 / FPS, 1), round(k / FPS, 1)))
            a0 = None
    return {"pictures": n + 1, "steps": steps, "stutters": stut, "standing": still, "change a second": [round(float(ch[i:i + FPS].mean()), 2) for i in range(0, n, FPS)]}
if __name__ == "__main__":
    for f in sys.argv[1:]:
        r = look(f); print(f); [print("  ", k, v) for k, v in r.items()]
