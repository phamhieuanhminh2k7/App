# pieces of yesterday's page, with settings in stage.json: every moment is "A(name)" = the frame of the word an agent chose
import json, math, os, re, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_r = HERE
while not os.path.isfile(os.path.join(_r, "research/kinds by skill/words on screen/tool/paints.py")): _r = os.path.dirname(_r)
_s = importlib.util.spec_from_file_location("ready", os.path.join(_r, "research/kinds by skill/words on screen/tool/paints.py")); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
clean = lambda t: re.sub(r"[^\w]", "", t.lower())
TIMES = json.load(open(os.path.join(_r, "research/kinds by skill/words on screen/remake/times.json"), encoding="utf-8"))["words"]
WORDS = [(clean(v["w"]), round(v["s"] * 30), round(v["e"] * 30)) for v in TIMES]
ST = json.load(open(os.path.join(HERE, "stage.json"), encoding="utf-8"))
AN, LB = ST["anchors"], ST.get("labels", {})
def A(name, off=0):
    i = AN.get(name)
    return 10 ** 6 if i is None else WORDS[i][1] + off
clamp, soft, out = P.clamp, P.soft, P.out
hard = lambda t: 1 - (1 - clamp(t)) ** 5
line = clamp
def tr(f, first, *steps):
    """a value over time: first, then (from frame, to frame, new value, way)"""
    v = first
    for s in steps:
        a, b, to, how = (*s, soft)[:4]
        if f >= a: v += (to - v) * how((f - a) / max(1, b - a))
    return v
BLUE, DEEP, NIGHT, PAPER, INK, SUN, EDGE, LINE = [ST.get("palette", {}).get(k, d) for k, d in zip("blue deep night paper ink sun edge line".split(), ["#1E37D8", "#14259A", "#0D0F1C", "#F2EEE6", "#12131A", "#FFD23F", "#DDD5C3", "#A39B88"])]
class Shim:                                                                    # lets a ready paint be called with plain frames
    def __init__(s, note): s.q = {"note": note}
    def at(s, m): return m

# ---------- moments ----------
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

def n_of(f):                                                                   # how often it is folded
    return tr(f, 10, (R23, T23 - 7, 22, lambda t: soft(t)), (T23, T23 + 8, 23, out), (R30, A("space", 14), 30), (R42, P42 - 5, 41), (P42, P42 + 8, 42, out))
def c_of(f):                                                                   # how far the camera has gone back
    return tr(f, 10, (R23 + 1, T23 - 5, 22, lambda t: soft(t)), (T23, T23 + 10, 23), (R30 + 3, A("space", 18), 30), (R42 + 3, P42 - 3, 41), (P42 + 1, P42 + 16, 42))

# ---------- the block from the side ----------
def ruled(k, x0, y0, wd, T, gap, alpha=1.0, M=None):
    if gap < 3: return
    y = y0 + T - gap
    while y > y0 + 3: k.line(x0, y, x0 + wd, y, 2.6, LINE, alpha=alpha, round=False, M=M); y -= gap
def block(k, x, base, wd, T, d=0.0, label=None, small="FOLD", face=None, gap=11, la=1.0, turn=0, big=None):
    """x the middle, base the lower edge, T the thickness we see, d the depth of the top face"""
    import numpy as np
    K = P.tool(k); M = K.T(x, base) @ K.R(turn); keep = k.M; k.M = keep @ M
    k.rect(0, 8, wd * .98, 22, "#000000", alpha=.28, round=11); k.rect(0, -T / 2, wd, T, EDGE); ruled(k, -wd / 2, -T, wd, T, gap, la)
    if d > 1:
        q = .10 * clamp(1 - d / 500) * wd / 2; pts = [(-wd / 2 + q, -T - d), (wd / 2 - q, -T - d), (wd / 2, -T), (-wd / 2, -T)]; P.poly(k, pts, PAPER)
        if face:
            pl = lambda u, v: ((-wd / 2 + u * wd) * (1 - q / (wd / 2) * (1 - v)), -T - d + v * d); P.letters_on(k, face, pl, wd, 537 * wd / 760, INK)
    if label:
        px = big or min(T * .62, wd * .62)
        if small and T > 700: k.text(small, 0, -T + LAB - 122, 62, INK); k.text(label, 0, -T + LAB, min(190, wd * .75), INK)
        elif small: k.text(small, 0, -T + T * .5 - px * .62, px * .34, INK); k.text(label, 0, -T * .5 + px * .2, px, INK)
        else: k.text(label, 0, -T / 2, px, INK)
    k.M = keep
