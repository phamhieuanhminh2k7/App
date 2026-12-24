# writes every score and its word times. python build.py   (then: python measure.py <name>)
import json, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "../../tool"); import kinetic as K
LOOK = {"font": "black", "colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A", "sun": "#FFC53D"}}
def put(name, text, screens, wpm=178, pause=None, look=None, code=None):
    t = K.estimate(text, wpm)
    for word_no, sec in (pause or {}).items():                  # a silence of the voice before that word
        for w in t["words"][word_no:]: w["s"] = round(w["s"] + sec, 3); w["e"] = round(w["e"] + sec, 3)
        t["length"] = round(t["length"] + sec, 2)
    json.dump(t, open(name + " times.json", "w"), indent=0); d = {"title": name, "times": name + " times.json", "look": {**LOOK, **(look or {})}, "screens": screens}
    if code: d["code"] = code
    json.dump(d, open(name + ".json", "w"), indent=1)
N = dict(ground="night", text="paper"); A = dict(ground="accent", text="paper")
# 1, 2: every way in, each on the thought it should fit
put("ways1", "Take a sheet of paper. It is nothing. Now fold it. Seven folds: thick as a finger. But numbers never get tired.", [
    {"lines": ["Take a", "sheet of", "*paper.*"]},
    {"enter": "clear", "lines": ["It is", {"say": "nothing.", "size": "s"}]},
    {"enter": {"how": "turn", "to": "left"}, "lines": ["Now", {"say": "*fold*", "in": "slam"}, "it."]},
    {"enter": {"how": "wipe", "to": "up"}, **A, "lines": [{"say": "*Seven*", "colour": "paper"}, "folds:", "thick as", "a finger."]},
    {"enter": "cut", **N, "lines": ["But numbers", {"say": "*never*"}, "get tired."]}])
put("ways2", "So keep folding, in your head. Ten: as wide as your hand. Thirty: you are in space. And then it is everything.", [
    {"lines": ["So keep", "folding,", "in your", "*head.*"]},
    {"enter": {"how": "zoom", "from": "head"}, "lines": [{"say": "*Ten:*"}, "as wide as", "your hand."]},
    {"enter": {"how": "push", "to": "down"}, **N, "lines": [{"say": "*Thirty:*"}, "you are", "in space."]},
    {"enter": {"how": "flood", "from": "space"}, **A, "lines": ["And then it is", {"say": "*everything.*", "colour": "paper"}]}])
# 3: words carried from screen to screen; the last one is carried AND spoken (two copies on one spot, changed over in one frame)
put("carry crossing", "Now fold it. Two layers. Fold again. Four. Every fold doubles everything before it.", [
    {"lines": ["Now", {"say": "*fold*", "in": "slam"}, "it."]},
    {"enter": "clear", "lines": [{"show": "[fold]", "size": "m"}, {"say": "*Two*"}, "layers."]},
    {"enter": "clear", "lines": [{"show": "[Two]", "size": "s"}, {"say": "Fold again.", "size": "m"}, {"say": "*Four.*"}]},
    {"enter": "clear", "lines": [{"say": "Every", "xy": [520, 520], "size": 150}, {"show": "[Fold]", "xy": [520, 740], "size": 300, "colour": "accent"}, {"say": "fold", "xy": [520, 740], "size": 300, "colour": "accent", "in": "cut"},
        {"say": "doubles", "xy": [520, 960], "size": 170}, {"say": "everything", "xy": [520, 1130], "size": 130}, {"say": "before it.", "xy": [520, 1280], "size": 130}],
     "acts": [{"do": "fade", "of": "fold", "at": "fold#2-3", "over": 1}, {"do": "repeat", "of": "doubles", "n": 0}]}])
# the better one: FOLD never leaves its spot, everything else changes round it
H = lambda s, **k: {"say": s, "xy": [520, 760], "size": 300, "colour": "accent", **k}; G = {"show": "[fold]", "xy": [520, 760], "size": 300, "colour": "accent"}
W_ = lambda s, y, z: {"say": s, "xy": [520, y], "size": z}; SWAP = {"do": "fade", "of": "fold", "at": "fold#2-3", "over": 1}
put("carry", "Now fold it. Two layers. Fold again. Four. Every fold doubles everything before it.", [
    {"lines": [W_("Now", 560, 150), H("fold", **{"in": "slam"}), W_("it.", 960, 150)]},
    {"enter": "clear", "lines": [G, W_("Two layers.", 970, 140)]},
    {"enter": "clear", "lines": [G, H("Fold", **{"in": "cut"}), W_("again.", 960, 150), W_("Four.", 1160, 240)], "acts": [SWAP, {"do": "punch", "of": "fold#2", "at": "fold#2"}]},
    {"enter": "clear", "lines": [W_("Every", 560, 150), G, H("fold", **{"in": "cut"}), W_("doubles", 980, 190), W_("everything", 1150, 130), W_("before it.", 1290, 130)], "acts": [SWAP]}])
