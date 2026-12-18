# Does the checker catch mistakes? It breaks copies of the example in memory, one mistake each, and expects a complaint
# that names the right thing. It also tries good edits, which must stay valid. Nothing is written.
# usage: python tools/test_check.py
import sys, os, json, copy
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check

sys.stdout.reconfigure(encoding="utf-8")
EX = os.path.join(os.path.dirname(check.HERE), "example", "i_solved_it")
GOOD = json.load(open(os.path.join(EX, "project.json"), encoding="utf-8")); MEAS = json.load(open(os.path.join(EX, "measured.json"), encoding="utf-8"))
SCHEMA = check.read(os.path.join(check.FORMAT, "project.schema.json"))

def it(p, i):
    for t in p["tracks"]:
        for x in t["items"]:
            for y in [x] + x.get("parts", []):
                if y["id"] == i: return y
    raise KeyError(i)
def track(p, i): return next(t for t in p["tracks"] if t["id"] == i)["items"]
def drop(p, i):
    for t in p["tracks"]: t["items"] = [x for x in t["items"] if x["id"] != i]
def run(edit):
    p = copy.deepcopy(GOOD); edit(p); out = []
    check.shape(p, SCHEMA, SCHEMA, "", out)
    if out: return out, None
    pr = check.Project(p, MEAS); pr.check(); return pr.problems, pr

