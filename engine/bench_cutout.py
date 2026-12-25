# The speaker without his background for single pictures of a short: bench_cutout.py <quick|fine> <video> <folder> <seconds it may take> <who called> <picture> <picture> ...   (pictures counted from 0)
# The models are those of 24 December (research/night of roles/tools for the speaker). Who calls holds the lock for heavy work (safe.heavy, sort "stills" or "cutout"): nothing is locked here.
#   quick  MediaPipe's small person model: 0.15 s a picture, 1 GB: drafts, and where nothing of him stands on a light page
#   fine   BiRefNet on the PROCESSOR: 7.3 s a picture, 6.2 GB of memory, no graphics memory; every second picture, the ones between are carried along with the movement.
#          Never on the graphics card: there it took 14 of its 16 GB whatever the setting (measured 25 December; the owner's rule is under 80%)
# Added here: only the piece that carries a face stays (a spacesuit in the background came along and flickered), and it ends when who called it is gone (Stop).
import os, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "research", "night of roles", "tools for the speaker"))
import ctypes
def watch(pid):
    k = ctypes.windll.kernel32; k.OpenProcess.restype = ctypes.c_void_p; h = ctypes.c_void_p(k.OpenProcess(0x00100000, False, pid))
    if not h: os._exit(3)
    k.WaitForSingleObject(h, 0xFFFFFFFF); os._exit(3)
if __name__ == "__main__":
    how, video, folder, may, pid, *N = sys.argv[1:]; N = list(map(int, N)); threading.Thread(target=watch, args=(int(pid),), daemon=True).start(); t0 = time.time()
    import common as c, cutout as C, face
    if (os.cpu_count() or 1) >= 2 * c.THREADS:                                 # common.py puts every such tool on the first six processors: four of them there side by side took ten times as long. The fine one has the other six, drafts may be anywhere (each still has six threads, below normal priority)
        half = (1 << c.THREADS) - 1; k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetProcessAffinityMask(ctypes.c_void_p(k.GetCurrentProcess()), ctypes.c_size_t(half << c.THREADS if how == "fine" else half | half << c.THREADS))
    np, cv2 = c.np, c.cv2; v = c.Video(video); look = face.finder(); quick = C.Cutter(look) if how == "quick" else None; fine = None if quick else C.Fine(card=False); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); prev = None; seen = (-99, []); made = 0
    def rough(f, F):
        if fine: return fine.mask(f)
        m = quick.rough(f, F); h, w = f.shape[:2]
        for x, y, sw, sh in C.squares(F, w, h) if F else []:                   # somebody who stands far away goes on below the square the small model looks at
            if y + sh < h - 4 and (m[y + sh - 3:y + sh, x:x + sw] > .5).any(): q = quick.model(f).reshape(h, w); m[y + sh - 6:, x:x + sw] = np.maximum(m[y + sh - 6:, x:x + sw], q[y + sh - 6:, x:x + sw])
        return C.guided(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, m, max(5, h // 90) | 1) if quick else m
    def put(n, f, m, g):
        global prev, seen, made
        th = c.thumb(f); same = prev is not None and prev[3] == n - 1 and not c.new_view(prev[4], th)
        if not same or n - seen[0] >= 8: seen = (n, look.find(f) or (seen[1] if same else []))
        if quick: m = C.harden(m)
        k, lab, stat, _ = cv2.connectedComponentsWithStats((m > .35).astype(np.uint8), 8)
        if k > 2:
            hit = {int(q) for x, y, w, h in (b[:4] for b in seen[1]) for q in np.unique(lab[max(0, int(y + h * .2)):int(y + h), max(0, int(x + w * .2)):int(x + w * .8)])} - {0} or {1 + int(np.argmax(stat[1:, cv2.CC_STAT_AREA]))}
            keep = cv2.GaussianBlur(cv2.dilate(np.isin(lab, list(hit)).astype(np.float32), np.ones((9, 9), np.uint8)), (9, 9), 0); m = m * np.clip(keep * 1.4, 0, 1)
        if same: m = C.calm(prev[1], m, prev[2], g)
        prev = (f, m, g, n, th); cv2.imencode(".png", C.see_through(f * (m > .004)[..., None], m), [cv2.IMWRITE_PNG_COMPRESSION, 1])[1].tofile(os.path.join(folder, f"f{n + 1:05d}.png")); made += 1
    grey = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); key = None; i = 0
    while i < len(N) and time.time() - t0 < float(may):
        n = N[i]; f = v.frame(n)
        if f is None: break
        if quick: put(n, f, rough(f, look.find(f)), grey(f)); i += 1; continue
        if key and key[0] == n - 1 and i + 1 < len(N) and N[i + 1] == n + 1 and (f2 := v.frame(n + 1)) is not None:      # between two fine ones
            g, g2 = grey(f), grey(f2); m2 = rough(f2, None); put(n, f, C.between(n, key[0], n + 1, key[1], m2, key[2], g2, g, dis), g); put(n + 1, f2, m2, g2); key = (n + 1, m2, g2); i += 2; continue
        g, m = grey(f), rough(f, None); put(n, f, m, g); key = (n, m, g); i += 1
    print(made)
