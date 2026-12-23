# Makes the voice of an order ONCE through the app's own code and turns it into times.json + voice.wav for the drawing kit.
#   python voice.py <folder with script.txt> [voice] [style]       run from the app's folder; a take that was paid is kept by the app and never paid again
import os, sys, json, re, shutil
sys.path[:0] = [os.path.abspath("engine")]; sys.stdout.reconfigure(encoding="utf-8")
import voice as V, skills_ui as SU
d = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else "Puck"
style = sys.argv[3] if len(sys.argv) > 3 else "a warm, curious storyteller explaining a small wonder to a friend; lively, clear, a little playful, brisk pace, short breaths between sentences"
L = [l.strip() for l in open(os.path.join(d, "script.txt"), encoding="utf-8-sig") if l.strip()]
if not SU.key_state()["there"]: sys.exit("no key")
try: r = V.make(" ".join(L), name, style)
except V.VoiceStopped as e: sys.exit("no voice: " + json.dumps(e.plain()))
want = [(w, i + 1) for i, l in enumerate(L) for w in l.split()]; W = r["words"]
print("length", r["length"], "credits", r["credits"], "words", len(want), "timed", len(W), "not heard", r.get("not_heard"))
assert len(W) == len(want), [w["w"] for w in W]
words = [{"w": w, "s": round(x["s"], 3), "e": round(x["e"], 3), "line": n} for (w, n), x in zip(want, W)]
lines = [{"text": l, "s": next(x["s"] for x in words if x["line"] == i + 1), "e": [x["e"] for x in words if x["line"] == i + 1][-1]} for i, l in enumerate(L)]
json.dump({"estimated": False, "voice": name, "fps": 30, "length": round(r["length"] + .35, 2), "lines": lines, "words": words}, open(os.path.join(d, "times.json"), "w", encoding="utf-8"), indent=1)
shutil.copy2(r["file"], os.path.join(d, "voice.wav")); print("words a minute", round(len(want) / r["length"] * 60))
for l in lines: print(l["s"], l["e"], l["text"])
