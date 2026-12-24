"""what is really heard in a finished film: its sound written down by speech-to-text and held against the order's words.   python heard.py <order.json> <film.mp4>"""
import difflib, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "tool"), os.path.join(HERE, "..", "..", "..", "..", "engine")]
import tutorial as t, safe
want = [t.bare(w) for w in t.spoken(t.load(sys.argv[1])).split()]
with tempfile.TemporaryDirectory() as d, safe.heavy("listening to a tutorial"):
    f = os.path.join(d, "a.wav"); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", sys.argv[2], "-ar", "16000", "-ac", "1", f], check=True)
    from faster_whisper import WhisperModel
    M = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "small.en", device="cpu", compute_type="int8", local_files_only=True); text = " ".join(s.text for s in M.transcribe(__import__('scipy.io.wavfile').io.wavfile.read(f)[1].astype('float32') / 32768, language="en")[0])
got = [t.bare(w) for w in text.split()]; print(text)
for op, a, b, c, e in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes():
    if op != "equal": print(op, "wanted:", want[a:b], "heard:", got[c:e])
print(len(want), "words wanted,", len(got), "heard")
