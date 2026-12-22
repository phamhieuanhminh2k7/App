# The pace step: a take of the narrator as the voice service gave it -> the line as it is heard in the video. It EDITS a real recording by
# code, it never makes a sound: the silence at both ends is cut, every pause inside is shortened to `keep` seconds, the pitch goes up a
# touch (x1.06, as in the test the owner accepted), the line is brought to its written Pace (x1.04), and to the common level.
# A port of the owner's own script (Among us (2)\work\video 05 - if not then me\build\assemble_voice.py); the numbers are his.
import os, sys, subprocess
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SR, PACE_K, PITCH, KEEP, LEVEL = 48000, 1.04, 1.06, 0.09, -19.0               # LEVEL: dB of every line (its Loud is added)

def rms(a): return float(np.sqrt(np.mean(a ** 2))) if len(a) else 0.0
def tighten(x, sr, keep=KEEP):
    """cut the silence at both ends and shorten every pause inside to `keep` seconds -> (the take, seconds cut)"""
    fr = int(0.005 * sr); e = np.array([rms(x[i:i + fr]) for i in range(0, len(x) - fr, fr)])
    if not len(e) or e.max() <= 0: return x, 0.0
    loud = e > max(e.max() * 0.035, 0.003); k = np.where(loud)[0]
    if not len(k): return x, 0.0
    a, b = k[0], k[-1] + 1; out, i, cut = [], a, 0.0
    while i < b:
        j = i
        while j < b and loud[j] == loud[i]: j += 1
        n = j - i
        if not loud[i] and n * 0.005 > keep + 0.03:
            h = max(2, int(keep / 0.005 / 2)); one, two = x[i * fr:(i + h) * fr].copy(), x[(j - h) * fr:j * fr].copy(); f = int(0.006 * sr)
            one[-f:] *= np.linspace(1, 0, f); two[:f] *= np.linspace(0, 1, f); out += [one, two]; cut += n * 0.005 - keep
        else: out.append(x[i * fr:j * fr])
        i = j
    y = np.concatenate(out); f = int(0.004 * sr); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y, cut
def bring(src, dest, words, pace=0, loud=0.0, keep=KEEP, pitch=PITCH, pace_k=PACE_K):
    """src: the take; dest: the line. words: how many are said; pace: words a minute as written, 0 = the take keeps its own speed (the shouts)
    -> {length, wpm, raw_wpm, pause_cut, speed}"""
    sr, x = wavfile.read(src); x = x.astype(float) / (32768 if x.dtype == np.int16 else 1); x = x if x.ndim == 1 else x.mean(axis=1); pace = float(pace or 0); keep = float(keep or KEEP)
    if keep <= 0.1 and pace > 0: pace *= pace_k                                # the quiet ending (a longer Keep) keeps its own pace
    for k in [k for k in (0.09, 0.14, 0.20, 0.28, 0.36, 0.45) if k >= keep] or [keep]:      # a take that comes out faster than asked keeps longer pauses first, and is slowed only for the rest
        y, cut = tighten(x, sr, k); wpm = words / (len(y) / sr) * 60
        if pace <= 0 or wpm <= pace * 1.03: break
    speed = max(0.82, min(1.55, pace / wpm)) if pace > 0 and wpm > 0 else 1.0; at = max(0.5, speed / pitch); stem = f"{dest}.{os.getpid()}"
    try:
        wavfile.write(stem + ".in.wav", sr, (np.clip(y, -1, 1) * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", stem + ".in.wav", "-af", f"asetrate={int(sr * pitch)},aresample={SR},atempo={at:.4f}", "-ar", str(SR), "-ac", "1", stem + ".out.wav"], check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        _, z = wavfile.read(stem + ".out.wav"); z = z.astype(float) / 32768; z = z / (rms(z) + 1e-9) * 10 ** ((LEVEL + float(loud or 0)) / 20)
        over = np.abs(z) > 0.75; z[over] = np.sign(z[over]) * (0.75 + 0.2 * np.tanh((np.abs(z[over]) - 0.75) / 0.2))      # only the few highest peaks are rounded off
        wavfile.write(stem + ".done.wav", SR, (z * 32767).astype(np.int16)); os.replace(stem + ".done.wav", dest)
    finally:
        for e in (".in.wav", ".out.wav", ".done.wav"):
            if os.path.exists(stem + e): os.remove(stem + e)
    long = len(z) / SR; return {"length": round(long, 3), "wpm": round(words / long * 60) if long else 0, "raw_wpm": round(wpm), "asked": round(pace), "pause_cut": round(float(cut), 2), "speed": round(speed, 3), "pitch": pitch}
