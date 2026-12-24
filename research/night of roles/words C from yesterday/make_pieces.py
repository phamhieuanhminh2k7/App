# turns yesterday's page of drawing code (remake/hero/moves.py) into pieces with settings (stage.json). Run once: python make_pieces.py
import os
H = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H, "../../kinds by skill/words on screen/remake/hero/moves.py"), encoding="utf-8").read()
def rep(a, b, count=1):
    global src
    n = src.count(a); assert n == count, (a, n); src = src.replace(a, b)
# the head: settings instead of fixed words
head = src[:src.index("clamp, soft, out =")]
rep(head, '''# pieces of yesterday's page, with settings in stage.json: every moment is "A(name)" = the frame of the word an agent chose
import json, math, os, re, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_r = HERE
while not os.path.isfile(os.path.join(_r, "research/kinds by skill/words on screen/tool/paints.py")): _r = os.path.dirname(_r)
_s = importlib.util.spec_from_file_location("ready", os.path.join(_r, "research/kinds by skill/words on screen/tool/paints.py")); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
clean = lambda t: re.sub(r"[^\\w]", "", t.lower())
TIMES = json.load(open(os.path.join(_r, "research/kinds by skill/words on screen/remake/times.json"), encoding="utf-8"))["words"]
WORDS = [(clean(v["w"]), round(v["s"] * 30), round(v["e"] * 30)) for v in TIMES]
ST = json.load(open(os.path.join(HERE, "stage.json"), encoding="utf-8"))
AN, LB = ST["anchors"], ST.get("labels", {})
def A(name, off=0):
    i = AN.get(name)
    return 10 ** 6 if i is None else WORDS[i][1] + off
''')
rep('BLUE, DEEP, NIGHT, PAPER, INK, SUN, EDGE, LINE = "#1E37D8", "#14259A", "#0D0F1C", "#F2EEE6", "#12131A", "#FFD23F", "#DDD5C3", "#A39B88"',
    'BLUE, DEEP, NIGHT, PAPER, INK, SUN, EDGE, LINE = [ST.get("palette", {}).get(k, d) for k, d in zip("blue deep night paper ink sun edge line".split(), ["#1E37D8", "#14259A", "#0D0F1C", "#F2EEE6", "#12131A", "#FFD23F", "#DDD5C3", "#A39B88"])]')
a = src.index("# ---------- moments ----------"); b = src.index("def n_of(f):")
rep(src[a:b], '''# ---------- moments ----------
FI = [i for i in AN.get("folds", []) if i is not None]
SPOKEN = {"two", "four", "eight", "sixteen"}
FOLDS = [WORDS[i][1] + (-9 if WORDS[i][0] in SPOKEN else 2 if WORDS[i][0] == "everything" else 1 if WORDS[i][0] == "before" else -6 if WORDS[i][0] == "seven" else -2) for i in FI]
FACES = ["paper"] + [(TIMES[i]["w"].strip(".,:;").lower() if WORDS[i][0] in SPOKEN else str(2 ** (n + 1))) for n, i in enumerate(FI)]
OVER = max(5, min(10, min([b - a for a, b in zip(FOLDS, FOLDS[1:])] or [11]) - 1))
SIDE = A("side", -7)
S8, S9, S10 = A("swing1", 4), A("swing2", -1), A("swing3", -11)
TEN = S10 + 10
R23, T23 = A("grow1", -1), A("grow2", -1)
R30 = A("space", -1); R42 = A("climb", -1); P42 = A("arrive", -2)
DIVE = A("dive", -1)
FLAT = A("fall_flat", -1)
ALL = A("explode", -6)
SMALL = max(A("explode", 21), A("shrink", -10)); NEAR = A("near", -2); LAST = A("last", -1)
NEAREND = A("near_end", 4)

''')
# the camera and the growing
rep('(R30, w("thirty") + 14, 30), (R42', '(R30, A("space", 14), 30), (R42')
rep('(R30 + 3, w("thirty") + 18, 30)', '(R30 + 3, A("space", 18), 30)')
rep('(R30, w("thirty") + 14, 570)', '(R30, A("space", 14), 570)')
rep('show = out((f - w("hand") + 6) / 8) if names[0] == "HAND" else 1', 'show = out((f - A("tower_show") + 6) / 8) if names[0] == "HAND" else 1')
rep('if v == 10 and f < w("hand") - 6: continue', 'if v == 10 and f < A("tower_show", -6): continue')
rep('[(22.98, 780, 420, ["TALLEST", "BUILDING"]), (16.3, 780, 820, ["HOUSE"]), (14.05, 780, 350, ["YOU"]), (10, 780, 350, ["HAND"])]',
    '[t for t in [(22.98, 780, 420, ["TALLEST", "BUILDING"]), (16.3, 780, 820, ["HOUSE"]), (14.05, 780, 350, ["YOU"]), (10, 780, 350, ["HAND"])] if " ".join(t[3]) in LB.get("towers", [])]')
