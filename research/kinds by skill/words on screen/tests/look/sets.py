B = {}
C0 = [{"at": "start", "zoom": 1, "over": 0}]          # a camera that does nothing: the check then only notes words outside the picture
def f(t, size=2000, **k): return {"say": t, "size": size, **k}
layouts = [
 ("1 all lines fill", B, {"gap": 26, "lines": [f("Every fold"), f("*doubles*"), f("everything"), f("before it")]}),
 ("2 small over giant", B, {"align": "left", "gap": 20, "lines": [f("thick as a", 110), f("*finger.*")]}),
 ("3 tall: giant short word", B, {"align": "left", "gap": 40, "lines": [f("*Ten:*"), f("as wide as", 110), f("your hand.", 110)]}),
 ("4 cropped giant", B, {"camera": C0, "lines": [f("And here", 110, xy=[300, 420]), f("your", 110, xy=[215, 540]), f("*hands*", 620, xy=[620, 900]), f("give up.", 110, xy=[265, 1260])]}),
 ("5 nearly empty", B, {"lines": [f("It is", 90), f("nothing.", 90)]}),
 ("6 empty, low left", B, {"align": "left", "place": "bottom", "lines": [f("maybe it is", 110), f("not failing.", 110)]}),
 ("7 turned word at the edge", B, {"camera": C0, "lines": [f("*taller*", 560, turn=-90, xy=[330, 960]), f("than the", 100, xy=[800, 640]), f("tallest", 100, xy=[800, 760]), f("building", 100, xy=[800, 880]), f("on Earth.", 100, xy=[800, 1000])]}),
 ("8 tilted pile", B, {"gap": 24, "camera": [{"at": "start", "turn": -8, "zoom": 1.0, "over": 0}], "lines": [f("The paper"), f("*fights*"), f("back.")]}),
 ("9 growing down", B, {"align": "left", "gap": 30, "lines": [f("nothing,", 90), f("nothing,", 130), f("nothing.", 200), f("And then", 90, gap=90), f("*everything.*")]}),
 ("10 top and bottom, gap", B, {"lines": [f("But numbers", 130), {"row": "space", "h": 620}, f("never", 130), f("get *tired.*", 130)]}),
 ("11 band of colour", B, {"align": "left", "shapes": [{"kind": "rect", "x": 540, "y": 1410, "w": 1080, "h": 1020, "colour": "accent", "in": "cut"}], "lines": [f("you are", 150, xy=[380, 780]), f("in", 150, xy=[180, 1010], colour="paper"), f("space.", 2000, xy=[520, 1190], colour="paper")]}),
 ("12 steps, left to right", B, {"lines": [f("Not", 130, xy=[230, 560]), f("a million.", 130, xy=[480, 720]), f("Not", 130, xy=[400, 980]), f("a thousand.", 130, xy=[570, 1140])]}),
]
def pile(**k): return {"gap": 26, "lines": [f("Every fold", **k), f("*doubles*", **k), f("everything", **k), f("before it", **k)]}
fonts = [(n, {"font": n}, pile()) for n in "black,wide,impact,narrow,plain,light,serif,serif italic,hand,typewriter".split(",")] + [("impact, lower case", {"font": "impact", "case": "lower"}, pile()), ("black, lower case", {"font": "black", "case": "lower"}, pile())]
def duo(small, big, sc="as is", bc="upper", gap=30): return (f"{big} + {small}", {"font": big}, {"align": "left", "gap": gap, "lines": [f("The paper", 120, font=small, case=sc), f("*fights*", case=bc), f("*back.*", case=bc), f("but numbers", 120, font=small, case=sc)]})
pairs = [duo("impact", "impact", "upper"), duo("narrow", "impact", "upper"), duo("light", "impact"), duo("serif italic", "impact"), duo("hand", "impact"), duo("typewriter", "impact"),
 duo("light", "black"), duo("serif italic", "black"), duo("light", "narrow"), duo("plain", "serif", "as is", "as is"), duo("narrow", "wide", "upper"), duo("light", "serif italic", "as is", "lower")]