def swing(k, f, a, over, x, base, wd, T, wd2, T2, was, now):
    """the right half of the block swings over the left half: half as wide, twice as thick; then we see its broader side"""
    p = clamp((f - a) / over); K = P.tool(k)
    if p >= 1:
        q = out((f - a - over) / 7); z = T2 / (2 * T); b = 1 + .07 * math.sin(math.pi * clamp((f - a - over) / 6)); block(k, x, base, (wd / 2 * z + (wd2 - wd / 2 * z) * q) * b, T2 * (2 - b), label=now); return
    z = 1 + (T2 / (2 * T) - 1) * soft(p); ww, t = wd * z, T * z; sh = ww / 4 * soft(p); keep = k.M; k.M = keep @ K.T(x + sh, base); g = -180 * (soft(p) * .4 + p ** 2.2 * .6)
    k.rect(-ww / 4, 8, ww / 2, 22, "#000000", alpha=.28, round=11); k.rect(-ww / 4, -t / 2, ww / 2, t, EDGE); ruled(k, -ww / 2, -t, ww / 2, t, 11)
    k.M = k.M @ K.T(0, -t) @ K.R(g) @ K.T(0, t); k.rect(ww / 4, -t / 2, ww / 2, t, EDGE); ruled(k, 0, -t, ww / 2, t, 11); k.line(0, -t, 0, 0, 3, LINE, round=False)
    k.M = keep

# ---------- the world: yellow, at true scale, everything stands at the foot of the column ----------
def tower(k, foot, base, s, h, wd, names):
    x = foot + 40 * s; W_, H_ = wd * s, h * s
    if H_ < 4 or x > 1080: return
    k.rect(x + W_ / 2, base - H_ / 2, W_, H_, SUN)
    n = len(names); K = P.tool(k)
    for i, t in enumerate(names):
        l, tp, r, b = K.ink(t, k.look["font"], -.01); px = min(H_ * .9 / (r - l), W_ / n * .84 / (b - tp)); k.text(t, x + W_ * (i + .5) / n, base - H_ / 2, px, INK, turn=-90) if px > 14 else None
STARS = [((i * 397 + 61) % 1080, (i * 733 + 140) % 1900, 2.2 + (i * 7) % 4) for i in range(46)]
def world(k, f):
    keep = k.M; _world(k, f); k.M = keep                                      # the dive is for the picture, not for the words
