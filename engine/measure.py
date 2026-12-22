# Measures a media file once: length, size, loudness, loudest point, silences, and for a voice take the time of every word.
# Nothing is downloaded: the speech-to-text model is the one already on this PC.
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                  # else numpy reserves a gigabyte of memory it never uses here
import re, json, difflib, subprocess
import numpy as np
from PIL import Image
from sound import read, db, SR

norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,avg_frame_rate", "-of", "json", path], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

def picture_facts(path, kind):
    if kind == "image":
        with Image.open(path) as im: return {"width": im.width, "height": im.height}
    if kind == "animation" and not path.lower().endswith(".gif"):              # WebP and PNG animations: ffmpeg does not know their length
        with Image.open(path) as im:
            n = getattr(im, "n_frames", 1); long = 0
            for k in range(n): im.seek(k); im.load(); long += im.info.get("duration", 0) or 100
            return {"width": im.width, "height": im.height, "length": round(long / 1000, 3), "fps": round(n / (long / 1000), 3)}
    info = probe(path); v = next(s for s in info["streams"] if s["codec_type"] == "video"); a, b = map(int, v["avg_frame_rate"].split("/"))
    if not a: a, b = map(int, v["r_frame_rate"].split("/"))
    return {"width": v["width"], "height": v["height"], "length": round(float(info["format"]["duration"]), 3), "fps": round(a / b, 3)}

def sound_facts(path, voice):
    x = read(path, sides=1 if voice else 2); hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)]); quiet = env < max(env.max() * 0.03, 0.002)
    sil, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j] == quiet[i]: j += 1
        if quiet[i] and (j - i) * 0.01 >= 0.12: sil.append([round(i * 0.01, 2), round(min(j * 0.01, len(x) / SR), 2)])
        i = j
    used = env[~quiet] if voice else env; out = {"length": round(len(x) / SR, 3), "loudness": round(float(db(np.sqrt(np.mean(used ** 2)))), 1), "peak": round(float(db(np.abs(x).max())), 1)}
    if not voice: w = int(0.03 * SR); out["peak_at"] = round(int(np.argmax(np.convolve(np.abs(x).max(axis=1), np.ones(w) / w, "same"))) / SR, 3)
    if sil: out["silences"] = sil
    return out

_model = None
def word_times(path, text, length):
    """every word of the text with its start and end in the take. A word the machine did not hear gets an estimate, marked as guessed."""
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel("medium.en", device="cpu", compute_type="int8", local_files_only=True)
    audio = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:"], capture_output=True, check=True).stdout
    names = " ".join(dict.fromkeys(w.strip(".,:;!?") for w in text.split() if w[0].isupper()))
    segs, _ = _model.transcribe(np.frombuffer(audio, np.float32), language="en", word_timestamps=True, vad_filter=False, condition_on_previous_text=False, initial_prompt=names + "." if names else None)
    heard = [(norm(w.word), float(w.start), float(w.end)) for s in segs for w in s.words]; want = text.split(); times = [None] * len(want)
    for i, j, n in difflib.SequenceMatcher(None, [norm(w) for w in want], [h[0] for h in heard], autojunk=False).get_matching_blocks():
        for k in range(n): times[i + k] = heard[j + k][1:]
    guessed = [t is None for t in times]; i = 0
    while i < len(want):                        # words it did not hear share the time between their neighbours
        if times[i] is None:
            j = i
            while j < len(want) and times[j] is None: j += 1
            a = times[i - 1][1] if i else 0.0; b = times[j][0] if j < len(want) else length; step = max(0.0, b - a) / (j - i)
            for k in range(i, j): times[k] = (a + step * (k - i), a + step * (k - i + 1))
            i = j
        else: i += 1
    return [{"w": w, "s": round(min(max(0.0, s), length), 3), "e": round(min(e, length), 3), **({"guessed": True} if g else {})} for w, (s, e), g in zip(want, times, guessed)]

def facts(path, kind, text=None):
    if kind in ("footage", "image", "animation"): return picture_facts(path, kind)
    out = sound_facts(path, kind == "voice")
    if kind == "voice": out["words"] = kept_words(path, text) or word_times(path, text, out["length"])
    return out

def kept_words(path, text):
    """the word times the voice step made for this very take (<take>.words.json beside it): the same words are never timed twice"""
    try: W = json.load(open(os.path.splitext(path)[0] + ".words.json", encoding="utf-8"))
    except (OSError, ValueError): return None
    ok = isinstance(W, list) and W and all(isinstance(x, dict) and isinstance(x.get("s"), (int, float)) and isinstance(x.get("e"), (int, float)) for x in W)
    return W if ok and [x.get("w") for x in W] == str(text or "").split() else None
