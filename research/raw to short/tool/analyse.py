"""Measures and shows one creator's videos. python analyse.py <name> [...]   (reads raw-work/creators/<name>/, writes raw-work/look/<name>/)
Per video: <id> sheet N.jpg (stills with their second; every second under 200 s, else every 5 s), <id> cuts.jpg (the picture just before and just after each cut),
<id>.words.json (every word with its seconds), and in facts.json / FACTS.txt the numbers. Nothing here hears: "under" is measured, not listened to."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import sys, json, glob, subprocess, re
R = "C:/Users/Quan/raw-work"; sys.path.insert(0, R + "/lib"); sys.path.insert(0, "engine"); sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import measure
cv2.setNumThreads(2); FONT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15); FACE = [cv2.CascadeClassifier(cv2.data.haarcascades + f) for f in ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml")]
def raw(path, fps, w, h, gray):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-an", "-vf", (f"fps={fps}," if fps else "") + f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray" if gray else "rgb24", "pipe:"], stdout=subprocess.PIPE); n = w * h * (1 if gray else 3)
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape((h, w) if gray else (h, w, 3))
    p.wait()
def cuts(path, fps):
    """a cut: one frame differs from the one before far more than its neighbours do (so a shaking hand is not a cut, and a jump cut on the same face is)"""
    F = list(raw(path, None, 48, 48, True))
    if len(F) < 5: return []
    A = np.array(F, np.float32); d = np.abs(np.diff(A, axis=0)).mean(axis=(1, 2)); out = []
    for i in range(len(d)):
        near = np.concatenate([d[max(0, i - 8):max(0, i - 1)], d[i + 2:i + 9]]); m = max(0.6, float(np.max(near)) if len(near) else 0.6)
        if d[i] > 7 and d[i] > 2.2 * m and (not out or (i + 1) / fps - out[-1] > 0.2): out.append(round((i + 1) / fps, 2))
    return out
def tile(items, cols, path):
    if not items: return
    w = max(i.width for i, _ in items); h = max(i.height for i, _ in items); rows = -(-len(items) // cols); S = Image.new("RGB", (cols * (w + 3), rows * (h + 3)), "white")
    for k, (im, t) in enumerate(items):
        im = im.copy(); D = ImageDraw.Draw(im); D.rectangle((0, 0, 9 * len(t) + 6, 18), fill="black"); D.text((3, 1), t, "yellow", font=FONT); S.paste(im, (k % cols * (w + 3), k // cols * (h + 3)))
    S.save(path, quality=82)
_m = None
def words(path):
    global _m
    if _m is None:
        from faster_whisper import WhisperModel
        _m = WhisperModel(os.environ.get("EAR", "small.en"), device="cpu", compute_type="int8", cpu_threads=3, local_files_only=True)
    S, _ = _m.transcribe(measure.samples(path), language="en", word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
    return [[w.word.strip(), round(float(w.start), 2), round(float(w.end), 2), round(w.probability, 2)] for s in S for w in s.words]
def one(path, out):
    vid = os.path.splitext(os.path.basename(path))[0]; info = json.load(open(path[:-4] + ".info.json", encoding="utf-8")) if os.path.exists(path[:-4] + ".info.json") else {}
    f = measure.picture_facts(path, "footage"); L, W, H, fps = f["length"], f["width"], f["height"], f["fps"]; rot = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream_side_data=rotation", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip(" ,\r\n")
    if rot.split(",")[0] in ("90", "-90", "270"): W, H = H, W
    long = L > 200; step = 5 if long else 1; tall = H > W; w = (200 if tall else 300) if not long else (130 if tall else 220); h = round(w * H / W / 2) * 2
    st = []; share = []
    for k, im in enumerate(raw(path, 1 / step, w * 2, h * 2, False)):
        g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); B = [b for c in FACE for b in c.detectMultiScale(g, 1.1, 6, minSize=(w // 6, w // 6))]; share.append(max((b[2] * b[3] / (w * h * 4) for b in B), default=0)); st.append((Image.fromarray(im).resize((w, h)), f"{k * step}"))
    per = (40 if tall else 36) if not long else 90; cols = (10 if tall else 6) if not long else (15 if tall else 9)
    for a in range(0, len(st), per): tile(st[a:a + per], cols, f"{out}/{vid} sheet {a // per + 1}.jpg")
    C = cuts(path, fps); items = []
    for t in C[:24]:
        for u in (max(0, t - 0.12), t + 0.06):
            b = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{u:.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={150 if tall else 240}:-2", "-f", "image2pipe", "-c:v", "png", "pipe:"], capture_output=True).stdout
            if b: import io; items.append((Image.open(io.BytesIO(b)).convert("RGB"), f"{u:.1f}"))
    tile(items, 12 if tall else 8, f"{out}/{vid} cuts.jpg")
    has = any(s["codec_type"] == "audio" for s in measure.probe(path)["streams"]); T = words(path) if has else []; r = {"id": vid, "title": info.get("title"), "date": info.get("upload_date"), "page": info.get("webpage_url"), "track": info.get("track"), "length": round(L, 1), "size": f"{W}x{H}", "fps": round(fps, 1)}
    json.dump(T, open(f"{out}/{vid}.words.json", "w", encoding="utf-8"), ensure_ascii=False)
    r["cuts"] = len(C); r["cut_at"] = C[:80]; r["shot_mean"] = round(L / (len(C) + 1), 1); seen = [s for s in share if s]; r["face_seen_share"] = round(len(seen) / max(1, len(share)), 2); r["face_size_share_of_frame"] = round(float(np.median(seen)), 3) if seen else 0
    if has:
        x = measure.samples(path); n = 800; e = np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, axis=1) + 1e-12); db = 20 * np.log10(e); said = np.zeros(len(db), bool)
        for q in T: said[int(q[1] * 20):int(q[2] * 20) + 1] = True
        wide = said.copy()
        for k in range(1, 5): wide[k:] |= said[:-k]; wide[:-k] |= said[k:]
        r["words"] = len(T); r["ear_sure"] = round(float(np.median([q[3] for q in T])), 2) if T else 0; talk = sum(q[2] - q[1] for q in T); r["talk_share"] = round(talk / L, 2)
        G = [(round(a[2], 1), round(b[1] - a[2], 1)) for a, b in zip(T, T[1:]) if b[1] - a[2] >= 0.5]; r["pauses"] = len(G); r["longest_pauses"] = sorted(G, key=lambda g: -g[1])[:8]; span = (T[-1][2] - T[0][1]) if T else 0
        r["words_a_minute"] = round(len(T) / L * 60) if T else 0; r["words_a_minute_without_pauses_over_half_s"] = round(len(T) / max(1, span - sum(g[1] for g in G)) * 60) if len(T) > 5 else 0; r["first_word_at"] = T[0][1] if T else None; r["after_last_word"] = round(L - T[-1][2], 1) if T else None
        sp = float(np.median(db[said])) if said.any() else None; ga = db[~wide]; r["speech_db"] = round(sp, 1) if sp is not None else None
        if len(ga) > 10: r["between_words_db"] = round(float(np.median(ga)), 1); r["between_words_quiet_end_db"] = round(float(np.percentile(ga, 10)), 1); r["between_under_speech"] = round((sp if sp is not None else float(np.median(db))) - float(np.median(ga)), 1)
        r["um_like_you_know"] = sum(re.sub(r"\W", "", q[0].lower()) in ("um", "uh", "like", "so", "okay", "yeah") for q in T)
    else: r["sound"] = "none"
    r["_text"] = " ".join(q[0] for q in T); return r
for name in sys.argv[1:]:
    out = f"{R}/look/{name}"; os.makedirs(out, exist_ok=True); A = {a["id"]: a for a in json.load(open(out + "/facts.json", encoding="utf-8"))} if os.path.exists(out + "/facts.json") else {}
    for p in sorted(glob.glob(f"{R}/creators/{name}/*.mp4"), key=os.path.getsize):
        v = os.path.splitext(os.path.basename(p))[0]
        if v in A or "." in v: continue
        try: A[v] = one(p, out); print(name, v, A[v]["length"], A[v]["cuts"], A[v].get("words"), flush=True)
        except Exception as e: print("FAILED", name, v, repr(e), flush=True)
        json.dump(list(A.values()), open(out + "/facts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(out + "/FACTS.txt", "w", encoding="utf-8") as f:
        for a in sorted(A.values(), key=lambda a: a["length"]): f.write("\n".join(f"{k}: {v}" for k, v in a.items() if k != "_text") + "\nTEXT: " + a["_text"] + "\n\n")
