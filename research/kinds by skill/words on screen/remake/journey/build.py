# writes score.json. Run from anywhere: python build.py. The camera is worked out from the word times: run it again when times.json has the true voice.
import json, math, os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(here, "..", "..", "tool")]
import kinetic as K, world as W
H, U, X7 = W.H, W.U, W.X7; F = "impact"
times = json.load(open(os.path.join(here, "..", "times.json"), encoding="utf-8")); ws = times["words"]; seen, KEY, ON = {}, [], {}
for w in ws: p = K.plain(w["w"]); seen[p] = seen.get(p, 0) + 1; key = p if seen[p] == 1 else f"{p}#{seen[p]}"; KEY.append(key); ON[key] = round(w["s"] * 30)
LASTW = {}
for i, q in enumerate(KEY): LASTW[q] = round(ws[i - 1]["e"] * 30) if i else 0         # when the word before it has been said
END = math.ceil(times["length"] * 30)
def fr(a):
    import re; m = re.fullmatch(r"(.*?)([+-]\d+)?", a); return (0 if m[1] == "start" else ON[m[1]]) + int(m[2] or 0)
anchors = sorted((v, q) for q, v in ON.items())
def name(f): b = [(v, q) for v, q in anchors if v <= f]; v, q = b[-1] if b else (0, "start"); return f"{q}+{f - v}"
OWN = {"the": (-5, 8), "maybe#2": (-9, 11), "everything#2": (-9, 9), "fold#2": (2, 11), "again#2": (-1, 10), "seven": (-6, 9)}      # moves with a time of their own
def move(key):
    """a move lies in the silence before a word: it leaves when the last word is said and is there when the next is heard; 7 to 10 frames"""
    if key in OWN: a, n = OWN[key]; return ON[key] + a, n
    n = max(7, min(10, ON[key] + 1 - LASTW[key] + 1)); return ON[key] + 1 - n, n
def view(k, x0, sx, sy): return ((x0 + (540 - sx) / k), (960 - sy) / k, k)       # the point (x0, ground) of the world stands at sx, sy of the picture
kg = 1080 / H(42); k42 = 1000 / H(42); k30 = 1900 / H(30)
V = {"sheet": view(.5, 0, 540, 1520), "tenth": view(1.5, 0, 540, 1010), "fold": view(.5, 0, 540, 1290), "two": view(.95, 0, 540, 1290), "four": view(1.75, 0, 540, 1290), "eight": view(1.9, 0, 540, 1330),
     "every": view(.5, 0, 540, 1500), "seven": view(800 / H(7), 0, 300, 1480), "hands": view(.62, 0, 540, 1000 + H(7) * .62), "fights": (0, -760, 1.75), "numbers": (0, -1950, 1.75),
     "keep": view(.45, 0, 540, 1180 + H(7) * .45), "head": view(1130 / H(9), 0, 235, 1500), "ten": view(800 / H(10), 0, 250, 1480), "23": view(770 / H(23), 0, 230, 1480), "30": view(k30, 0, 240, 920 + W.AIR * k30),
     "42": view(k42, 0, 215, 1560), "alone": view(k42, 0, 540, 2560), "row": view(kg, 0, 900, 1480), "flat": view(kg, X7, 465, 1330), "flat2": view(kg, X7 + 11.5 * U, 540, 1330), "flat3": view(kg, X7 + 21.5 * U, 540, 1330), "then": view(kg, -8.5 * U, 540, 1330), "white": (0, -.5 * H(42), kg * 24),
     "small": view(kg, X7, 540, 1330), "only": view(800 / H(7), X7, 250, 1480), "last": view(.5, W.LAST, 540, 1520)}
# ---- the words: view, words, middle x, middle y, size or ("w", width), more
lines, acts, marks, at_ = [], [], [], [0]
def say(v, text, sx, sy, size, colour="ink", **o):
    cx, cy, k = V[v]; up = text.upper().replace("*", ""); l, t, r, b = K.ink(up, F, -.01); px = size[1] / (r - l) if isinstance(size, tuple) else size; al = o.pop("al", None)
    if al: sx = sx + (r - l) * px / 2 if al == "left" else sx - (r - l) * px / 2
    q = {"say": text, "xy": [cx + (sx - 540) / k, cy + (sy - 960) / k], "size": px / k, "colour": colour, **o}; lines.append(q); n = len(K.spoken(text)); ks = KEY[at_[0]:at_[0] + n]; at_[0] += n; return ks