def setv(i, **kw): return lambda p: it(p, i).update(kw)
BAD = [
    ("a property that does not exist", setv("reactor", colour="red"), "colour"),
    ("a time written wrongly", setv("pick_sign", start="line_01 + 2"), "not written the way"),
    ("volume below zero", setv("music_1", volume=-1), "below"),
    ("an unknown effect", setv("rewind", effects=[{"type": "sparkle"}]), "sparkle"),
    ("the same id twice", lambda p: it(p, "reactor").update(id="rewind"), "twice"),
    ("a resource that does not exist", setv("message_sticker", resource="pic_phone"), "pic_phone"),
    ("a style that does not exist", setv("message_sticker", style="fancy"), "fancy"),
    ("a region that does not exist", setv("pink_votes_card", crop="vote_orange"), "vote_orange"),
    ("a colour the character has not", setv("who_blue", recolor="teal"), "teal"),
    ("hanging on an item that is gone", lambda p: drop(p, "line_20"), "line_20"),
    ("hanging on words nobody says", setv("pick_sign", start="line_01.say(I sent a red).start"), "does not say"),
    ("words said more than once", setv("white_asked", start="line_33.say(White).start"), "times"),
    ("times in a circle", setv("line_02", start="line_03.end + 1"), "circle"),
    ("a shot before the one it follows", setv("pick_sign", start=0.5), "not after"),
    ("a hole at the start", setv("reactor", start=0.4), "hole"),
    ("a shot with its own end", setv("reactor", end=1.0), "until the next"),
    ("a sticker that outlives its shot", setv("message_sticker", end="rewind.end"), "its shot"),
    ("the egg at another speed", setv("pink_egg", source={"from": 0, "speed": 2}), "own speed"),
    ("footage past its end", setv("defeat_card", source={"from": 1009, "to": 1012}), "long"),
    ("music past its end", setv("music_2", source={"from": 100.0}), "long"),
    ("from and to the same", setv("medbay", source={"from": 355, "to": 355}), "hold"),
    ("two voice lines at once", setv("line_05", start="line_04.end - 1"), "speaks over"),
    ("a picture on the voice track", lambda p: track(p, "voice").append({"id": "x", "kind": "image", "resource": "pic_watch", "place": {"x": 1, "y": 1}, "height": 9, "start": 1}), "belong"),
    ("a sound used as a picture", setv("message_sticker", resource="whoosh_long"), "cannot"),
    ("a crop outside the picture", setv("pink_in_cafeteria", crop=[1000, 480, 2560, 900]), "sticks out"),
    ("stuck on something in another shot", setv("message_count", place={"on": "nine_min_watch"}), "same shot"),
    ("a change outside its item", lambda p: it(p, "sus_green").update(changes=[{"at": 2, "set": {"opacity": 0.5}}]), "outside the item"),
    ("a marker that does not exist", setv("body_banner_7", start="marker(turn)"), "turn"),
    ("a missing start", lambda p: it(p, "alarm_body_3").pop("start"), "start"),
    ("a way between shots on a sticker", setv("message_sticker", enter={"how": "push", "length": 0.3}), "only a shot"),
    ("a side that does not exist", setv("pick_sign", enter={"how": "push", "from": "middle", "length": 0.3}), "middle"),
    ("a way between shots longer than the shots", setv("pick_sign", enter={"how": "whip", "length": 30}), "at most"),
    ("a mask without its picture", setv("pick_sign", enter={"how": "mask", "length": 0.5}), "shape"),
    ("a ramp that stops", setv("pick_sign", ramp=[[0, 1], [1, 0]]), "above 0"),
    ("a ramp with steps going back", setv("pick_sign", ramp=[[0, 1], [0.6, 2], [0.4, 1]]), "begin at 0"),
    ("a count without a number", setv("message_count", text="many", reveal={"how": "count", "length": 1}), "number"),
    ("words following a thing that is not a voice line", setv("message_count", reveal={"how": "words", "with": "reactor"}), "voice line"),
    ("a glitch on a sticker", setv("message_sticker", effects=[{"type": "glitch"}]), "only the effect"),
    ("a dip on a sticker", setv("message_sticker", enter={"how": "dip", "length": 0.4}), "only a shot"),
    ("a colour on a push", setv("pick_sign", enter={"how": "push", "length": 0.3, "color": [255, 0, 0]}), "colour goes with dip"),
    ("a punch on a text", setv("message_count", effects=[{"type": "punch"}]), "only the effect"),
    ("a punch that shrinks", setv("pick_sign", effects=[{"type": "punch", "strength": 0.8}]), "above 1"),
    ("a flash on a glitch", setv("pick_sign", effects=[{"type": "glitch", "flash": 0.5}]), "goes with punch"),
    ("a repeat whose way there is longer than half a round", lambda p: it(p, "sus_green").update(changes=[{"at": "sus_green.start", "over": 0.3, "every": 0.4, "set": {"scale": 1.2}}]), "at most half"),
    ("until without every", lambda p: it(p, "sus_green").update(changes=[{"at": "sus_green.start", "until": "sus_green.end", "set": {"scale": 1.2}}]), "goes with every"),
    ("a slide in from a size", setv("message_sticker", enter={"how": "slide", "from": 0.5, "length": 0.3}), "from a side"),
    ("a dip as a way out", setv("message_sticker", exit={"how": "dip", "length": 0.3}), "way in"),
    ("an ease that does not exist", lambda p: it(p, "sus_green").update(changes=[{"at": "sus_green.start", "over": 0.2, "ease": "wobbly", "set": {"turn": 90}}]), "wobbly"),
]
GOOD_EDITS = [
    ("the pause after 'What' half a second longer", setv("line_17", start="line_16.end + 1.35"), lambda a, b: abs(b - a - 0.5) < 1e-6),
    ("the thought line after it cut out, and the next tied to the one before", lambda p: (drop(p, "line_23"), it(p, "line_24").update(start="line_22.end + 0.1"),
        drop(p, "i_type_it"), drop(p, "nana_and_gray"), drop(p, "cut_i_type_it")), lambda a, b: a - b > 2),
    ("a sticker put at the top", lambda p: it(p, "stop_sticker").update(place={"x": 300, "y": 150}), lambda a, b: a == b),
    ("a whip into a shot, a ramp, a glitch and a look on it", setv("pick_sign", enter={"how": "whip", "from": "left", "length": 0.25}, ramp=[[0, 1], [0.5, 0.3], [1, 2]],
        effects=[{"type": "glitch", "length": 0.3}, {"type": "grade", "look": "warm"}]), lambda a, b: a == b),
    ("a dip to white into a shot, a punch with a flash and a zoom blur on it", setv("pick_sign", enter={"how": "dip", "color": [255, 255, 255], "length": 0.4},
        effects=[{"type": "punch", "strength": 1.6, "flash": 0.8}, {"type": "zoom_blur", "strength": 0.1, "length": 0.2}]), lambda a, b: a == b),
    ("a sticker that slides in and pulses", setv("message_sticker", enter={"how": "slide", "from": "left", "length": 0.3},
        changes=[{"at": "message_sticker.start", "over": 0.3, "every": 0.6, "until": "message_sticker.start + 1.2", "set": {"scale": 1.15}}]), lambda a, b: a == b),
    ("a zoom between shots with a blur, a counter counting down", lambda p: (it(p, "pick_sign").update(enter={"how": "zoom", "blur": 0.3, "length": 0.4}),
        it(p, "message_count").update(reveal={"how": "count", "from": 6, "length": 1, "ease": "straight"})), lambda a, b: a == b),
    ("a text that types itself and flips", setv("message_count", reveal={"how": "letters", "length": 0.5}, changes=[{"at": "message_count.start", "over": 0.4, "ease": "elastic", "set": {"turn": 180}}]), lambda a, b: a == b),
]

fails = 0
base, pr0 = run(lambda p: None)
end0 = pr0.when(("project", "")) if pr0 else 0
if base: print("the example itself is not valid"); fails += 1
for name, edit, want in BAD:
    out, _ = run(edit); ok = any(want in f"{w} {t}" for w, t in out); fails += not ok
    print(("caught   " if ok else "MISSED   ") + name + (f"  ->  {next(f'{w}: {t}' for w, t in out if want in f'{w} {t}')}" if ok else f"  got {out[:2]}"))
for name, edit, want in GOOD_EDITS:
    out, pr = run(edit); ok = not out and want(end0, pr.when(("project", ""))); fails += not ok
    print(("stays valid  " if ok else "WRONG  ") + name + (f"  ->  {end0:.2f} s becomes {pr.when(('project', '')):.2f} s" if ok else f"  {out[:3]}"))
print("all good" if not fails else f"{fails} wrong"); sys.exit(1 if fails else 0)
