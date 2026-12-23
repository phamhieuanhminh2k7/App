"""The seconds of the words in a real voice take. The app's own timing (engine/measure.py) loses the NUMBERS: the listener writes "100" where the script says "one hundred",
and the words after it are guessed, sometimes by seconds. Here the listener may not write digits at all.
    python listen.py <folder>       script.txt + voice take named in take.json -> words.json, voice.wav   (take.json = what engine/voice.py's make() gave)"""
import os, sys, json, difflib, subprocess; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from kit import norm, Clock
def times(sound, text, model="small.en"):
    import numpy as np; from faster_whisper import WhisperModel
    M = WhisperModel(model, device="cpu", compute_type="int8", local_files_only=True, cpu_threads=6); tok = M.hf_tokenizer; bad = [-1] + [i for w, i in tok.get_vocab().items() if any(c.isdigit() or c in "%$" for c in w) and i < 50257]
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(sound), "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:"], capture_output=True, check=True).stdout, np.float32)
    segs, _ = M.transcribe(a, language="en", word_timestamps=True, vad_filter=False, condition_on_previous_text=False, suppress_tokens=bad, temperature=0.0, beam_size=1); H = []
    for s in segs:
        for w in s.words:                                             # "thirty-two" may come as two words: joined by the pieces of the script below
            H += [(norm(q), w.start, w.end) for q in [w.word] if norm(q)]
    want = text.split(); parts = [(norm(q), i) for i, w in enumerate(want) for q in w.split("-") if norm(q)]; heard = []
    for q, s, e in H:
        heard.append((q, s, e))
    T = [None] * len(want); full = [(norm(w), i) for i, w in enumerate(want)]
    for A in (full, parts):                                           # first whole words, then the halves of "thirty-two"
        for i, j, n in difflib.SequenceMatcher(None, [x[0] for x in A], [h[0] for h in heard], autojunk=False).get_matching_blocks():
            for k in range(n): m = A[i + k][1]; s, e = heard[j + k][1:]; T[m] = (s, e) if T[m] is None else (min(T[m][0], s), max(T[m][1], e)) if A is parts and abs(s - T[m][0]) < 1.2 else T[m]
    lost = [want[i] for i, t in enumerate(T) if t is None]; L = len(a) / 16000; i = 0
    while i < len(T):
        if T[i] is None:
            j = i
            while j < len(T) and T[j] is None: j += 1
            u = T[i - 1][1] if i else 0.0; v = T[j][0] if j < len(T) else L; d = max(0, v - u) / (j - i)
            for k in range(i, j): T[k] = (u + d * (k - i), u + d * (k - i + 1))
            i = j
        else: i += 1
    n = 160; lev = np.sqrt(np.maximum(1e-12, (a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1))); loud = lev > max(.004, np.percentile(lev, 90) * .06)      # 10 ms steps: is somebody speaking?
    for i, (s, e) in enumerate(T):                                    # after a pause the listener lets a word begin where the pause begins: move it to where the sound begins
        k = int(s * 100); q = k
        while q < min(len(loud), int(e * 100)) and not loud[q:q + 4].all(): q += 1
        if q - k > 6 and q < int(e * 100): T[i] = (q / 100, e)
    return [{"w": w, "s": round(float(s), 3), "e": round(float(e), 3)} for w, (s, e) in zip(want, T)], lost, " ".join(h[0] for h in heard)
