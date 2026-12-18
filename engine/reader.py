# The video reader, code part: everything about a finished video that needs no model, for almost nothing. Cuts and shot lengths, pace,
# flashes, shakes, zoom jumps, still stretches, the loudness curve and sudden sounds, speech with word times, and frames at any rate laid
# out as contact sheets with the time printed on each. Agents get these numbers and small pictures, never the raw video.
# usage: python engine/reader.py <video> <work folder> [--words] [--sheets 1,smart]   -> <work>/measured.json (+ sheets/*.jpg)
import os, io, re, sys, json, time, math, argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
LOCK = os.path.join(APP, "cache", "heavy.lock")
SCAN_W, SCAN_H = 90, 160                       # the small grey picture the numbers are measured on (any shape is squeezed to it)
FRAME_W = 360                                  # the frames kept on disk; sheets are made smaller from them

def run(cmd, **k): return subprocess.run(cmd, capture_output=True, check=True, **k)
def probe(v):
    o = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "json", v]).stdout)
    vs = next(s for s in o["streams"] if s["codec_type"] == "video"); a, b = vs["r_frame_rate"].split("/")
    return {"length": round(float(o["format"]["duration"]), 2), "width": vs["width"], "height": vs["height"], "fps": round(int(a) / max(1, int(b)), 2),
            "sound": any(s["codec_type"] == "audio" for s in o["streams"])}

class Heavy:
    """one heavy job at a time on this PC: waits while another job's lock is younger than 20 minutes"""
    def __enter__(self):
        while os.path.exists(LOCK) and time.time() - os.path.getmtime(LOCK) < 1200: time.sleep(5)
        open(LOCK, "w").write(f"video reader {os.getpid()}"); return self
    def __exit__(self, *a):
        try: os.remove(LOCK)
        except OSError: pass

# ---------- the picture, measured ----------
def scan(v, fps):
    """grey frames SCAN_W x SCAN_H at the video's own rate (at most 30) plus a small colour histogram of each"""
    r = min(30, fps); raw = run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"fps={r},scale={SCAN_W}:{SCAN_H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:"]).stdout
    rgb = np.frombuffer(raw, np.uint8).reshape(-1, SCAN_H, SCAN_W, 3).astype(np.float32)
    return r, rgb.mean(axis=3), rgb
def hist(f): return np.concatenate([np.histogram(f[..., c], 16, (0, 256))[0] for c in range(3)]) / (f.shape[0] * f.shape[1])
def shift(a, b):
    """how far picture b moved against a (phase correlation), in scan pixels"""
    A, B = np.fft.fft2(a - a.mean()), np.fft.fft2(b - b.mean()); R = A.conj() * B; R /= np.abs(R) + 1e-6; c = np.abs(np.fft.ifft2(R))
    y, x = np.unravel_index(np.argmax(c), c.shape); y = y - c.shape[0] if y > c.shape[0] // 2 else y; x = x - c.shape[1] if x > c.shape[1] // 2 else x
    return float(x), float(y)
