# writes score.json. A poster row: a text stretched to stand exactly in x0..x1, y0..y1. No frame numbers, only words.
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "..", "..", "tool"))
from kinetic import ink, places, plain
L0, R0, T0, B0 = 90, 950, 288, 1440
class S:
    def __init__(s, **k): s.q = {"lines": [], "acts": [], **k}; s.n = {}; s.now = {}
    def _name(s, w): p = plain(w); s.n[p] = s.n.get(p, 0) + 1; return p if s.n[p] == 1 else f"{p}#{s.n[p]}"
    def row(s, text, y0, y1, colour=None, how="cut", x0=L0, x1=R0, show=None, **k):
        """one giant line; the words of it move together"""
        opened = how == "open"; how = "cut" if opened else how; t = re.sub(r"[\[\]{}*]", "", text.upper()); l, a, r, b = ink(t, "impact", -.01); px = (x1 - x0) / (r - l); h = (b - a) * px; X, _ = places(t, "impact", -.01); at = 0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; ln = {"show" if show else "say": text, "size": round(px, 2), "xy": [cx, cy], "in": how, **k}
        if show: ln["at"] = show
        if colour: ln["colour"] = colour
        s.q["lines"].append(ln); names = []
        for w in t.split():
            wl, wt, wr, wb = ink(w, "impact", -.01); n = s._name(w); names.append(n)
            s.now[n] = dict(ox=X[at] * px / 200 - l * px + (wl + wr) / 2 * px - (r - l) * px / 2, oy=((wt + wb) / 2 - (a + b) / 2) * px, w=x1 - x0, h=h, cx=cx, cy=cy, dx=0, dy=0, bx=cx, by=cy); at += len(w) + 1
        if opened:                                                              # it opens out of a line, in 4 pictures, on its word
            m = (y0 + y1) / 2; s.to(names, "start-1", m - 20, m + 20, over=1, do="stretch", x0=x0, x1=x1); s.to(names, f"{names[0]}-1", y0, y1, 5, "hard")
        else: s.to(names, "start-1", y0, y1, over=1, do="stretch", x0=x0, x1=x1)
        return names
    def folded(s, text, tall, y1, at, colour=None):
        """a first line that stands tall while it is alone, and folds up when the next word comes"""
        n = s.row(text, T0, tall, colour); s.to(n, at, T0, y1, 5, "hard"); return n
    def to(s, names, at, y0, y1, over=6, ease="soft", do="move", x0=None, x1=None, **k):
        """from that moment the row stands in y0..y1 (and x0..x1)"""
        for n in [names] if isinstance(names, str) else names:
            v = s.now[n]; a0 = v["bx"] - v["w"] / 2 if x0 is None else x0; a1 = v["bx"] + v["w"] / 2 if x1 is None else x1; sx, sy = (a1 - a0) / v["w"], (y1 - y0) / v["h"]
            dx = (a0 + a1) / 2 - v["bx"] + v["ox"] * (sx - 1); dy = (y0 + y1) / 2 - v["by"] + v["oy"] * (sy - 1)
            s.q["acts"].append({"do": do, "of": n, "at": at, "over": over, "ease": ease, "sx": round(sx, 4), "sy": round(sy, 5), "dx": round(dx - v["dx"], 2), "dy": round(dy - v["dy"], 2), **k}); v["dx"], v["dy"] = dx, dy
    def small(s, text, y, px=120, colour=None, x=L0, right=False, how="cut", centre=False, show=None, **k):
        """a plain line, its left (or right) edge at x"""
        l, _, r, _ = ink(text.upper(), "impact", k.get("track", -.01)); w = (r - l) * px; ln = {"show" if show else "say": text, "size": px, "xy": [540 if centre else x - w / 2 if right else x + w / 2, y], "in": how, **k}
        if show: ln["at"] = show
        if colour: ln["colour"] = colour
        s.q["lines"].append(ln); return [s._name(w) for w in text.split()]
    def hidden(s, text): s.q["lines"].append({"say": text, "size": 100, "xy": [540, 864], "painted": True}); return s._name(text)
    def act(s, do, of, at, **k): s.q["acts"].append({"do": do, "of": of, "at": at, **k})
    def gone(s, names, at): s.act("fade", names, at, over=1)
    def count(s, a, b, form, y, h, at, until, over, colour="accent"): s.q["lines"].append({"row": "count", "id": "count", "from": a, "to": b, "format": form, "xy": [520, y], "w": 860, "h": h, "at": at, "until": until, "over": over, "colour": colour, "ease": "out"})
