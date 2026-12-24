# the words and seconds of the two videos
import json, os, re
A = "research/night of roles/words A orchestrator"; K = "research/kinds by skill/words on screen"
os.makedirs(A + "/runs/first", exist_ok=True); os.makedirs(A + "/runs/second", exist_ok=True)
t = json.load(open(K + "/remake/times.json", encoding="utf-8")); t["audio"] = os.path.relpath(K + "/voice/order1/voice.wav", A + "/runs/first").replace("\\", "/")
json.dump(t, open(A + "/runs/first/times.json", "w", encoding="utf-8"), indent=0)
S = "Look at one spoon of honey. It looks like nothing. But one bee makes only a twelfth of a teaspoon in her whole life. One jar takes two million flowers. She flies, she dances, she points the way. Her wings beat two hundred times a second. Then the bees fan the nectar until the water is gone. They seal it shut. Sealed, it can last for years. So eat it slowly. Somebody gave a life for that spoon."
now, out = .3, []
for w in S.split():
    out.append({"w": w, "s": round(now, 2), "e": round(now + .33, 2)}); now += 1 / 2.6 + (.35 if re.search(r"[.!?]$", w) else .12 if w.endswith(",") else 0)
json.dump({"source": "invented, 2.6 words a second", "audio": None, "length": round(out[-1]["e"] + 1.6, 2), "words": out}, open(A + "/runs/second/times.json", "w", encoding="utf-8"), indent=0)
print(len(out), "words", out[-1]["e"])