# 4: one poster 5900 points tall, the camera climbs it; ground, tower and Moon are shapes
P = "Ten: as wide as your hand. Twenty-three: taller than the tallest building on Earth. Thirty: you are in space. Forty-two folds, and you have passed the Moon."
def poster(over, ease, early, last):
    L = lambda s, x, y, z, **k: {"say": s, "xy": [x, y], "size": z, **k}
    Q = lambda s, d, z, c: L(s, round(540 - d * .2079), round(-2700 + d * .9781), z, colour=c, turn=12)      # this phrase lies 12 degrees askew, d = how far down its own pile
    return [{"lines": [L("*Ten:*", 520, 700, 330), L("as wide as", 520, 930, 130), L("your hand.", 520, 1070, 130),
        L("*Twenty-three:*", 520, -1000, 118), L("taller than", 520, -850, 130), L("the tallest", 520, -710, 130), L("building", 520, -560, 170), L("on Earth.", 520, -400, 130),
        Q("*Thirty:*", -200, 220, "sun"), Q("you are", 0, 130, "paper"), Q("in space.", 170, 170, "paper"),
        L("*Forty-two*", 520, -4900, 150, colour="sun"), L("folds, and you", 520, -4740, 100, colour="paper"), L("have passed", 520, -4610, 130, colour="paper"), L("the Moon.", 520, -4225, 90, colour="ink")],
     "shapes": [{"kind": "rect", "x": 540, "y": -4600, "w": 9000, "h": 5200, "colour": "night", "in": "cut"}, {"kind": "rect", "x": 540, "y": 5400, "w": 9000, "h": 8000, "colour": "accent", "in": "cut"}, {"kind": "circle", "x": 520, "y": -4380, "r": 0.1, "colour": "paper", "in": "cut"},
                {"kind": "rect", "x": 1010, "y": 300, "w": 60, "h": 2200, "colour": "ink", "in": "cut"}, {"kind": "circle", "x": 520, "y": -4225, "r": 300, "colour": "sun", "in": "cut"}],
     "camera": [{"at": f"Twenty-three-{early}", "on": [540, -610], "over": over, "ease": ease}, {"at": f"Thirty-{early}", "on": [540, -2620], "turn": -12, "over": over, "ease": ease}, {"at": f"Forty-two-{early}", "on": [540, -4580], "turn": 0, "over": over, "ease": ease}] + last}]
put("poster early", P, poster(14, "soft", 13, []))
put("poster", P, poster(10, "soft", 6, [{"at": "Moon+18", "zoom": .24, "on": [540, -1900], "over": 20, "ease": "soft"}]))
put("poster fast", P, poster(8, "line", 4, []))                  # the cheap one, to compare
# 5: a hold of a second, then the burst. The same words with and without a silence of the voice
B = "It looks like nothing, nothing, nothing. And then it is everything."
def hold(): return [
    {"lines": ["It looks like", {"say": "nothing,", "size": "m"}, {"say": "nothing,", "size": 110}, {"say": "nothing.", "size": 75}]},
    {"enter": "clear", "lines": [{"say": "And then", "size": 90}, {"say": "it is", "size": 90}]},
    {"enter": {"how": "flood", "from": "is", "over": 6}, **A, "paint": "burst", "lines": [{"say": "*everything.*", "colour": "paper", "in": "slam"}], "camera": [{"at": "everything+2", "do": "punch", "power": .1, "over": 10}]}]
put("hold", B, hold(), pause={10: .95}, code="moves.py"); put("hold none", B, hold(), code="moves.py")
# 6: the same pair of screens with every way in and three lengths, only measured and put side by side
for how in K.ENTERS: put("pair " + how, "Two layers. Fold again.", [{"lines": [{"say": "*Two*"}, "layers."]}, {"enter": {"how": how, **({"from": "layers"} if how in ("zoom", "flood") else {})}, **N, "lines": [{"say": "*Fold*"}, "again."]}])
# 7: slow even movement
put("creep", "Two layers.", [{"creep": .04, "lines": ["Two", "layers."]}]); put("drift", "Two layers.", [{"camera": [{"at": "start", "on": [600, 960], "over": 70, "ease": "line"}], "lines": ["Two", "layers."]}])
for how in ("push", "flood", "cut"): put("carry " + how, "Two layers. Fold again.", [{"lines": [{"say": "*Two*"}, "layers."]}, {"enter": how, **N, "lines": [{"show": "[Two]", "size": "s"}, {"say": "*Fold*"}, "again."]}])
