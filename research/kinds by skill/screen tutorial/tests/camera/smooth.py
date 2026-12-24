"""Is a finished tutorial calm to watch? Measures the MOVEMENT in the mp4 itself; it knows nothing of the order or the tool's plan.
    python "research/kinds by skill/screen tutorial/tests/camera/smooth.py" <film.mp4> [...]
Camera: from each picture to the next the page inside the window is fitted by one zoom and one shift. Pointer: found by its drawn shape.
Speeds are in % of the window's width (1016 px) per picture (30 a second), measured where the picture moves most (a corner of the window).
A scroll (the bars of the page stand still) is told apart from the camera and not judged. FAULTS: jump (a step more than 1.8 times both sides), repeat (a step under 0.4 of both sides), hard start or stop, two moves with under 0.6 s
of rest, a move back within 1.5 s, camera too fast, pointer too fast. NOTES: pointer and camera moving together. <film>.move.json keeps every number."""
import json, os, subprocess, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[k] = "1"
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.signal import fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "tool"))
import tutorial as T
Q = 4                                  # the camera is measured on a picture of a quarter of the size
STILL = .35                            # finished px a picture: under this the camera counts as still
FAST, PTR = 9.0, 9.0                   # % of the width a picture


def film(path, first, count):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf", f"trim=start_frame={first}:end_frame={first + count},crop={T.WIN}:{T.TALL}:{T.X0}:{T.TOP}", "-an", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1"], stdout=subprocess.PIPE)
    n = T.WIN * T.TALL
    while len(b := p.stdout.read(n)) == n: yield np.frombuffer(b, np.uint8).reshape(T.TALL, T.WIN)
    p.wait()


def height(a):
    """how far down the window goes: under it lies the flat ground"""
    rows = np.flatnonzero(np.abs(a[:, 200:-200].astype(int) - int(a[-1, 3])).mean(1) > 12); return int(rows.max()) + 1 if len(rows) else T.TALL


def small(a, h): h = h // Q * Q; return a[:h, :T.WIN // Q * Q].reshape(h // Q, Q, T.WIN // Q, Q).mean((1, 3)).astype(np.float32)


def fit(A, B, start):
    """m = (zoom - 1, shift x, shift y) about the middle, so that B(p) = A(p*(1+zoom)+shift); robust: what does not follow the camera is left out"""
    best = None
    for m0 in start:
        m = np.r_[np.array(m0, float), 0, 0]                               # the last two: the page grows darker or lighter as a whole
        for blur, turns in ((5, 8), (2, 6), (.8, 5)):
            a, b = gaussian_filter(A, blur), gaussian_filter(B, blur); gy, gx = np.gradient(a); h, w = a.shape; Y, X = np.mgrid[4:h - 4:2, 4:w - 4:2].astype(np.float32); x, y = X - w / 2, Y - h / 2; bb = b[4:h - 4:2, 4:w - 4:2]
            for _ in range(turns):
                c = [Y + m[0] * y + m[2], X + m[0] * x + m[1]]; ok = (c[0] > 1) & (c[0] < h - 2) & (c[1] > 1) & (c[1] < w - 2)
                r = (map_coordinates(a, c, order=1, mode="nearest") * (1 + m[3]) + m[4] - bb)[ok]; ix = map_coordinates(gx, c, order=1, mode="nearest")[ok]; iy = map_coordinates(gy, c, order=1, mode="nearest")[ok]
                J = np.stack([ix * x[ok] + iy * y[ok], ix, iy, (r + bb[ok] - m[4]) / 40, np.ones(len(r))], 1); J[:, 3] = (J[:, 3] * 40) / (1 + m[3]); s = max(1.0, 1.5 * np.median(np.abs(r[(np.abs(ix) + np.abs(iy)) > .5])) if ((np.abs(ix) + np.abs(iy)) > .5).any() else 1.0); wt = 1 / (1 + (r / s) ** 2); JW = J * wt[:, None]
                d = np.linalg.solve(JW.T @ J + np.diag([1e-1, 1e-3, 1e-3, 1e2, 1e-1]), -JW.T @ r); m = m + d
                if np.abs(d[1:3]).max() < .004 and abs(d[0]) < 2e-5: break
        if ok.sum() < 500: continue
        left = float(np.minimum(np.abs(r), 40).mean())
        if best is None or left < best[1]: best = (m[:3], left)
    if best is None: return np.zeros(3), 99.0
    return best