def gone(ks, at, over=4): acts.append({"do": "fade", "of": ks, "at": at, "over": over})
def left(ks, key): f, n = move(key); gone(ks, name(f + 2), max(3, n - 4))
def w(x): return ("w", x)
printed = []
def on_sheet(text, y, size, born):                                               # y over the ground in points of the sheet
    l, t, r, b = K.ink(text.upper(), F, -.01); px = size[1] / (r - l); x = -size[1] / 2; X, _ = K.places(text.upper(), F, -.01); i = 0
    for wd, bb in zip(text.upper().split(), born): a = K.ink(wd, F, -.01); printed.append([wd, -(l + r) / 2 * px + X[i] / 200 * px + (a[0] + a[2]) / 2 * px, y, px, bb]); i += len(wd) + 1
    say("sheet", text, 540, 1520 + y / 2, px / 2, painted=True)
on_sheet("Take", -1800, w(1500), ["start"]); on_sheet("a sheet of", -1080, w(1500), ["a", "sheet", "of"]); on_sheet("paper.", -480, w(1500), ["paper"])
a = say("sheet", "It is", 540, 800, 130) + say("sheet", "nothing.", 540, 965, 170); left(a, "a#2")
a = say("tenth", "A tenth of a", 540, 860, 150) + say("tenth", "millimetre.", 540, 1180, 150, "paper"); left(a, "now")
a = say("fold", "Now", 540, 365, 130) + say("fold", "*fold*", 540, 600, 400, "paper", **{"in": "slam"}) + say("fold", "it.", 540, 835, 130); left(a, "two")
a = say("two", "*Two*", 540, 480, 420, "paper") + say("two", "layers.", 540, 790, 200); gone(a, "fold#2-6")
a = say("four", "Fold again.", 540, 520, w(860)); gone(a, "four-5"); a = say("four", "*Four.*", 540, 620, 400, "paper"); gone(a, "again#2-5")
a = say("eight", "Again.", 540, 560, w(760)); gone(a, "eight-5"); a = say("eight", "*Eight.*", 540, 620, 400, "paper"); left(a, "every")
a = say("every", "Every fold", 540, 335, w(560)) + say("every", "*doubles*", 540, 545, w(860), "paper") + say("every", "everything", 90, 755, w(490), al="left") + say("every", "before it.", 950, 755, w(335), al="right"); left(a, "seven")
a = say("seven", "*Seven folds:*", 540, 365, w(860), "paper") + say("seven", "thick as a", 540, 550, 140) + say("seven", "*finger.*", 560, 1080, w(800), turn=-90); left(a, "and")
a = say("hands", "And here your", 540, 420, 140) + say("hands", "hands", 540, 840, w(800), painted=True) + say("hands", "give", 540, 1160, w(320)) + say("hands", "up.", 540, 1345, w(270)); left(a, "the")
a = say("fights", "The paper", 540, 560, w(560)) + say("fights", "*fights*", 540, 840, w(860), "red", **{"in": "slam"}) + say("fights", "*back.*", 540, 1230, w(860), "red", **{"in": "slam"}); left(a, "but")
a = say("numbers", "But", 90, 420, 130, al="left") + say("numbers", "*numbers*", 540, 600, w(860), "red") + say("numbers", "never get", 540, 840, w(860)) + say("numbers", "*tired.*", 540, 1140, w(860), "red"); left(a, "so")
a = say("keep", "So keep", 540, 480, w(540)) + say("keep", "*folding,*", 540, 700, w(540)); left(a, "in")
a = say("head", "in your", 400, 620, 150, al="left") + say("head", "*head.*", 400, 860, w(540), "paper", al="left"); left(a, "ten")
say("ten", "*Ten:*", 90, 425, w(440), "paper", al="left"); say("ten", "as wide", 950, 355, w(370), al="right"); say("ten", "as your", 950, 505, w(370), al="right"); say("ten", "*hand.*", 550, 1080, w(800), turn=-90)
say("23", "*Twenty-three:*", 540, 335, w(860), "paper"); say("23", "taller than", 540, 470, w(560)); say("23", "the tallest", 540, 600, w(560)); say("23", "*building*", 440, 1100, w(759), turn=-90); say("23", "on", 600, 1170, 150, al="left"); say("23", "Earth.", 600, 1330, w(350), al="left")
say("30", "*Thirty:*", 510, 1160, w(440), "ink", al="left"); say("30", "you are in", 540, 335, 140, "paper"); say("30", "*space.*", 540, 555, w(860), "paper")
a = say("42", "*Forty-two*", 380, 985, w(570), "red", al="left") + say("42", "folds,", 380, 1115, 130, "paper", al="left") + say("42", "and you have", 380, 1245, 105, "paper", al="left") + say("42", "*passed*", 380, 1380, w(570), "red", al="left")
a += say("42", "the", 690, 618, 95) + say("42", "Moon.", 690, 726, 116); left(a, "fortytwo#2")
struck = []
def no(word, sy):                                                                # "Not a" by the tool; the word and the line through it by world.py (the tool's own line vanishes at this scale)
    whole = "NOT A " + word.upper(); l, t, r, b = K.ink(whole, F, -.01); px = 760 / (r - l); X, _ = K.places(whole, F, -.01); a = K.ink(word.upper(), F, -.01); x0 = 160 + (X[6] / 200 + a[0] - l) * px; wd = (a[2] - a[0]) * px; cx, cy, k = V["alone"]
    q = say("alone", "Not a", 160, sy, px, "paper", al="left"); q += say("alone", word, x0 + wd / 2, sy, px, "paper", painted=True); struck.append([K.plain(word), word.upper(), cx + (x0 + wd / 2 - 540) / k, cy + (sy - 960) / k, px, wd]); return q
