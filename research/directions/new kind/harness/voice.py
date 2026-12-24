# The one voice of a kind, through engine/voice.py only. python voice.py <folder with script.txt> <voice> "<style>" <speed>
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); sys.path[:0] = [os.path.join(APP, "engine")]; sys.stdout.reconfigure(encoding="utf-8")
import voice as V
d, name, style, speed = sys.argv[1:5]; L = open(os.path.join(d, "script.txt"), encoding="utf-8").read().split("\n"); L = [l for l in L if l.strip()]
try: r = V.make(" ".join(L), name, style, float(speed))
except V.VoiceStopped as e: print("NO VOICE", e.plain()); sys.exit(2)
W, i, out = r["words"], 0, []
for n, l in enumerate(L, 1): k = len(l.split()); out.append({"n": n, "text": l, "s": W[i]["s"], "e": W[i + k - 1]["e"], "words": W[i:i + k]}); i += k
assert i == len(W); shutil.copyfile(r["file"], os.path.join(d, "voice.wav"))
json.dump({"length": r["length"], "voice": name, "sentences": out}, open(os.path.join(d, "times.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(os.path.basename(d), r["length"], "s", len(W), "words, paid", r["credits"], "credits; not heard:", r["not_heard"], "; estimated:", [w["w"] for w in W if w.get("estimated")])
