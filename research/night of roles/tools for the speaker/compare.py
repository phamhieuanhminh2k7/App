# Quick model against fine model: the 20 stills side by side, and the 2 seconds of the moving hand. Sheets into raw-work.
#   <venv python> compare.py stills | motion NAME FROM TO
import os, sys, time
import common as c
import cutout, face, prove, motion
np, cv2 = c.np, c.cv2
OUT = os.path.expanduser(r"~\raw-work\tools-env\proof")

def read(name): return cv2.imdecode(np.fromfile(os.path.join(OUT, "stills", name), np.uint8), cv2.IMREAD_COLOR)

def stills():
    fine = cutout.Fine(); quick = cutout.Cutter(); yn = cv2.FaceDetectorYN.create(os.path.join(cutout.FINE, "yunet", "face_detection_yunet_2023mar.onnx"), "", (320, 320), 0.6, 0.3, 50)
    rows, sec, faces = [], {"fine": [], "fine_half": [], "yunet": []}, []
    for v, t in [(v, t) for v, ts in prove.TIMES.items() for t in ts]:
        f = read(f"{t:05.2f}.png")
        with c.turn("quick and fine cut-out of a still"):
            q = quick.fine(f, quick.rough(f))
            t0 = time.perf_counter(); m = fine.mask(f); sec["fine"].append(time.perf_counter() - t0)
            half = cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA); t0 = time.perf_counter(); fine.mask(half); sec["fine_half"].append(time.perf_counter() - t0)
            yn.setInputSize((f.shape[1], f.shape[0])); t0 = time.perf_counter(); got = yn.detect(f)[1]; sec["yunet"].append(time.perf_counter() - t0)
        faces.append((v, t, [] if got is None else [(int(x[0]), int(x[1]), int(x[2]), int(x[3]), round(float(x[14]), 2)) for x in got]))
        rows.append(np.hstack([prove.label(cv2.resize(cutout.on_green(f, q), (960, 540)), f"{v} {t} quick"), prove.label(cv2.resize(cutout.on_green(f, m), (960, 540)), "fine")]))
        cv2.imwrite(os.path.join(OUT, f"fine_mask_{t:05.2f}.png"), (m * 255).astype(np.uint8))
    for k in range(0, len(rows), 5): prove.put(f"compare_{k // 5 + 1}.jpg", np.vstack(rows[k:k + 5]))
    for row in faces: print("yunet", *row)
    print("median seconds", {k: round(float(np.median(x)), 3) for k, x in sec.items()}, "fine on the", fine.on)

def moving(name, a, b):
    fine = cutout.Fine(); runs = {}
    for every in (1, 3, 6):
        clock = {}
        if every == 1: got = list(cutout.fine_stretch(prove.VIDEO, a, b, 1, fine=fine, clock=clock))
        else:                                    # the same fine pictures used again: only every Nth of them, the rest carried
            got = list(cutout.fine_stretch(prove.VIDEO, a, b, every, fine=Again(base), clock=clock))
        if every == 1: base = [(f, m) for _, f, m in got]
        runs[every] = [m for _, _, m in got]; frames = frames if every > 1 else [f for _, f, _ in got]
        print(f"{name} fine every {every}: {clock['work'] / len(got):.3f} s a picture measured" + ("" if every == 1 else " (without the model: it was not run again)"), flush=True)
    greys = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    with c.turn("numbers and sheets, fine in motion"):
        for every, masks in runs.items():
            j, _ = motion.shimmer(masks, greys)
            off = [float((np.abs(m - r) > 0.5).sum()) / (r > 0.5).sum() * 100 for m, r in zip(masks, runs[1]) if (r > 0.5).mean() > 0.01]
            print(f"{name} every {every}: shimmer {j:.1f}, differs from every-picture by {np.mean(off):.2f}% (worst {max(off):.2f}%)")
        for every in (1, 6):
            prove.sheet(f"motion_{name}_fine{every}.jpg", [prove.label(cv2.resize(cutout.on_green(f, m), (640, 360), interpolation=cv2.INTER_AREA), str(k)) for k, (f, m) in enumerate(zip(frames, runs[every]))], cols=6, w=480)

class Again:
    """gives back the fine masks already made, by looking which picture this is"""
    def __init__(self, base): self.base = base
    def mask(self, f): return min(self.base, key=lambda x: int(cv2.absdiff(x[0], f).sum(dtype=np.int64)))[1]

if __name__ == "__main__": stills() if sys.argv[1] == "stills" else moving(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
