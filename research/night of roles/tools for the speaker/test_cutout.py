# Free check of cutout.py (no model call, nothing paid, nothing downloaded): the arithmetic, and a made-up moving picture through the whole tool.
import os, shutil, tempfile
import common as c
import cutout
np, cv2 = c.np, c.cv2
ok = bad = 0
def is_(what, good):
    global ok, bad
    ok += bool(good); bad += not good
    if not good: print("FAILED:", what)

s = cutout.squares([(900, 200, 300, 300), (0, 900, 80, 80)], 1920, 1080)
is_("squares round each face lie inside the picture", len(s) == 2 and all(x >= 0 and y >= 0 and x + a <= 1920 and y + b <= 1080 for x, y, a, b in s))
is_("no face: the whole picture", cutout.squares([], 640, 360) == [(0, 0, 640, 360)])
h = cutout.harden(np.float32([0.0, 0.5, 0.7, 0.9, 1.0]))
is_("the edge is tightened", h[0] == 0 and h[1] == 0 and 0.4 < h[2] < 0.6 and h[3] == 1 and h[4] == 1)
g = np.zeros((200, 200), np.float32); g[:, 100:] = 1; soft = cv2.blur(g.copy(), (41, 41))
e = cutout.guided(g, soft, 15)
is_("the soft edge is drawn to the edge of the picture: a bigger step there", e[100, 100] - e[100, 99] > 5 * (soft[100, 100] - soft[100, 99]))
rng = np.random.default_rng(2)
pic = cv2.GaussianBlur(rng.integers(0, 255, (360, 640), np.uint8), (0, 0), 3); moved = np.roll(pic, 12, axis=1)
mask = np.zeros((360, 640), np.float32); mask[100:260, 200:300] = 1
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
with c.turn("check of cutout.py"):
    to = cutout.carry(mask, pic, moved, dis)
    is_("a carried mask follows the movement", float(np.abs(to - np.roll(mask, 12, axis=1)).mean()) < float(np.abs(mask - np.roll(mask, 12, axis=1)).mean()) / 3)
    is_("calm: still picture keeps part of the old mask", abs(float(cutout.calm(np.ones((50, 50)), np.zeros((50, 50)), pic[:50, :50], pic[:50, :50]).mean()) - 0.6) < 0.01)
    is_("calm: moved picture takes the new one", float(cutout.calm(np.ones((50, 50)), np.zeros((50, 50)), pic[:50, :50], 255 - pic[:50, :50]).mean()) < 0.1)
    d = tempfile.mkdtemp(); v = os.path.join(d, "v.avi")
    w = cv2.VideoWriter(v, cv2.VideoWriter_fourcc(*"MJPG"), 25, (320, 180))
    for k in range(10): w.write(cv2.cvtColor(np.roll(pic[:180, :320], 3 * k, axis=1), cv2.COLOR_GRAY2BGR))
    w.release()
cutter = cutout.Cutter()
got = {e: list(cutout.stretch(v, 0.0, 0.4, e, cutter=cutter, turn_frames=4)) for e in (1, 3)}
is_("every picture comes out, with any --every", [n for n, _, _ in got[1]] == list(range(10)) == [n for n, _, _ in got[3]])
is_("a mask fits its picture and lies in 0..1", all(m.shape == f.shape[:2] and 0 <= m.min() and m.max() <= 1 for _, f, m in got[3]))
is_("see-through pictures have four channels", cutout.see_through(got[1][0][1], got[1][0][2]).shape == (180, 320, 4))
# the finer path with a stand-in for its model: the arithmetic of the in-between pictures, not the 224 MB
class Stand:
    def mask(self, f): return (cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) > 128).astype(np.float32)
fine = list(cutout.fine_stretch(v, 0.0, 0.4, 4, fine=Stand()))
is_("fine: every picture comes out in order, with in-between ones", [n for n, _, _ in fine] == list(range(10)))
is_("fine: a carried mask lies close to the picture's own", float(np.mean([np.abs(m - Stand().mask(f)).mean() for _, f, m in fine])) < 0.12)
cutter.close(); shutil.rmtree(d, ignore_errors=True)
print(f"test_cutout: {ok} passed, {bad} failed")
raise SystemExit(bool(bad))