SCALES = (0.6, 0.8, 0.9, 0.95, 1.0, 1.05, 1.11, 1.25, 1.6)
def zoom_of(a, b):
    """-> (scale, how much better than none): b looks like a grown by scale around the middle"""
    h, w = a.shape; best, err0 = 1.0, None; errs = {}
    for s in SCALES:
        ch, cw = int(h * 0.6 / max(1, s)), int(w * 0.6 / max(1, s)); y0, x0 = (h - ch) // 2, (w - cw) // 2
        if s >= 1: src = a[y0:y0 + ch, x0:x0 + cw]; dst = b[int(h * 0.2):int(h * 0.2) + int(h * 0.6), int(w * 0.2):int(w * 0.2) + int(w * 0.6)]
        else: src = a[int(h * 0.2):int(h * 0.2) + int(h * 0.6), int(w * 0.2):int(w * 0.2) + int(w * 0.6)]; dst = b[(h - int(h * 0.6 * s)) // 2:(h - int(h * 0.6 * s)) // 2 + int(h * 0.6 * s), (w - int(w * 0.6 * s)) // 2:(w - int(w * 0.6 * s)) // 2 + int(w * 0.6 * s)]
        src = np.asarray(Image.fromarray(src.astype(np.uint8)).resize((dst.shape[1], dst.shape[0]), Image.BILINEAR), np.float32)
        errs[s] = float(np.abs(src - dst).mean())
    best = min(errs, key=errs.get); return best, errs[1.0] - errs[best]

def picture(v, info):
    fps, g, rgb = scan(v, info["fps"]); n = len(g); t = np.arange(n) / fps
    luma = g.mean(axis=(1, 2)); diff = np.r_[0, np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))]
    H = np.array([hist(f) for f in rgb]); hd = np.r_[0, np.abs(np.diff(H, axis=0)).sum(axis=1) / 2]           # 0 same colours .. 1 nothing alike
    # cuts: a big jump of colours that stands above its neighbours; soft changes: several frames of medium change in a row (a transition)
    cuts = []
    for i in range(1, n):
        loc = np.median(hd[max(1, i - 8):i + 8]) if n > 2 else 0
        if hd[i] > 0.28 and diff[i] > 12 and hd[i] >= hd[max(1, i - 1):i + 2].max() and hd[i] > 2.5 * loc + 0.08: cuts.append(i)
    soft = []; i = 1
    while i < n:
        j = i
        while j < n and 0.06 < hd[j] <= 0.28 + 1 and diff[j] > 4 and j - i < 30: j += 1
        if j - i >= 4 and not any(i <= c < j for c in cuts): soft.append([round(t[i], 2), round(t[j - 1], 2), round(float(hd[i:j].sum()), 2)])
        i = j + 1
    # flashes: brightness leaps up and comes back within 0.4 s
    flashes = []
    for i in range(1, n):
        if luma[i] - luma[i - 1] > 35 and (not flashes or t[i] - flashes[-1][0] > 0.3):
            back = next((k for k in range(i + 1, min(n, i + int(0.4 * fps) + 2)) if luma[k] < luma[i] - 25), None)
            if back: flashes.append([round(t[i], 2), round((back - i) / fps, 2), int(luma[i] - luma[i - 1])])
    # movement of the whole picture between frames (at most 15 a second), zoom jumps and shakes
    step = max(1, int(round(fps / 15))); moves, zooms = [], []
    cutset = set(cuts)
    for i in range(step, n, step):
        if any(i - step < c <= i for c in cutset): moves.append((t[i], 0, 0)); continue
        dx, dy = shift(g[i - step], g[i]); moves.append((t[i], dx, dy))
        if diff[i] > 6:
            s, gain = zoom_of(g[i - step], g[i])
            if s != 1.0 and gain > 3: zooms.append([round(t[i], 2), s, round(gain, 1)])
    shakes = []; M = np.array(moves) if moves else np.zeros((0, 3))
    for k in range(2, len(M)):                     # direction flips back and forth with real size: a shake
        w = M[max(0, k - 5):k + 1]; flips = sum(1 for a, b in zip(w[:-1], w[1:]) if (a[1] * b[1] < 0 and abs(a[1]) + abs(b[1]) > 1.5) or (a[2] * b[2] < 0 and abs(a[2]) + abs(b[2]) > 1.5))
        if flips >= 2 and not any(w[0][0] - 0.3 <= z[0] <= M[k][0] + 0.3 for z in zooms):
            if shakes and M[k][0] - shakes[-1][1] < 0.4: shakes[-1][1] = round(M[k][0], 2)
            else: shakes.append([round(w[0][0], 2), round(M[k][0], 2)])
    stills = []; i = 0
    while i < n:                                   # nothing moves at all: a freeze frame or a still picture
        j = i
        while j + 1 < n and diff[j + 1] < 0.6: j += 1
        if (j - i) / fps >= 0.5: stills.append([round(t[i], 2), round(t[j], 2)])
        i = j + 1
    cuts = [c for c in cuts if not any(-0.05 <= t[c] - f[0] <= f[1] + 0.2 for f in flashes)]     # a flash is not a cut, unless the picture differs after it
    for f in flashes:
        i, j = int(round(f[0] * fps)), min(n - 1, int(round((f[0] + f[1] + 0.2) * fps)))
        if np.abs(H[max(0, i - 1)] - H[j]).sum() / 2 > 0.28: cuts.append(i); f.append("on a cut")
    cuts.sort()
    cut_t = [round(t[c], 2) for c in cuts]; edges = [0] + cut_t + [info["length"]]
    shots = [round(b - a, 2) for a, b in zip(edges[:-1], edges[1:]) if b - a > 0.05]
    pace = [sum(1 for c in cut_t if k <= c < k + 5) for k in range(0, int(math.ceil(info["length"])), 5)]
    return {"cuts": cut_t, "soft": soft, "shots": {"count": len(shots), "mean": round(float(np.mean(shots)), 2) if shots else 0, "median": round(float(np.median(shots)), 2) if shots else 0,
            "shortest": min(shots) if shots else 0, "longest": max(shots) if shots else 0}, "cuts_per_5s": pace, "flashes": flashes, "zooms": zooms, "shakes": shakes, "stills": stills,
            "change": [round(float(x), 1) for x in diff[::max(1, int(fps // 2))]]}    # picture change twice a second, for a curve

# ---------- the sound, measured ----------
def sound(v, info):
    if not info["sound"]: return {"none": True}
    sr = 16000; x = np.frombuffer(run(["ffmpeg", "-v", "error", "-i", v, "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:"]).stdout, np.float32)
    hop = sr // 20; e = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(x) - hop + 1, hop)])     # dB every 50 ms
    hits = []
    for i in range(10, len(e)):
        if e[i] > -35 and e[i] - np.median(e[i - 10:i]) > 10 and (not hits or i / 20 - hits[-1][0] > 0.4): hits.append([round(i / 20, 2), round(float(e[i] - np.median(e[i - 10:i])), 1)])
    quiet = e < max(-50, e.max() - 40); sil, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        if (j - i) / 20 >= 0.3: sil.append([round(i / 20, 2), round(j / 20, 2)])
        i = max(j, i + 1)
    half = [round(float(e[k:k + 10].max()), 1) for k in range(0, len(e), 10)]
    return {"loudness_db": round(float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)), 1), "every_half_second_db": half, "hits": hits, "silences": sil,
            "never_quiet": not sil}

def hearing(v, m):
    """what can be measured of the sound of a finished video, with its words and cuts: is there a voice and how fast, is there music and
    where, how loud under the voice, effects a minute and on which cuts. Measured only: nobody here can hear."""
    if not m["info"].get("sound"): return {"none": True}
    sr = 16000; x = np.frombuffer(run(["ffmpeg", "-v", "error", "-nostdin", "-i", v, "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:"]).stdout, np.float32)
    hop = sr // 20; n = len(x) // hop; e = 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9) if n else np.zeros(0)
    segs = [g for g in (m.get("words") or []) if g.get("speech", 1) >= 0.5 and g.get("words")]
    talk = np.zeros(n, bool)
    for g in segs:
        for a, b, _ in g["words"]: talk[int(a * 20):int(b * 20) + 1] = True
    W = sum(len(g["words"]) for g in segs); talk_s = float(talk.sum()) / 20
    out = {"voice": bool(W >= 5), "words": W, "speaking_s": round(talk_s, 1), "words_per_minute": round(W / talk_s * 60, 1) if talk_s > 3 else None}
    gaps = (~talk) & (e > -60)
    bed = np.percentile(e[~talk], 50) if (~talk).sum() > 20 else None; voice_db = np.percentile(e[talk], 75) if talk.sum() > 20 else None
    steady = []                                                     # music: sound that goes on between words and in stretches without words, at an even level
    k = 0; L = len(e)
    while k < L:
        j = k
        while j < L and e[j] > -45: j += 1
        if (j - k) / 20 >= 4 and np.std(e[k:j]) < 9: steady.append([round(k / 20, 1), round(j / 20, 1)])
        k = max(j, k + 1)
    music_s = sum(b - a for a, b in steady)
    out["music"] = bool(steady) and (music_s > 0.5 * m["info"]["length"] or (~talk).sum() / 20 > 2 and bed is not None and bed > -45)
    out["music_where"] = steady[:20]
    if out["music"] and voice_db is not None and bed is not None:
        under = np.percentile(e[talk], 10) if talk.sum() > 20 else None      # between syllables the bed shows through
        out["music_under_voice_db"] = round(float(voice_db - (under if under is not None else bed)), 1)
    hits = (m.get("sound") or {}).get("hits") or []; cuts = (m.get("picture") or {}).get("cuts") or []
    on = [h for h in hits if any(abs(h[0] - c) <= 0.12 for c in cuts)]
    out["effects_per_minute"] = round(len(hits) / max(m["info"]["length"], 1e-6) * 60, 1); out["effects_on_cuts"] = len(on); out["effects"] = len(hits)
    out["cuts_with_effect"] = round(len(on) / len(cuts), 2) if cuts else None
    return out

def sound_findings(d):
    """findings about sound from the measurements of every video read (code, no model): sure only when measured in two or more
    videos (and in at least half of them), otherwise to try. -> [finding] in the form of the style's findings"""
    H = {}
    for i in d["order"]:
        m = d["measured"][i]
        try: H[i] = m.get("hearing") or hearing(m["video"], m)
        except Exception: continue
    F = []
    def add(text, vids, why, kind):
        F.append({"finding": text, "why": why, "about": "sound", "kind": kind, "seen": [{"video": v, "at": []} for v in vids], "sure": len(vids) >= 2 and len(vids) >= len(H) / 2,
                  "measured": True, "try": None if len(vids) >= 2 else "Use it in the next video and ask the owner to listen."})
    v = [i for i, h in H.items() if h.get("voice")]
    if v:
        w = [H[i]["words_per_minute"] for i in v if H[i].get("words_per_minute")]
        add(f"A voice speaks" + (f", about {round(float(np.median(w)))} words a minute while speaking" if w else ""), v, "speech-to-text found words in " + ", ".join(f"{i}: {H[i]['words']} words" for i in v), "voice")
    mu = [i for i, h in H.items() if h.get("music")]
    if mu:
        u = [H[i]["music_under_voice_db"] for i in mu if H[i].get("music_under_voice_db") is not None]
        add("Music plays under the video" + (f", about {round(float(np.median(u)))} dB under the voice" if u else ""), mu, "an even sound goes on between the words and where nobody speaks", "music")
    ef = [i for i, h in H.items() if h.get("effects")]
    if ef:
        add(f"Sound effects: about {round(float(np.median([H[i]['effects_per_minute'] for i in ef])))} a minute, "
            f"{round(100 * float(np.median([H[i]['cuts_with_effect'] or 0 for i in ef])))}% of the cuts have one", ef, "sudden sounds 10 dB over what came before, and the cuts of the picture", "effects")
    return F

def words(v, model="small.en"):
    """speech with the time of every word (faster-whisper on the processor). A heavy job: holds the lock"""
    from faster_whisper import WhisperModel
    with Heavy():
        m = WhisperModel(model, device="cpu", compute_type="int8", local_files_only=True)
        audio = np.frombuffer(run(["ffmpeg", "-v", "error", "-nostdin", "-i", v, "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:"]).stdout, np.float32)
        segs, _ = m.transcribe(audio, language="en", word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
        segs = list(segs); out = [{"a": round(s.start, 2), "b": round(s.end, 2), "text": s.text.strip(), "words": [[round(w.start, 2), round(w.end, 2), w.word.strip()] for w in (s.words or [])],
                "sure": round(math.exp(s.avg_logprob), 2), "speech": round(1 - s.no_speech_prob, 2)} for s in segs]
    return out

# ---------- frames and sheets ----------
def keep_frames(v, work, info):
    """every frame of the video (at most 30 a second) kept small on disk once; sheets are cut from these"""
    d = os.path.join(work, "frames"); os.makedirs(d, exist_ok=True)
    if not os.listdir(d): run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"fps={min(30, info['fps'])},scale={FRAME_W}:-2", "-q:v", "4", os.path.join(d, "%05d.jpg")])
    return d
def frame(work, t, fps):
    d = os.path.join(work, "frames"); n = len(os.listdir(d)); k = min(n, max(1, int(round(t * min(30, fps))) + 1))
    return Image.open(os.path.join(d, f"{k:05d}.jpg")).convert("RGB")
def times(m, rate, a=0.0, b=None):
    """the moments to look at: rate frames a second, or 'smart' = 1 a second + bursts around every cut, soft change, flash, zoom and shake"""
    b = m["info"]["length"] if b is None else b
    if rate != "smart": r = float(rate); return [round(a + k / r, 2) for k in range(int((b - a) * r) + (0 if (b - a) * r == int((b - a) * r) else 1)) if a + k / r < b - 0.02]
    T = set(round(a + k, 2) for k in range(int(b - a) + 1) if a + k < b - 0.02); p = m["picture"]
    marks = p["cuts"] + [s[0] for s in p["soft"]] + [s[1] for s in p["soft"]] + [f[0] for f in p["flashes"]] + [z[0] for z in p["zooms"]] + [s[0] for s in p["shakes"]]
    for c in marks:
        for d in (-0.2, -0.07, 0.07, 0.2, 0.4):
            if a <= c + d < b: T.add(round(c + d, 2))
    return sorted(T)
def label_font(size):
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default()
def sheets(work, m, T, width=180, per=12, cols=None, quality=80):
    """-> list of JPEG bytes: the frames at times T, `per` to a sheet, each `width` px wide, its second printed at the top-left"""
    fps = m["info"]["fps"]; out = []; ratio = m["info"]["height"] / m["info"]["width"]; h = int(round(width * ratio)); cols = cols or (6 if ratio > 1 else 3)
    F = label_font(max(12, width // 9))
    for s in range(0, len(T), per):
        part = T[s:s + per]; rows = -(-len(part) // cols); sheet = Image.new("RGB", (min(cols, len(part)) * width, rows * h), (0, 0, 0))
        for k, t in enumerate(part):
            im = frame(work, t, fps).resize((width, h), Image.LANCZOS); ImageDraw.Draw(im).text((4, 2), f"{t:.2f}", font=F, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
            sheet.paste(im, (k % cols * width, k // cols * h))
        b = io.BytesIO(); sheet.save(b, "JPEG", quality=quality); out.append(b.getvalue())
    return out
def tokens(sheet_bytes):
    """what a picture costs a model, about: width x height / 750 tokens (pictures over 1568 px a side are made smaller first)"""
    w, h = Image.open(io.BytesIO(sheet_bytes)).size; s = min(1, 1568 / max(w, h)); return int(w * s * h * s / 750)

# ---------- the whole measurement ----------
def measure(v, work, with_words=True, model="small.en"):
    os.makedirs(work, exist_ok=True); f = os.path.join(work, "measured.json")
    if os.path.exists(f):
        m = json.load(open(f, encoding="utf-8"))
        if m.get("video") == os.path.abspath(v) and (m.get("words") is not None or not with_words): keep_frames(v, work, m["info"]); return m
    info = probe(v); t0 = time.time()
    with Heavy(): keep_frames(v, work, info); pic = picture(v, info); snd = sound(v, info)
    m = {"video": os.path.abspath(v), "info": info, "picture": pic, "sound": snd, "words": words(v, model) if with_words and info["sound"] else None, "seconds": 0}
    try: m["hearing"] = hearing(v, m)
    except Exception as e: m["hearing"] = {"failed": str(e)[:200]}
    m["seconds"] = round(time.time() - t0, 1); json.dump(m, open(f, "w", encoding="utf-8"), ensure_ascii=False); return m

def in_words(m, a=0.0, b=None):
    """the measurements of a stretch as short lines for an agent (times in seconds of the whole video)"""
    b = m["info"]["length"] if b is None else b; p, s = m["picture"], m["sound"]; inn = lambda x: a <= x < b
    L = [f"VIDEO {m['info']['width']}x{m['info']['height']}, {m['info']['length']} s; this stretch {a:.1f}-{b:.1f} s",
         "CUTS (hard, by code): " + (", ".join(f"{c:.2f}" for c in p["cuts"] if inn(c)) or "none"),
         "SOFT CHANGES (several frames of change in a row: a transition, a fast camera or a moving overlay): " + (", ".join(f"{x[0]:.2f}-{x[1]:.2f}" for x in p["soft"] if inn(x[0])) or "none"),
         "FLASHES (brightness up and back): " + (", ".join(f"{x[0]:.2f}" for x in p["flashes"] if inn(x[0])) or "none"),
         "ZOOM JUMPS (the picture grows or shrinks between two frames): " + (", ".join(f"{x[0]:.2f} x{x[1]}" for x in p["zooms"] if inn(x[0])) or "none"),
         "SHAKES: " + (", ".join(f"{x[0]:.2f}-{x[1]:.2f}" for x in p["shakes"] if inn(x[0])) or "none"),
         "STILL (nothing moves): " + (", ".join(f"{x[0]:.2f}-{x[1]:.2f}" for x in p["stills"] if inn(x[0])) or "none")]
    if s.get("none"): L.append("SOUND: none")
    else:
        L.append("SUDDEN SOUNDS (dB above the moment before): " + (", ".join(f"{h[0]:.2f} (+{h[1]:.0f})" for h in s["hits"] if inn(h[0])) or "none"))
        L.append("SILENCES: " + (", ".join(f"{x[0]:.1f}-{x[1]:.1f}" for x in s["silences"] if inn(x[0])) or "none"))
    W = [w for seg in (m.get("words") or []) for w in seg["words"] if inn(w[0])]
    L.append("SPEECH (speech-to-text, may mishear game sounds and music): " + (" ".join(f"[{w[0]:.1f}]{w[2]}" for w in W) or "none heard"))
    return "\n".join(L)

def stretches(m, most=25.0):
    """the video cut into stretches of at most `most` seconds, each ending at a cut where it can"""
    L = m["info"]["length"]; cuts = m["picture"]["cuts"]; out, a = [], 0.0
    while a < L - 0.5:
        b = min(L, a + most)
        if b < L:
            inside = [c for c in cuts if a + most * 0.6 <= c <= b]
            if inside: b = inside[-1]
        if L - b < most * 0.3: b = L
        out.append([round(a, 2), round(b, 2)]); a = b
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("work"); ap.add_argument("--words", action="store_true"); ap.add_argument("--model", default="small.en")
    ap.add_argument("--sheets", default="", help="rates to lay out, e.g. 1,smart"); ap.add_argument("--width", type=int, default=180); g = ap.parse_args()
    m = measure(g.video, g.work, g.words, g.model); p = m["picture"]
    print(f"{m['info']['length']} s, {p['shots']['count']} shots (mean {p['shots']['mean']} s), {len(p['flashes'])} flashes, {len(p['zooms'])} zoom jumps, {len(p['shakes'])} shakes, {len(m['sound'].get('hits', []))} sudden sounds, measured in {m['seconds']} s")
    for r in filter(None, g.sheets.split(",")):
        d = os.path.join(g.work, "sheets", str(r)); os.makedirs(d, exist_ok=True)
        for k, b in enumerate(sheets(g.work, m, times(m, r), g.width)): open(os.path.join(d, f"{k + 1:02d}.jpg"), "wb").write(b)
if __name__ == "__main__": main()

# ---------- the crew flow read_video (crew/flows/read_video.json): its gives and code steps, hung on the crew's Run and Gives ----------
# How much each observer sees, from the experiment in cache/reader/report.md
LOOK = {"texts": {"rate": "2", "width": 240, "per": 12}, "motion": {"rate": "8", "width": 120, "per": 24, "fine": 180, "fine_per": 12}}
FINE = 3.0                                     # soft changes (gradual transitions) per 10 s from which the motion watcher gets the bigger frames
STRETCH = 25.0
AREAS = ("structure", "pace", "layout", "captions", "text", "transitions", "effects", "camera", "inserts", "sound", "voice")
def videos_given(g):
    """the videos to read: given folder (every video in it), or recording (one file, or several joined by |)"""
    out = []
    if g.get("folder") and os.path.isdir(str(g["folder"])): out = sorted(os.path.join(g["folder"], f) for f in os.listdir(g["folder"]) if f.lower().endswith((".mp4", ".mov", ".mkv", ".webm")))
    for x in str(g.get("recording") or "").split("|"):
        if x.strip() and os.path.isfile(x.strip()): out.append(os.path.abspath(x.strip()))
    return list(dict.fromkeys(out))
def slug(s): return re.sub(r"[^a-z0-9]+", "_", str(s).lower()).strip("_") or "channel"

def attach(Run, Gives):
    Gives.ALL = tuple(Gives.ALL) + ("reader_part", "reader_texts_frames", "reader_motion_frames", "reader_notes", "reader_all")
    def R(self): return self.r.data["reader"]
    def m_of(self, part): return R(self)["measured"][part["video"]]
    def reader_part(self, part):
        m = m_of(self, part); v = part["video"]
        return f"YOUR STRETCH: {R(self)['titles'][v]} (video {v}), {part['a']:.1f} to {part['b']:.1f} s, stretch {part['k']} of {part['of']} of this video.\n" + in_words(m, part["a"], part["b"])
    def frames_for(kind):
        def f(self, part):
            m = m_of(self, part); L = dict(LOOK[kind]); T = times(m, L["rate"], part["a"], part["b"])
            soft = sum(1 for x in m["picture"]["soft"] if part["a"] <= x[0] < part["b"]) * 10 / max(1, part["b"] - part["a"])
            if "fine" in L and soft >= FINE: L.update(width=L["fine"], per=L["fine_per"])      # many gradual transitions: small frames lose their kind
            S = sheets(m["work"], m, T, L["width"], L["per"])
            return f"THE SHEETS: {len(S)} picture(s), {len(T)} frames ({'1 a second plus close bursts around every cut and sudden change' if L['rate'] == 'smart' else L['rate'] + ' a second'}), {L['width']} px wide, each with its second in yellow.", S
        return f
    def reader_notes(self, part):
        n = part["n"]; tx, mo = self.r.data.get(f"texts/{n}", ""), self.r.data.get(f"motion/{n}", ""); m = m_of(self, part); p = m["picture"]
        said = [float(x[0]) for x in re.findall(r"^\s*(\d+(?:\.\d+)?)\s+(CUT|TRANSITION|EFFECT|INSERT)", mo, re.M)]
        miss = [f"{c:.2f} cut" for c in p["cuts"] if part["a"] <= c < part["b"] and not any(abs(c - t) <= 0.35 for t in said)]
        miss += [f"{f[0]:.2f} flash" for f in p["flashes"] if part["a"] <= f[0] < part["b"] and not any(abs(f[0] - t) <= 0.35 for t in said)]
        return (f"THE TEXT WATCHER'S LINES\n{tx or '(none)'}\n\nTHE MOTION WATCHER'S LINES\n{mo or '(none)'}\n\n"
                f"CODE SEES THESE WITH NO LINE OF THE MOTION WATCHER WITHIN 0.35 s: {', '.join(miss) or 'nothing'}")
    def reader_all(self, part):
        d = R(self); out = [f"CHANNEL: {d['channel']}; {len(d['order'])} video(s)"]
        for v in d["order"]:
            m = d["measured"][v]; p = m["picture"]; s = m["sound"]; W = " ".join(f"[{w[0]:.0f}]{w[2]}" for seg in (m.get("words") or []) for w in seg["words"])
            out.append(f"\n=== VIDEO {v}: {d['titles'][v]} ({m['info']['length']:.0f} s, {m['info']['width']}x{m['info']['height']})\n"
                       f"MEASURED: {p['shots']['count']} shots, shot length mean {p['shots']['mean']} s, median {p['shots']['median']} s, longest {p['shots']['longest']} s; cuts per 5 s: {p['cuts_per_5s']}; "
                       f"{len(p['flashes'])} flashes; {len(p['zooms'])} zoom jumps; {len(p['stills'])} still stretches; {len(s.get('hits', []))} sudden sounds; silences: {len(s.get('silences', []))}\n"
                       f"SPEECH (speech-to-text, [second]word): {W or 'none heard'}")
            for q in self.r.parts:
                if q["video"] == v: out.append(f"-- {q['a']:.0f}-{q['b']:.0f} s, text watcher:\n{self.r.data.get(f'texts/{q[chr(110)]}', '')}\n-- motion watcher:\n{self.r.data.get(f'motion/{q[chr(110)]}', '')}")
        return "\n".join(out)
    for name, f in (("reader_part", reader_part), ("reader_texts_frames", frames_for("texts")), ("reader_motion_frames", frames_for("motion")), ("reader_notes", reader_notes), ("reader_all", reader_all)): setattr(Gives, name, f)

    def code_reader_prepare(self, job):
        g = self.given; V = videos_given(g)
        if not V: raise RuntimeError("no video to read: give folder (a folder of videos) or recording (one video, or several joined by |)")
        channel = str(g.get("title") or os.path.basename(os.path.dirname(V[0])) or "channel"); out = os.path.abspath(str(g.get("work") or os.path.join(APP, "cache", "reader", "style", slug(channel))))
        os.makedirs(out, exist_ok=True); d = {"channel": channel, "out": out, "order": [], "titles": {}, "measured": {}, "files": {}}
        for k, v in enumerate(V):
            if self.state != "run": raise RuntimeError("stopped")
            i = f"v{k + 1}"; job["now"] = f"Measures {os.path.basename(v)} ({k + 1} of {len(V)})"; job["steps"].append({"text": job["now"]}); self.tell(True)
            m = measure(v, os.path.join(out, "measure", i)); m["work"] = os.path.join(out, "measure", i)
            d["order"].append(i); d["measured"][i] = m; d["files"][i] = v; d["titles"][i] = os.path.splitext(os.path.basename(v))[0]
        titles = g.get("titles") if isinstance(g.get("titles"), dict) else {}
        for i, v in d["files"].items(): d["titles"][i] = titles.get(os.path.basename(v), d["titles"][i])
        self.data["reader"] = d; P = []
        for i in d["order"]:
            S = stretches(d["measured"][i], STRETCH)
            for k, (a, b) in enumerate(S): P.append({"n": len(P) + 1, "video": i, "k": k + 1, "of": len(S), "a": a, "b": b, "title": f"{i} {a:.0f}-{b:.0f} s"})
        self.parts = P; total = sum(d["measured"][i]["info"]["length"] for i in d["order"])
        return f"{len(V)} video(s), {total:.0f} s in all, {len(P)} stretches of at most {STRETCH:.0f} s; measured: cuts, flashes, zoom jumps, shakes, sounds, speech", []
    def code_reader_save(self, job):
        d = self.data["reader"]; raw = self.data.get("style", ""); mt = re.search(r"\{.*\}", raw, re.S)
        try: st = json.loads(mt[0])
        except (TypeError, ValueError): raise RuntimeError("the style answer was not JSON: " + raw[:300])
        return save_style(d, st, self.parts, self.data), []
    Run.code_reader_prepare = code_reader_prepare; Run.code_reader_save = code_reader_save

def save_style(d, st, parts, data):
    """writes style.json, style.md, workflow.json, notes/ and adds what the app cannot do exactly to cache/reader/gaps.md -> a short report"""
    out = d["out"]; N = len(d["order"]); F = st.setdefault("findings", [])
    try: F += [f for f in sound_findings(d) if not any(f["kind"] in str(g.get("finding", "")).lower() and g.get("measured") for g in F)]      # sound, measured by code
    except Exception: pass
    for f in F:                                            # sure is decided by the count of videos, not by the reasoner alone
        seen = [s for s in f.get("seen", []) if isinstance(s, dict) and s.get("video") in d["order"]]; f["seen"] = seen; n = len({s["video"] for s in seen}); f["videos"] = f"{n} of {N}"
        times_seen = sum(len(s.get("at") or []) for s in seen); ok = (n >= 2 and n >= N / 2) if N > 1 else times_seen >= 3
        if f.get("sure") and not ok:
            f["sure"] = False; f["why_sure"] = (f.get("why_sure", "") + f" Made unsure by code: seen in {n} of {N} videos" + (f", {times_seen} times" if N == 1 else "") + ".").strip()
            f.setdefault("try", f"Use it in the next video where it fits and ask the owner if it feels like {d['channel']}.")
            if not f.get("try"): f["try"] = f"Use it in the next video where it fits and ask the owner if it feels like {d['channel']}."
    st["videos"] = [{"id": i, "title": d["titles"][i], "file": os.path.basename(d["files"][i]), "seconds": d["measured"][i]["info"]["length"], "shots": d["measured"][i]["picture"]["shots"]} for i in d["order"]]
    st["read"] = time.strftime("%Y-%m-%d %H:%M"); wf = st.pop("workflow", {})
    json.dump(st, open(os.path.join(out, "style.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"channel": d["channel"], "temporary": True, "from_videos": N, **wf}, open(os.path.join(out, "workflow.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(out, "notes"), exist_ok=True)
    for i in d["order"]:
        with open(os.path.join(out, "notes", f"{i}.md"), "w", encoding="utf-8") as h:
            h.write(f"# {d['titles'][i]} ({i})\n")
            for p in parts:
                if p["video"] == i: h.write(f"\n## {p['a']:.0f}-{p['b']:.0f} s\n### text\n{data.get(f'texts/{p[chr(110)]}', '')}\n### motion\n{data.get(f'motion/{p[chr(110)]}', '')}\n")
    L = [f"# The style of {d['channel']}", f"Read from {N} video(s) on {st['read']}: " + "; ".join(f"{v['title']} ({v['seconds']:.0f} s)" for v in st["videos"]) + ".", "", st.get("summary", ""), ""]
    for sure in (True, False):
        L.append("## Sure: seen again and again" if sure else "## Not sure yet: to try in the next videos")
        for a in AREAS + ("other",):
            G = [f for f in F if bool(f.get("sure")) == sure and (f.get("area") if f.get("area") in AREAS else "other") == a]
            if not G: continue
            L.append(f"### {a.capitalize()}")
            for f in G: L.append(f"- {f.get('what', '')} *Why:* {f.get('why', '')} ({f['videos']} videos" + ("" if f.get("exact", True) else f"; nearest in the app: {f.get('function', '')}") + ")" + ("" if sure else f" **Try:** {f.get('try', '')}"))
        L.append("")
    L += ["## A first, temporary workflow", wf.get("about", "")] + [f"- {j.get('id')}: {j.get('kind')}: {j.get('does')} (needs {', '.join(j.get('needs') or []) or 'nothing'}; {j.get('how_often', '')}; {'sure' if j.get('sure') else 'unsure'})" for j in wf.get("jobs", [])]
    open(os.path.join(out, "style.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    gaps = [f for f in F if f.get("exact") is False]; g = os.path.join(APP, "cache", "reader", "gaps.md")
    old = open(g, encoding="utf-8").read() if os.path.exists(g) else "# Gaps: what channels do that the app's functions match only roughly (for the app's builders, not for users)\n"
    new = [f"- {d['channel']}: {f.get('what', '')[:220]} -> nearest now: {f.get('function', '')} ({f['videos']} videos)" for f in gaps]
    new = [x for x in new if x.split(" -> ")[0] not in old]
    if new: open(g, "w", encoding="utf-8").write(old.rstrip("\n") + "\n" + "\n".join(new) + "\n")
    s = sum(1 for f in F if f.get("sure"))
    return f"{len(F)} findings ({s} sure, {len(F) - s} to try), {len(wf.get('jobs', []))} jobs in the temporary workflow, {len(gaps)} rough matches noted as gaps. Saved in {out}"