a = say("alone", "*Forty-two.*", 540, 480, w(860), "paper") + no("million.", 800) + no("thousand.", 1010); left(a, "that")
a = say("row", "That is what", 90, 390, 130, "paper", al="left") + say("row", "*doubling*", 90, 575, w(650), "paper", al="left") + say("row", "does.", 90, 760, 130, "paper", al="left"); left(a, "it#4")
def flat(text, fold, sy, size, **o): cx, cy, k = V["flat"]; return say("flat", text, 540 + (X7 + (fold - 7) * U - cx) * k, sy, size, "paper", **o)
fl = flat("It looks like", 8, 830, w(860)); [fl.extend(flat("nothing" + c, x, 1195, w(860))) for c, x in ((",", 8), (",", 18.5), (".", 28.5))]; left(fl[:4], "nothing#3"); left(fl[4:5], "nothing#4"); left(fl[5:], "and#3")
a = say("then", "And then it is", 480, 880, w(780), "paper"); left(a, "everything#2")
say("white", "*everything.*", 540, 960, w(900), "ink", **{"in": "cut"})
a = say("small", "So if your", 540, 560, 130, "paper") + say("small", "small thing", 540, 720, 130, "paper") + say("small", "still looks", 540, 880, 130, "paper") + say("small", "*small,*", 540, 1050, 130, "red"); gone(a, "maybe-3")
a = say("small", "maybe it is", 540, 640, 130, "paper") + say("small", "*not failing.*", 540, 830, w(860), "paper"); left(a, "maybe#2")
a = say("only", "Maybe you are", 540, 365, w(860)) + say("only", "only on", 540, 545, 150) + say("only", "*fold*", 410, 890, w(540), "paper", al="left") + say("only", "*seven.*", 410, 1200, w(540), "paper", al="left")
say("last", "Keep", 540, 620, w(750)); say("last", "*folding.*", 540, 1190, w(750), "red")
assert at_[0] == len(ws), (at_, len(ws))
# ---- the camera: [starts, lasts, view, slow approach afterwards]
C = [("a#2", "tenth", 1.06), ("now", "fold", 1), ("two", "two", 1.03), ("fold#2", "four", 1.03), ("again#2", "eight", 1.03), ("every", "every", 1), ("seven", "seven", 1.04), ("and", "hands", 1.04), ("the", "fights", 1.03), ("but", "numbers", 1.03),
     ("so", "keep", 1), ("in", "head", 1.02), ("ten", "ten", 1.05), ("twentythree", "23", 1.05), ("thirty", "30", 1.05), ("fortytwo", "42", 1.05), ("fortytwo#2", "alone", 1), ("that", "row", 1), ("it#4", "flat", 1), ("nothing#3", "flat2", 1), ("nothing#4", "flat3", 1),
     ("and#3", "then", 1), ("everything#2", "white", .98), ("so#2", "small", 1.04), ("maybe#2", "only", 1.03), ("keep#2", "last", 1.04)]
