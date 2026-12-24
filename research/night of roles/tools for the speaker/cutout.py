#!/usr/bin/env python
# The speaker cut out of his background. A stretch of a video in, pictures with see-through ground out.
#   python cutout.py VIDEO --from 7.0 --to 9.0 -o OUTFOLDER [--every 2] [--width 960] [--masks-only]
# Model: MediaPipe selfie segmenter (Apache-2.0, 250 KB, sees 256x256). Three things are added by code:
#   1. it looks at a square round each person (found by the face), not at the whole picture, so it has more dots for him;
#   2. the edge is drawn tighter along the real picture (guided filter);
#   3. a part of the edge that did not move is kept as it was, so it does not shimmer.
# --every 2 or 3: the model sees only every 2nd or 3rd picture; between, the mask is carried along with the movement.
import argparse, os, time
import common as c
import face
np, cv2 = c.np, c.cv2

def squares(faces, w, h):
    """one square round each person: five faces wide, the head near its top"""
    out = []
    for x, y, fw, fh in (f[:4] for f in faces):
        side = int(min(max(fw * 5.0, h * 0.35), max(w, h)))
        cx = x + fw / 2; x0 = int(cx - side / 2); y0 = int(y - fh * 0.9)
        y0 = max(0, min(y0, h - min(side, h))); x0 = max(0, min(x0, w - min(side, w)))
        out.append((x0, y0, min(side, w), min(side, h)))
    return out or [(0, 0, w, h)]

def guided(guide, mask, r, eps=2e-4):
    """guided filter (He et al.): the mask follows the edges of the picture. guide, mask: float 0..1, one channel"""
    box = lambda a: cv2.boxFilter(a, -1, (r, r))
    mi, mp = box(guide), box(mask); a = (box(guide * mask) - mi * mp) / (box(guide * guide) - mi * mi + eps); b = mp - a * mi
    return np.clip(box(a) * guide + box(b), 0, 1)

def harden(m, lo=0.5, hi=0.9):                  # tighter than the middle: the model leaves a soft dark halo on a black studio
    t = np.clip((m - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)

class Cutter:
    def __init__(self, faces=None):
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
        self.mp = mp
        with open(os.path.join(c.MODELS, "selfie_segmenter.tflite"), "rb") as h: model = h.read()
        self.s = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_buffer=model), output_confidence_masks=True, output_category_mask=False))
        self.faces = faces or face.Finder()
    def close(self): self.s.close(); self.faces.close()
    def model(self, bgr):
        im = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(bgr[:, :, ::-1]))
        return np.squeeze(self.s.segment(im).confidence_masks[0].numpy_view()).astype(np.float32).copy()
    def rough(self, f, faces=None):
        """-> the mask as the model says it, full size"""
        h, w = f.shape[:2]
        faces = self.faces.find(f) if faces is None else faces
        if not faces: return self.model(f)
        out = np.zeros((h, w), np.float32)
        for x, y, sw, sh in squares(faces, w, h):
            np.maximum(out[y:y + sh, x:x + sw], self.model(f[y:y + sh, x:x + sw]).reshape(sh, sw), out[y:y + sh, x:x + sw])
        return out
    @staticmethod
    def fine(f, rough):
        h = f.shape[0]; grey = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        return harden(guided(grey, rough, max(5, h // 90) | 1))

def carry(mask, from_grey, to_grey, dis):
    """the mask of one picture moved along to another (optical flow, at a third of the size)"""
    h, w = to_grey.shape; sw, sh = max(64, w // 3), max(36, h // 3)
    a, b = cv2.resize(from_grey, (sw, sh)), cv2.resize(to_grey, (sw, sh))
    flow = cv2.resize(dis.calc(b, a, None), (w, h)) * np.float32([w / sw, h / sh])
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(mask, gx + flow[..., 0], gy + flow[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def calm(prev_mask, mask, prev_grey, grey, moved=10.0):
    """where the picture stood still, mix with the mask before; where it moved, take the new one"""
    d = cv2.blur(cv2.absdiff(grey, prev_grey).astype(np.float32), (9, 9)); keep = 0.6 * np.clip(1 - d / moved, 0, 1)
    return mask * (1 - keep) + prev_mask * keep

def stretch(video, start, end, every=1, width=None, cutter=None, turn_frames=25, clock=None):
    """yields (frame number, picture, mask 0..1) for the seconds start..end. The lock is taken for turn_frames pictures at a time"""
    v = c.Video(video); cutter = cutter or Cutter(); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    first, last = int(round(start * v.fps)), min(int(round(end * v.fps)), v.count)
    clock = clock if clock is not None else {}; prev = None; n = first
    def get(k):
        f = v.frame(k)
        if f is not None and width and width != f.shape[1]: f = cv2.resize(f, (width, round(f.shape[0] * width / f.shape[1] / 2) * 2), interpolation=cv2.INTER_AREA)
        return f
    seen = {"at": -99, "faces": None, "thumb": None}
    def places(f, k):
        """the faces, looked for anew every 8th picture and after a change of view (the search is half the work otherwise)"""
        th = c.thumb(f)
        if k - seen["at"] >= 8 or c.new_view(seen["thumb"], th): seen.update(at=k, faces=cutter.faces.find(f))
        seen["thumb"] = th; return seen["faces"]
    while n < last:
        out = []
        with c.turn(f"cut-out of {os.path.basename(video)}"):
            t0 = time.perf_counter()
            while n < last and len(out) < turn_frames:
                group = [x for x in (get(k) for k in range(n, min(n + every, last))) if x is not None]
                if not group: n = last; break
                greys = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in group]; key = cutter.rough(group[0], places(group[0], n))
                for i, (f, g) in enumerate(zip(group, greys)):
                    cut = prev is not None and c.new_view(c.thumb(prev[0]), c.thumb(f))
                    if i == 0: rough = key
                    elif c.new_view(c.thumb(group[0]), c.thumb(f)): key = cutter.rough(f, places(f, n + i)); greys[0] = g; rough = key
                    else: rough = carry(key, greys[0], g, dis)
                    mask = cutter.fine(f, rough)
                    if prev is not None and not cut: mask = calm(prev[1], mask, prev[2], g)
                    prev = (f, mask, g); out.append((n + i, f, mask))
                n += len(group)
            clock["work"] = clock.get("work", 0) + time.perf_counter() - t0; clock["pictures"] = clock.get("pictures", 0) + len(out)
        yield from out                                    # writing the files stands outside the lock

def see_through(f, mask): return np.dstack([f, (mask * 255).astype(np.uint8)])
def on_green(f, mask): m = mask[..., None]; return (f * m + np.float32([60, 220, 60]) * (1 - m)).astype(np.uint8)

def main():
    p = argparse.ArgumentParser(description="cut the speaker out of a stretch of video")
    p.add_argument("video"); p.add_argument("--from", dest="start", type=float, required=True); p.add_argument("--to", type=float, required=True)
    p.add_argument("-o", "--out", required=True); p.add_argument("--every", type=int, default=1); p.add_argument("--width", type=int)
    p.add_argument("--masks-only", action="store_true", help="grey mask pictures (small) instead of see-through pictures")
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True); clock = {}; k = 0
    for n, f, m in stretch(a.video, a.start, a.to, max(1, a.every), a.width, clock=clock):
        ok, data = cv2.imencode(".png", (m * 255).astype(np.uint8) if a.masks_only else see_through(f, m), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        data.tofile(os.path.join(a.out, f"f{n:06d}.png")); k += 1
    print(f"{k} pictures -> {a.out}; {clock.get('work', 0) / max(1, k):.3f} s a picture")
if __name__ == "__main__": main()
