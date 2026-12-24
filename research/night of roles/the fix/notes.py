# THE 60 NOTES, each with what must happen (done) and what may differ (may). Written before any run; the judge never sees how the path reads.
import re
M = lambda *a: list(a)
def rng(a, b): return list(range(a, b + 1))
class T:
    """the two traces of one result, and what a judge asks of them"""
    def __init__(s, B, tb, ta): s.B, s.tb, s.ta = B, tb, ta; s.mom = {m["n"]: m for m in B["V"]["moments"]}
    def frames(s, ms):
        if ms is None: return range(len(s.tb))
        out = []
        for n in ms: m = s.mom[n]; out += range(int(round(m["s"] * 10)), min(len(s.tb), int(round(m["e"] * 10))))
        return out
    def keys(s, t, f, rx): return [k for k in t[f] if re.fullmatch(rx, k)]
    def share(s, rx, ms, pred, least=.6):
        """of the frames where such an item is on screen before, how many satisfy pred(old, new or None)"""
        hit = all_ = 0
        for f in s.frames(ms):
            for k in s.keys(s.tb, f, rx): all_ += 1; hit += bool(pred(s.tb[f][k], s.ta[f].get(k)))
        return all_ > 0 and hit / all_ >= least
    def added(s, ms, least=.4):
        fr = list(s.frames(ms)); return sum(any(k.startswith(("thing:", "beside:")) and k not in s.tb[f] for k in s.ta[f]) for f in fr) >= least * len(fr)
    def seen(s, t, rx, ms=None): return [f for f in s.frames(ms) if s.keys(t, f, rx)]
    def when(s, t, cond, ms=None):
        return next((f / 10 for f in s.frames(ms) if cond(t[f])), None)

bigger = lambda o, n: n and n.get("w", 0) > o.get("w", 1e9) * 1.08
smaller = lambda o, n: n and n.get("w", 1e9) < o.get("w", 0) * .93
colour = lambda *c: (lambda o, n: n and n.get("colour") in c)
right = lambda o, n: n and n["x"] - o["x"] > 50
left = lambda o, n: n and o["x"] - n["x"] > 50
up = lambda o, n: n and o["y"] - n["y"] > 50
down = lambda o, n: n and n["y"] - o["y"] > 50
gone = lambda o, n: n is None
slower = lambda o, n: n and n.get("speed") == "slow"
faster = lambda o, n: n and n.get("speed") == "fast"
def calmer(x, rx, ms):
    return (x.share(r"words:.*", ms, lambda o, n: n and n["act"] in ("none",) and (o["act"] != "none" or n["enter"] in ("pop", "cut", "rise", "fade"))) and (x.share(r"words:.*", ms, lambda o, n: n and (n["act"] != o["act"] or n["enter"] != o["enter"]), .3)) ) or x.share(rx, ms, lambda o, n: n and ((n["speed"] == "slow" != o["speed"]) or (o["act"] != "none" and n["act"] == "none")), .5)
def livelier(x, rx, ms):
    return x.share(r"words:.*", ms, lambda o, n: n and (n["act"] not in ("none", o["act"]) or (n["enter"] != o["enter"] and n["enter"] in ("slam", "drop", "stretch", "punch", "whip", "flash", "zoom", "grow"))), .4) or x.share(rx, ms, lambda o, n: n and ((n["speed"] == "fast" != o["speed"]) or (n["act"] != o["act"] and n["act"] != "none")), .5)
def simpler(x, ms):
    fr = list(x.frames(ms))
    lost = lambda rx: sum(len(x.keys(x.tb, f, rx)) - len([k for k in x.keys(x.tb, f, rx) if k in x.ta[f]]) for f in fr) > 3
    acts = sum(1 for f in fr for k in x.tb[f] if x.tb[f][k].get("act", "none") != "none" and x.ta[f].get(k, {}).get("act") == "none")
    states = lambda t: len({(k, t[f][k].get("state")) for f in fr for k in t[f] if k.startswith("thing:")})
    still = sum(any(k.startswith("thing:") for k in x.ta[f]) for f in fr) >= .7 * sum(any(k.startswith("thing:") for k in x.tb[f]) for f in fr)
    return still and (lost(r"beside:.*") or lost(r"label|count") or acts > 3 or states(x.ta) < states(x.tb))