Z = []
def new(**k): x = S(**k); Z.append(x); return x
def half(k): return {"kind": "rect", "x": 540, "y": 480, "w": 1080, "h": 960, "colour": k, "in": "cut"}
NIGHT = dict(ground="night", text="paper")

# 1
s = new(); s.row("Take", T0, B0); s.to("take", "a-3", T0, 716, 6, "hard"); s.row("a sheet of", 740, 904); s.row("paper.", 928, B0, "accent", "open")
s.q["camera"] = [{"do": "punch", "at": "paper", "power": .05}]
# 2
s = new(enter={"how": "clear", "over": 4}); s.row("[paper.]", 928, B0, "accent"); s.to("paper", "nothing-3", 860, 869, 7, "in"); s.small("It is", 780, 120); s.small("nothing.", 780, 120, x=318); s.small("A tenth of a", 960, 120); s.small("millimetre.", 1090, 120)
s.q["shapes"] = [{"kind": "rect", "x": 520, "y": 864.5, "w": 860, "h": 9, "colour": "accent", "in": "cut", "at": "nothing+3"}]
# 3
s = new(enter="cut", ground="accent"); s.folded("Now", 910, 500, "fold-4"); s.row("fold it.", 524, 910, "accent")
s.q["shapes"] = [half("paper"), {"kind": "rect", "x": 540, "y": 1440, "w": 1080, "h": 961, "colour": "paper", "in": "cut", "back": False, "moves": [{"at": "it+4", "sy": 0.004, "dy": -480, "over": 6, "ease": "in", "colour": "#A89F8C"}, {"at": "it+10", "sy": 1, "dy": -480, "over": 6, "ease": "out", "colour": "shade"}]}]
# 4
s = new(enter="cut", ground="accent"); s.q["shapes"] = [half("shade")]; s.row("Two", T0, 920, "ink", "pop"); s.row("layers.", 1000, B0, "paper", "open")
# 5
s = new(enter="cut"); s.row("Fold", T0, 856); a = s.row("again.", 872, B0, "accent"); s.to("fold", "again+11", T0, 564, 5, "in"); s.to("again", "again+11", 580, 856, 5, "in")
r = [T0 + i * 292 for i in range(4)]; s.gone(["fold", "again"], "four-2")
for i in range(4): s.row("Four.", r[i], r[i] + 276, "ink" if i < 2 else "accent", show=None if i == 0 else "four-1")
s.q["camera"] = [{"do": "punch", "at": "four-2", "power": .06}]
# 6
s = new(enter="cut"); s.row("Again.", T0, B0, "accent"); s.to("again", "again+10", T0, 856, 6, "in"); s.gone("again", "eight-2")
for i in range(8): s.row("Eight.", T0 + i * 146, T0 + i * 146 + 130, "ink" if i < 4 else "accent", show=None if i == 0 else "eight-1")
s.q["camera"] = [{"do": "punch", "at": "eight-2", "power": .06}]
# 7
s = new(enter="cut"); s.folded("Every fold", 1100, 490, "doubles-5"); s.row("doubles", 512, 742, "accent"); s.to("doubles", "doubles+4", 512, 972, 6, "back"); s.row("everything", 994, 1200); s.row("before it.", 1222, B0)
# 8
s = new(enter="cut"); s.row("Seven", T0, 856); s.row("folds:", 872, B0); s.to("seven", "thick-6", T0, 376, 5, "in"); s.to("folds", "thick-6", 392, 480, 5, "in")
s.row("thick", 1132, 1222, "accent"); [s.to("thick", f"thick+{3 + 5 * i}", 1222 - h, 1222, 4, "hard") for i, h in enumerate((180, 360, 712))]; s.row("as a finger.", 1250, B0)
# 9
s = new(enter="cut"); s.folded("And here your", 900, 420, "hands-4"); s.row("hands", 444, 960, "accent", "open"); s.row("give up.", 984, B0); s.act("lean", "hands", "give-1", turn=9, over=6); s.act("fall", "hands", "up", over=13, turn=40)
# 10
RED = dict(ground="accent", text="paper")
s = new(enter="cut", **RED); s.folded("The paper", 1100, 480, "fights-4"); s.row("fights", 504, B0, "ink", "slam"); s.to("fights", "back-4", 504, 930, 6, "hard"); s.row("back.", 954, B0, None); s.to("back", "start", 1431, B0, 1); s.to("back", "back-4", 954, B0, 6, "hard")
s.q["camera"] = [{"at": "start", "turn": -5, "zoom": .97, "over": 0}, {"do": "shake", "at": "fights", "power": 26}, {"do": "shake", "at": "back", "power": 40}]
# 11
def doubling(s):
    """128, 256, 512 ... a true doubling every third picture, as long as the screen stands"""
    ids = [s.small(f"{2 ** (7 + i):,}", 620, 214, "ink", show=f"numbers+{7 + 3 * i}")[0] for i in range(13)]; [s.gone(a, f"numbers+{3 * i + 9}") for i, a in enumerate(ids[:-1])]
