#!/usr/bin/env python
# Where the faces are. A video in, a small table out: one row per half second, boxes in pixels of the video.
#   python face.py VIDEO -o faces.txt [--from 0 --to 60] [--step 0.5] [--json faces.json]
# Model: MediaPipe BlazeFace short range (Apache-2.0, 230 KB). It is made for near faces, so the picture is also searched
# in overlapping squares, which finds the small faces of a wide shot. A hand or an ear is often taken for a face, so every
# find is asked a second question: MediaPipe's face landmarker (Apache-2.0, 3.6 MB) must find eyes and mouth at that place.
import argparse, json, os
import common as c
np, cv2 = c.np, c.cv2

def tiles(w, h):
    """the whole picture as a square, then overlapping squares of the full height, then of 0.55 of it"""
    out = [(0, 0, w, h)]
    for side, rows in ((h, [0]), (int(h * 0.55), [0, int(h * 0.22), int(h * 0.45)])):
        side = min(side, w); n = max(2, int(np.ceil((w - side) / (side * 0.7))) + 1)
        out += [(int(round(x)), y, side, side) for y in rows for x in np.linspace(0, w - side, n)]
    return out

def small_tiles(w, h):
    """squares of a third of the height over the middle of the picture, for the small faces of a wide shot"""
    side = int(h * 0.32)
    return [(int(x), int(y), side, side) for y in np.linspace(h * 0.15, h * 0.85 - side, 4) for x in np.linspace(0, w - side, int(w / (side * 0.7)) + 1)]

def iou(a, b):
    """overlap of two boxes (x, y, w, h): intersection over the smaller one"""
    x = max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])); y = max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    return x * y / max(1, min(a[2] * a[3], b[2] * b[3]))

def merge(found):
    """[(box, score)] from many squares -> one per face, the surest first"""
    keep = []
    for box, s in sorted(found, key=lambda x: -x[1]):
        if all(iou(box, k) < 0.4 for k, _ in keep): keep.append((box, s))
    return keep

YUNET = os.path.join(os.environ.get("TOOLS_FINE") or os.path.expanduser(r"~\raw-work\tools-env\models"), "yunet", "face_detection_yunet_2023mar.onnx")

class Yunet:
    """YuNet (OpenCV's face model, MIT, 233 KB): reads small and side-on faces too. One look at the whole picture"""
    def __init__(self, sure=0.8): self.d = cv2.FaceDetectorYN.create(YUNET, "", (320, 320), sure, 0.3, 50)
    def find(self, f, every_square=True):
        """-> [(x, y, w, h, score)] left to right"""
        self.d.setInputSize((f.shape[1], f.shape[0])); got = self.d.detect(f)[1]
        if got is None: return []
        return sorted((max(0, int(x[0])), max(0, int(x[1])), int(x[2]), int(x[3]), round(float(x[14]), 2)) for x in got if x[2] > f.shape[0] * 0.025)
    def close(self): pass

def finder():
    """YuNet when its model is there, else the MediaPipe way"""
    return Yunet() if os.path.isfile(YUNET) else Finder()

class Finder:
    def __init__(self, sure=0.6):
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
        self.mp = mp
        with open(os.path.join(c.MODELS, "blaze_face_short_range.tflite"), "rb") as h: model = h.read()
        self.d = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(base_options=BaseOptions(model_asset_buffer=model), min_detection_confidence=sure))
        with open(os.path.join(c.MODELS, "face_landmarker.task"), "rb") as h: marks = h.read()
        self.l = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_buffer=marks), num_faces=3, min_face_detection_confidence=0.3, min_face_presence_confidence=0.5))
    def really(self, f, box):
        """are there eyes and a mouth where this box says a face is"""
        x, y, w, h = box; cx, cy = x + w / 2, y + h / 2; side = max(w, h) * 2.0
        x0, y0 = int(max(0, cx - side / 2)), int(max(0, cy - side / 2)); part = f[y0:int(cy + side / 2), x0:int(cx + side / 2)]
        if part.size == 0: return False
        if part.shape[0] < 256: part = cv2.resize(part, None, fx=256 / part.shape[0], fy=256 / part.shape[0]); k = part.shape[0] / min(f.shape[0] - y0, int(cy + side / 2) - y0)
        else: k = 1.0
        im = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(part[:, :, ::-1]))
        for pts in self.l.detect(im).face_landmarks:
            xs = [p.x * part.shape[1] / k + x0 for p in pts]; ys = [p.y * part.shape[0] / k + y0 for p in pts]
            if iou(box, (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))) > 0.6 and (max(xs) - min(xs)) > 0.55 * w: return True
        return False
    def close(self): self.d.close(); self.l.close()
    def on(self, bgr):
        im = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(bgr[:, :, ::-1]))
        return [((d.bounding_box.origin_x, d.bounding_box.origin_y, d.bounding_box.width, d.bounding_box.height), d.categories[0].score) for d in self.d.detect(im).detections]
    def find(self, f, every_square=True):
        """-> [(x, y, w, h, score)] left to right"""
        h, w = f.shape[:2]; found = []
        def search(squares):
            for x, y, tw, th in squares:
                for (bx, by, bw, bh), s in self.on(f[y:y + th, x:x + tw]): found.append(((bx + x, by + y, bw, bh), s))
        def proven(): return [(b, s) for b, s in merge(found) if b[2] > h * 0.025 and self.really(f, b)]
        search(tiles(w, h) if every_square else [(0, 0, w, h)]); out = proven()
        if every_square and not any(b[2] > h * 0.12 for b, _ in out): search(small_tiles(w, h)); out = proven()     # a wide shot
        out = [(*map(int, b), round(float(s), 2)) for b, s in out]
        return sorted(out)