rep('k.line(foot + 14, my, mx - 112, my, 6, SUN, part=out((f - w("moon") + 3) / 7), round=False) if f > w("moon") - 3 else None', 'k.line(foot + 14, my, mx - 112, my, 6, SUN, part=out((f - A("moon_line") + 3) / 7), round=False) if f > A("moon_line", -3) else None')
rep('pulse = 1 + .16 * math.exp(-max(0, f - (T23 + 8 if f < R30 else w("thirty") + 14 if f < R42 else P42 + 8)) / 3)', 'pulse = 1 + .16 * math.exp(-max(0, f - (T23 + 8 if f < R30 else A("space", 14) if f < R42 else P42 + 8)) / 3)')
rep('k.text("FOLD", x, ly - 122, 62, INK', 'k.text(LB.get("column", "FOLD"), x, ly - 122, 62, INK')
# HANDS
rep('a = w("hands") - 5\n    if f < a: return\n    K = P.tool(k); name = k.look["font"]; W_ = "HANDS"', 'a = A("press", -5)\n    if f < a: return\n    K = P.tool(k); name = k.look["font"]; W_ = LB.get("presser", "HANDS")')
rep('up_, go = w("up") + 2, w("back") - 1', 'up_, go = A("limp", 2), A("throw", -1)')
rep('side = [-1, -1, .35, 1, 1][i]; far = [1.0, .55, .3, .6, 1.0][i]', 'side = [-1, -1, .35, 1, 1, 1, 1, 1, 1, 1][i]; far = [1.0, .55, .3, .6, 1.0, .5, .5, .5, .5, .5][i]')
rep('A = K.ink(ch, name, 0); X = x + (cx / 200 + (A[0] + A[2]) / 2', 'I = K.ink(ch, name, 0); X = x + (cx / 200 + (I[0] + I[2]) / 2')
# fast windows
a = src.index("def fast():"); b = src.index("FAST = fast()")
rep(src[a:b], '''def fast():
    """from, to, how many moments are laid over each other in one picture (the blur is made here: the words of the voice stay sharp)"""
    a = A("press", -5); b = A("throw", -1); n4 = NEAREND
    W = [(A("flat", -2), A("flat_until", 7), 10), (A("open", -1), A("open", 8), 10), (A("finger_in", -4), A("finger_in", 6), 12), (A("finger_out", -3), A("finger_out", 8), 12), (a, a + 6, 14), (b, b + 20, 12), (A("row", -3), S8, 8),
         (S8, TEN + 8, 10), (A("tower_show", -6), A("tower_show", 3), 12), (R23, T23 - 4, 32), (T23, T23 + 11, 20), (R30, A("space", 19), 20), (R42, P42 + 17, 16), (DIVE, DIVE + 5, 24), (FLAT, FLAT + 9, 16), (SMALL, SMALL + 12, 32), (NEAR, n4, 6), (LAST, LAST + 20, 8)]
    return [t for t in W if t[0] < 10 ** 5 and t[1] < 10 ** 5]
''')
# the sheet and the folds
rep('k.fill(BLUE); a, b = w("it") - 2, w("is") + 6; c, d = w("now") - 1, w("now") + 7', 'k.fill(BLUE); a, b = A("flat", -2), A("flat_until", 6); c, d = A("open", -1), A("open", 7)')
rep('beat = 1 + .05 * math.exp(-(f - w("paper") + 1) / 3) if f >= w("paper") - 1 else 1', 'beat = 1 + .05 * math.exp(-(f - A("beat") + 1) / 3) if f >= A("beat", -1) else 1')
rep('if f >= w("tenth") - 2 and f < c + 3:', 'if f >= A("measure", -2) and f < c + 3:')
rep('q = out((f - w("tenth") + 2) / 8) * 1.0', 'q = out((f - A("measure") + 2) / 8) * 1.0')
rep('P.letters_on(k, "PAPER", place, W_, H_, INK)', 'P.letters_on(k, LB.get("print", "PAPER"), place, W_, H_, INK)')
rep('k.fill(BLUE); H1, H2 = w("and") - 3, w("and") + 7; m = (SIDE, SIDE + 11)', 'k.fill(BLUE); H1, H2 = A("finger_out", -3), A("finger_out", 7); m = (SIDE, SIDE + 11)')
rep('q = clamp((f - w("a", 4) + 4) / 9)', 'q = clamp((f - A("finger_in") + 4) / 9)')
rep('k.text("FINGER", X + 520', 'k.text(LB.get("beside", "FINGER"), X + 520')
rep('a, hit, back = w("hands"), w("fights"), w("back") - 1; sq = 1.0', 'a, hit, back = A("press"), A("crouch"), A("throw", -1); sq = 1.0')
rep('(.07 if f < w("up") + 2 else 0)', '(.07 if f < A("limp", 2) else 0)')
rep('th = clamp((f - w("thick") + 3) / 5)', 'th = clamp((f - A("side") + 3) / 5)')
rep('label="THICK" if th > 0 else None', 'label=LB.get("side", "THICK") if th > 0 else None')
rep('label="FOLD 7", small=None, big=172)\n        if f < back + 22', 'label=LB.get("block", "FOLD 7"), small=None, big=172)\n        if f < back + 22')
rep('r0 = w("numbers") - 3', 'r0 = A("row", -3)')
rep('k.text("×2", X, 1345', 'k.text(LB.get("symbol", "×2"), X, 1345')
rep('; X = lambda i: 1200 + i * 250 - (f - w("numbers") + 3) * 34\n', '\n')
rep('t0 = w("that") - 2\n        if f < t0', 't0 = A("number_off", -2)\n        if f < t0')
rep('A = [w("what"), w("doubling") + 1, w("doubling") + 7, w("does") + 1, w("does") + 7, w("does") + 12]; m = sum(f >= a for a in A)', 'C = [A("crease1"), A("crease2", 1), A("crease2", 7), A("crease3", 1), A("crease3", 7), A("crease3", 12)]; m = sum(f >= a for a in C)')
rep('q = out((f - A[i]) / 5)', 'q = out((f - C[i]) / 5)')
rep('k.text("42", 540, 610, 190 * 4.55, INK)', 'k.text(LB.get("big_number", "42"), 540, 610, 190 * 4.55, INK)')
rep('D = [w("nothing", 2), w("nothing", 3), w("nothing", 4)]', 'D = [A("double1"), A("double2"), A("double3")]')
rep('a = w("everything", 2)\n            if f >= a', 'a = A("explode")\n            if f >= a')
rep('(SMALL, SMALL + 11, math.log2(.16)), (NEAR, w("fold", 4) + 4, 0)); by = tr(f, 960, (SMALL, SMALL + 11, 905), (NEAR, w("fold", 4) + 4, 1040)); a, b = w("maybe") - 1, w("not", 3) - 1',
    '(SMALL, SMALL + 11, math.log2(.16)), (NEAR, NEAREND, 0)); by = tr(f, 960, (SMALL, SMALL + 11, 905), (NEAR, NEAREND, 1040)); a, b = A("tip", -1), A("stand", -1)')
rep('lift = tr(f, 1, (NEAR, w("fold", 4) + 4, 0))', 'lift = tr(f, 1, (NEAR, NEAREND, 0))')
rep('label="FOLD 7", small=None, big=172)\n        e = clamp', 'label=LB.get("block", "FOLD 7"), small=None, big=172)\n        e = clamp')
rep('def everything(k, x, y, z, a=1.0): k.text("EVERY", x, y - 195 * z, 400 * z, INK, alpha=a); k.text("THING", x, y + 195 * z, 400 * z, BLUE, alpha=a)',
    'def everything(k, x, y, z, a=1.0):\n    one, two = LB.get("big", ["EVERY", "THING"]); k.text(one, x, y - 195 * z, 400 * z, INK, alpha=a); k.text(two, x, y + 195 * z, 400 * z, BLUE, alpha=a)')
assert 'w("' not in src, [l for l in src.split("\n") if 'w("' in l]
open(os.path.join(H, "pieces.py"), "w", encoding="utf-8", newline="\n").write(src)
print("pieces.py written", len(src))