s = new(enter="cut", **RED); s.folded("But numbers", 1100, 480, "numbers+3"); doubling(s); s.row("never get", 760, 960); s.row("tired.", 984, B0); s.to("tired", "tired+4", 1240, B0, 7, "in"); s.to("tired", "tired+11", 984, B0, 6, "back")
# 12
s = new(enter="cut", **RED); s.folded("So keep", 1100, 460, "folding-4"); s.row("folding,", 484, B0, "ink"); s.to("folding", "folding+6", 484, 800, 6, "hard"); s.row("in your", 824, 980); s.row("head.", 1004, B0)
# 13
def number(s, spoken, fig, colour="paper"): s.hidden(spoken); return s.row(fig, T0, 1160 if fig != "10" else B0, colour, show=f"{spoken.strip(':').lower()}-2")
s = new(enter={"how": "zoom", "from": "head", "over": 8}, **NIGHT); number(s, "Ten:", "10"); s.to("10", "as-4", T0, 760, 6, "hard"); s.small("as", 850, 130); s.small("10 cm", 850, 130, "hot", x=R0, right=True, show="as-2")
s.row("wide", 930, 1230, "hot", x0=400, x1=640); s.to("wide", "wide-1", 930, 1230, 7, "back", x0=L0, x1=R0); s.row("as your hand.", 1254, B0)
# 14
s = new(enter={"how": "push", "to": "down", "over": 8}, **NIGHT); number(s, "Twenty-three:", "23"); s.count(.1, 839, "{:,.0f} M", 1310, 200, "twentythree-2", "taller-6", 18, "hot"); s.to("23", "taller-4", T0, 480, 6, "hard"); s.act("move", "count", "taller-4", dy=-752, scale=.6, over=6, ease="hard")
s.row("taller", 1131, 1140); s.to("taller", "taller-2", 640, 1140, 8, "hard"); s.row("than the tallest", 1164, 1290); s.row("building on Earth.", 1314, B0)
# 15
s = new(enter="cut", **NIGHT); number(s, "Thirty:", "30"); s.count(.839, 107, "{:,.0f} KM", 1310, 200, "thirty-2", "you-9", 13, "hot")
s.act("move", "30", "you-8", scale=.12, dy=560, over=12, ease="soft"); s.act("fade", "30", "you-2", over=5); s.act("move", "count", "you-8", dy=130, scale=.5, over=10)
s.small("you are in", 640, 130, centre=True); s.row("space.", 800, 960, "paper"); 
s.q["shapes"] = [{"kind": "circle", "x": 540, "y": 3020, "r": 1500, "colour": "accent", "in": "cut", "moves": [{"at": "you-8", "dy": 60, "over": 14}]}] + [{"kind": "circle", "x": x, "y": y, "r": r, "colour": "paper", "at": "you", "in": "grow"} for x, y, r in ((180, 330, 6), (860, 250, 9), (700, 480, 5), (300, 1130, 7), (930, 1240, 5), (90, 620, 5), (620, 1270, 8), (430, 190, 5))]
# 16
s = new(enter={"how": "push", "to": "down", "over": 8}, **NIGHT); number(s, "Forty-two", "42", "hot"); s.to("42", "start", 700, 1230, 1); s.row("folds,", 1254, B0); s.to("42", "folds+6", T0, 640, 11, "out"); s.to("folds", "folds+6", 660, 760, 11, "out")
s.small("and you have", 836, 110); s.row("passed", 904, 1080, "hot"); s.small("the", 1190, 110, "night", centre=True); s.small("Moon.", 1340, 200, "night", centre=True)
s.q["shapes"] = [{"kind": "circle", "id": "disc", "x": 540, "y": 460, "r": 180, "colour": "paper", "in": "cut", "moves": [{"at": "folds+6", "dy": 1010, "scale": 2.0, "over": 11, "ease": "out"}]}]
# 17
s = new(enter="cut", **NIGHT); number(s, "Forty-two.", "42", "hot"); s.to("42", "start", T0, B0, 1); s.to("42", "not-5", T0, 740, 6, "hard")
s.small("Not a", 820, 120); s.hidden("million."); s.row("1,000,000", 890, 1060, show="million-2"); s.small("Not a", 1145, 120); s.hidden("thousand."); s.row("1,000", 1215, B0, show="thousand-2")
s.act("strike", "1000000", "million+5", colour="accent", by=34); s.act("strike", "1000", "thousand+5", colour="accent", by=46)
# 18
s = new(enter="cut", **NIGHT); s.q["paint"] = "double_words"; s.q["note"] = {"word": "fold", "at": ["is", "what", "doubling", "doubling+6", "does", "does+6"], "first": [540, 864, 1000, 1500], "other": "paper", "colour": "accent", "over": 6}
s.q["gap"] = 84; s.q["lines"] = [{"say": "That is what", "size": 150, "colour": "ink", "in": "cut"}, {"say": "doubling", "size": 250, "colour": "ink", "in": "slam"}, {"say": "does.", "size": 250, "colour": "ink", "in": "slam"}]
s.q["marks"] = [{"do": "box", "of": ["that", "is", "what"], "at": "start", "over": 1, "pad": 30, "colour": "paper"}, {"do": "box", "of": "doubling", "at": "doubling-2", "over": 3, "pad": 30, "colour": "paper"}, {"do": "box", "of": "does", "at": "does-2", "over": 3, "pad": 30, "colour": "paper"}]
# 19
s = new(enter="cut"); it = s.small("It looks like", 700, 120); y = 800
for i, h in enumerate((60, 120, 240)): s.row("nothing," if i < 2 else "nothing.", y, y + h, "accent"); y += h + 24
s.act("fade", it, "nothing#3+10", over=4); [s.to("nothing" + ("" if i == 1 else f"#{i}"), "nothing#3+10", 860, 869, 5, "in") for i in (1, 2, 3)]; s.gone(["nothing", "nothing#2", "nothing#3"], "nothing#3+15")
s.q["shapes"] = [{"kind": "rect", "x": 520, "y": 864.5, "w": 860, "h": 9, "colour": "accent", "in": "cut", "at": "nothing#3+14"}]
# 20
LINE = {"kind": "rect", "x": 520, "y": 864.5, "w": 860, "h": 9, "colour": "accent", "in": "cut", "until": "everything-1"}
s = new(enter="clear"); w = s.small("And then it is", 340, 110); s.hidden("everything."); s.act("colour", w, "everything-2", colour="paper", over=1); s.row("every", 855, 864, "paper", show="everything-1"); s.row("thing.", 865, 874, "paper", show="everything-1"); s.to("every", "everything-1", 424, 920, 7, "hard"); s.to("thing", "everything-1", 944, B0, 7, "hard")
s.q["shapes"] = [LINE, {"kind": "rect", "x": 540, "y": 960, "w": 1300, "h": 2300, "colour": "accent", "in": "cut", "at": "everything-1"}]; s.q["camera"] = [{"do": "shake", "at": "everything+2", "power": 34, "over": 14}, {"at": "everything+5", "zoom": 1.08, "over": 30, "ease": "out", "on": [530, 880]}]
# 21
s = new(enter="cut")
for i, t in enumerate(("So if your", "*small* thing", "still looks", "small,")): s.small(t, 700 + 125 * i, 110, centre=True, how="cut", **({"colour": "accent"} if i == 3 else {}))
s.act("shrink", "small#2", "small#2+4", scale=.6, over=8)
# 22
s = new(enter="cut"); s.folded("maybe it is", 1000, 480, "not-4"); s.row("not", 504, 960, "accent", "open"); s.row("failing.", 1010, 1400); s.act("lean", "failing", "failing+3", turn=8, over=6, ease="in"); s.act("lean", "failing", "failing+10", turn=0, over=6)
# 23
s = new(enter="cut"); s.row("Maybe you are only on", T0, 390); s.row("fold seven.", 414, 690, "accent"); s.q["lines"].append({"row": "dots", "n": 42, "cols": 7, "lit": 7, "xy": [520, 1118], "w": 902, "h": 773, "at": "start", "over": 10, "until": "seven-2", "colour": "accent"})
# 24
s = new(enter="cut"); s.row("Keep", T0, B0); s.to("keep", "folding-4", T0, 800, 6, "hard"); s.row("folding.", 1360, B0, "accent"); [s.to("folding", f"folding+{2 + 5 * i}", B0 - h, B0, 4, "back") for i, h in enumerate((155, 308, 616))]

score = {"title": "Forty-two folds (posters)", "times": "../times guessed.json", "look": {"font": "impact", "case": "upper", "ground": "paper", "text": "ink", "lead": 1, "colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A", "hot": "#FF5A36", "shade": "#D8D0BF"}}, "screens": [x.q for x in Z]}
json.dump(score, open(os.path.join(here, "score silent.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
