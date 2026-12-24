# Free check of the resource database and its tools (engine/flow_tools_resources.py, resources/). No model, nothing from the internet, nothing drawn. A small database of its own in Windows' temp folder, then the real one, only read.
#   python tools/test_resources.py
import os, sys, json, shutil, tempfile, types
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_resources_"); S = os.path.join(T, "shelf")
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), APP_NOTE=os.path.join(T, "state", "app.json"), SHELF_HOME=S); os.environ.pop("RESOURCES_HOME", None); os.makedirs(os.path.join(T, "state")); sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, str(more)[:900], flush=True)
def put(f, d): f = os.path.join(S, f); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8").write(d if isinstance(d, str) else json.dumps(d))
MADE = {"kind": "made here", "by": "the check", "when": "2026-12-24"}
def c(i, sec, what, words=(), use=None, rights=MADE, **k): return {"id": i, "section": sec, "what": what, "looks": "as it is called", "mood": ["calm"], "words": list(words), "fits": "a check", "not_for": "", "use": use or {"kind": "call", "kit": "2d", "call": f"{i}(g);"}, "restyle": "colour", "picture": "pictures/x.jpg", "rights": rights, **k}
put("sections.json", {s: {"what": s, "who": "all"} for s in ("poses", "marks", "fonts", "sounds")}); put("pictures/x.jpg", "x"); put("files/letters.ttf", "l" * 4000); put("files/OFL.txt", "licence"); put("files/tick.ogg", "t" * 900)
put("kits.json", {"2d": {"folder": "engine", "files": ["safe.py", "programs.py"]}, "raw": {"folder": "engine", "files": ["safe.py"]}})
put("cards/poses.json", [c("tired-sitting", "poses", "a tired person who sits, head hanging", ["exhausted", "chair"]), c("tired", "poses", "is tired: hanging head and arms", ["exhausted"]), c("sit-on-crate", "poses", "sits on a wooden box", ["chair"]), c("cheer", "poses", "cheers with both arms up", ["victory"])])
put("cards/marks.json", [c("arrow-bent", "marks", "a bent arrow that draws itself, any direction", ["hand", "drawn", "pointer"]), c("cross-red", "marks", "a red cross as if drawn with a felt pen", ["wrong"]), c("label-tape", "marks", "a word on tape with a drawn arrow", ["name"], {"kind": "row", "kit": "raw", "call": "{}"})])
OFL = {"kind": "OFL 1.1", "by": "A Maker", "page": "https://example.org/f", "words": "Open Font License", "checked": "2026-12-24 by the check"}
put("cards/fonts.json", [c("font-heavy", "fonts", "very heavy narrow letters", ["impact", "bold"], {"kind": "file", "file": "files/letters.ttf", "with": ["files/OFL.txt"]}, OFL)]); put("cards/sounds.json", [c("clock-tick", "sounds", "a clock ticks", ["time"], {"kind": "file", "file": "files/tick.ogg"}, {**OFL, "kind": "CC0"})])
import flow_tools as F, flow_tools_resources as D, resources as R, places
from flow import Broke
first = lambda w, *a, **k: next((x["id"] for _, x in D.find(w, *a, **k)), None)

# ---------- finding ----------
t("the owner's kind of words: a tired person sitting", first("a tired person sitting") == "tired-sitting", D.find("a tired person sitting"))
t("a small arrow that points left, hand drawn", first("a small arrow that points left, hand drawn") == "arrow-bent", D.find("a small arrow that points left, hand drawn"))
t("another word for the same: an exhausted man on a chair", first("an exhausted man on a chair") in ("tired-sitting", "tired"), D.find("an exhausted man on a chair"))
t("tired alone gives the plain one first", first("tired") == "tired")
t("what is not there is not made up", D.find("a red submarine with torpedoes") == [], D.find("a red submarine with torpedoes"))
t("one word of many is not enough", D.find("a cross old teacher shouting in school") == [], D.find("a cross old teacher shouting in school"))
t("the thing itself stands first: what comes after it may be missing", first("a tired person, on a red sofa beside an old lamp") in ("tired-sitting", "tired"), D.find("a tired person, on a red sofa beside an old lamp"))
t("a section that is not the agent's stays shut", first("a clock ticks", ["poses"]) is None and first("a clock ticks") == "clock-tick")
t("a thing of a kit that cannot be drawn there is not offered", first("a word on tape", ["marks"], drawn=["2d"]) != "label-tape" and first("a word on tape", ["marks"]) == "label-tape")
t("a file fits every kit", first("heavy letters", drawn=["2d"]) == "font-heavy")
t("empty words find nothing and break nothing", D.find("") == [] and D.find("the of and") == [])
t("a card as an agent reads it has no path in it", "files/" not in D.told(D.card("font-heavy")) and "CALL: arrow-bent(g);" in D.told(D.card("arrow-bent")))

