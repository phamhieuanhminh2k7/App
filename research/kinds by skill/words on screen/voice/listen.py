# a second machine listens to the finished sound: are all words there, and do they lie where times.json says?   python listen.py <folder>
import difflib, json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
d = sys.argv[1]; W = json.load(open(d + "/times.json", encoding="utf-8"))["words"]; n = lambda w: re.sub(r"\W", "", w.lower())
raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", d + "/voice.wav", "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:"], capture_output=True, check=True).stdout
seg, _ = WhisperModel("small.en", device="cpu", compute_type="int8", local_files_only=True).transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
H = [(n(w.word), w.start, w.end) for s in seg for w in s.words]; print("HEARD:", " ".join(h[0] for h in H)); D = []
for i, j, k in difflib.SequenceMatcher(None, [n(w["w"]) for w in W], [h[0] for h in H], autojunk=False).get_matching_blocks(): D += [(round((W[i + q]["s"] + W[i + q]["e"]) / 2 - (H[j + q][1] + H[j + q][2]) / 2, 2), W[i + q]["w"]) for q in range(k)]
v = np.array([x[0] for x in D]); print(f"{len(D)} of {len(W)} words found again; middle of a word against the first machine: usual {np.median(v):+.2f} s, 9 of 10 within {np.percentile(abs(v), 90):.2f} s; the worst:", sorted(D, key=lambda q: -abs(q[0]))[:8])
