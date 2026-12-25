"""Sound of the finished films by numbers and by transcript: python sound.py w1 o1 ..."""
import sys, os, json, re, subprocess, difflib
sys.path[:0] = ["research/inside the app/watched", "engine"]
import numpy as np, films as F
def load(p, sr=48000): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
db = lambda x: round(float(10 * np.log10(np.mean(np.square(x)) + 1e-12)), 1)
def numbers(n):
    p = F.film(n); e = subprocess.run(["ffmpeg", "-v", "info", "-nostdin", "-threads", "4", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="ignore").stderr
    M = [(float(a), float(b)) for a, b in re.findall(r"t: *([\d.]+).*?M: *(-?[\d.]+)", e)]; tail = e[e.rfind("Summary"):]; g = lambda k: float((re.search(k + r": *(-?[\d.]+|-inf)", tail) or [0, "nan"])[1])
    x = load(p); hop = 480; L = np.array([10 * np.log10(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
    out = dict(film=p, lufs=g("I"), range_lu=g("LRA"), true_peak=g("Peak"), clipped=int((np.abs(x) > .995).sum()), moment_low=min(b for a, b in M if a > .5), moment_high=max(b for a, b in M))
    q = L < -50; s, runs = None, []
    for i, v in enumerate(list(q) + [False]):
        if v and s is None: s = i
        if not v and s is not None:
            if i - s >= 25: runs.append([round(s / 100, 2), round(i / 100, 2)])
            s = None
    out["silent_over_quarter_s"] = runs
    vf = F.voice(n)
    if vf:
        v = load(vf); m = min(len(v), len(x)); a, b = x[:m], v[:m]; best = 0; k = 1 << int(np.ceil(np.log2(2 * m))); c = np.fft.irfft(np.fft.rfft(a, k) * np.conj(np.fft.rfft(b, k)), k); d = int(np.argmax(c)); d = d - k if d > k / 2 else d
        b = np.roll(b, d); gain = float((a * b).sum() / (b * b).sum()); r = a - gain * b; out.update(voice_shift_ms=round(d / 48, 1), voice_gain_db=round(20 * np.log10(abs(gain) + 1e-9), 1))
        h = 4800; V = np.array([np.mean((gain * b[i:i + h]) ** 2) for i in range(0, m - h, h)]); R = np.array([np.mean(r[i:i + h] ** 2) for i in range(0, m - h, h)]); on = V > np.percentile(V, 90) * 10 ** -2
        D = 10 * np.log10((V + 1e-12) / (R + 1e-12)); out.update(voice_db=db(gain * b), under_db=db(r), voice_over_rest_middle=round(float(np.median(D[on])), 1), voice_over_rest_worst10=round(float(np.percentile(D[on], 10)), 1))
        out["voice_less_than_6db_over_rest"] = [(round(i / 10, 1), round(float(D[i]), 1)) for i in np.flatnonzero(on & (D < 6))]
        Rd = 10 * np.log10(R + 1e-12); out["sudden_under"] = [(round(i / 10, 1), round(float(Rd[i]), 1), round(float(Rd[i] - np.median(Rd[max(0, i - 8):i])), 1)) for i in range(5, len(Rd)) if Rd[i] - np.median(Rd[max(0, i - 8):i]) > 10 and Rd[i] > -45]
    return out
def said(n):
    import measure, safe
    W = F.words(n); text = " ".join(w for w, _ in W); p = F.film(n); x = measure.samples(p)
    with safe.heavy("hearing a finished film", sort="speech"): H = measure.hear(x, text)
    A = measure.parts([w for w, _ in W], [h[0] for h in H]); B = measure.parts([h[0] for h in H], [w for w, _ in W]); ops = []
    for t, i, i2, j, j2 in difflib.SequenceMatcher(None, [a[0] for a in A], [b[0] for b in B], autojunk=False).get_opcodes():
        if t != "equal": ops.append(dict(what=t, script=" ".join(a[0] for a in A[i:i2]), heard=" ".join(b[0] for b in B[j:j2]), second=round((W[A[min(i, len(A) - 1)][1]][1] - 1) / 30, 2)))
    T = measure.placed([w for w, _ in W], H, measure.quiet_spans(x), len(x) / 16000); T2 = None
    if F.voice(n): y = measure.samples(F.voice(n)); T2 = measure.placed([w for w, _ in W], H, measure.quiet_spans(y), len(y) / 16000)   # the pauses of the clean voice, the hearing of the film
    return dict(heard=" ".join(h[0] for h in H), differences=ops, times=[(w, k, round(t["s"] * 30 + 1), t.get("estimated", False), t.get("guessed", False)) for (w, k), t in zip(W, T2 or T)])
for n in sys.argv[1:]:
    r = numbers(n); r.update(said(n)); json.dump(r, open(f"research/inside the app/watched/data/sound {n}.json", "w", encoding="utf8"), indent=1)
    t = r.pop("times"); r["word_begins_minus_expected_pictures"] = [(w, k, h - k) for w, k, h, e, g in t if abs(h - k) > 3]; print(n, json.dumps(r), flush=True)