WARM = {"cream", "brown", "orange", "wine", "red", "yellow", "gold", "pink"}
COOL = {"blue", "night", "green", "sky", "lightblue", "black"}
DARK = {"night", "black", "brown", "wine", "green", "grey", "blue"}
def look(x, good, least=.7): return x.share(r"ground", None, lambda o, n: n and n["colour"] in good, least) or x.share(r"thing:.*", None, lambda o, n: n and n["colour"] in good and o["colour"] not in good, .7)
def redone(x, ms):
    vis = ("name", "state", "x", "y", "w", "colour", "art", "text", "n")
    return x.share(r"thing:.*", ms, lambda o, n: n is None or any(n.get(k) != o.get(k) for k in vis), .5) or x.added(ms)
def state_from(t, x, rx, ms, value):
    return x.when(t, lambda fr: any(re.fullmatch(rx, k) and re.search(value, str(fr[k].get("state", ""))) for k in fr), ms)
def earlier(x, cond, ms=None, by=.25):
    a, b = x.when(x.tb, cond, ms), x.when(x.ta, cond, ms); return a is not None and b is not None and a - b >= by
def later(x, cond, ms=None, by=.25):
    a, b = x.when(x.tb, cond, ms), x.when(x.ta, cond, ms); return a is not None and b is not None and b - a >= by
def on(rx, **want): return lambda fr: any(re.fullmatch(rx, k) and all(re.search(v, str(fr[k].get(a, ""))) for a, v in want.items()) for k in fr)

TH, WD, ALL = r"thing:.*", r"words:.*", None
def N(id, wf, type, note, done, may, at=None, before=None, earlier_note=None):
    return dict(id=id, wf=wf, type=type, note=note, done=done, may=may, at=at, before=before, earlier=earlier_note)

# may = [(item regex, attributes or None for all, moments or None for all)]
SHAPE = ["w", "h", "size", "x", "y"]
def prior(ms, **set_):                                     # the state an earlier note left
    def f(V):
        for t in V["things"]:
            if t["n"] in ms: t.update(set_)
    return f
def prior_words(ms, **set_):
    def f(V):
        for t in V["words"]:
            if t["n"] in ms: t.update(set_)
    return f
def prior_ground(ms, g):
    def f(V):
        for n in ms: V["look"]["grounds"][str(n)] = g
    return f

