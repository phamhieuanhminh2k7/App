# The seconds of the words (engine/measure.py), proven on the real voice takes that lie in cache/voices. Free: no voice service, nothing heard by anybody, nothing written into the cache.
# usage: python tools/test_measure.py [--listen]     What the listeners heard in each take is kept in tools/test_measure_heard.json, so the check takes seconds; a take that is new, or a
#        changed hear(), is listened to (about a minute a take). --listen: all of it again. Takes that are not on this PC are left out; the cases without a take always run.
import glob, hashlib, importlib.util, inspect, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); KINDS = os.path.join(APP, "research", "kinds by skill"); KEPT = os.path.join(HERE, "test_measure_heard.json"); sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path[:0] = [os.path.join(APP, "engine")]; sys.path += [os.path.join(KINDS, "words on screen", "voice"), os.path.join(KINDS, "data story", "kit")]
import numpy as np
from scipy.io import wavfile
import measure as m, voice as V
good = bad = 0; NEAR = 0.0801
def t(what, ok, tell=""):
    global good, bad; good += bool(ok); bad += not ok; print(f"{'ok  ' if ok else 'FAIL'}  {what}" + (f"   {tell}" if tell else ""), flush=True)

# ---------- cases without a take ----------
def lay(text, heard, S=(), long=10.0): return m.placed(text.split(), heard, list(S), long)
def row(words, a=0.0, d=0.4): return [(w, round(a + i * d, 3), round(a + (i + 1) * d, 3)) for i, w in enumerate(words.split())]
marks = lambda W, k: [w["w"] for w in W if w.get(k)]
W = lay("It was twenty-five in nineteen ninety already.", row("It was 25 in 1990 already.")); t("numbers written as digits by the listener are found", not marks(W, "guessed") and W[2]["s"] == .8 and W[6]["s"] == 2.0, str([(w["w"], w["s"]) for w in W]))
t("the second word inside a number written as one is marked as estimated, nothing else", marks(W, "estimated") == ["ninety"], str(marks(W, "estimated")))
W = lay("About 190 km, 43% & $5 in 2005.", row("About one hundred and ninety km forty three percent and five dollars in two thousand and five")); t("numbers and signs written as digits in the script are found", not marks(W, "guessed") and not marks(W, "estimated") and W[1]["e"] == 2.0 and W[-1]["s"] == 5.2, str([(w["w"], w["s"]) for w in W]))
W = lay("Hermann Ebbinghaus wore a T-shirt today", row("Herman Ebbing house wore a t shirt today")); t("words the listener writes differently are found", not marks(W, "guessed") and W[1]["s"] == .4 and W[2]["s"] == 1.2, str([(w["w"], w["s"], w["e"]) for w in W]))
W = lay("One two. Three", [("One", 0, .4), ("two.", .4, .8), ("Three", .8, 2.4)], [(.8, 2.0)]); t("a word after a pause begins where the sound begins", W[2]["s"] == 2.0, str(W[2]))
W = lay("One two missing words here", [("One", 0, .4), ("two", .4, .8), ("here", 3.0, 3.4)], [(.8, 2.0)]); t("words not heard share what sounds, not the pause, and are marked", marks(W, "guessed") == ["missing", "words"] == marks(W, "estimated") and W[2]["s"] >= 2.0, str(W[2:4]))
t("nothing heard at all: every word still has a time", len(lay("a few words", [])) == 3 and all(w["e"] > w["s"] for w in lay("a few words", [])))
t("a dash alone is not a missed word", not marks(lay("One \u2014 two", row("One two")), "guessed")); t("no words, no times", lay("", []) == [])
wrong = [n for n in list(range(0, 3000)) + [9999, 10000, 123456, 10 ** 6, 5 * 10 ** 9, 10 ** 15] if any(not p.isalpha() for x in m.number(n) for p in x)]; t("every number can be said in words", not wrong, str(wrong[:5]))

# ---------- the real takes ----------
def level(x, sr, win):
    n, h = int(sr * win), int(sr * .005); c = np.concatenate([[0], np.cumsum(x ** 2)]); a = np.arange(0, len(x) - n + 1, h); return 10 * np.log10((c[a + n] - c[a]) / n + 1e-12)