# ---------- the tool, as a step of a workflow ----------
class Job:
    mode = None; procs = []
    def __init__(s, used, fixed="", folder=None, gives=("out",)): s.have, s.used, s.reads, s.gives = used, list(used), list(used), list(gives); s.agent = {"name": "Shelf", "fixed": [{"name": "Own resources", "text": fixed}]}; s.run = types.SimpleNamespace(folder=folder or os.path.join(T, "projects", "v"), name="v", d={"skill": "Test Kind"}, Q={g: {"kind": "list"} for g in (*gives, *used)})
    def read(s, x): return {"text": s.have[x], "files": []}
    def check(s): pass
def broke(f):
    try: f(); return ""
    except Broke as e: return str(e)
MINE = "Sections: poses, marks\nKits: 2d\nCards: 2"
r = F.TOOLS["res_find"]["fn"](Job({"needs": "## part 1\nNeeds: a tired person sitting; a red submarine\n\n## part 2\nNeeds: a bent arrow", "plan": "## Shot 1 | 1:After\nSeen: Mia sits\n\n## Shot 2 | 2:food\nSeen: a stomach\n\n## Shot 3 | 3:x\nSeen: nothing"}, MINE), None); x = r["out"]["text"]
t("the cards stand under the shot of the plan they are for", x.index("## Shot 1") < x.index("Seen: Mia") < x.index("[tired-sitting]") < x.index("## Shot 2") < x.index("[arrow-bent]") < x.index("## Shot 3"), x)
t("what is lacking is said there, with what to do", "NEED: a red submarine\n  NOT IN THE DATABASE" in x and r["out"]["data"]["lacking"] == ["a red submarine"], x)
t("and is written down for whoever fills the database", os.path.isfile(D.LACKING) and "a red submarine" in open(D.LACKING, encoding="utf-8").read() and D.LACKING.startswith(places.STATE) and places.STATE.startswith(T))
t("two things in one wish are two wishes", D.wishes("Needs: an empty plate and a cup; bread and butter") == ["an empty plate", "a cup", "bread and butter"], D.wishes("Needs: an empty plate and a cup; bread and butter"))
t("no more cards than the agent's own resource says", x.split("## Shot 2")[0].count("\n[") <= 2, x)
x2 = F.TOOLS["res_find"]["fn"](Job({"needs": "- a tired person\n- heavy letters"}), None)["out"]["text"]; t("a plain list without the word Needs works too, all sections when none is named", "[tired-sitting]" in x2 and "[font-heavy]" in x2, x2)
t("a section nobody knows stops the step in plain words", "no section posez" in broke(lambda: D.shelf_of({"fixed": [{"text": "Sections: posez"}]})))
t("a kit nobody knows too", "no kit 3d" in broke(lambda: D.shelf_of({"fixed": [{"text": "Kits: 3d"}]})))
say = lambda text: F.CHECKS["res_uses"](Job({}, MINE), {"shots": text})
t("the check: named items that are there and mine", say("code\nUses: tired-sitting, arrow-bent") == [])
t("the check: an invented item goes back with the nearest", any('no "arrow-bend"' in b and "arrow-bent" in b for b in say("Uses: arrow-bend")), say("Uses: arrow-bend"))
t("the check: an item of a foreign section, or of a kit that cannot draw here, goes back", any("sounds" in b for b in say("Uses: clock-tick")) and any("kit raw" in b for b in say("Uses: label-tape")))
t("a list of code in square brackets is no item", D.named("g.line([[0, 1]]); x[abc-def]") == [])

# ---------- into the video ----------
v = os.path.join(T, "projects", "v"); os.makedirs(v); r = F.TOOLS["res_fetch"]["fn"](Job({"shots": "Uses: tired-sitting, font-heavy\n\nUses: clock-tick, nowhere-there"}, folder=v), None); got = r["out"]["data"]["items"]
t("files are laid into the video, with their licence", os.path.isfile(got["font-heavy"]["file"]) and os.path.isfile(os.path.join(v, "shelf", "font-heavy", "OFL.txt")) and got["font-heavy"]["file"].startswith(v.replace("\\", "/")), got)
t("a drawn thing is named with its kit, nothing is copied", got["tired-sitting"]["kit"] == "2d" and not os.path.isdir(os.path.join(v, "shelf", "tired-sitting")))
t("the list says where each comes from and its rights", "font-heavy" in r["out"]["text"] and "OFL 1.1, by A Maker, https://example.org/f" in r["out"]["text"] and "Named, but not in the database: nowhere-there" in r["out"]["text"], r["out"]["text"])
n = len(R.ledger("Test Kind")); D.fetch(["font-heavy"], v, "Test Kind", v); t("the same again is not copied and not booked twice", len(R.ledger("Test Kind")) == n == 1, R.ledger("Test Kind"))
R.set_allowance("Small Kind", storage_mb=0.001)
def over():
    try: D.fetch(["font-heavy"], os.path.join(T, "projects", "w"), "Small Kind", "w"); return False
    except R.Over: return not os.path.exists(os.path.join(T, "projects", "w", "shelf", "font-heavy"))
t("over the user's storage limit nothing is copied, and he is asked", over() and len(R.questions("Small Kind")) == 1)
def climbs():
    try: D.path_of("../engine/safe.py"); return True
    except ValueError: return False