NOTES = [
 # ---------------- the sheet of paper (D) ----------------
 N("D01", "D", "text", "where it says 0.1 mm, just write 0,1 millimetre", lambda x: x.share("label", M(3), lambda o, n: n and re.search(r"(?i)0[.,]1 ?milli", n["text"])), [("label", ["text"], M(3)), (TH, ["label"], M(3))]),
 N("D02", "D", "size", "the paper's way too small when it says it is nothing... no wait, the words. make the words bigger on \"It is nothing\"", lambda x: x.share(WD, M(2), bigger), [(WD, SHAPE, M(2))]),
 N("D03", "D", "colour", "why is the paper red?? paper is white", lambda x: x.share(TH, ALL, colour("white", "snow", "paper", "cream"), .9), [(TH, ["colour"], None)]),
 N("D04", "D", "move", "in the Burj Khalifa bit shove the paper over to the right side", lambda x: x.share(TH, M(15), right), [(TH, ["x", "y"], M(15)), ("label|beside:.*", ["x", "y"], M(15)), (WD, ["x", "y", "w", "h"], M(15))]),
 N("D05", "D", "earlier", "the finger shows up too late, i want it there as soon as he starts the seven folds line... actually even a sentence before", lambda x: earlier(x, lambda fr: "beside:finger" in fr), [("beside:finger", None, M(8, 9))]),
 N("D06", "D", "speed", "the folding goes by too fast around four and eight, slow it down there", lambda x: x.share(TH, M(7, 8), slower), [(TH, ["speed"], M(7, 8))]),
 N("D07", "D", "calmer", "the part where the paper fights back is too much, chill it out", lambda x: calmer(x, TH, M(11)), [(TH, ["speed", "act"], M(11)), (WD, ["act", "enter"], M(11))]),
 N("D08", "D", "simpler", "that finger part has too much going on", lambda x: simpler(x, M(9)), [("beside:.*|label|count", None, M(9)), (TH, ["act", "label", "state"], M(9)), (WD, ["act", "enter"], M(9))]),
 N("D09", "D", "remove", "get rid of the hand", lambda x: x.share("beside:hand", M(14), gone, .9), [("beside:hand", None, None)]),
 N("D10", "D", "add", "put a little clock somewhere when he says numbers never get tired", lambda x: x.added(M(12)), [("thing:.*clock.*|beside:.*clock.*", None, M(12))]),
 N("D11", "D", "idea", "the doubling one - that is what doubling does - do something else there, it's boring", lambda x: redone(x, M(20)), [(TH + "|label|beside:.*|count", None, M(20)), (WD, ["act", "enter"], M(20))]),
 N("D12", "D", "look", "can the whole thing feel warmer", lambda x: look(x, WARM), [("ground", ["colour"], None), (TH, ["colour"], None), (WD, ["colour"], None)]),
 N("D13", "D", "longer", "leave the moon there longer, till he's done with that doubling sentence... till the end of \"That is what doubling does\"", lambda x: len(x.seen(x.ta, "beside:moon", M(20))) >= .6 * len(x.frames(M(20))), [("beside:moon", None, M(20))]),
 N("D14", "D", "dislike", "meh. don't like this", lambda x: redone(x, M(13)) or calmer(x, TH, M(13)) or livelier(x, TH, M(13)), [(TH + "|label|beside:.*", None, M(13)), (WD, None, M(13))], at=18.0),
 N("D15", "D", "two", "make the 42 bigger and put it in blue when he says forty-two folds", lambda x: x.share("label", M(17), lambda o, n: n and n["size"] > o["size"] * 1.08) or x.share(TH + "|" + WD, M(17), bigger), [("label|" + TH + "|" + WD, SHAPE + ["colour"], M(17)), ("beside:.*", SHAPE, M(17))]),
 N("D16", "D", "missing", "the elephant is too big", lambda x: True, []),
 N("D17", "D", "contradict", "nah too big now, go back to how it was", lambda x: x.share(TH, M(16), smaller), [(TH + "|label|beside:.*", SHAPE, M(16))], before=prior(M(16), size=1.35), earlier_note="make the space part bigger"),
 N("D18", "D", "size", "paper's tiny in the keep folding in your head part, bigger pls", lambda x: x.share(TH, M(13), bigger), [(TH + "|label|beside:.*", SHAPE, M(13)), (WD, SHAPE, M(13))]),
 N("D19", "D", "colour", "last line, keep folding - dark background for that one", lambda x: x.share("ground", M(26), colour("night", "black")), [("ground", ["colour"], M(26)), (WD, ["colour"], M(26))]),
 N("D20", "D", "later", "you show the 128... the 7 on the paper too early at the hands part, wait till he says hands", lambda x: later(x, on("label", text="7"), M(10)), [("label", None, M(10)), (TH, ["label"], M(10))]),
 # ---------------- bees and honey (R) ----------------
 N("R01", "R", "text", "change \"looks like nothing\" to \"seems like nothing\" on screen", lambda x: x.share("words:2", M(2), lambda o, n: n and "seems like nothing" in n["text"].lower()), [("words:2", ["text", "key"], M(2))]),
 N("R02", "R", "size", "the jar needs to be bigger", lambda x: x.share("thing:jar", M(9, 10, 16, 17, 18), bigger), [("thing:jar", SHAPE, None)]),
 N("R03", "R", "colour", "make the background blue while we're looking at the globe", lambda x: x.share("ground", M(11, 12, 13, 14), colour("blue", "night", "lightblue", "sky"), .8), [("ground", ["colour"], M(11, 12, 13, 14)), (WD, ["colour"], M(11, 12, 13, 14))]),
 N("R04", "R", "move", "the spoon sits kinda high, bring it down a bit", lambda x: x.share("thing:spoon", rng(1, 8), down), [("thing:spoon", ["x", "y"], None)]),
 N("R05", "R", "earlier", "the bees on the spoon should come sooner, right when he says spoonful the second time", lambda x: earlier(x, on("thing:spoon", state="twelve"), None, .3), [("thing:spoon", ["state"], rng(3, 6))]),
 N("R06", "R", "speed", "the earth bit zips by, slower", lambda x: x.share("thing:globe", M(11, 12, 13, 14), slower), [("thing:globe", ["speed"], None)]),
 N("R07", "R", "livelier", "the flowers part is kinda dead, liven it up", lambda x: livelier(x, "thing:flowers", M(15)), [("thing:flowers", ["speed", "act"], M(15)), ("words:15", ["act", "enter", "size"], M(15))]),
 N("R08", "R", "simpler", "make the ending less busy", lambda x: simpler(x, M(19, 20)) or x.share(WD, M(19), lambda o, n: n and o["act"] != "none" and n["act"] == "none"), [("thing:comb", ["state", "act"], M(19, 20)), (WD, ["act", "enter"], M(19, 20)), ("label|beside:.*", None, M(19, 20))]),
 N("R09", "R", "remove", "take out the globe completely", lambda x: x.share("thing:globe", M(11, 12, 13, 14), gone, .9), [("thing:globe", None, None), (WD, ["x", "y", "w", "h"], M(11, 12, 13, 14))]),
 N("R10", "R", "add", "when he says then she dies, can there be a little gravestone", lambda x: x.added(M(8)), [("thing:.*(grave|stone|tomb).*|beside:.*(grave|stone|tomb).*", None, M(8, 7))]),
 N("R11", "R", "idea", "show something different for the two million flowers", lambda x: redone(x, M(15)), [(TH + "|label|beside:.*", None, M(15)), ("words:15", ["act", "enter"], M(15))]),
 N("R12", "R", "look", "this should feel more serious, its about them dying", lambda x: look(x, DARK), [("ground", ["colour"], None), (TH, ["colour", "speed"], None), (WD, ["colour", "enter", "act"], None)]),
 N("R13", "R", "longer", "keep the flowers on screen for the next line too", lambda x: len(x.seen(x.ta, "thing:flowers", M(16))) >= .7 * len(x.frames(M(16))), [("thing:flowers", None, M(16, 17, 18)), ("thing:jar", None, M(16, 17, 18)), (WD, ["x", "y", "w", "h"], M(16, 17, 18))]),
 N("R14", "R", "dislike", "i dont like this part", lambda x: redone(x, M(19)) or calmer(x, TH, M(19)) or livelier(x, TH, M(19)), [(TH + "|label|beside:.*", None, M(19, 20)), (WD, None, M(19))], at=26.0),
 N("R15", "R", "two", "spoon smaller and the words under it bigger, at the start", lambda x: x.share("thing:spoon", M(1, 2), smaller) and x.share(WD, M(1, 2), bigger), [("thing:spoon", SHAPE, rng(1, 8)), (WD, SHAPE, rng(1, 8))]),
 N("R16", "R", "missing", "make the beekeeper stand on the other side", lambda x: True, []),
 N("R17", "R", "contradict", "actually no, i liked the old place, put the honeycomb back", lambda x: x.share("thing:comb", M(19, 20), up), [("thing:comb", ["x", "y"], None)], before=prior(M(19, 20), dy=180), earlier_note="move the honeycomb down"),
 N("R18", "R", "size", "words are too big in the middle of the earth part, around 16 seconds", lambda x: x.share(WD, M(12), smaller) or x.share(WD, M(12, 13), smaller, .5), [(WD, SHAPE, M(11, 12, 13, 14))], at=16.0),
 N("R19", "R", "colour", "the text on the last two screens in yellow", lambda x: x.share(WD, M(19, 20), colour("yellow", "gold", "accent"), .9), [(WD, ["colour"], M(19, 20))]),
 N("R20", "R", "later", "dont let the jar fill up until he says fill it", lambda x: later(x, on("thing:jar", state="full"), rng(9, 10), .25), [("thing:jar", ["state"], M(9, 10))]),
 # ---------------- the man with the questions (E) ----------------
 N("E01", "E", "text", "the badge thing at the end - 200 should say two hundred", lambda x: x.share("label", M(13), lambda o, n: n and "two hundred" in n["text"].lower()), [("label", ["text"], M(13))]),
 N("E02", "E", "size", "that phone is tiny, make it bigger", lambda x: x.share("thing:phone.*", M(14), bigger), [("thing:phone.*|label", SHAPE, M(14)), (WD, SHAPE, M(14))]),
 N("E03", "E", "colour", "the desk should be green", lambda x: x.share("thing:desk.*", M(7, 20), colour("green"), .9), [("thing:desk.*", ["colour"], None)]),
 N("E04", "E", "move", "put the office tower on the right instead", lambda x: x.share("thing:office-tower", M(17), right), [("thing:office-tower|label", ["x", "y"], M(17)), ("words:17", ["x", "y", "w", "h"], M(17))]),
 N("E05", "E", "earlier", "the question crowd comes in late, have it there when he starts \"Every time\"", lambda x: earlier(x, on("thing:crowd shape", state="appears"), M(10), .3), [("thing:crowd shape", ["state"], M(10))]),
 N("E06", "E", "speed", "the counting from 3 weeks to 4 days, make that slower", lambda x: x.share("thing:counting card", M(15), slower), [("thing:counting card", ["speed"], M(15))]),
 N("E07", "E", "calmer", "too jumpy around the bottleneck line", lambda x: calmer(x, TH, M(6)), [(TH, ["speed", "act"], M(6)), (WD, ["act", "enter"], M(6))]),
 N("E08", "E", "simpler", "the invoice bit is cluttered", lambda x: x.share("label", M(4), lambda o, n: n is None or len(n["text"]) < len(o["text"]), .5) or x.share("thing:labels", M(4), lambda o, n: n and n["state"] != o["state"], .3), [("thing:labels", ["state", "act"], M(4)), ("label", None, M(4)), ("words:4", ["act", "enter"], M(4))]),
 N("E09", "E", "remove", "lose the pile of paper", lambda x: x.share("thing:pile-of-paper", M(13), gone, .9), [("thing:pile-of-paper|label|count", None, M(13)), ("words:13", ["x", "y", "w", "h"], M(13))]),
 N("E10", "E", "add", "a little calendar when he says by month six would be nice", lambda x: x.added(M(13)), [("thing:.*calendar.*|beside:.*calendar.*", None, M(13))]),
 N("E11", "E", "idea", "i want another idea for \"while you sleep\"", lambda x: redone(x, M(20)), [(TH + "|label|beside:.*", None, M(20)), ("words:20", ["act", "enter"], M(20))]),
 N("E12", "E", "look", "everything feels a bit cold, warm it up", lambda x: look(x, WARM), [("ground", ["colour"], None), (TH, ["colour"], None), (WD, ["colour"], None)]),
 N("E13", "E", "longer", "let the tower stay through the next sentence", lambda x: len(x.seen(x.ta, "thing:office-tower", M(18))) >= .7 * len(x.frames(M(18))), [("thing:office-tower|label", None, M(18)), ("thing:giant word", None, M(18)), (WD, ["x", "y", "w", "h"], M(18))]),
 N("E14", "E", "dislike", "nope, not this one", lambda x: redone(x, M(5)) or calmer(x, TH, M(5)) or livelier(x, TH, M(5)), [(TH + "|label|beside:.*", None, M(5)), ("words:5", None, M(5))], at=13.0),
 N("E15", "E", "two", "bigger brackets and take the word me out of them", lambda x: x.share("thing:brackets", M(3), bigger) and x.share("label", M(3), lambda o, n: n is None or not n["text"].strip(), .9), [("thing:brackets", SHAPE, M(3)), ("label", None, M(3))]),
 N("E16", "E", "missing", "the dog at the end is distracting", lambda x: True, []),
 N("E17", "E", "contradict", "hmm the white background was better, undo that", lambda x: x.share("ground", M(9, 10), colour("lightpage", "room"), .9), [("ground", ["colour"], M(9, 10))], before=prior_ground(M(9, 10), "night"), earlier_note="darker background for the boring part and the question part"),
 N("E18", "E", "size", "the giant ONLY at the start could be even more giant", lambda x: x.share("thing:giant word", M(1), bigger) or x.share("words:1", M(1), bigger), [("thing:giant word|label|words:1", SHAPE, M(1))]),
 N("E19", "E", "two", "kill the label on the counting card and make the card red", lambda x: x.share("thing:counting card", M(15), colour("red"), .9) and x.share("label", M(15), lambda o, n: n is None or not n["text"].strip(), .9), [("thing:counting card", ["colour"], M(15)), ("label", None, M(15))]),
 N("E20", "E", "later", "the angry customer tag pops up before he's even said angry - hold it till customer", lambda x: later(x, on("thing:labels", state="angry"), M(4), .15), [("thing:labels", ["state"], M(4)), ("label", ["text"], M(4))]),
]
assert len(NOTES) == 60 and len({n["id"] for n in NOTES}) == 60
