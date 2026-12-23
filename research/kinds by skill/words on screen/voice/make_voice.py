# The voice of an order, made ONCE through the app's own code (engine/voice.py); then its true word times are found and its pauses are set.
#   python make_voice.py <spoken.txt> <voice name> "<style>" <out folder> [longest usual pause] ['{"then it is": 1.1, ...}']
# The last: words before a pause -> the seconds of silence after them. spoken.txt = the script, <short pause> / <long pause> allowed.
# Asking again costs nothing: the app keeps the take. Nothing is synthesized: pauses of the real take are cut shorter, or a gap is left longer.
# WHY THE TIMES ARE CORRECTED: the machine that hears the words (faster-whisper) begins a word right where the last one ended, so a word after a pause
# "begins" up to 1.4 s before it is heard. The silences in the sound itself tell where it really begins.
import json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); sys.path.insert(0, os.path.join(APP, "engine"))
import numpy as np
from scipy.io import wavfile
plain = lambda w: re.sub(r"[^\w]", "", w.lower())
MISSED = []                                                                    # wanted silences that could not be set, because the voice speaks on there
def silences(x, sr, least=.12, under=23):
    """stretches quieter than `under` dB below the voice -> [(from, to)] in seconds"""
    n = sr // 100; e = np.sqrt(np.convolve(x * x, np.ones(n) / n, "same"))[::n]; q = 20 * np.log10(e + 1e-6); s = q < np.percentile(q, 90) - under; out, a = [], None
    for i, v in enumerate([*s, False]):
        if v and a is None: a = i
        if not v and a is not None:
            if (i - a) / 100 >= least: out.append((a / 100, i / 100))
            a = None
    return out
def true_times(W, S):
    """every word shrinks to its longest piece that is not silence"""
    out = []
    for w in W:
        P, a = [], w["s"]
        for u, v in S:
            if v <= a or u >= w["e"] or v - u < .2: continue
            if u > a: P.append((a, u))
            a = v
        if a < w["e"]: P.append((a, w["e"]))
        a, b = max(P, key=lambda p: p[1] - p[0]) if P else (next((v for u, v in S if u <= w["s"] < v), w["s"]), 0); out.append({**w, "s": a, "e": max(b, a + .08), "moved": round(a - w["s"], 2)})
    for u, v in zip(out, out[1:]): u["e"] = min(u["e"], v["s"]) if v["s"] > u["s"] else u["e"]
    return out
def paced(x, sr, W, usual, P):
    """pauses between words set: at most `usual`, or what P says -> sound, words"""
    want = {}
    for phrase, sec in P.items():
        q = [plain(v) for v in phrase.split()]; at = [i for i in range(len(W) - len(q)) if [plain(w["w"]) for w in W[i:i + len(q)]] == q]
        if len(at) != 1: raise SystemExit(f"'{phrase}' stands {len(at)} times in the script: take more words")
        want[at[0] + len(q) - 1] = sec
    S = silences(x, sr); parts, last, shift, out = [], 0, 0.0, [dict(W[0])]
    for i in range(len(W) - 1):
        near = [(u, v) for u, v in S if W[i]["e"] - .1 < (u + v) / 2 < W[i + 1]["s"] + .02]
        if near:
            u, v = max(near, key=lambda p: p[1] - p[0]); new = want.get(i, min(v - u, usual)); c0 = int((u + min(.06, new / 2)) * sr)
            if new < v - u: parts.append(x[last:c0]); last = c0 + int((v - u - new) * sr)
            elif new > v - u: parts += [x[last:c0], np.zeros(int((new - v + u) * sr))]; last = c0
            shift += new - (v - u)
        elif i in want: MISSED.append(W[i]["w"]); print("NOT SET, the voice makes no stop after", W[i]["w"])
        out.append({**W[i + 1], "s": W[i + 1]["s"] + shift, "e": W[i + 1]["e"] + shift})
    return np.concatenate([*parts, x[last:int((W[-1]["e"] + .35) * sr)], np.zeros(int(1.5 * sr))]), out
def main(txt, name, style, out, usual=".24", pauses="{}"):
    import skills_ui, voice
    if not skills_ui.key_state()["there"]: print("no key"); return 1
    text = open(txt, encoding="utf-8").read(); os.makedirs(out, exist_ok=True)
    try: r = voice.make(text, name, style)
    except voice.VoiceStopped as e: print("the service gave no voice:", e.plain()); return 2
    sr, x = wavfile.read(r["file"]); x = x / 32768.0; W = true_times(r["words"], silences(x, sr)); late = [w for w in W if w["moved"] > .15]; print(len(late), "words begin later than the machine said, the most by", max([w["moved"] for w in late] or [0]), "s")
    y, W = paced(x, sr, W, float(usual), json.loads(pauses)); wavfile.write(os.path.join(out, "voice.wav"), sr, (np.clip(y, -1, 1) * 32767).astype(np.int16)); T = {"source": f"voice {name}, {r['model']}", "audio": "voice.wav", "length": round(len(y) / sr, 3), "words": [{"w": w["w"], "s": round(w["s"], 3), "e": round(w["e"], 3), **({"guessed": True} if w.get("guessed") else {})} for w in W]}
    json.dump(T, open(os.path.join(out, "times.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(W), "words;", T["length"], "s;", round(len(W) / (W[-1]["e"] - W[0]["s"]) * 60), "words a minute; not heard by the machine:", [w["w"] for w in W if w.get("guessed")], "; paid now:", r["paid"], r["credits"], "credits")
    S = silences(y, sr); bad = [w["w"] for w in W if any(u + .05 < w["s"] < v - .06 for u, v in S)] + [f"{v['w']} before {u['w']}" for u, v in zip(W, W[1:]) if v["s"] <= u["s"]]; print("words that begin inside a silence:", bad or "none")
if __name__ == "__main__": sys.exit(main(*sys.argv[1:]))