def _world(k, f):
    n, c = n_of(f), c_of(f); up = lambda v: 2.0 ** (v - c)
    H = tr(f, 780, (R30, A("space", 14), 570), (R42, P42, 780)); base = 1060; x, wd = 270, 250; foot = x + wd / 2
    sky = base - H * up(29.90); R = H * up(35.891); air = H * up(29.9)       # the radius of the Earth, 100 km of air
    dive = tr(f, 0, (DIVE, DIVE + 5, 1)); K = P.tool(k)
    if dive > 0:                                                              # into the number on the column
        top = base - H; ly = top + LAB; z = 4.55 ** dive; k.M = k.M @ K.T(x + (540 - x) * dive, ly + (610 - ly) * dive) @ K.S(z) @ K.T(-x, -ly)
    if dive < 1:
        k.fill(NIGHT if c > 24 else BLUE)
        a = clamp((c - 30.5) / 3)
        for u, v, r in STARS: k.circle(u, v, r, PAPER, .75 * a)
        r = max(R, 46)                                                         # the Earth is kept visible: from 38 folds on it would be a point
        if r + air > 9000: k.rect(540, sky + 3000, 1300, 6000, BLUE) if sky > -10 else k.fill(BLUE)
        else: k.circle(x, base + r, r + max(air, 5), "#4A64FF"); k.circle(x, base + r, r, BLUE)
        g = clamp((c - 10.6) / 3)
        if r + air > 9000: k.rect(540, base + 700, 1300, 1400, DEEP, alpha=g)
        else: k.circle(x, base + r, r - 3, DEEP, alpha=clamp((R - 400) / 3000))
        if f < R30 + 30:
            for v, h, ww, names in [t for t in [(22.98, 780, 420, ["TALLEST", "BUILDING"]), (16.3, 780, 820, ["HOUSE"]), (14.05, 780, 350, ["YOU"]), (10, 780, 350, ["HAND"])] if " ".join(t[3]) in LB.get("towers", [])]:
                show = out((f - A("tower_show") + 6) / 8) if names[0] == "HAND" else 1
                if v == 10 and f < A("tower_show", -6): continue
                if v > 10 and f < R23: continue
                tower(k, foot + (1 - show) * 700, base, up(v), h, ww, names)
        my = base - H * up(math.log2(384400e6 / .1)); mx = 690
        if my > -200 and f > R42: k.circle(mx, my, 92, SUN); k.circle(mx - 30, my - 22, 17, "#E0B52C"); k.circle(mx + 34, my + 14, 24, "#E0B52C"); k.circle(mx - 10, my + 46, 12, "#E0B52C"); k.line(foot + 14, my, mx - 112, my, 6, SUN, part=out((f - A("moon_line") + 3) / 7), round=False) if f > A("moon_line", -3) else None
    T = H * 2.0 ** (n - c); v = abs(n_of(f + 1) - n_of(f - 1)) / 2; frac = c - math.floor(c); gap = 22 * 2.0 ** -frac
    k.rect(x, base - T / 2, wd, T, EDGE); la = clamp(1 - v * 5) * (1 - dive)
    if la > 0 and T < 6000: ruled(k, x - wd / 2, base - T, wd, T, 11, la)
    if v * 5 > .15 and dive == 0:                                              # in the rush: broad bands run down the column
        gg = 130 * 2.0 ** -frac; j = 0
        while gg * (j + 1) < min(T, 2000): k.rect(x, base - gg * (j + .5), wd, gg * .5, LINE, alpha=.55 * clamp(v * 5 - .15)); j += 1
    k.rect(x, max(-100, base - T) + 7, wd + 26, 14, PAPER) if dive == 0 else None
    ly = base - H + LAB; pulse = 1 + .16 * math.exp(-max(0, f - (T23 + 8 if f < R30 else A("space", 14) if f < R42 else P42 + 8)) / 3) if f > T23 + 8 else 1
    k.rect(x, ly - 22, wd, 250, EDGE) if v * 5 > .15 else None
    k.text(LB.get("column", "FOLD"), x, ly - 122, 62, INK, alpha=1 - clamp(dive * 3)); k.text(f"{int(n_of(math.floor(f)) + 1e-6)}", x, ly, 190 * pulse, INK)
LAB = 215

