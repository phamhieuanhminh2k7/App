# Measures a film with sounds against the same film without them, from the finished files: how far the rest lies under the voice, where each sound begins, and whether a listening machine still hears the same words.
#   python tool/listen_back.py without.mp4 with.mp4 [seconds of the sounds, comma]
import sys, os, re, difflib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import part as P
sys.stdout.reconfigure(encoding="utf-8"); a, b = P.samples(sys.argv[1]), P.samples(sys.argv[2]); n = min(len(a), len(b)); a, b = a[:n], b[:n]; d = b - a; V, D = P.windows(a), P.windows(d); talk = V > np.percentile(V, 90) * 10 ** (-23 / 20); k = [i for i in range(len(V)) if talk[i]]; far = [P.db(V[i]) - P.db(D[i]) for i in k]
print(f"voice while it speaks {P.db(np.median(V[talk])):.1f} dB; everything else then {P.db(np.median(D[talk])):.1f} dB; in {np.mean([f > 10 for f in far]):.0%} of the speaking moments the voice is more than 10 dB above the rest, in {np.mean([f > 0 for f in far]):.0%} above it; loudest point {P.db(np.abs(b).max()):.1f} dB")
for s in [float(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3 else [])]: i = int(s * 10); print(f"at {s}: the rest is {P.db(D[max(0, i - 2):i].max()):.1f} dB just before, {P.db(D[i:i + 4].max()):.1f} dB just after; the voice there {P.db(V[i:i + 4].max()):.1f} dB")
os.environ["HF_HUB_OFFLINE"] = "1"
from faster_whisper import WhisperModel
for name in ("small.en", "small", "base.en", "base", "medium.en", "medium", "large-v3-turbo", "turbo"):
    try: m = WhisperModel(name, device="cpu", compute_type="int8"); break
    except Exception: m = None
if not m: print("no listening model lies on this PC"); sys.exit()
import subprocess
hear = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
T = [re.findall(r"[\w'%-]+", " ".join(s.text for s in m.transcribe(hear(f), language="en", beam_size=5)[0]).lower()) for f in sys.argv[1:3]]; q = difflib.SequenceMatcher(None, *T); print(f"heard by '{name}': {len(T[0])} words without sounds, {len(T[1])} with; different:", [(T[0][i:j], T[1][k:l]) for o, i, j, k, l in q.get_opcodes() if o != "equal"] or "none")
