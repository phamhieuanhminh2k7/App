"""Finish and check: the mp4 with subtitles, one picture a second as a sheet, the game's own save notice, repeated pictures."""
from rm import *
import subprocess, shutil
D = HERE + "remake.mp4"; n = [i for i in range(1, 1354) if not os.path.exists(OUT + f"\\f{i:05d}.png")]
print("missing:", n[:10], len(n))
subprocess.run([sys.executable, "research/minecraft film/remake/timing.py", "finish", OUT, D], check=True)
tmp = os.path.join(os.environ["TEMP"], "rmsheet"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
shutil.copy(D, tmp + "/m.mp4"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp + "/m.mp4", "-vf", "select='eq(mod(n,30),15)',scale=240:-1,tile=9x5", "-fps_mode", "vfr", "-frames:v", "1", tmp + "/s.png"], check=True)
shutil.copy(tmp + "/s.png", HERE + "sheet.png")
from PIL import Image
CUT = [41, 81, 108, 171, 213, 342, 378, 427, 459, 497, 536, 574, 596, 661, 684, 737, 777, 815, 850, 897, 940, 991, 1085, 1179, 1214, 1251, 1285, 1318]
a = None; same = []; note = []; big = []
for i in range(1, 1354):
    im = Image.open(OUT + f"\\f{i:05d}.png").convert("RGB"); x = np.asarray(im).astype(int); c = x[1250:1280, 600:720]; w = (c.min(axis=2) > 215).sum()
    if 60 < w < 900: note.append((i, int(w)))
    y = np.asarray(im.resize((90, 160))).astype(int)
    if a is not None:
        d = np.abs(y - a).mean()
        if d < .05: same.append(i)
        if d > 14 and i not in CUT: big.append((i, round(float(d))))
    a = y
print("the same picture twice:", same); print("great changes that are no cut:", big); print("maybe the save notice:", note[:40], len(note))
