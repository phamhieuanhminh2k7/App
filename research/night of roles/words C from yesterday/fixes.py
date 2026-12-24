# three notes of an imagined user: one Haiku call each turns the note into a change of the settings; code applies only that and rebuilds
import json, os, sys, time, copy, shutil
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "../../../tools"))
from role_run import call
from build import W, N, F, K, score_of
from cards import PALETTES
base = json.load(open(os.path.join(H, "v2/decisions.json"), encoding="utf-8")); RUN = os.path.relpath(os.path.join(H, "runs/fixes")); os.makedirs(RUN, exist_ok=True)
screens = "\n".join(f"screen {k + 1} (starts at word {s['start']}): lines " + " | ".join(" ".join(f"{i}:{W[i]['w']}" for i in l) for l in s["lines"]) + f"; big word: {s['stress']}" for k, s in enumerate(base["screens"]))
NOTES = {"big_word": "In 'maybe you are only on fold seven', the word SEVEN should be the big one, not FOLD.",
         "calmer": "I don't like the third moment, make it calmer.",
         "warmer": "Make the whole thing in warmer colours."}
ASK = """A user looked at a words-on-screen video and left a note. Turn it into ONE change. Change only what the note asks.
The screens:
""" + screens + """
The colour sets: """ + ", ".join(PALETTES) + """ (now: """ + base["stage"]["palette"] + """).
Answer with only one JSON of these forms:
{"change": "big_word", "screen": number, "word": word number}
{"change": "calm", "screen": number}            (that screen: small quiet type, no big word, no accent colour)
{"change": "colours", "set": "name"}
The note: """
for name, note in NOTES.items():
    t0 = time.time(); r = call(RUN, "fix " + name, "haiku", ASK + note, os.path.join(RUN, name + ".txt"), effort="low"); c = json.JSONDecoder().raw_decode(r["text"][r["text"].index("{"):])[0]
    d = copy.deepcopy(base)
    if c["change"] == "big_word":
        d["screens"][c["screen"] - 1]["stress"] = [c["word"]]; d["screens"][c["screen"] - 1]["big"] = c["word"]
        d["screens"][c["screen"] - 1]["lines"] = [p for l in d["screens"][c["screen"] - 1]["lines"] for p in ([l[:l.index(c["word"])], [c["word"]], l[l.index(c["word"]) + 1:]] if c["word"] in l else [l]) if p]      # the big word stands alone, so it can be big
    elif c["change"] == "calm": d["screens"][c["screen"] - 1]["calm"] = True
    elif c["change"] == "colours": d["stage"]["palette"] = c["set"]
    out = os.path.join(H, "fix", name); score_of(d["screens"], d["stage"], out); bad = K.Film(os.path.join(out, "score.json")).check()[0]
    print(name, json.dumps(c), f"${r['dollars']:.4f} {time.time() - t0:.1f} s, faults {bad}")