def steady(samples):
    """the faces seen in the pictures of one half second -> one box each (the middle value); a face seen in under half of them is left out"""
    groups = []
    for n, faces in enumerate(samples):
        for f in faces:
            g = next((g for g in groups if iou(f[:4], g[-1][1][:4]) > 0.3 and g[-1][0] != n), None)
            if g: g.append((n, f))
            else: groups.append([(n, f)])
    need = max(1, (len(samples) + 1) // 2)
    return sorted([int(np.median([f[i] for _, f in g])) for i in range(4)] for g in groups if len(g) >= need)

def heads_of(mask, faces_wanted=4):
    """where no face can be read (a wide shot, a head turned away): the top of each person the cut-out sees -> [(x, y, w, h)].
    mask: 0..1 of the whole picture. A rough place to keep words off, not a face"""
    h, w = mask.shape; m = (mask > 0.6).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((max(3, h // 150) | 1,) * 2, np.uint8))
    n, lab, stat, _ = cv2.connectedComponentsWithStats(m, 8); out = []
    for k in sorted(range(1, n), key=lambda k: -stat[k, cv2.CC_STAT_AREA])[:faces_wanted]:
        x, y, bw, bh, area = stat[k]
        if area < w * h * 0.003 or bw > w * 0.4: continue       # wider than that is no person but a big word or a blur
        tall = max(8, int(bh * 0.3)); cols = np.where((lab[y:y + tall, x:x + bw] == k).any(axis=0))[0]
        out.append((int(x + cols.min()), int(y), int(cols.max() - cols.min() + 1), tall))
    return sorted(out)

def free_side(faces, w, h):
    """where words or a card can stand: the widest stretch without a face, and whether the strip above the heads is free"""
    if not faces: return "all"
    left = min(f[0] - f[2] * 0.35 for f in faces); right = w - max(f[0] + f[2] * 1.35 for f in faces); top = min(f[1] - f[3] * 0.6 for f in faces)
    side = f"left {int(max(0, left))}" if left >= right else f"right {int(max(0, right))}"
    return side + (f", top {int(top)}" if top > h * 0.08 else "")

def table(rows, w, h, fps):
    """rows [{t, faces, cut}] -> the text a cheap model reads"""
    head = [f"picture {w}x{h}. box = x y width height of a face (x, y: its top left corner). free = widest room beside all faces, in pixels.",
            "a box with ? = no face could be read, this is only the top of a person: keep off it too. none = nobody found (maybe a drawn page).", "second | view | faces (left to right) | free"]
    view = 0
    for k, r in enumerate(rows):
        view += r["cut"] or k == 0
        boxes = r["faces"] or r.get("heads", []); mark = "" if r["faces"] else " ?"
        head.append(f"{r['t']:.1f} | {view} | " + ("; ".join(" ".join(map(str, f)) + mark for f in boxes) or "none") + " | " + free_side(boxes, w, h))
    return "\n".join(head) + "\n"

def run(video, start=0.0, end=None, step=0.5, per_row=3, look=None, turn_rows=400, heads=True):
    v = c.Video(video); own = look is None; look = look or finder(); cutter = None
    if heads:
        import cutout
        cutter = cutout.Cutter(look)
    end = min(end if end is not None else v.count / v.fps, v.count / v.fps)
    rows, t, before = [], start, None
    while t < end - 1e-6:
        with c.turn(f"face places of {os.path.basename(video)}"):
            for _ in range(turn_rows):
                if t >= end - 1e-6: break
                a, b = int(round(t * v.fps)), int(round(min(end, t + step) * v.fps))
                frames = [x for x in (v.frame(int(n)) for n in np.linspace(a, max(a, b - 1), per_row)) if x is not None]
                if not frames: t = end; break
                th = [c.thumb(x) for x in frames]
                cut = c.new_view(before, th[0]) or any(c.new_view(p, q) for p, q in zip(th, th[1:]))
                before = th[-1]
                if cut: frames = [frames[-1]]               # the row belongs to the view that begins
                row = {"t": round(t, 2), "cut": bool(cut), "faces": steady([look.find(x) for x in frames])}
                if cutter and not row["faces"]: row["heads"] = heads_of(cutter.model(frames[-1]).reshape(v.h, v.w))
                rows.append(row); t += step
    if cutter: cutter.s.close()
    if own: look.close()
    return rows, v

def main():
    p = argparse.ArgumentParser(description="where the faces are, a row per half second")
    p.add_argument("video"); p.add_argument("-o", "--out", required=True); p.add_argument("--json")
    p.add_argument("--from", dest="start", type=float, default=0.0); p.add_argument("--to", type=float); p.add_argument("--step", type=float, default=0.5)
    a = p.parse_args()
    rows, v = run(a.video, a.start, a.to, a.step)
    c.safe.write_text(a.out, table(rows, v.w, v.h, v.fps))
    if a.json: c.safe.write_json(a.json, {"w": v.w, "h": v.h, "rows": rows}, None)
    print(f"{len(rows)} rows -> {a.out}")
if __name__ == "__main__": main()