def lum(c): return sum(k * (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]))
def con(a, b): a, b = sorted((lum(a), lum(b))); return (b + .05) / (a + .05)
SETS = {"paper": ("#F2EEE6", "#16161A", "#E5391C"), "night": ("#12131A", "#F2EEE6", "#FF5A36"), "yellow": ("#FFD21F", "#16161A", "#D3201F"), "red": ("#D92B17", "#FFF6E8", "#16161A"), "blue": ("#1E37D8", "#FFFFFF", "#FFD84A"),
 "green": ("#0E3B2E", "#F4EFD9", "#FFB52E"), "pink": ("#FFC9D6", "#2A0F2E", "#D4145A"), "grey": ("#E4E6EA", "#1B2430", "#1F4FE0"), "black gold": ("#0A0A0A", "#FFFFFF", "#FFC400"), "sand": ("#E9D8B8", "#2B1D14", "#B5301B"), "violet": ("#4B1FA8", "#FFFFFF", "#B6FF3C"), "white": ("#FFFFFF", "#111111", "#0057FF")}
def look(n, font="impact"): g, t, a = SETS[n]; return {"font": font, "colours": {"paper": g, "ink": t, "accent": a}}
colours = [(f"{n} {con(g, t):.1f} / {con(g, a):.1f}", look(n), {"align": "left", "gap": 28, "lines": [f("Seven folds:", 120), f("*thick*"), f("as a finger.", 120)], "shapes": [{"kind": "rect", "x": 540, "y": 1690, "w": 1080, "h": 460, "colour": "accent", "in": "cut"}]}) for n, (g, t, a) in SETS.items()]
I = {"font": "impact"}
sizes = [(n, {"font": n, "case": "as is"}, {"align": "left", "gap": 40, "lines": [f("Taller than", 60), f("the tallest", 75), f("building on", 90), f("Earth but it", 110), f("never gets", 130), f("tired now", 150)]}) for n in ("impact", "narrow", "black", "light", "serif italic", "typewriter")]
layouts2 = [
 ("A full pile", I, pile()),
 ("B small, giant, small", I, {"align": "left", "gap": 28, "lines": [f("The paper", 120), f("*fights*"), f("*back.*")]}),
 ("C number as a poster", I, {"align": "left", "gap": 40, "lines": [f("*Ten*"), f("as wide as", 130), f("your hand.", 130)]}),
 ("D cropped giant", I, {"camera": C0, "align": "left", "gap": 0, "lines": [f("Your", 130), {"row": "space", "h": 640}, f("give up.", 130), f("*hands*", 760, xy=[560, 830])]}),
 ("E alone in emptiness", I, {"lines": [f("It is nothing.", 100)]}),
 ("F tower at the edge", I, {"camera": C0, "zone": [500, 288, 950, 1440], "align": "left", "place": "bottom", "gap": 24, "lines": [f("*taller*", 720, turn=-90, xy=[250, 960]), f("than the", 120), f("tallest", 120), f("building", 120), f("on Earth.", 120)]}),
 ("G tilted pile", I, {"gap": 24, "camera": [{"at": "start", "turn": -8, "zoom": 1.12, "over": 0}], "lines": [f("The paper"), f("*fights*"), f("back.")]}),
 ("H growing down", I, {"align": "left", "gap": 26, "lines": [f("nothing,", 90), f("nothing,", 170), f("nothing.", 280), f("*everything.*")]}),
 ("I top and bottom", I, {"align": "left", "lines": [f("But numbers", 130), {"row": "space", "h": 620}, f("never get", 130), f("*tired.*")]}),
 ("J band of colour", I, {"align": "left", "gap": 0, "place": "bottom", "shapes": [{"kind": "rect", "x": 540, "y": 1410, "w": 1080, "h": 1020, "colour": "accent", "in": "cut"}], "lines": [f("Thirty:", 130), f("you are in", 130, gap=30), f("space.", 2000, gap=90, colour="paper")]}),
 ("K steps", I, {"zone": [90, 288, 950, 1440], "gap": 34, "lines": [f("Not", 130, align="left"), f("a million.", 200, align="left"), f("Not", 130, align="right", gap=120), f("a thousand.", 200, align="right")]}),
 ("L boxed words", I, {"align": "left", "gap": 60, "marks": [{"do": "box", "of": "layers", "over": 1, "pad": 26}], "lines": [f("Two", 2000), f("layers.", 2000, colour="paper")]}),
]
P = {"font": "impact", "colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A", "hot": "#FF5A36"}}
templates = [
 ("1 FULL PILE", P, {"align": "left", "gap": 26, "lines": [f("Every fold"), f("*doubles*"), f("everything"), f("before it")]}),
 ("2 SMALL, GIANT", P, {"align": "left", "gap": 28, "lines": [f("The paper", 120), f("*fights*"), f("*back.*")]}),
 ("3 POSTER NUMBER", P, {"align": "left", "gap": 40, "lines": [f("*Ten*"), f("as wide as", 130), f("your hand.", 130)]}),
 ("4 CROPPED", P, {"camera": C0, "align": "left", "gap": 0, "lines": [f("Here your", 130), {"row": "space", "h": 490}, f("*hands*", 465, xy=[540, 864]), f("give up.", 130)]}),
 ("5 ALONE", P, {"lines": [f("It is nothing.", 100)]}),
 ("6 TOWER", P, {"camera": C0, "zone": [545, 288, 950, 1440], "align": "left", "place": "bottom", "gap": 24, "lines": [f("*taller*", 600, turn=-90, xy=[262, 960]), f("than the", 120), f("tallest", 120), f("building", 120), f("on Earth.", 120)]}),
 ("7 TILTED PILE", P, {"zone": [150, 288, 930, 1440], "gap": 24, "camera": [{"at": "start", "turn": -7, "over": 0}], "lines": [f("The paper"), f("*fights*"), f("back.")]}),
 ("8 GROWING DOWN", P, {"align": "left", "gap": 26, "lines": [f("nothing,", 90), f("nothing,", 170), f("nothing.", 280), f("*everything.*", gap=70)]}),
 ("9 HIGH AND LOW", P, {"align": "left", "gap": 30, "lines": [f("But numbers", 130), {"row": "space", "h": 420}, f("never get", 130), f("*tired.*")]}),
 ("10 HORIZON", P, {"ground": "night", "text": "paper", "align": "left", "gap": 40, "place": "bottom", "shapes": [{"kind": "rect", "x": 540, "y": 1512, "w": 1080, "h": 816, "colour": "accent", "in": "cut"}], "lines": [f("Thirty:", 130), f("you are in", 130), f("*space.*", gap=130, colour="paper")]}),
 ("11 TWO SIDES", P, {"gap": 24, "lines": [f("Not", 130, align="left"), f("a million.", 170, align="left"), f("Not", 130, align="right", gap=190), f("a thousand.", 170, align="right")]}),
 ("12 LABEL", P, {"align": "left", "gap": 60, "marks": [{"do": "box", "of": "layers", "over": 1, "pad": 26}], "lines": [f("Two"), f("layers.", colour="paper")]}),
]
D = {"ground": "night", "text": "paper"}; RD = {"ground": "accent", "text": "paper"}
journey = [
 ("0 s", P, {"align": "left", "gap": 34, "lines": [f("Take a sheet of", 130), f("*paper.*")]}),
 ("3 s", P, templates[4][2]), ("8 s", P, templates[11][2]), ("11 s", P, templates[0][2]),
 ("15 s", P, {"align": "left", "gap": 28, "lines": [f("Seven folds:", 130), f("*thick*"), f("as a finger.", 130)]}),
 ("18 s: the turn", P, {**RD, "align": "left", "gap": 28, "lines": [f("The paper", 130), f("fights"), f("back.")]}),
 ("24 s", P, {**RD, "align": "left", "gap": 40, "lines": [f("Ten"), f("as wide as", 130), f("your hand.", 130)]}),
 ("27 s", P, {**D, "camera": C0, "zone": [545, 288, 950, 1440], "align": "left", "place": "bottom", "gap": 24, "lines": [f("taller", 600, turn=-90, xy=[262, 960], colour="hot"), f("than the", 120), f("tallest", 120), f("building", 120), f("on Earth.", 120)]}),
 ("30 s", P, {**D, "lines": [f("you are in space.", 100)]}),
 ("33 s: the biggest", P, {**D, "align": "left", "gap": 30, "lines": [f("Forty-two folds,", 130), f("and you have", 130), f("passed", colour="hot"), f("the Moon.")]}),
 ("39 s", P, templates[7][2]), ("44 s: the end", P, {"align": "left", "gap": 34, "lines": [f("Keep", 130), f("*folding.*")]}),
]