# ---------- the word HANDS: lands, presses, goes limp, is thrown out ----------
def hands(k, f, x, top):
    a = A("press", -5)
    if f < a: return
    K = P.tool(k); name = k.look["font"]; W_ = LB.get("presser", "HANDS"); px = 325; xs, _ = K.places(W_, name, -.01); l, t, r, b = K.ink(W_, name, -.01); up_, go = A("limp", 2), A("throw", -1)
    drop = clamp((f - a) / 5); y0 = top - (b - t) * px / 2 + 8 - (1 - drop ** 2) * 700
    for i, (ch, cx) in enumerate(zip(W_, xs)):
        I = K.ink(ch, name, 0); X = x + (cx / 200 + (I[0] + I[2]) / 2 - (l + r) / 2) * px; g = 0; Y = y0
        if a + 5 <= f < up_: q = (f - a - 5) / 8; X += 5 * math.sin(f * 2.3 + i); Y += 4 * math.cos(f * 2.9 + i)
        side = [-1, -1, .35, 1, 1, 1, 1, 1, 1, 1][i]; far = [1.0, .55, .3, .6, 1.0, .5, .5, .5, .5, .5][i]
        q = clamp((f - up_ - abs(i - 2)) / 11); s = P.into(q) * .55 + soft(q) * .45; g += side * far * 62 * s; X += side * far * 62 * s; Y += (far * 150 - 10) * s if far > .5 else 26 * s
        if f >= go: u = f - go; X += side * far * 26 * u; Y += -88 * u + 1.7 * u * u; g += side * (14 + 6 * i) * u
        if Y > -400: k.text(ch, X, Y, px, SUN, turn=g)

# ---------- everything in order ----------
def fast():
    """from, to, how many moments are laid over each other in one picture (the blur is made here: the words of the voice stay sharp)"""
    a = A("press", -5); b = A("throw", -1); n4 = NEAREND
    W = [(A("flat", -2), A("flat_until", 7), 10), (A("open", -1), A("open", 8), 10), (A("finger_in", -4), A("finger_in", 6), 12), (A("finger_out", -3), A("finger_out", 8), 12), (a, a + 6, 14), (b, b + 20, 12), (A("row", -3), S8, 8),
         (S8, TEN + 8, 10), (A("tower_show", -6), A("tower_show", 3), 12), (R23, T23 - 4, 32), (T23, T23 + 11, 20), (R30, A("space", 19), 20), (R42, P42 + 17, 16), (DIVE, DIVE + 5, 24), (FLAT, FLAT + 9, 16), (SMALL, SMALL + 12, 32), (NEAR, n4, 6), (LAST, LAST + 20, 8)]
    return [t for t in W if t[0] < 10 ** 5 and t[1] < 10 ** 5]
FAST = fast()
def hero(k, f, s):
    n = max([m for a, b, m in FAST if a <= f <= b] or [1])
    if n == 1: return _hero(k, f, s)
    total = 0
    for j in range(n): _hero(k, f + .5 * j / n, s); total = total + k.a
    k.a[:] = total / n
