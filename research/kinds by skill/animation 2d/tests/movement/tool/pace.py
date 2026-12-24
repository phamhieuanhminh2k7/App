"""Is the movement in a video.mp4 even?   python "<this file>" <video.mp4> [--cuts 2.47,8.0]
Reads every picture small and grey. change = mean difference to the picture before (0..255).
pace = change against the median of the 3 steps before and after: an eased move lies between its two sides (1); a jump lies above, a halt below."""
import subprocess, sys
import numpy as np
f = sys.argv[1]; cuts = [float(x) for x in sys.argv[sys.argv.index("--cuts") + 1].split(",")] if "--cuts" in sys.argv else []
w, h, F = 270, 480, 30
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={w}:{h}:flags=area,crop={w}:345:0:0,gblur=1.5", "-r", str(F), "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout   # the subtitles are cut away
a = np.frombuffer(raw, np.uint8).reshape(-1, 345, w).astype(np.float32)
ch = np.abs(a[1:] - a[:-1]).mean((1, 2)); found = []
for k in range(3, len(ch) - 3):
    lo, hi = sorted((np.median(ch[k-3:k]), np.median(ch[k+1:k+4]))); s = (k + 1) / F
    if any(abs(s - c) < .1 for c in cuts): continue
    if ch[k] > 1.8 and ch[k] > 2.2 * max(hi, .3): found.append((s, "JUMP", ch[k], hi))
    elif lo > .8 and ch[k] < .3 * lo: found.append((s, "HALT", ch[k], lo))
print(f"{f}: {len(a)} pictures; change median {np.median(ch):.2f}, highest {ch.max():.1f}; pictures that hardly change (<0.05): {(ch < .05).mean()*100:.0f}%")
for s, k, c, b in found: print(f"  {k} at {s:.2f} s: change {c:.1f} against {b:.1f} around it")
if not found: print("  even: no jump, no halt")