def parts(A, B, m):
    """of the places the found camera would have changed much: how many did not change at all (a scroll leaves the bars of the page standing)"""
    A, B = gaussian_filter(A, 1.2), gaussian_filter(B, 1.2)                # thin letters half a point beside their place are no proof
    h, w = A.shape; Y, X = np.mgrid[2:h - 2, 2:w - 2].astype(np.float32); x, y = X - w / 2, Y - h / 2; new = map_coordinates(A, [Y + m[0] * y + m[2], X + m[0] * x + m[1]], order=1, mode="constant", cval=np.nan); a, b = A[2:h - 2, 2:w - 2], B[2:h - 2, 2:w - 2]
    must = np.abs(np.nan_to_num(new - a)) > 12; return float(((np.abs(b - a)[must] < 5) & (np.abs(b - new)[must] > 10)).mean()) if must.sum() > 40 else 0.0


def corners(m, w, h): x, y = np.array([-w / 2, w / 2, -w / 2, w / 2]), np.array([-h / 2, -h / 2, h / 2, h / 2]); return float(np.hypot(m[0] * x + m[1], m[0] * y + m[2]).max())


ARROW = T.arrow(None)[0]
def shape(): im = ARROW.resize((round(ARROW.width / 16), round(ARROW.height / 16)), Image.Resampling.LANCZOS); a = np.asarray(im, np.float32); return a[..., :3].mean(2), (a[..., 3] > 200).astype(np.float32)
TEMPLATE, MASK = shape()
def pointer(a, near):
    """where the pointer's tip is in the window and how sure (1 = exactly its shape); None when it is not there"""
    half = a[:a.shape[0] // 2 * 2].reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3)).astype(np.float32); th, tw = TEMPLATE.shape
    for r in ([70] if near else []) + [None]:
        x0, y0 = (max(0, int(near[0] / 2) - r), max(0, int(near[1] / 2) - r)) if r else (0, 0); part = half[y0:y0 + 2 * r + th, x0:x0 + 2 * r + tw] if r else half
        if part.shape[0] < th or part.shape[1] < tw: continue
        n = MASK.sum(); t = (TEMPLATE - (TEMPLATE * MASK).sum() / n) * MASK; f = lambda k: fftconvolve(part, k[::-1, ::-1], "valid"); s1 = f(MASK); s2 = fftconvolve(part * part, MASK[::-1, ::-1], "valid"); c = f(t) / np.sqrt(np.maximum(s2 - s1 * s1 / n, n * 9) * (t * t).sum())
        j, i = np.unravel_index(c.argmax(), c.shape)
        if c[j, i] > .8:
            o = lambda l, m, r_: 0 if l + r_ - 2 * m >= -1e-9 else .5 * (l - r_) / (l + r_ - 2 * m); dx = o(c[j, i - 1], c[j, i], c[j, i + 1]) if 0 < i < c.shape[1] - 1 else 0; dy = o(c[j - 1, i], c[j, i], c[j + 1, i]) if 0 < j < c.shape[0] - 1 else 0
            return (2 * (x0 + i + dx) + 5.7, 2 * (y0 + j + dy) + 5.7, float(c[j, i]))
    return None


def runs(on, join=2):
    out = []
    for i in np.flatnonzero(on):
        if out and i - out[-1][1] <= join: out[-1][1] = int(i)
        else: out.append([int(i), int(i)])
    return out


def piece(a):
    path, first, count = a
    cam, change, left, ptr, stood, last, was, h, m = [], [], [], [], [], None, None, None, np.zeros(3)
    for a in film(path, first, count):
        h = h or height(a); s = small(a, h); p = pointer(a[:h], was); was = p or was; ptr.append(p)
        if last is not None:
            d = np.abs(s - last); ch = float(d.mean()); change.append(ch)
            if (d > 3).mean() < .0005: m = np.zeros(3); res = ch                      # nothing but the pointer or grain
            else: m, res = fit(last, s, [(0, 0, 0)] + ([tuple(m)] if np.abs(m).max() > 1e-3 else []))
            cam.append([m[0], m[1] * Q, m[2] * Q]); left.append(res); stood.append(parts(last, s, m) if np.abs(m[1:]).max() > .1 or abs(m[0]) > 1e-3 else 0)
        last = s
    return cam, change, left, ptr, h, stood


def measure(path):
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip(", \n")); c = [n * i // 5 for i in range(6)]
    with Pool(5) as pool: R = pool.map(piece, [(path, a, b - a + (b < n)) for a, b in zip(c, c[1:])])                     # each part ends on the first picture of the next
    j = lambda k: np.array(sum((r[k] for r in R), [])); return j(0), j(1), j(2), sum((r[3][:-1] for r in R[:-1]), []) + R[-1][3], max(r[4] for r in R), j(5)


def judge(path):
    cam, change, left, ptr, h, stood = measure(path); n = len(cam) + 1; W = T.WIN; sp = np.array([corners(c, W, h) for c in cam]); t = lambda k: f"{(k + 1) / 30:.2f} s"; faults, notes = [], []
    cut = (left > 7) | (sp > W * .25); sp = np.where(cut, 0, sp)              # after the best fit the page is still another page: a cut or a page that changed
    scroll = [r for r in runs((stood > .12) & (left > .9), 6) if r[1] - r[0] >= 5]                       # a part of the page moves and the rest stands: a scroll, not the camera
    for a, b in scroll: sp[max(0, a - 6):b + 7] = 0; cam[max(0, a - 6):b + 7] = 0
    moves = [r for r in runs(sp > STILL) if r[1] - r[0] >= 4]; blips = [r for r in runs(sp > 1.5) if r[1] - r[0] < 4]; out = []
    for a, b in moves:
        v = sp[a:b + 1]; k = int(v.argmax()); z = float(np.prod(1 / (1 + cam[a:b + 1, 0]))); acc = np.abs(np.diff(np.r_[0, v, 0]))
        out.append(dict(start=round((a + 1) / 30, 2), pictures=b - a + 1, zoom=round(z, 3), peak=round(float(v.max()) / W * 100, 2), change_of_speed=round(float(acc.max()) / W * 100, 2), a=a, b=b)); peak = v.max()
        if peak / W < .003: continue                                          # a slow drift: no start or stop to be seen
        for i in range(1, len(v) - 1):
            lo, hi = sorted((v[i - 1], v[i + 1]))
            if hi > .1 * peak and v[i] > 1.8 * hi: faults.append(f"jump at {t(a + i)}: {v[i]:.1f} px, beside it {lo:.1f} and {hi:.1f}")
            if lo > .1 * peak and v[i] < .4 * lo: faults.append(f"{'the same picture twice' if v[i] < STILL else 'half step'} during a move at {t(a + i)}")
        for what, x in (("start", v[0]), ("stop", v[-1])):
            if x > .35 * peak: faults.append(f"hard {what} of the move at {t(a)}: its {'first' if what == 'start' else 'last'} step is {x / peak * 100:.0f}% of its fastest")
        if peak / W * 100 > FAST: faults.append(f"camera too fast at {t(a + k)}: {peak / W * 100:.1f}% of the width in one picture")
    for p, q in zip(out, out[1:]):
        rest = (q["a"] - p["b"] - 1) / 30
        if min(p["peak"], q["peak"]) < .3: continue
        if rest < .6: faults.append(f"only {rest:.2f} s of rest before the move at {t(q['a'])}")
        elif rest < 1.5 and (p["zoom"] - 1) * (q["zoom"] - 1) < -.01: faults.append(f"zoom in and out again within {rest:.2f} s at {t(q['a'])}")
    P = np.array([[np.nan] * 2 if p is None else p[:2] for p in ptr]); step = np.hypot(*np.diff(P, axis=0).T); own = []      # its own way: the camera's part taken off
    for i in range(n - 1):
        x, y = P[i] - (W / 2, h / 2); e = 1 + cam[i][0]; own.append(np.hypot(P[i + 1][0] - W / 2 - (x - cam[i][1]) / e, P[i + 1][1] - h / 2 - (y - cam[i][2]) / e) if not cut[i] else np.nan)
    own = np.nan_to_num(np.array(own)); seen = np.nan_to_num(step); path_ = [r for r in runs(own > 1.5, 3) if r[1] - r[0] >= 5]; both = int(((own > 1.5) & (sp > 1.5)).sum())
    if seen.max() / W * 100 > PTR: faults.append(f"pointer too fast at {t(int(seen.argmax()))}: {seen.max() / W * 100:.1f}% of the width in one picture")
    for a, b in path_:
        straight = np.hypot(*(P[b + 1] - P[a])); 
        for i in range(a + 1, b):
            lo, hi = sorted((own[i - 1], own[i + 1]))
            if own[i] > 2 * hi + 3: faults.append(f"the pointer jumps at {t(i)}: {own[i]:.0f} px")
    if both > 5: notes.append(f"pointer and camera move together in {both} pictures ({both / 30:.1f} s)")
    secs = n / 30; moving = float((sp > STILL).sum()) / 30; r = dict(film=os.path.basename(path), seconds=round(secs, 1), window=[W, h], moves=[{k: v for k, v in o.items() if k not in "ab"} for o in out], moving_share=round(moving / secs, 3), pointer_paths=[dict(start=round((a + 1) / 30, 2), pictures=b - a + 1, peak=round(float(own[a:b + 1].max()) / W * 100, 2)) for a, b in path_], pointer_peak_seen=round(float(seen.max()) / W * 100, 2), pointer_found=round(float(np.isfinite(P[:, 0]).mean()), 3), scrolls=[[round((a + 1) / 30, 2), round((b + 1) / 30, 2)] for a, b in scroll], page_changes=[round((r_[0] + 1) / 30, 2) for r_ in runs(cut)], small_shifts=[round((r_[0] + 1) / 30, 2) for r_ in blips], faults=faults, notes=notes)
    json.dump({**r, "camera": cam.round(5).tolist(), "camera_speed_px": sp.round(3).tolist(), "left_over": left.round(2).tolist(), "pointer": np.where(np.isfinite(P), P.round(2), None).tolist()}, open(os.path.splitext(path)[0] + ".move.json", "w"))
    print(f"\n{r['film']}: {secs:.1f} s, {len(out)} camera moves, camera moving {moving / secs * 100:.0f}% of the time")
    for o in out: print(f"  move at {o['start']:6.2f} s  {o['pictures']:3} pictures  zoom x{o['zoom']:.2f}  fastest {o['peak']:.2f}%  greatest change of speed {o['change_of_speed']:.2f}%")
    print(f"  pointer: {len(path_)} ways, fastest {r['pointer_peak_seen']}% as seen, found in {r['pointer_found'] * 100:.0f}% of the pictures; whole page changed at {r['page_changes']}; scrolls {r['scrolls']}; short shifts of something on the page at {r['small_shifts']}")
    print("\n".join(["  FAULT " + x for x in faults] + ["  note  " + x for x in notes]) or "  no fault"); return r


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2: sys.exit(__doc__)
    for f in sys.argv[1:]: judge(f)
