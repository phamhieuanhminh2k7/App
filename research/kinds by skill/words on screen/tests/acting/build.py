# writes the scores of this folder and their guessed times: python build.py
import json, os, sys; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "../../tool"); sys.dont_write_bytecode = True
import kinetic as K
LOOK = {"colours": {"night": "#12131A", "soft": "#9A968C"}}
def score(name, text, screens, **look):
    pause = {}; out = []                                                         # "up. |0.8 The": a silence of 0.8 s more
    for w in text.split(): pause.__setitem__(len(out), float(w[1:])) if w[0] == "|" else out.append(w)
    t = K.estimate(" ".join(out)); add = 0
    for i, w in enumerate(t["words"]): add += pause.get(i, 0); w["s"] = round(w["s"] + add, 3); w["e"] = round(w["e"] + add, 3)
    t["length"] = round(t["length"] + add, 2); json.dump(t, open(f"{name} times.json", "w", encoding="utf-8"), indent=0)
    json.dump({"title": name, "times": f"{name} times.json", "code": "moves.py", "look": {**LOOK, **look}, "screens": screens}, open(f"{name}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
exec(open("scores.py", encoding="utf-8").read())
