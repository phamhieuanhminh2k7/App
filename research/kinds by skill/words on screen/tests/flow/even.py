# is an even movement even? measured in the finished film, in full size, finer than a pixel
import subprocess, numpy as np
def gray(n): b = subprocess.run(["ffmpeg", "-v", "error", "-i", n, "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, 1920, 1080).astype(np.float32)
def tell(name, v): d = np.diff(v); print(f"{name}: steps mean {d.mean():.3f} px, least {d.min():.3f}, most {d.max():.3f}, spread {d.std():.3f}; repeated pictures {int((abs(d) < .1 * abs(d.mean())).sum())} of {len(d)}")
X = np.arange(1080)
a = gray("drift.mp4"); dark = np.clip(242 - a, 0, None); dark[dark < 20] = 0; c = [(p.sum(0) * X).sum() / p.sum() for p in dark]; tell("camera, line, frames 25-60 (asked 0.857 to the left)", np.array(c[25:61]))
a = gray("creep.mp4"); dark = np.clip(242 - a, 0, None); dark[dark < 20] = 0; s = [np.sqrt((p.sum(0) * (X - (p.sum(0) * X).sum() / p.sum()) ** 2).sum() / p.sum()) for p in dark]; s = np.array(s); tell("creep: half width of the words, frames 25 on, in thousandths", s[25:-1] / s[25] * 1000)
a = gray("pair push.mp4"); y = [float((p[:, 5] - p[:, 5].min()).sum() / max(1, 242 - 19)) if p[:, 5].min() < 100 else 1920. for p in a]; print("push: edge moves per frame", [round(v) for v in np.diff(y[20:34])])
