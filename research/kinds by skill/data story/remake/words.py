"""script.txt -> words.json (estimated seconds). With the voice: python words.py voice (once; engine/voice.py keeps the takes)"""
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "kit"), os.path.join(HERE, "..", "..", "..", "..", "engine")]
from kit import *
L = [l.strip() for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8") if l.strip()]
if sys.argv[1:] == ["voice"]:
    import voice as V
    K = V.make(" ".join(L), "Charon", "calm, clear and curious, close to the microphone; a small pause before each surprise", 1.0, video="data story"); d = from_voice(L, K, os.path.join(HERE, "voice.wav"))
    print("credits", K["credits"], "length", K["length"], "model", K["model"], "not heard:", K["not_heard"])
else: d = estimate(L)
json.dump(d, open(os.path.join(HERE, "words.json"), "w", encoding="utf-8"), indent=1); print(sum(len(l.split()) for l in L), "words", d["end"], "s", d["from"])
for i, l in enumerate(d["lines"], 1): print(i, l["s"], l["e"], l["text"])
