# Consecutive pictures of the original and the remake below it: strips.py <film v1> <from> <to> <every n-th picture> <out.jpg> [cols]   ; "code": what code sees in every picture of BOTH films, the same measures
import os, subprocess, sys, tempfile, shutil
import numpy as np
sys.path.insert(0, "engine"); sys.stdout.reconfigure(encoding="utf-8"); import bench as B
d = B.home(open(os.path.join("cache", "level test", "video.txt"), encoding="utf-8").read().strip()); REF = os.path.join("..", "premium-intro.mp4")
def frames(f, w=192, h=108):
    o = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-threads", "6", "-"], capture_output=True).stdout; return np.frombuffer(o, np.uint8).reshape(-1, h, w, 3)
name = sys.argv[1]; f = os.path.join(d, "films", name + ".mp4")
if len(sys.argv) > 2:
    from PIL import Image
    a, b, n, out = float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; cols = int(sys.argv[6]) if len(sys.argv) > 6 else 8; X, Y = frames(REF, 480, 270), frames(f, 480, 270); F = list(range(round(a * 25), min(len(Y), round(b * 25) + 1), n)); rows = []
    for k in range(0, len(F), cols): rows += [[(Image.fromarray(X[q]), f"o {q / 25:.2f}") for q in F[k:k + cols]], [(Image.fromarray(Y[q]), f"r {q / 25:.2f}") for q in F[k:k + cols]]]
    B.board(rows, cols, 240 if cols >= 8 else 320).save(out, quality=88)
else:
    for who, g in (("original", REF), ("remake", f)):
        A = frames(g).astype(np.float32); D = np.abs(np.diff(A, axis=0)).mean((1, 2, 3)); still = D < .12; run, long, L = 0, 0, []
        for k, s in enumerate(still):
            run = run + 1 if s else 0
            if run == 13: L.append(round((k - 12) / 25, 2))
            long = max(long, run)
        cuts = [k for k in range(1, len(D)) if D[k] > 18 and D[k] > 3 * np.median(D[max(0, k - 8):k + 8])]
        one = [round((k + 1) / 25, 2) for k in range(len(D) - 1) if D[k] > 6 and D[k + 1] > 6 and np.abs(A[k + 2] - A[k]).mean() < .35 * min(D[k], D[k + 1])]
        print(f"{who}: {len(A)} pictures | half a second or more without movement at {L or 'nowhere'}, longest {long / 25:.2f} s | single wrong pictures {one or 'none'} | hard cuts {len(cuts)} at {[round((c + 1) / 25, 2) for c in cuts]} | movement a picture, middle {np.median(D):.2f}, upper tenth {np.percentile(D, 90):.1f} | light {A.mean():.0f}")
