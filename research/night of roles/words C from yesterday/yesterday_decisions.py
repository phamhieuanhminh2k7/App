# yesterday's decisions, read out of its score by code, in the same form the agents answer in
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from build import *
sc = json.load(open(os.path.join(KS, "remake/hero/score.json"), encoding="utf-8"))
i = 0; screens = []; painted = []
for s in sc["screens"]:
    start = i; lines = []; stress = []; sizes = []
    for ln in s["lines"]:
        ln = {"say": ln} if isinstance(ln, str) else ln; toks = (ln.get("say") or ln.get("show")).split(); idx = list(range(i, i + len(toks)))
        for t, j in zip(toks, idx):
            assert plain(t) == plain(W[j]["w"]), (t, W[j])
            if "*" in t or ln.get("colour") == "accent": stress.append(j)
        if ln.get("painted"): painted += idx
        else: lines.append(idx)
        i += len(toks)
    screens.append({"start": start, "lines": lines, "stress": stress, "ground": s["ground"]})
assert i == N
stage = json.load(open(os.path.join(H, "yesterday/stage.json"), encoding="utf-8"))
stage.update(strikes=[86, 89], tower_words=[66, 67], palette="blue"); stage["anchors"].update(printed=4, beside_word=34)
json.dump({"screens": screens, "stage": stage, "painted": painted}, open(os.path.join(H, "yesterday/decisions.json"), "w", encoding="utf-8"), indent=1)
print(len(screens), "screens,", sum(len(s["stress"]) for s in screens), "stressed words, painted", painted)
