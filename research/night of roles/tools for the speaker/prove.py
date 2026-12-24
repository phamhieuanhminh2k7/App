# The proof on real pictures: 20 stills of the example, sheets into raw-work (they show other people), numbers printed.
#   python prove.py          (pictures: C:\Users\Quan\raw-work\tools-env\proof)
import os, json, time
import common as c
import face, cutout, programs
np, cv2 = c.np, c.cv2
VIDEO = os.path.join(c.APP, "..", "premium-intro.mp4")
OUT = os.path.expanduser(r"~\raw-work\tools-env\proof")
TIMES = {"A close": [2.8, 3.5, 4.5, 6.95, 7.2, 12.9, 13.5, 16.0], "B close": [14.3, 14.9, 22.25, 24.6, 30.1, 34.8, 35.3, 36.3, 29.0], "wide": [37.0, 41.4, 42.2]}

def put(name, im): os.makedirs(OUT, exist_ok=True); cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tofile(os.path.join(OUT, name))
def label(im, t):
    cv2.rectangle(im, (0, 0), (10 + 11 * len(t), 26), (0, 255, 255), -1); cv2.putText(im, t, (5, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA); return im
def sheet(name, ims, cols=4, w=640):
    cells = [cv2.resize(i, (w, round(i.shape[0] * w / i.shape[1])), interpolation=cv2.INTER_AREA) for i in ims]
    while len(cells) % cols: cells.append(np.zeros_like(cells[0]))
    put(name, np.vstack([np.hstack(cells[k:k + cols]) for k in range(0, len(cells), cols)]))

def main():
    os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
    stills = [(v, t) for v, ts in TIMES.items() for t in ts]
    with c.turn("20 stills of the example"):
        for v, t in stills:
            programs.run(["ffmpeg", "-v", "error", "-threads", "2", "-y", *c.safe.SAFE_IN, "-ss", t, "-i", VIDEO, "-frames:v", "1", os.path.join(OUT, "stills", f"{t:05.2f}.png")], 60, "ffmpeg")
    pics = [(v, t, cv2.imdecode(np.fromfile(os.path.join(OUT, "stills", f"{t:05.2f}.png"), np.uint8), cv2.IMREAD_COLOR)) for v, t in stills]
    with c.turn("faces and cut-outs of 20 stills"):
        F = face.Finder(); C = cutout.Cutter()
        boxes, plainonly, green, rawg, sec = [], [], [], [], {"face": [], "face_whole_only": [], "cut": [], "cut_half": [], "raw_model": [], "cut_faces_known": [], "cut_half_faces_known": []}
        counts = []
        for v, t, f in pics:
            t0 = time.perf_counter(); faces = F.find(f); sec["face"].append(time.perf_counter() - t0)
            t0 = time.perf_counter(); whole = F.find(f, False); sec["face_whole_only"].append(time.perf_counter() - t0)
            t0 = time.perf_counter(); raw = C.model(f); sec["raw_model"].append(time.perf_counter() - t0)
            t0 = time.perf_counter(); mask = C.fine(f, C.rough(f)); sec["cut"].append(time.perf_counter() - t0)
            known = [x[:4] for x in faces]; t0 = time.perf_counter(); C.fine(f, C.rough(f, known)); sec["cut_faces_known"].append(time.perf_counter() - t0)
            half = cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA); hk = [[n // 2 for n in b] for b in known]
            t0 = time.perf_counter(); C.fine(half, C.rough(half, hk)); sec["cut_half_faces_known"].append(time.perf_counter() - t0)
            t0 = time.perf_counter(); C.fine(half, C.rough(half)); sec["cut_half"].append(time.perf_counter() - t0)
            im = f.copy()
            for x, y, w, h, s in faces:
                cv2.rectangle(im, (x, y), (x + w, y + h), (0, 255, 255), 5); cv2.putText(im, f"{s} {w}x{h}", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
            boxes.append(label(im, f"{v} {t}"))
            green.append(label(cutout.on_green(f, mask), f"{v} {t}"))
            rawg.append(label(cutout.on_green(f, raw.reshape(f.shape[:2])), f"{v} {t}"))
            counts.append((v, t, len(faces), len(whole), [x[:4] for x in faces]))
        F.close(); C.close()
    sheet("faces.jpg", boxes)
    for k in range(0, len(green), 8): sheet(f"cutout_{k // 8 + 1}.jpg", green[k:k + 8], cols=2, w=960)
    sheet("cutout_model_alone.jpg", rawg)
    for row in counts: print(*row)
    print({k: round(float(np.median(v)), 3) for k, v in sec.items()})
if __name__ == "__main__": main()