cam = []
def mix(a, b, p):                                                                # a zoom that is even to the eye, round the point that stands still
    (x0, y0, k0), (x1, y1, k1) = a, b; k = k0 * (k1 / k0) ** p; q = p if abs(k1 / k0 - 1) < 1e-3 else (1 / k - 1 / k0) / (1 / k1 - 1 / k0)
    return (x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, k) if p < 1 else b
now = V["sheet"]; path = {0: now}; f = 0
for i, (a, v, creep) in enumerate(C):
    s, over = move(a); e = move(C[i + 1][0])[0] if i + 1 < len(C) else END; start = now
    E = K.EASE["soft"]
    for f in range(s, s + over + 1): 
        t = (f - s) / over; path[f] = mix(start, V[v], E(t))
        if v == "small" and t < 1: g = E(min(1, t / .5)); h = E(t); path[f] = tuple(a + (b - a) * h for a, b in zip(start[:2], V[v][:2])) + (start[2] * (V[v][2] / start[2]) ** g,)      # first out, then along the row back to its start
    now = V[v]
    if creep != 1:
        x, y, k = V[v]
        for f in range(s + over + 1, e + 1): t = (f - s - over) / max(1, e - s - over); path[f] = now = (x, y, k * creep ** t)
last = None; L = sorted(path)
cam.append({"at": "start", "zoom": path[0][2], "on": list(path[0][:2]), "over": 0, "ease": "line"}); prev = path[0]
for f in range(1, END):
    if f in path and path[f] != prev: x, y, k = path[f]; cam.append({"at": name(f - 1), "zoom": k, "on": [x, y], "over": 1, "ease": "line"}); prev = path[f]
cam += [{"at": a, "do": "shake", "power": p} for a, p in (("fights", 26), ("back", 34), ("everything#2+7", 18), ("passed+4", 16))]
hx = V["hands"]
def g(key, n, lag=0): f, over = move(key); return [name(f + lag), over, n, "soft"]
note = {"struck": struck, "struck_gone": name(move("that")[0] + 2), "k30": k30, "k42": k42, "k42g": kg, "fall": "it-9", "printed": printed, "hinge": ["fold+1", "fold#2+1"], "row": name(move("that")[0] + 4), "speck": "small", "flood": name(move("everything#2")[0] + 2),
        "grow": [["fold+1", 9, 1, "soft"], ["fold#2+1", 9, 2, "soft"], ["again#2+1", 9, 3, "back"], ["doubles", 8, 4, "back"], ["everything", 8, 5, "back"], ["before", 8, 6, "back"], ["seven", 8, 7, "back"], ["keep", 7, 8, "back"], ["folding+3", 12, 9, "soft"], g("ten", 10),
                 g("twentythree", 23), g("thirty", 30), g("fortytwo", 41), ["passed-1", 12, 42, "soft"]],
        "spring": [["hands", "press"], ["fights-1", "jump"], ["back-1", "jump"]], "hands": {"px": 800 / (K.ink("HANDS", F, -.01)[2] - K.ink("HANDS", F, -.01)[0]) / hx[2], "y": hx[1] + (880 - 960) / hx[2]},
        "burst": {"y": V["white"][1], "px": 900 / (K.ink("EVERYTHING.", F, -.01)[2] - K.ink("EVERYTHING.", F, -.01)[0]) / V["white"][2], "step": 218 / V["white"][2]}}
au = os.path.relpath(os.path.join(here, "..", times["audio"]) if os.path.exists(os.path.join(here, "..", times["audio"])) else times["audio"], here).replace(os.sep, "/"); assert os.path.exists(os.path.join(here, au)), au
json.dump({**times, "audio": au}, open(os.path.join(here, "times here.json"), "w", encoding="utf-8"))
score = {"title": "Forty-two folds, one journey", "times": "times here.json", "code": "world.py", "look": {"font": F, "case": "upper", "colours": {"paper": "#F6F2EA", "ink": "#14141C", "red": "#F0482A", "accent": "#F0482A", "night": "#14141C", "ground": "#B32C14", "line": "#A79F8E"}, "ground": "red", "zone": [-1e18, 0, 1e18, 1920]},
         "screens": [{"paint": "world", "note": note, "lines": lines, "acts": acts, "marks": marks, "camera": cam}]}
json.dump(score, open(os.path.join(here, "score.json"), "w", encoding="utf-8"), indent=0); print(len(lines), "lines,", len(cam), "camera steps")
