# A PREVIEW of the pack's short: the same cut, the same subtitles, small and fast, before the full film is drawn. Letters are drawn once for each group and laid on small pictures.
#   RAW_SMALL=0.5 python ../kit/cut.py SEEN plan.json small.mp4          the cut, small (its base.json still speaks in full-size pixels)
#   python preview.py small.mp4 edit.json preview.mp4 [480]              the preview, that many pixels wide
#   python preview.py copy raw.mp4 copy.mp4 [480]                        a small copy of the footage: what a phone would send first
import os, sys, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
from core import *
def copy(f, out, wide=480):
    I = probe(f); a = f"scale=w={wide}:h=-2" if I["w"] >= I["h"] or I["w"] > wide else "scale=w=min(iw\\,480):h=-2"; r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-threads", "6", "-i", f, "-vf", a, "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-threads", "6", "-c:a", "aac", "-b:a", "64k", "-ac", "1", out], capture_output=True, text=True, **QUIET)
    if r.returncode: raise Wrong(r.stderr[-300:])
def preview(base, edit, out, wide=480):
    """what is laid on the film is asked of the film maker itself (make.py) on black and on white: the difference is how much it covers"""
    import make as MK; M = MK.Maker(base, edit); M.stop(); w, h = wide // 2 * 2, wide * 16 // 9 // 2 * 2; k = w / W; laid = {}
    def cover(f):
        """the group of subtitles and the things there at f -> (what is left of the picture, what is laid on it), small; one picture for as long as nothing changes"""
        g = tuple(q.k for q in (M.caps.G if M.caps else []) if q.f0 <= f < q.f1); T = [t for t in M.things if t.f0 <= f < t.f1]; key = (g, tuple(id(t) for t in T), f if T else 0)
        if not g and not T: return None
        if key not in laid:
            P = []
            for v in (0, 255):
                a = np.full((H, W, 3), v, np.uint8); last = max([q.f1 - 6 for q in M.caps.G if q.k in g and q.f1 - 6 > q.f0], default=f) if not T else f; [t.draw(a, f, None) for t in T]; M.caps and M.caps.draw(a, last); P.append(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32))
            laid.clear(); laid[key] = (np.clip((P[1] - P[0]) / 255, 0, 1), P[0])
        return laid[key]
    snd = out + ".wav"; wav(snd, sound(base, SR, 2)); t = time.time()
    with Film(out, w, h, sound=snd, crf=28, preset="ultrafast") as o:
        for f, a in enumerate(frames(base, w, h, n=M.show.n)):
            z = M.show.matrix(f)
            if z[0] > 1: x, y = z[1] * k, z[2] * k; a = cv2.warpAffine(a, np.float32([[z[0], 0, w / 2 - x * z[0]], [0, z[0], h / 2 - y * z[0]]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); B = M.show.d.get("bars")
            if z[0] > 1 and B: a[:int(B[0] * k)] = a[int(B[1] * k):] = colour(M.L, B[2])[::-1]
            c = cover(f); o.add(a if c is None else np.clip(a * c[0] + c[1], 0, 255).astype(np.uint8))
    os.remove(snd); return time.time() - t
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) > 2 and a[0] == "copy": copy(a[1], a[2], *map(int, a[3:]))
    elif len(a) > 2: print(f"drawn in {preview(a[0], load(a[1]), a[2], *map(int, a[3:])):.1f} s")
    else: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
