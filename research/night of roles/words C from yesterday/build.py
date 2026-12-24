# code: the agents' answers -> stage.json and score.json. All seconds, places and sizes are computed here; no agent writes one.
#   stage = {"anchors": {...word numbers}, "labels": {...}, "strikes": [word numbers], "palette": name}
#   screens = [{"start": word number, "lines": [[word numbers],...], "stress": [word numbers]}]
import json, os, re, sys, shutil, importlib.util
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "../../..")
KS = os.path.join(A, "research/kinds by skill/words on screen")
def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
K = load(os.path.join(KS, "tool/kinetic.py"), "kinetic")
sys.path.insert(0, H); from cards import PALETTES
W = json.load(open(os.path.join(KS, "remake/times.json"), encoding="utf-8"))["words"]
N = len(W); plain = K.plain; F = [round(w["s"] * 30) for w in W]
CHAIN = "printed beat flat flat_until measure open folds side finger_in beside_word finger_out press limp crouch throw row swing1 swing2 swing3 tower_show grow1 grow2 space climb arrive moon_line dive number_off crease1 crease2 crease3 fall_flat double1 double2 double3 explode shrink tip stand near near_end last".split()
NEED = "flat open folds side press swing1 swing2 swing3 grow1 grow2 space climb arrive dive fall_flat double1 double2 double3 explode shrink near near_end last".split()

