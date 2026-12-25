"""How a film feels, in numbers: python measure.py a.mp4 b.mp4 ... -> one line a film (json).
shots: cuts found by code (a change of the whole picture far above its neighbours). camera: how far the picture slides a second, in % of its width: 24 tiles are matched
from picture to picture (three apart), the MEDIAN tile counts, so a figure that moves does not count as camera; then the middle over each shot. subtitles: white letters with
black beside them, found on the picture. light, colour (strength), warmth: means of the picture (0 to 100; red minus blue)."""
import json, subprocess, sys
import numpy as np
def read(p, w, h, fps=None):
    c = ["ffmpeg", "-v", "error", "-threads", "4", "-i", p, "-vf", (f"fps={fps}," if fps else "") + f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    b = subprocess.run(c, capture_output=True, check=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, h, w, 3)
def rate(p):
    a, b = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().strip(",").split("/"); return int(a) / int(b)
T = 48; WIN = np.outer(np.hanning(T), np.hanning(T))
def slide(a, b):
    """how far the picture slid between two gray pictures (180 x 320): the middle of 24 tiles"""
    out = []
    for y in range(8, 320 - T, 52):
        for x in range(6, 180 - T + 1, 40):
            p, q = a[y:y+T, x:x+T].astype(float), b[y:y+T, x:x+T].astype(float)
            if p.std() < 4: continue                                    # sky or a bare wall: nothing to hold on to
            f = np.fft.fft2((p - p.mean()) * WIN) * np.conj(np.fft.fft2((q - q.mean()) * WIN)); r = np.fft.ifft2(f / (np.abs(f) + 1e-6)).real
            j = np.unravel_index(r.argmax(), r.shape); v = []
            for k, n in enumerate(j):                                     # finer than one point: the neighbours of the peak
                lo, hi = (r[(j[0]-1) % T, j[1]], r[(j[0]+1) % T, j[1]]) if k == 0 else (r[j[0], (j[1]-1) % T], r[j[0], (j[1]+1) % T]); c = r[j]
                s = (hi - lo) / (2 * (2 * c - hi - lo) + 1e-9); v.append((n if n < T / 2 else n - T) + float(np.clip(s, -.5, .5)))
            out.append((v[0], v[1]))
    return float(np.median([np.hypot(*v) for v in out])) if len(out) > 5 else None
def subs(p):
    F = read(p, 720, 1280, 3); tops, bots = [], []
    for f in F:
        g = f[560:1200, 60:660].astype(int); white, dark = (g.min(2) > 224) & (g.max(2) - g.min(2) < 10), g.max(2) < 50
        near = np.zeros_like(dark)
        for d in (2, 4, 6):
            near[:, d:] |= dark[:, :-d]; near[:, :-d] |= dark[:, d:]
        r = np.where((white & near).sum(1) > 10)[0]
        if len(r) < 12: continue
        s = max(np.split(r, np.where(np.diff(r) > 6)[0] + 1), key=len)
        if 18 <= len(s) <= 130: tops.append(560 + s[0]); bots.append(560 + s[-1])
    if not tops: return dict(seen=f"0 of {len(F)}")
    t, b = np.array(tops), np.array(bots); m = lambda v: round(float(np.median(v)) / 12.8, 1)
    return dict(top=m(t), bottom=m(b), height=m(b - t + 1), wander=round(float(np.percentile((t + b) / 2, 90) - np.percentile((t + b) / 2, 10)) / 12.8, 1), seen=f"{len(t)} of {len(F)}")
def measure(p):
    fps = rate(p); F = read(p, 180, 320); G = F.mean(3); d = np.array([0] + [np.abs(a.astype(int) - b).mean() for a, b in zip(F, F[1:])]); cuts = [0]
    for i in range(1, len(d)):
        n = np.median(d[max(0, i - 8):i + 9])
        if d[i] > 14 and d[i] > 3 * n and i - cuts[-1] >= 8: cuts.append(i)
    L = np.diff(cuts + [len(F)]) / fps; sp = []
    for a, b in zip(cuts, cuts[1:] + [len(F)]):
        v = [s for i in range(a, b - 3, 4) if (s := slide(G[i], G[i + 3])) is not None]
        if v: sp.append(float(np.median(v)) / 180 * 100 * fps / 3)
    S = F[::10].astype(float); q = lambda v: dict(low=round(float(np.percentile(v, 25)), 2), middle=round(float(np.median(v)), 2), high=round(float(np.percentile(v, 75)), 2)); mx, mn = S.max(3), S.min(3)
    return dict(film=p, seconds=round(len(F) / fps, 1), shots=len(cuts), shot_seconds=q(L), camera=q(sp), subtitles=subs(p), light=round(mx.mean() / 2.55, 1), colour=round(float(((mx - mn) / (mx + 1)).mean()) * 100, 1), warmth=round((S[..., 0].mean() - S[..., 2].mean()) / 2.55, 1), cuts=[round(c / fps, 2) for c in cuts])
if __name__ == "__main__":
    for p in sys.argv[1:]: print(json.dumps(measure(p)))