t("a card cannot name a file outside the database", not climbs())

# ---------- what a kind of video needs ----------
put("needs/test_kind.json", {"skill": "Test Kind", "sections": ["poses", "fonts"], "kits": ["2d"], "items": ["font-heavy", "gone-item"], "asks the user for": ["your logo"], "not there yet": [{"what": "a handwritten font"}]}); q = D.needs("Test Kind")
t("before the first video: so many MB, what is here, what is missing, what he is asked for", q["have"] == ["font-heavy", "2d"] and q["missing"] == ["gone-item", "a handwritten font"] and "your logo" in q["says"] and q["mb"] > 0, q)
t("a kind without a list says nothing", D.needs("Unknown Kind") is None)

# ---------- the look after the database ----------
t("a good database has no fault", D.faults() == [], D.faults())
put("cards/sounds.json", [c("clock-tick", "sounds", "a clock ticks", ["time"], {"kind": "file", "file": "files/tick.ogg"}, {"kind": "CC BY-SA 4.0"}), c("bell", "sounds", "a bell", ["ring"], {"kind": "file", "file": "files/none.ogg"}, {"kind": "CC0"}), c("tired", "sounds", "a yawn", ["x"], {"kind": "file", "file": "files/tick.ogg"}, MADE)]); os.utime(os.path.join(S, "cards", "sounds.json"), (1, 1)); B = "\n".join(D.faults())
t("a licence that may not lie here is found", 'clock-tick: rights "CC BY-SA 4.0" may not lie here' in B, B)
t("rights without page and maker, a missing file, an id twice are found", "bell: rights need by, page, words and checked" in B and "bell: its file is not there" in B and "tired: twice" in B, B)

put("sections.json", {s: {"what": s, "who": "all"} for s in ("poses", "marks", "fonts", "sounds", "music")}); put("cards/sounds.json", []); put("files/song.ogg", "s" * 900)
put("cards/music.json", [c("music-home", "music", "calm music", ["explaining"], {"kind": "file", "file": "files/song.ogg"}, {**OFL, "kind": "CC0"}, picture=None)]); put("cards/poses.json", []); put("cards/marks.json", []); put("cards/fonts.json", [])
t("music needs no still, and is found by its mood", D.faults() == [] and first("calm music", ["music"]) == "music-home", D.faults())

# ---------- the real one, only read ----------
D.HOME = os.path.join(APP, "resources"); D._KEPT.clear()
if os.path.isdir(os.path.join(D.HOME, "cards")):
    C = D.cards(); B = D.faults(); t(f"the real database: {len(C)} items, no fault", len(C) > 100 and not B, "\n".join(B)[:800])
    n = [c["section"] for c in C.values()]; t(f"real: there is music and sound to choose from ({n.count('music')} and {n.count('sounds')})", n.count("music") >= 20 and n.count("sounds") >= 40)
    for w, s in (("tense music", "music"), ("sad piano music", "music"), ("calm music under an explanation", "music"), ("playful music", "music"), ("coins falling", "sounds"), ("a knock on a door", "sounds"), ("typing on a keyboard", "sounds"), ("rain falling", "sounds")): t(f"real: {w} -> something", D.find(w, [s]), D.find(w, [s]))
    L = [("a tired person sitting", "animation", ("tired-sitting",)), ("a small arrow that points left, hand drawn", "", ("arrow-bent",)), ("green meadow under the sun", "", ("meadow-day", "house-in-summer")), ("inside of a blood vessel", "", ("inside-blood-vessel",)), ("an alarm clock", "", ("clock",)), ("a brain", "", ("brain",)), ("a dog", "", ("dog-standing", "dog-sitting")), ("a line over years", "", ("line-over-years",)), ("a green tick", "", ("tick-green",)), ("a price crossed out", "", ("price-tag-paper",)), ("a kitchen room in early afternoon", "", ("kitchen", "kitchen-table")), ("a woman walking briskly, then joyful with arms raised", "", ("walk",)), ("a dog running happily beside a person", "", ("dog-standing", "dog-sitting")), ("red blood cells drifting along", "", ("inside-blood-vessel",))]
    for w in ("a stomach cut open, large, kneading food", "a person sitting at a desk with computer and lamp", "bites of food, such as bread and apple pieces", "a sugar cube"): t(f"real, not there and not made up: {w}", not D.find(w, None, 1, .62), D.find(w, None, 1, .62) and D.find(w)[0][1]["id"])
    for w, _, good in L: t(f"real: {w} -> {good[0]}", first(w) in good, [(s, x["id"]) for s, x in D.find(w)])

    for f in sorted(os.listdir(os.path.join(D.HOME, "needs"))): q = D.needs(f[:-5]); t(f"real: what \"{q['skill']}\" needs can be said", q["mb"] >= 0 and all(s in D.sections() for s in q["sections"]) and not [m for m in q["missing"] if m in q["have"]], q)
shutil.rmtree(T, ignore_errors=True); print(f"\n{ok} ok, {bad} failed"); sys.exit(bool(bad))