def _hero(k, f, s):
    K = P.tool(k)
    if f < SIDE:                                                               # the sheet, and the seven folds
        k.fill(BLUE); a, b = A("flat", -2), A("flat_until", 6); c, d = A("open", -1), A("open", 7)
        tip = tr(f, 0, (a, b, 1), (c, d, 0)); z = tr(f, 1.6, (c, d, 1)); y = tr(f, 880, (c, d, 700)); beat = 1 + .05 * math.exp(-(f - A("beat") + 1) / 3) if f >= A("beat", -1) else 1
        if tip < .001:
            keep = k.M; k.M = k.M @ K.T(540, y) @ K.S(z * beat) @ K.T(-540, -700)
            P.fold_sheet(k, f, Shim({"faces": [[FACES[0], 0]] + [[t, m] for t, m in zip(FACES[1:], FOLDS)], "x": 540, "y": 700, "box": [760, 800], "over": OVER, "zoom": 8, "paper": PAPER, "edge": EDGE, "line": LINE, "ink": INK, "least": 5})); k.M = keep; return
        g = math.pi / 2 * tip; W_, H_ = 566 * z, 800 * z; D = 3400
        def place(u, v): q = (v - .5) * H_; m = D / (D + q * math.sin(g)); return 540 + (u - .5) * W_ * m, y + q * math.cos(g) * m
        mm = 5; th = max(mm, 0); P.poly(k, [place(0, 1), place(1, 1), (place(1, 1)[0], place(1, 1)[1] + th), (place(0, 1)[0], place(0, 1)[1] + th)], PAPER if tip > .98 else EDGE)
        if tip < .995: P.poly(k, [place(0, 0), place(1, 0), place(1, 1), place(0, 1)], P.mix(k, PAPER, "#000000", .22 * math.sin(g) * (1 - tip ** 6))); P.letters_on(k, LB.get("print", "PAPER"), place, W_, H_, INK)
        else: k.rect(540, y + 2, W_, mm, PAPER)
        if f >= A("measure", -2) and f < c + 3:                                    # two arrows pinch the hairline
            q = out((f - A("measure") + 2) / 8) * 1.0; al = 1 - clamp((f - c) / 3); k.arrow(540, y - 300 + 60 * q, 540, y - 26, 16, SUN, q, al); k.arrow(540, y + 300 - 60 * q, 540, y + 30, 16, SUN, q, al)
        return
    if f < S8:                                                                 # the block and the hands
        k.fill(BLUE); H1, H2 = A("finger_out", -3), A("finger_out", 7); m = (SIDE, SIDE + 11)
        wd = tr(f, 760, (*m, 860), (H1, H2, 620)); T = tr(f, 230, (*m, 419), (H1, H2, 302)); d = tr(f, 537, (*m, 70), (H1, H2, 100), (S8 - 9, S8, 0)); base = tr(f, 1084, (*m, 800), (H1, H2, 1180), (S8 - 9, S8, 1060))
        q = clamp((f - A("finger_in") + 4) / 9); go = clamp((f - H1) / 7)
        if q > 0 and go < 1: X = 170 + (1 - out(q)) * 1000 + 1100 * P.into(go); k.rect(X + 700, 1210, 1400, 419, SUN, round=205); k.rect(X + 135, 1130, 190, 150, "#FFE795", round=70); k.text(LB.get("beside", "FINGER"), X + 520, 1225, 250, INK)
        a, hit, back = A("press"), A("crouch"), A("throw", -1); sq = 1.0
        if f >= a: sq = 1 - .30 * math.exp(-(f - a) / 5) * math.cos((f - a) * .55) - (.07 if f < A("limp", 2) else 0)
        if f >= hit - 1: sq = tr(f, 1, (hit - 1, back - 1, .55), (back, back + 3, 1.75, out), (back + 3, back + 9, .86), (back + 9, back + 14, 1.05), (back + 14, back + 18, 1))
        jump = 170 * math.sin(math.pi * clamp((f - back) / 9)) if f > back else 0; wd *= 1 + (1 - sq) * .22; T *= sq; d *= min(1, 1 / max(sq, .5)); base -= jump
        th = clamp((f - A("side") + 3) / 5); lab = None
        shake = 9 * math.sin(f * 2.4) if hit - 1 <= f < back else 0
        if f < H1: block(k, 540, base, wd, T, d, face="128" if d > 90 else None, label=LB.get("side", "THICK") if th > 0 else None, small=None, big=340 * (.6 + .4 * P.back(th))) 
        else: block(k, 540 + shake, base, wd, T, d, label=LB.get("block", "FOLD 7"), small=None, big=172)
        if f < back + 22: hands(k, f, 540, base - T - d * .55 + (jump if f > back else 0))
        r0 = A("row", -3)
        if f >= r0:                                                             # numbers never get tired
            for i in range(60):
                X = 1200 + i * 250 - (f - r0) * 34
                if -200 < X < 1300: k.text(LB.get("symbol", "×2"), X, 1345, 190, SUN, alpha=clamp((S8 - f) / 6))
        return
    if f < R23:
        k.fill(BLUE)
        x = tr(f, 540, (TEN - 3, TEN + 7, 270))
        if f < S9: swing(k, f, S8, 10, x, 1060, 620, 302, 420, 470, "7", "8")
        elif f < S10: swing(k, f, S9, 10, x, 1060, 420, 470, 330, 620, "8", "9")
        elif f < TEN + 8: swing(k, f, S10, 10, x, 1060, 330, 620, 250, 780, "9", "10")
        else: world(k, f)
        return
    if f < DIVE + 5: world(k, f); return
    if f < FLAT:                                                               # the paper is the ground: the number, then the creases
        k.fill(EDGE if 0 else P.mix(k, EDGE, PAPER, clamp((f - DIVE - 5) / 8))); t0 = A("number_off", -2)
        if f < t0: k.text(LB.get("big_number", "42"), 540, 610, 190 * 4.55, INK)
        C = [A("crease1"), A("crease2", 1), A("crease2", 7), A("crease3", 1), A("crease3", 7), A("crease3", 12)]; m = sum(f >= a for a in C)
        for i in range(m):
            q = out((f - C[i]) / 5); up = i % 2 == 0; N = 2 ** (i // 2)
            for j in range(N):
                v = (j + .5) / N; k.line(0, 1920 * v, 1080, 1920 * v, 12 - i * 1.2, "#B9AE95", q, round=False) if up else k.line(1080 * v, 0, 1080 * v, 1920, 12 - i * 1.2, "#B9AE95", q, round=False)
        return
    if f < SMALL:                                                         # nothing, nothing, nothing ... everything
        k.fill(BLUE); y = 1130; D = [A("double1"), A("double2"), A("double3")]; q = soft((f - FLAT) / 9); h = 4.0
        for a in D: h += h * out((f - a) / 4) if f >= a else 0
        if f < FLAT + 9: H_ = 1920 * (1 - q) + 4 * q; Y = 960 + (y - 960) * q; k.rect(540, Y, 1080 - 180 * q, H_, PAPER); return
        if f < ALL: k.rect(540, y, 900, h, PAPER); return
        if f < SMALL:
            h *= 2 ** min(7, (f - ALL) * 1.15); g = clamp((h - 200) / 1200); k.rect(540, y + (960 - y) * g, 900 + 180 * clamp((h - 60) / 300), h * 1.02, PAPER)
            a = A("explode")
            if f >= a: z = 1 + .13 * math.exp(-(f - a) / 2.5) + .0009 * (f - a); shake = 14 * math.exp(-(f - a) / 4); everything(k, 540 + shake * math.sin(f * 2.4), 864 + shake * math.cos(f * 3.1), z)
            return
    # the whole picture shrinks into the small block of fold seven
    k.fill(BLUE); z = 2.0 ** tr(f, 4.6, (SMALL, SMALL + 11, math.log2(.16)), (NEAR, NEAREND, 0)); by = tr(f, 960, (SMALL, SMALL + 11, 905), (NEAR, NEAREND, 1040)); a, b = A("tip", -1), A("stand", -1)
    keep = k.M; lift = tr(f, 1, (NEAR, NEAREND, 0)); fold = f >= LAST
    pt = 0 if f < a else 27 * P.into((f - a) / max(4, b - a)) if f < b else tr(f, 27, (b, b + 6, -5, out), (b + 6, b + 11, 2), (b + 11, b + 15, 0))
    k.M = k.M @ K.T(540, by) @ K.S(z)
    if fold: swing(k, f, LAST, 12, 0, 151, 620, 302, 470, 500, "7", "8")
    else:
        q = math.radians(pt); fx = 310; k.M = k.M @ K.T(fx, 151) @ K.R(pt) @ K.T(-fx, -151); block(k, 0, 151, 620, 302, 100, label=LB.get("block", "FOLD 7"), small=None, big=172)
        e = clamp(math.log2(z) / 1.2 + .4) if f < SMALL + 11 else 0
        if e > 0: k.rect(0, 0, 620, 420, PAPER, alpha=e); k.M = k.M @ K.S(1 / 2 ** 4.6); everything(k, 0, -96, 1, e)
    k.M = keep
def everything(k, x, y, z, a=1.0):
    one, two = LB.get("big", ["EVERY", "THING"]); k.text(one, x, y - 195 * z, 400 * z, INK, alpha=a); k.text(two, x, y + 195 * z, 400 * z, BLUE, alpha=a)
