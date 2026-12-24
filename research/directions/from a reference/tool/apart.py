"""TAKING A REFERENCE APART, the code half: one finished video in, everything an agent with eyes needs to say what it is made of.
  python apart.py <video> <out folder> [--words known.words.json]        (heavy: call it through slow.py, or many at once with a list file: python apart.py @list.json)
Leaves in the folder: evidence.txt (numbers, the words by second, the sound by second), sheet 1..4.jpg (stills with their second), moves.jpg (six short strips: how things come and go).
It never says what a video IS: that is the agent's work. Nothing here hears music; it measures how loud it is when nobody speaks."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import glob, json, math, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); sys.path[:0] = [os.path.join(APP, "engine"), "C:/Users/Quan/raw-work/lib"]; sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import measure
cv2.setNumThreads(3); FACE = [cv2.CascadeClassifier(cv2.data.haarcascades + f) for f in ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml")]; _ear = None
def frames(path, fps, w, h, gray=False, at=None, long=None):
    n = w * h * (1 if gray else 3); p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-threads", "6", *(["-ss", f"{at:.3f}"] if at is not None else []), "-i", path, *(["-t", f"{long:.3f}"] if long else []), "-an", "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray" if gray else "rgb24", "pipe:"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape((h, w) if gray else (h, w, 3))
    p.wait()
def tiles(L, cols, path, size=20):
    w, h = L[0][0].size; F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size); S = Image.new("RGB", (cols * (w + 4), -(-len(L) // cols) * (h + 4)), "white")
    for k, (im, t) in enumerate(L):
        im = im.copy(); D = ImageDraw.Draw(im); b = D.textbbox((0, 0), t, font=F); D.rectangle((0, 0, b[2] + 8, b[3] + 6), fill="black"); D.text((4, 2), t, "yellow", font=F); S.paste(im, (k % cols * (w + 4), k // cols * (h + 4)))
    S.thumbnail((1900, 1900)); S.save(path, quality=84)
def words(path):
    global _ear
    if _ear is None:
        from faster_whisper import WhisperModel
        _ear = WhisperModel(os.environ.get("EAR", "small.en"), device="cpu", compute_type="int8", cpu_threads=6, local_files_only=True)
    S, _ = _ear.transcribe(measure.samples(path), language="en", word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
    return [[w.word.strip(), round(float(w.start), 2), round(float(w.end), 2), round(w.probability, 2)] for s in S for w in s.words]
def one(path, out, known=None):
    os.makedirs(out, exist_ok=True); [os.remove(f) for f in glob.glob(out + "/*") if os.path.isfile(f)]
    f = measure.picture_facts(path, "footage"); L, W, H, fps = f["length"], f["width"], f["height"], min(30.0, f["fps"] or 30)
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream_side_data=rotation", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip(" ,\r\n").split(",")[0]
    if r in ("90", "-90", "270"): W, H = H, W
    tall = H >= W; step = max(1, math.ceil(L / 60)); w = 300 if tall else 420; h = round(w * H / W / 2) * 2
    G = np.array(list(frames(path, fps, 48, 48, True)), np.float32); d = np.abs(np.diff(G, axis=0)).mean(axis=(1, 2)); cut = []
    for i in range(len(d)):
        near = np.concatenate([d[max(0, i - 8):max(0, i - 1)], d[i + 2:i + 9]]); m = max(0.6, float(np.max(near)) if len(near) else 0.6)
        if d[i] > 7 and d[i] > 2.2 * m and (not cut or (i + 1) / fps - cut[-1] > 0.2): cut.append(round((i + 1) / fps, 2))
    sec = lambda t: d[int(t * fps):int((t + 1) * fps)]; still = [t for t in range(int(L)) if len(sec(t)) and float(np.percentile(sec(t), 90)) < 0.25]
    st, faces, flat = [], [], []
    for k, im in enumerate(frames(path, 1 / step, w, h)):
        g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); B = [b for c in FACE for b in c.detectMultiScale(g, 1.1, 6, minSize=(w // 9, w // 9))]; faces.append(max((b[2] * b[3] / (w * h) for b in B), default=0))
        q = (im[::3, ::3] >> 4).reshape(-1, 3).astype(int); c = np.sort(np.bincount(q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2], minlength=4096))[::-1]; flat.append(c[:3].sum() / c.sum()); st.append((Image.fromarray(im), f"{k * step} s"))
    per = 20 if tall else 16; pages = [st[a:a + per] for a in range(0, len(st), per)][:4]
    for n, P in enumerate(pages, 1): tiles(P, 7 if tall else 4, f"{out}/sheet {n}.jpg")
    # six moments in which something comes, goes or changes: half before, half after, 10 pictures a second
    e = np.convolve(d, np.ones(5), "same") if len(d) > 5 else d; pick = []
    for i in np.argsort(-e):
        t = i / fps
        if all(abs(t - p) > max(2.5, L / 14) for p in pick) and 0.5 < t < L - 1: pick.append(t)
        if len(pick) == 6: break
    M = []
    for t in sorted(pick):
        for k, im in enumerate(frames(path, 10, 190 if tall else 230, round((190 if tall else 230) * H / W / 2) * 2, at=max(0, t - 0.4), long=0.95)):
            if k < 9: M.append((Image.fromarray(im), f"{t - 0.4 + k / 10:.1f}"))
        while len(M) % 9: M.append((Image.new("RGB", M[0][0].size), "-"))
    if M: tiles(M, 9, out + "/moves.jpg", 15)
    sound = any(s["codec_type"] == "audio" for s in measure.probe(path)["streams"]); T = (json.load(open(known, encoding="utf-8")) if known else words(path)) if sound else []; json.dump(T, open(out + "/words.json", "w", encoding="utf-8"), ensure_ascii=False); E = []
    E += [f"LENGTH {L:.1f} s; {W}x{H} ({'upright' if H > W else 'square' if H == W else 'wide'})", f"CUTS seen by code (hard ones only; a soft join, or a change inside a drawn picture, is missed): {len(cut)}" + (f", one every {L / (len(cut) + 1):.1f} s; at " + ", ".join(map(str, cut[:60])) if cut else "")]
    E.append(f"A FACE is found on {np.mean([x > 0 for x in faces]):.0%} of the stills" + (f", usually {np.median([x for x in faces if x]):.0%} of the picture large" if any(faces) else "")); E.append(f"THREE COLOURS cover {np.median(flat):.0%} of the usual still (filmed pictures: mostly under 45%; drawn or plain grounds: mostly over 55%)"); E.append(f"THE PICTURE STANDS QUITE STILL in {len(still)} of {int(L)} seconds" + (": " + ", ".join(map(str, still[:50])) if still else ""))
    if sound:
        x = measure.samples(path); n = 800; db = 20 * np.log10(np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, axis=1) + 1e-12)); said = np.zeros(len(db), bool)
        for q in T: said[max(0, int(q[1] * 20) - 3):int(q[2] * 20) + 4] = True
        talk = [db[int(q[1] * 20):int(q[2] * 20) + 1].mean() for q in T if q[2] > q[1]]; sp = float(np.median(talk)) if talk else None; ga = db[~said]
        P = [(round(a[2], 1), round(b[1] - a[2], 1)) for a, b in zip(T, T[1:]) if b[1] - a[2] >= 0.6]
        E.append(f"WORDS HEARD {len(T)} ({len(T) / L * 60:.0f} a minute)" + (f"; first at {T[0][1]} s, after the last one {L - T[-1][2]:.1f} s; {len(P)} silences of the voice over 0.6 s, longest [at, seconds]: {sorted(P, key=lambda g: -g[1])[:8]}" if T else ""))
        if sp is not None and len(ga) > 8: E.append(f"BETWEEN THE WORDS it is {sp - np.median(ga):.0f} dB quieter than the voice (over 35: silence, as from a studio or a made voice; 15 to 35: a room or a place; under 12: music, wind or a machine lies under it)")
        E.append("LOUDNESS of each second, dB: " + " ".join(f"{db[k * 20:(k + 1) * 20].mean():.0f}" for k in range(min(len(db) // 20, 120))))
        rows = {}
        for q in T: rows.setdefault(int(q[1]) // step * step, []).append(q[0])
        E.append("WHAT IS SAID (a machine heard it: names and songs may be wrong), by second:\n" + ("\n".join(f"{t:>4} s  {' '.join(v)}" for t, v in sorted(rows.items())) or "nobody speaks"))
    else: E.append("SOUND: the file has none")
    open(out + "/evidence.txt", "w", encoding="utf-8", newline="\n").write("\n".join(E) + "\n"); print("DONE", out, f"{L:.1f} s, {len(pages)} sheets, {len(cut)} cuts, {len(T)} words", flush=True)
if __name__ == "__main__":
    if sys.argv[1].startswith("@"):
        for j in json.load(open(sys.argv[1][1:], encoding="utf-8")):
            if os.path.exists(j["out"] + "/evidence.txt"): continue
            try: one(j["video"], j["out"], j.get("words"))
            except Exception as x: print("FAILED", j["out"], repr(x), flush=True)
    else: one(sys.argv[1], sys.argv[2], sys.argv[4] if "--words" in sys.argv else None)