def fill_missing(stage):
    """-> (anchors the drawing can live with, names that had to be invented). A required link of the chain an agent left out is put between its neighbours."""
    an = dict(stage["anchors"]); made = []
    have = lambda k: an.get(k) not in (None, [])
    for i, k in enumerate(CHAIN):
        if k in NEED and not have(k):
            before = next((an[q] for q in reversed(CHAIN[:i]) if have(q)), 0); after = next((an[q] for q in CHAIN[i + 1:] if have(q)), N - 1)
            before = max(before) if isinstance(before, list) else before; after = min(after) if isinstance(after, list) else after
            an[k] = list(range(before + 1, before + 4)) if k == "folds" else min(N - 1, (before + after) // 2); made.append(k)
    defaults = {"printed": 4, "beat": an.get("printed", 4), "flat_until": an["flat"] + 1, "number_off": an["dive"] + 7, "crease1": an["dive"] + 9}
    for k, v in defaults.items():
        if not have(k): an[k] = min(N - 1, v)
    return an, made

def state_of(f, an):
    """which piece is on the screen at frame f: the free boxes it leaves for words, the ground, the text colour. Declared by the pieces."""
    at = lambda k: F[an[k]] if an.get(k) is not None else 10 ** 6
    top = lambda y0, y1: (90, y0, 950, y1)
    if f >= at("near_end"): return [top(290, 730), top(1215, 1470)], "blue", "paper"                 # the block is near: the lower box starts under it
    if f >= at("shrink"): return [top(290, 730), top(1110, 1440)], "blue", "paper"
    if f >= at("explode") - 40 and f >= at("double3") + 1: return [top(300, 470)], "blue", "paper"
    if f >= at("fall_flat"): return [top(290, 1000)], "blue", "paper"
    if f >= at("crease1"): return [top(560, 1360)], "paper", "ink"
    if f >= at("dive"): return [top(1000, 1440)], "paper", "ink"
    if f >= at("swing3"): return [top(1105, 1440)], "night" if f >= at("space") else "blue", "paper"
    if f >= at("swing1"): return [top(1100, 1440)], "blue", "paper"
    if f >= at("row"): return [top(288, 740)], "blue", "paper"
    if f >= at("finger_out") or f >= at("press"): return [top(300, 480), top(1270, 1430)], "blue", "paper"
    if f >= at("side"): return [top(850, 1000)], "blue", "paper"
    if f >= at("open"): return [top(1165, 1440)], "blue", "paper"
    if f >= at("flat"): return [top(310, 520), top(1240, 1440)], "blue", "paper"
    return [top(290, 640)], "blue", "ink"

def painted_words(stage, an):
    """the words a piece draws itself (on the paper, on a thing), so they are not set as text"""
    P = {an.get("printed"), an.get("side"), an.get("beside_word"), an.get("press"), an.get("tower_show"), an.get("explode")}
    P |= {i for i in an.get("folds", []) if plain(W[i]["w"]) in ("two", "four", "eight", "sixteen")}
    P |= set(stage.get("tower_words", []))
    return {i for i in P if i is not None}

def size_of(text, stressed, box_h, lines_in_box):
    l, t, r, b = K.ink(text.upper(), "impact", -.01); gap = 26
    px = min(330 if stressed else 170, 860 / (r - l), (box_h - gap * (lines_in_box - 1)) / lines_in_box / (b - t))
    return max(60, int(px)), (b - t)

def score_of(screens, stage, out):
    os.makedirs(out, exist_ok=True); an, made = fill_missing(stage); painted = painted_words(stage, an)
    slots = {int(k): v for k, v in stage.get("slots", {}).items()}
    screens = sorted(screens, key=lambda s: s["start"]); ends = [s["start"] for s in screens[1:]] + [N]; S = []
    for sc, end in zip(screens, ends):
        a = sc["start"]; boxes, ground, text = state_of(F[(a + end - 1) // 2], an); stress = set() if sc.get("calm") else set(sc.get("stress", []))
        if a <= an.get("near_end", -1) < end: boxes, ground, text = [(90, 290, 950, 730), (90, 1215, 950, 1470)], "blue", "paper"     # the block comes near in this screen: the lower box starts under it
        if a <= an.get("explode", -1) < end: boxes, ground, text = [(90, 300, 950, 470)], "blue", "paper"
        # lines: the typesetter's breaks, and every painted word on its own
        cut = {ln[0] for ln in sc.get("lines", []) if ln}; groups = []
        for i in range(a, end):
            if i in painted: groups.append(("painted", [i]))
            elif i in slots: groups.append(("slot", [i]))
            elif not groups or groups[-1][0] != "text" or i in cut: groups.append(("text", [i]))
            else: groups[-1][1].append(i)
        # a word said again and again stands on its own line each time
        groups = [(k, h) for k, g in groups for h in ([[i] for i in g] if k == "text" and len({plain(W[i]["w"]) for i in g}) == 1 and len(g) > 1 else [g])]
        texts = [g for k, g in groups if k == "text"]
        k = (len(texts) + 1) // 2 if len(boxes) == 2 and len(texts) > 1 else 0 if len(boxes) == 2 else len(texts)
        if len(boxes) == 2 and sc.get("big") is not None: k = next((n for n, g in enumerate(texts) if sc["big"] in g), k)      # a word the user made big gets the lower box to itself
        where = [texts[:k], texts[k:]] if len(boxes) == 2 else [texts]
        place = {}
        for box, L in zip(boxes, where):
            if not L: continue
            x0, y0, x1, y1 = box; say = lambda g: " ".join(W[i]["w"] for i in g)
            sz = [size_of(say(g), bool(stress & set(g)), y1 - y0, len(L)) for g in L]
            sz = [(min(px, 110), h) for px, h in sz] if sc.get("calm") else sz; tall = [px * h for px, h in sz]; y = (y0 + y1 - sum(tall) - 26 * (len(L) - 1)) / 2
            for g, (px, _), h in zip(L, sz, tall): place[g[0]] = (px, int(y + h / 2)); y += h + 26
        lines = []
        for kind, g in groups:
            if kind == "slot":
                x, y, px = slots[g[0]]; lines.append({"say": "*" + W[g[0]]["w"] + "*", "xy": [x, y], "size": px}); continue
            if kind == "painted": lines.append({"say": W[g[0]]["w"], "xy": [540, 700], "size": 100, "painted": True}); continue
            px, y = place[g[0]]; light = ground == "paper" and stress & set(g)                       # yellow cannot be read on paper: the other colour
            line = {"say": " ".join(("*" + W[i]["w"] + "*") if i in stress and not light else W[i]["w"] for i in g), "xy": [540, y], "size": px}
            if light: line["colour"] = "blue"
            lines.append(line)
        entry = {"enter": "cut", "paint": "hero", "ground": ground, "text": text, "lines": lines}
        acts = []; name = lambda i: f"{plain(W[i]['w'])}#{sum(plain(W[j]['w']) == plain(W[i]['w']) for j in range(a, i + 1))}"
        for i in stage.get("strikes", []):
            if a <= i < end and i not in painted: acts.append({"do": "strike", "of": name(i), "at": name(i) + "+7", "colour": "blue", "by": 24})
        e = an.get("explode")
        if a <= e < end and e > a:
            before = [name(i) for i in range(a, e) if i not in painted]
            if before: acts += [{"do": "colour", "of": before, "colour": "ink", "at": name(e) + "-2", "over": 1}, {"do": "fade", "of": before, "at": name(e) + "+20", "over": 3}]
        if acts: entry["acts"] = acts
        S.append(entry)
    pal = PALETTES[stage.get("palette", "blue")]
    look = {"font": "impact", "lead": 1, "accent": "accent", "ground": "blue", "text": "paper",
            "colours": {"paper": pal["paper"], "ink": pal["ink"], "accent": pal["sun"], "blue": pal["blue"], "night": pal["night"]}}
    score = {"title": "Forty-two folds", "times": os.path.relpath(os.path.join(KS, "remake/times.json"), out).replace("\\", "/"), "code": "pieces.py", "look": look, "screens": S}
    json.dump(score, open(os.path.join(out, "score.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump({"anchors": an, "labels": stage.get("labels", {}), "palette": pal}, open(os.path.join(out, "stage.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    shutil.copy(os.path.join(H, "pieces.py"), os.path.join(out, "pieces.py"))
    return an, made

if __name__ == "__main__":
    d = sys.argv[1]; dec = json.load(open(os.path.join(d, "decisions.json"), encoding="utf-8"))
    an, made = score_of(dec["screens"], dec["stage"], d); print("filled by code:", made)
    Fm = K.Film(os.path.join(d, "score.json")); bad, tell = Fm.check(); print("\n".join("WRONG: " + b for b in bad) or "no fault found by the checks")