def pauses_and_starts(x, sr):
    """the check's own eyes on the sound, not the engine's: the five longest pauses, and where the sound comes back: the first 30 ms on end within 20 dB of the loudest of the next 0.4 s -> [(pause from, start)]"""
    q, f = level(x, sr, .02), level(x, sr, .01); low = q < np.percentile(q, 95) - 27; e = np.flatnonzero(np.diff(np.concatenate([[0], low, [0]]))).reshape(-1, 2); out = []
    for a, b in sorted([(a, b) for a, b in e if a and b < len(q) - 20], key=lambda p: p[0] - p[1])[:5]:
        near = f[b:b + 80]; z = near.max() - 20; k = next(k for k in range(max(a, b - 10), b + 80) if (f[k:k + 6] >= z).all()); out.append((a * .005 + .02, k * .005 + .005))
    return sorted(out)
def by_pause_step(W, x, sr):
    """the last step of research/kinds by skill/data story/kit/listen.py, on the engine's words"""
    n = sr // 100; lev = np.sqrt(np.maximum(1e-12, (x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1))); loud = lev > max(.004, np.percentile(lev, 90) * .06); out = []
    for w in W:
        k = q = int(w["s"] * 100)
        while q < min(len(loud), int(w["e"] * 100)) and not loud[q:q + 4].all(): q += 1
        out.append(q / 100 if q - k > 6 and q < int(w["e"] * 100) else w["s"])
    return out
