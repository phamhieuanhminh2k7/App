"""the take that was paid for once: timed again without digits, played 1.08 times as fast (same pitch), words.json and voice.wav for all remakes"""
import sys, os, json, glob; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "kit"), os.path.join(HERE, "..", "..", "..", "..", "engine")]
from kit import *; import listen, voice as V
L = [l.strip() for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8") if l.strip()]; txt = " ".join(L)
f = next(f for f in glob.glob(os.path.join(V.CACHE, "*.json")) if not f.endswith(".words.json") and json.load(open(f, encoding="utf-8")).get("text") == txt)[:-5] + ".wav"
W_, lost, heard = listen.times(f, txt); print("lost:", lost); print(heard); K = 1.08; fast = "C:/Users/Quan/kinds-work/data story/voice fast.wav"; V.at_speed(f, fast, K)
d = from_voice(L, {"file": fast, "words": [{**w, "s": w["s"] / K, "e": w["e"] / K} for w in W_]}, os.path.join(HERE, "voice.wav")); json.dump(d, open(os.path.join(HERE, "words.json"), "w", encoding="utf-8"), indent=1)
for i, l in enumerate(d["lines"], 1): print(i, l["s"], l["e"], " ".join(f"{w['w']}@{w['s']}" for w in l["words"]))
