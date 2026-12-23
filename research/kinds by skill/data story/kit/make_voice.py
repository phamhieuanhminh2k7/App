"""ONE voice for a script, once: python make_voice.py <folder> [speed]     script.txt (one sentence line = one line) -> voice.wav, words.json
Only through the app's engine/voice.py. Without a key or over the day's limit it says so and writes estimated seconds: the film is then silent. Run again: the kept take is used, nothing is paid twice."""
import os, sys, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "..", "engine")]
from kit import *
def make(folder, speed=1.08, voice="Charon", style="calm, clear and curious, close to the microphone; a small pause before each surprise", silent=False, skill=None, video="data story"):
    L = [" ".join(l.split()) for l in open(os.path.join(folder, "script.txt"), encoding="utf-8") if l.strip()]; txt = " ".join(L); say_ = "silent, as asked"; d = estimate(L)
    if not silent:
        import voice as V, listen
        try:
            K = V.make(txt, voice, style, 1.0, skill=skill, video=video, words=False); W_, lost, heard = listen.times(K["file"], txt); fast = os.path.join(folder, "take fast.wav"); V.at_speed(K["file"], fast, speed)
            d = from_voice(L, {"file": fast, "words": [{**w, "s": w["s"] / speed, "e": w["e"] / speed} for w in W_]}, os.path.join(folder, "voice.wav")); os.remove(fast); say_ = f"voice made ({K['credits']} credits); words the listener did not hear: {', '.join(lost) or 'none'}"
        except V.VoiceStopped as e: say_ = "no voice: " + e.plain()["words"]
    json.dump(d, open(os.path.join(folder, "words.json"), "w", encoding="utf-8"), indent=1); return d, say_
if __name__ == "__main__":
    d, s = make(sys.argv[1], *(float(x) for x in sys.argv[2:3])); print(s); print(d["end"], "s,", d["from"])
    for i, l in enumerate(d["lines"], 1): print(i, " ".join(f"{w['w']}@{w['s']}" for w in l["words"]))