try: kept = json.load(open(KEPT, encoding="utf-8"))
except (OSError, ValueError): kept = {}
mark = hashlib.sha256(inspect.getsource(m.hear).encode()).hexdigest()[:12]; again = "--listen" in sys.argv
if kept.get("hear") != mark or again: kept = {"hear": mark, "takes": {}, "second": {} if again else kept.get("second", {})}
def keep(): f = KEPT + ".part"; open(f, "w", encoding="utf-8").write(json.dumps(kept, ensure_ascii=False, separators=(",", ":")).replace('"],[', '"],\n[').replace("]],", "]],\n")); os.replace(f, KEPT)
KNOWN = {("3041b3", "inside"): "the old repair takes the stop before the s inside the word (0.23 s) for its beginning", ("6f506f", "into"): "the old repair takes the stop of the t inside the word (0.2 s) for its beginning"}     # both listeners begin the word where the engine does
files = [f for f in sorted(glob.glob(os.path.join(V.CACHE, "*.wav"))) if os.path.isfile(f[:-4] + ".json") and "_x" not in os.path.basename(f)]
if not files: print("no voice takes on this PC: only the cases above")
n_all = n_est = n_guess = 0; late, off, far, both, n_early = [], [], [], 0, 0
for f in files:
    b = os.path.basename(f)[:-4]; text = V.spoken_words(json.load(open(f[:-4] + ".json", encoding="utf-8"))["text"]); audio = m.samples(f); long = len(audio) / m.RATE; sr, x = wavfile.read(f); x = x / 32768.0
    if b not in kept["takes"]: print("listens to", b[:6], flush=True); kept["takes"][b] = [[w, round(s, 3), round(e, 3)] for w, s, e in m.hear(audio, text)]; keep()
    W = m.placed(text.split(), kept["takes"][b], m.quiet_spans(audio), long); G, E = marks(W, "guessed"), marks(W, "estimated"); n_all += len(W); n_guess += len(G); n_est += len(E); name = f"{b[:6]}: "
    t(name + "every word has a time inside the take", [w["w"] for w in W] == text.split() and all(0 <= w["s"] < w["e"] <= long + .001 for w in W), str([w for w in W if not 0 <= w["s"] < w["e"] <= long + .001][:3] or ""))
    t(name + "times never go backwards", all(q["s"] > p["s"] and q["s"] >= p["e"] - .001 for p, q in zip(W, W[1:])), str([(p, q) for p, q in zip(W, W[1:]) if not (q["s"] > p["s"] and q["s"] >= p["e"] - .001)][:2] or ""))
    P = []
    for u, v in [(u, v) for u, v in pauses_and_starts(x, sr) if v - u >= .25]: w = min(W, key=lambda w: abs(w["s"] - v)); inside = [q["w"] for q in W if u + .05 < q["s"] < v - NEAR]; P.append((w["w"], round(w["s"] - v, 3), inside)); late.append(abs(w["s"] - v))
    t(name + "after the five longest pauses (a quarter of a second or more: a short take has only the stops inside its words) a word begins where the sound begins (80 ms), none inside the pause", all(abs(d) <= NEAR and not i for _, d, i in P), " ".join(f"{w} {d * 1000:+.0f}" for w, d, _ in P))
    t(name + "nine of ten words are heard, not guessed", len(G) <= len(W) / 10, f"{len(W)} words, {len(W) - len(E)} matched, {len(E)} estimated" + (f": {' '.join(E)}" if E else "") + (f"; of these not heard: {' '.join(G)}" if G else ""))
    try: import make_voice as MV
    except ImportError: MV = None
    if MV: D = [(p["w"], p["s"], round(q["s"] - p["s"], 2)) for p, q in zip(W, MV.true_times(W, MV.silences(x, sr))) if abs(q["s"] - p["s"]) > NEAR]; off += D; t(name + "the repair of \"words on screen\" changes nothing more", all((b[:6], w) in KNOWN for w, _, _ in D), "; ".join(f"{w} at {s:.2f} {d:+.2f}: {KNOWN.get((b[:6], w), 'not explained')}" for w, s, d in D))
    D = [(p["w"], p["s"], round(q - p["s"], 2)) for p, q in zip(W, by_pause_step(W, x, sr)) if abs(q - p["s"]) > NEAR]; off += D; t(name + "the pause step of \"data story\" changes nothing more", not D, str(D or ""))
    if b not in kept["second"]:
        spec = importlib.util.spec_from_file_location("listen_of_data_story", os.path.join(KINDS, "data story", "kit", "listen.py"))     # two kinds have a file of this name
        try: listen = importlib.util.module_from_spec(spec); spec.loader.exec_module(listen)
        except (ImportError, OSError): continue
        print("the other listener listens to", b[:6], flush=True); X, lost, _ = listen.times(f, text); kept["second"][b] = [[w["w"], w["s"], w["w"] in lost] for w in X]; keep()
    D = [(p["w"], p["s"], round(q[1] - p["s"], 2), "not heard by it" if q[2] else "") for p, q in zip(W, kept["second"][b]) if abs(q[1] - p["s"]) > NEAR]; both += len(W); far += D
    still = m.quiet_spans(audio, 0.1); early = lambda s: any(u - (.08 if v - u >= .2 else .02) <= s < v - .08 for u, v in still); n_early += sum(early(s + d) for _, s, d, _ in D)     # its own fault: it begins a word inside a pause, or in the last sound before a long one
    v = [abs(q[1] - p["s"]) for p, q in zip(W, kept["second"][b]) if not q[2] and not early(q[1])]; t(name + "another listener (the smaller model, the tool of \"data story\") puts nine of ten words within 0.15 s, those left out that it begins inside a pause", np.percentile(v, 90) <= .15, f"usual {np.median(v) * 1000:.0f} ms, 9 of 10 within {np.percentile(v, 90) * 1000:.0f} ms; more than 80 ms apart: {len(D)}" + (": " + ", ".join(f"{w} at {s:.2f} {d:+.2f}{' ' + y if y else ''}" for w, s, d, y in sorted(D, key=lambda z: -abs(z[2]))[:5]) if D else ""))
if files: print(f"{len(files)} takes, {n_all} words: {n_all - n_est} matched, {n_est} estimated (of these {n_guess} not heard). Starts after the {len(late)} longest pauses: at most {max(late) * 1000:.0f} ms from the sound. The two old repairs still move {len(off)} words by more than 80 ms. The other listener differs by more than 80 ms on {len(far)} of {both} words, on {n_early} of them because it begins the word inside a pause")
print(f"{good} passed, {bad} failed"); sys.exit(bool(bad))
