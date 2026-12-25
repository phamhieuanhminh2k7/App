# Free checks of how a project gets cheaper from video to video (engine/flow_grow.py): the store, the shadow, the comparison, the switch, the way back. No model is called,
# nothing is paid, no sound: the workers are played here. Everything lies in a folder of its own.      python tools/test_grow.py
import os, re, sys, json, time, types, shutil, tempfile, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_grow_")
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock"), GROW_WAIT="0.05", LEARN_WAIT="99999"); os.environ.pop("FLOW_STAND_IN_WAIT", None)
open(os.environ["FLOW_STAND_IN"], "w").write("{}"); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import flow_skill as FS, flow, flow_work as FW, flow_app, flow_grow as G, flow_learn as FL
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1200], flush=True)
def wait(cond, s=10):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.02)
    return bool(cond())
app_ = types.SimpleNamespace(show=None, change=threading.RLock(), address="", key="", tell=lambda o: None, settings=None, phone=types.SimpleNamespace(inbox=lambda *a, **k: []))
CALLS = []; PLAY = [None]
class Worker:
    """played: PLAY[0](call) -> its answer. Haiku costs 1 credit an answer, the lean Sonnet 3, the agent's own Sonnet 40"""
    def __init__(self, x): self.x, self.worth, self.use, self.names = x, 0.0, {"new": 100, "read": 0, "out": 10}, None
    def ask(self, text, pics=()):
        self.x.text, self.x.pics = text, pics; a = PLAY[0](self.x); self.worth += 0.001 if self.x.model == "haiku" else 0.003 if self.x.lean else 0.04
        if isinstance(a, Exception): raise a
        return a
    def close(self): pass
def plain(self, job, model, prompt, who, why, effort=None): job.check(); x = types.SimpleNamespace(who=who, why=why, model=model, system=prompt, text="", lean=True, key=job.key, video=job.run.title()); CALLS.append(x); w = Worker(x); w.by = model; return w
def worker(self, job, tools, turns=None, prompt=None, who=None, piece=""): x = types.SimpleNamespace(who="again" if "~" in job.key else "agent", why=job.mode, model="sonnet", system=prompt or "", text="", lean=False, key=job.key, video=job.run.title()); CALLS.append(x); return Worker(x)
FW.Maker.plain, FW.Maker.worker = plain, worker
F = flow_app.Flows(app_); F.show = lambda run: None; F.heard_of = lambda n: None
SKILL = lambda **k: {"resources": [{"id": "topic", "name": "Topic", "type": "variable", "kind": "text"}, {"id": "script", "name": "Script", "kind": "text"}, {"id": "plan", "name": "Plan", "kind": "list"}],
    "agents": [{"id": "writer", "name": "Writer", "model": "sonnet", "reads": ["topic"], "instructions": "Write it.", "steps": [{"works": ["write the script"], "gives": ["script"]}]}, {"id": "planner", "name": "Planner", "model": "sonnet", "reads": ["script"], "instructions": "Plan it.", "steps": [{"works": ["plan the shots"], "gives": ["plan"]}], **k}]}
SCRIPT = lambda s: f"What if {s} worked on everything? You would break one block. Then the whole hill falls down. Now you know why {s} is hidden."
PLAN = lambda s, **k: json.dumps({"shots": [{"id": f"s{n}", "from": 3 * n, "to": 3 * n + 3, "camera": k.get("camera", "slow push"), "speed": k.get("speed", 0.4), "shows": f"{s} in shot {n}"} for n in range(k.get("rows", 5))]})
def usual(x, **k):
    s = x.video.split()[0]; plan = x.key.startswith("planner"); g = "plan" if plan else "script"; w = PLAN(s, **k) if plan else SCRIPT(s)
    if x.who in ("checker", "manager"): return '{"faults": []}'
    if x.who in ("judge", "watcher"): return '{"notes": []}'
    if x.who == "keeper": return json.dumps({"notes": [], "join": []})
    return f"=== {g} ===\n{w}"
PLUS = {}
def project(name, on=True, **k):
    n = FS.new(name, SKILL(**k)); on and G.switch(n, {"do": "on", "set": {"split": "two", "checker": True, "above": "look", "parts": True, **PLUS}}); return n
def video(skill, title, play=usual, more=None, grow=True):
    """one video from its topic to the end, and what the app does after it"""
    PLAY[0] = play; CALLS.clear(); d = os.path.join(T, "state", "projects", title); os.makedirs(d, exist_ok=True); json.dump({"title": title}, open(os.path.join(d, "project.json"), "w")); json.dump({"skill": skill, "branch": "main", "materials": []}, open(os.path.join(d, "flow.json"), "w"))
    r = flow.FlowRun(d, FW.Maker(F)); r.give("topic", {"text": title}); r.start(); wait(lambda: r.r["state"] == "finished" or any(s["state"] == "failed" for s in r.S.values()))
    if more: more(r)
    if grow: G.grow(r, FW.Maker(F))
    return r
def note(r, on, text): r.note(on, text); wait(lambda: r.R[on]["state"] == "approval"); r.approve(on); wait(lambda: r.r["state"] == "finished")
B = lambda n, k: G.mine(FS.read(n), k); who = lambda key=None: [f"{x.who}:{x.why}" for x in CALLS if key is None or x.key.startswith(key)]

# ---------- the numbers ----------
a, b = PLAN("cake"), PLAN("cake", speed=0.8); C_ = G.compare(a, b)
t("two tables are compared column by column", C_["camera"] == 1 and C_["speed"] == 0.5 and C_["rows"] == 1 and "id" not in C_, C_)
t("a table drawn with | is read too", G.rows_of("x\n| id | size |\n|---|---|\n| a | 3 |\n| b | 4 |") == [{"id": "a", "size": "3"}, {"id": "b", "size": "4"}])
t("a missing row and a missing table cost", G.compare(a, PLAN("cake", rows=3))["rows"] == 0.6 and G.compare(a, "nothing here") == {"rows": 0.0})
t("the same feel is not the same words", G.alike(G.feel(SCRIPT("cake")), G.feel(SCRIPT("boats"))) > 0.95 > G.alike(G.feel(SCRIPT("cake")), G.feel("One long sentence " * 40)) and G.alike(G.feel(a), G.feel(PLAN("boat"))) > 0.95 > 0.9 > G.alike(G.feel(a), G.feel(PLAN("boat", speed=2, camera="whip", rows=12))), (G.alike(G.feel(SCRIPT("cake")), G.feel(SCRIPT("boats"))), G.alike(G.feel(a), G.feel(PLAN("boat")))))
t("a rule's check: words, a sentence, a phrase, a column", G.run_check({"count": "words", "op": "max", "value": 5}, SCRIPT("x")) and G.run_check({"first": "sentence", "op": "max", "value": 3}, SCRIPT("x")) and G.run_check({"says": "hill", "op": "never"}, SCRIPT("x")) and not G.run_check({"says": "hill", "op": "always"}, SCRIPT("x")) and len(G.run_check({"field": "speed", "op": "max", "value": 0.3}, a)) == 5 and not G.run_check({"field": "camera", "op": "in", "value": ["slow push"]}, a) and len(G.run_check({"field": "shows", "op": "most_words", "value": 3}, a)) == 5 and not G.run_check({"field": "shows", "op": "most_words", "value": 4}, a))
t("a check that is not of the form is none", not any(map(G.good_check, [None, {}, {"field": "x"}, {"count": "smiles", "op": "min", "value": 1}, {"says": "", "op": "never"}, {"field": "x", "op": "in", "value": "a"}])) and G.good_check({"field": "x", "op": "in", "value": ["a"]}))
u = G.merged("Before\n" + PLAN("cake", speed="?") + "\nafter", PLAN("cake", speed=0.7, camera="other"), ["speed"]); t("one column of another worker goes into the table, nothing else of his", G.rows_of(u)[0]["speed"] == 0.7 and G.rows_of(u)[0]["camera"] == "slow push" and u.startswith("Before") and u.endswith("after"))
t("  ... the same in a table drawn with |", G.merged("| id | a | b |\n|---|---|---|\n| 1 | ? | x |", "| id | a | b |\n|---|---|---|\n| 1 | 7 | y |", ["a"]).splitlines()[-1] == "| 1 | 7 | x |")

# ---------- off, and the first video ----------
N0 = project("Off", on=False); video(N0, "Cake 0"); t("a project that has not switched it on: as always, nothing is kept", who() == ["agent:", "agent:"] and not FS.read(N0).get("grow"), who())
N = project("Shorts"); r = video(N, "Cake 1")
t("the first video: Sonnet, its approved work is kept, no shadow", not [x for x in CALLS if "~" in x.key] and [w["title"] for w in B(N, "writer.0")["works"]] == ["Cake 1"] and B(N, "writer.0")["runs"][0]["credits"] == 40, who())

# ---------- the shadow ----------
r = video(N, "Boats 2"); W = [x for x in CALLS if x.key.startswith("writer.0~")]; ag = next(x for x in CALLS if x.key == "writer.0"); R = B(N, "writer.0")["runs"][-1]
t("the second video: Sonnet is told the first one's approved work", "YOUR LAST APPROVED WORKS" in ag.text and "What if Cake worked" in ag.text)
t("the shadow: two makers, the manager, a second Sonnet as the yardstick, each of the two read alone; no checker while there is no rule", sorted(x.who for x in W) == ["again", "judge", "judge", "maker", "maker", "manager"], [x.who for x in W])
t("  ... the shadow never sees this video's own work", all("What if Boats" not in x.text for x in W if x.who in ("maker", "again")))
t("  ... its price is beside the video, not in it", r.S["writer.0"]["credits"] == 40 and R["shadow"]["credits"] == 5 and R["learning"] == 5 + 40 + 6, R)
t("  ... each call is in the ledger as learning", {json.loads(l)["for"] for l in open(os.path.join(r.folder, "flow", "ledger.jsonl"))} == {"learning"})
t("  ... the yardstick and what was compared are kept, the works lie beside the video", R["yard"] and R["near"] == {"text": 1.0} and os.path.isfile(os.path.join(r.folder, "flow", "grow", "writer.0.json")) and R["steady"] > 0.9, R)
t("nothing goes over after one good shadow", B(N, "writer.0")["who"] == "sonnet" and "1 of 2" in B(N, "writer.0")["why"], B(N, "writer.0")["why"])
r = video(N, "Doors 3"); t("two in a row, and the videos are alike: both agents go over, the history says it", (B(N, "writer.0")["who"], B(N, "planner.0")["who"]) == ("cheap", "cheap") and any("goes over" in h["did"] for h in FS.read(N)["history"]), B(N, "planner.0")["why"])

# ---------- the cheap way at work ----------
E, _ = FL.expected(r); r = video(N, "Rails 4"); t("the fourth video: no Sonnet writes any more, the manager looks", not [x for x in CALLS if x.who == "agent"] and sorted(who("writer.0")) == ["maker:first 1", "maker:first 2", "manager:look"], who())
t("  ... it costs 5 instead of 40, in the video itself, and no shadow runs beside it", r.S["writer.0"]["credits"] == 5 and B(N, "writer.0")["runs"][-1]["who"] == "cheap" and not [x for x in CALLS if "~" in x.key], (r.S["writer.0"]["credits"], who()))
v = G.view(N); w = next(a for a in v["agents"] if a["step"] == "writer.0"); t("he can see it: who, the price before and now, the share of the Sonnet above", (w["who"], w["price"]["sonnet"], w["price"]["cheap"], w["share of the Sonnet above"]) == ("cheap", 40, 5, 0.6) and len(w["videos"]) == 4 and [m["to"] for m in v["moves"]] == ["cheap", "cheap"], w)
video(N, "Maps 5"); video(N, "Lamps 6"); video(N, "Bells 7"); t("three looks without a fault: the manager looks at every third video only", "manager:look" not in who(), who())
video(N, "Ropes 8"); video(N, "Nets 9"); t("  ... and then again", "manager:look" in who(), who())

# ---------- the way back ----------
r = video(N, "Fires 10", more=lambda r: note(r, "script", "the first line is too slow, start with the thing itself")); b = B(N, "writer.0")
t("his note on cheap work: back to Sonnet at once, with the reason, and Sonnet does the note", b["who"] == "sonnet" and "your note in Fires 10" in b["why"] and "agent:note" in who("writer.0") and b["need"] == 3 and B(N, "planner.0")["who"] == "cheap", (b["who"], b["why"], who("writer.0")))
def fails(x): return "=== plan ===\n" if x.who == "maker" and x.key == "planner.0" else usual(x)
r = video(N, "Pumps 11", fails); t("the small workers do not get through: Sonnet does it in the same video, and he is told", r.r["state"] == "finished" and "agent:" in who("planner.0") and any("did not get through" in x["text"] for x in r.r["says"]) and r.load_content("plan", 1)["text"].startswith("{"), who("planner.0"))
E = FL.expected(r)[0]; t("back on Sonnet the expected price is Sonnet's, so nothing stops at Haiku's ceiling", E["writer.0"]["credits"] >= 40, E)
video(N, "Wells 12", fails); t("  ... twice in a row: the agent goes back", B(N, "planner.0")["who"] == "sonnet" and "two videos in a row" in B(N, "planner.0")["why"], B(N, "planner.0")["why"])
M = project("Drift"); [video(M, x) for x in ("Cake a", "Boats b", "Doors c")]; video(M, "Rails d", lambda x: usual(x, speed=3, camera="whip pan now", rows=16)); t("cheap work that leaves the usual feel: back, and it says how far", B(M, "planner.0")["who"] == "sonnet" and "does not feel like" in B(M, "planner.0")["why"] and B(M, "writer.0")["who"] == "cheap", B(M, "planner.0")["why"])

# ---------- not good enough ----------
M = project("Far"); far = lambda x: '{"notes": ["the camera flies"]}' if x.who == "judge" and "whip pan" in x.text.split("THE WORK")[-1] else usual(x, speed=3, camera="whip pan", rows=9) if x.who == "maker" else usual(x); [video(M, x, far) for x in ("Cake a", "Boats b", "Doors c")]; t("a shadow that is not near stays a shadow", B(M, "planner.0")["who"] == "sonnet" and not {"camera", "speed", "rows"} & set(B(M, "planner.0")["parts"]) and B(M, "writer.0")["who"] == "cheap", B(M, "planner.0")["why"])
M = project("Refused"); no = lambda x: '{"notes": ["it is about another thing"]}' if x.who == "judge" and x.why == "cheap" else usual(x); [video(M, x, no) for x in ("Cake a", "Boats b", "Boats c")]
t("a shadow on which the owner would write more notes than on Sonnet's first version does not go over, however near", B(M, "writer.0")["who"] == "sonnet" and B(M, "writer.0")["runs"][-1]["judged"] == {"cheap": ["it is about another thing"], "first": []}, B(M, "writer.0")["runs"][-1])
M = project("Strict"); no = lambda x: '{"notes": ["not good"]}' if x.who == "judge" else usual(x); [video(M, x, no) for x in ("Cake a", "Boats b", "Boats c")]; t("  ... a judge who finds something in both holds it against neither", B(M, "writer.0")["who"] == "cheap", B(M, "writer.0")["why"])
M = project("Blind"); PL = lambda x: usual(x, speed=9, camera="whip pan", rows=9) if x.who == "maker" else usual(x); [video(M, x, PL) for x in ("Cake a", "Boats b", "Boats c")]; t("a judge who finds nothing is not enough: work much further from the approved one than a second Sonnet's does not go over whole", B(M, "planner.0")["who"] == "sonnet" and not {"speed", "camera"} & set(B(M, "planner.0")["parts"]), (B(M, "planner.0")["why"], B(M, "planner.0")["parts"]))
M = project("Uneven"); k_ = [0]
def uneven(x): return usual(x, speed=[0.4, 3][len(x.video) % 2], rows=[4, 14][len(x.video) % 2], camera=["slow", "whip"][len(x.video) % 2])
[video(M, x, uneven) for x in ("Cake a", "Boats b", "Rail c")]; t("near, but the videos are not alike: approved is not consistent, nothing goes over", B(M, "planner.0")["who"] == "sonnet" and "not alike" in B(M, "planner.0")["why"], B(M, "planner.0")["why"])

S_ = {**G.SET, "tries": 2, "rest": 3}; sh = lambda *L: {"since": 0, "runs": [{"at": n + 1, **({"shadow": 1} if x else {})} for n, x in enumerate(L)]}
t("learning does not cost for ever: after so many shadows without a switch, only every third video has one", [G.due(sh(*L), S_) for L in ((), (1,), (1, 1), (1, 1, 0), (1, 1, 0, 0), (1, 1, 0, 0, 1))] == [True, True, False, False, True, False])
FAULT = '{"faults": [{"where": "x", "problem": "the point is missing", "fix": "say it"}]}'
def forms(above, split="two"):
    M = project(f"Above {above} {split}"); G.switch(M, {"do": "set", "set": {"above": above, "split": split}}); video(M, "Cake a"); video(M, "Boats b", lambda x: FAULT if x.who == "manager" and x.why in ("look", "table") else "Think of the hill." if x.why == "before" else '{"best": "B"}' if x.who == "chooser" else "=== nothing ===" if x.why == "hand" else usual(x)); W = [x for x in CALLS if x.key == "writer.0~cheap"]; return [f"{x.who}:{x.why}" for x in W], W
w, X = forms("look"); t("the Sonnet above looks: it names a fault, a small worker mends it", w[-2:] == ["manager:look", "fixer:the manager's faults"] and "the point is missing" in X[-1].text and "THE WORK\n" in X[-2].text, w)
w, X = forms("table"); t("  ... or it reads only the table, not the work", "manager:table" in w and "What if Boats" not in next(x for x in X if x.who == "manager").text, w)
w, X = forms("hand"); t("  ... or it writes its change itself", w[-1] == "manager:hand" and "fixer" not in " ".join(w), w)
w, X = forms("brief"); t("  ... or it says it before", w[0] == "manager:before" and all("Think of the hill." in x.text for x in X if x.who == "maker") and X[0].model == "sonnet", w)
w, X = forms("never", "four"); t("four makers and a chooser; a thinker first; one alone", sorted(w) == ["chooser:best"] + [f"maker:first {n}" for n in range(1, 5)] and forms("never", "outline")[0][0] == "thinker:before" and forms("never", "one")[0] == ["maker:first 1"], w)

# ---------- only a part of the job ----------
M = project("Parts"); part = lambda x: '{"notes": ["too fast"]}' if x.who == "judge" and '"speed": 9' in x.text.split("THE WORK")[-1] else usual(x, speed=9, rows=5) if x.who == "maker" and x.key.startswith("planner") else usual(x); [video(M, x, part) for x in ("Cake a", "Boats b", "Doors c")]; b = B(M, "planner.0"); t("one column is far off, the others hold: only those go over", b["who"] == "sonnet" and "camera" in b["parts"] and "speed" not in b["parts"], (b["parts"], b["why"], b["runs"][-1]["near"]))
def open_(x):
    if x.who == "agent" and x.key == "planner.0": return "=== plan ===\n" + json.dumps({"shots": [{**s, **{c: "?" for c in b["parts"]}} for s in json.loads(PLAN("Rails"))["shots"]]})
    return PLAN("Rails", speed=9) if x.who == "filler" else part(x)
r = video(M, "Rails d", open_); p = json.loads(r.load_content("plan", 1)["text"])["shots"]; a_ = next(x for x in CALLS if x.key == "planner.0" and x.who == "agent"); t("  ... Sonnet leaves them open, a small worker fills them, Sonnet's own column stays", "Write only ? there" in a_.text and p[0]["camera"] == "slow push" and p[0]["speed"] == 0.4 and "filler:" in " ".join(who("planner.0")), (p[0], who("planner.0")))

# ---------- the rules ----------
M = project("Rules"); keep = lambda rule, check=None, same=None: lambda x: json.dumps({"notes": [{"note": 1, "same_as": same, "rule": rule, "check": check}]}) if x.who == "keeper" else usual(x)
video(M, "Cake a", keep("Not one word more than thirty.", {"count": "words", "op": "max", "value": 30}), lambda r: note(r, "script", "too long")); b = B(M, "writer.0"); t("a note becomes one rule with a check, and what it came from", len(b["rules"]) == 1 and b["rules"][0]["check"]["value"] == 30 and b["rules"][0]["note"] == "too long", b["rules"])
r = video(M, "Boats b", keep("", None, 1), lambda r: note(r, "script", "again too long")); b = B(M, "writer.0"); t("the same note in the next video makes no second rule: it is worth more", len(b["rules"]) == 1 and len(b["rules"][0]["from"]) == 2, b["rules"])
t("  ... and the rule reaches Sonnet, the makers and the checker", all("Not one word more than thirty" in x.text for x in CALLS if x.who in ("agent", "maker", "checker") and x.why != "note" and x.key.startswith("writer")) and "checker:rules" in who("writer.0~"), who("writer.0~"))
G.grow(r, FW.Maker(F)); t("the same video looked at twice counts once", len(B(M, "writer.0")["runs"]) == 2 and len(B(M, "writer.0")["works"]) == 2)
long_ = lambda x: f"=== script ===\n{SCRIPT('x')} {'And so it goes on for a while. ' * 4}" if x.key.startswith("writer") and x.who == "agent" else usual(x); video(M, "Doors c", long_); g1 = B(M, "writer.0")["rules"][0]["against"]; video(M, "Rails d", long_); t("approved work breaks a rule twice: it is let go", g1 == 1 and not B(M, "writer.0")["rules"] and "Not one word more than thirty." in B(M, "writer.0")["gone"], B(M, "writer.0")["rules"])
R0 = {"rules": [{"text": f"rule {i} about {w}", "from": ["a"] if i > 2 else ["a", f"b{i}"], "against": 0, "note": ""} for i, w in enumerate("apples boats cakes doors eggs fires gates hills inks jars kites".split())]}; run_ = types.SimpleNamespace(name="v"); G.taught(R0, {"join": [{"rules": [2, 3], "rule": "boats and cakes"}]}, [], run_, {}, 9); t("rules that say the same are joined, and no more than the most stay; the oldest seen once goes first", len(R0["rules"]) == 9 and any(r["text"] == "boats and cakes" for r in R0["rules"]) and R0["rules"][0]["text"] == "rule 0 about apples", [r["text"] for r in R0["rules"]])
bad_rule = keep("Always say moon.", {"says": "moon", "op": "always"}); video(M, "Maps e", bad_rule, lambda r: note(r, "script", "nicer")); t("a check that the approved work itself breaks is not kept; the words are", B(M, "writer.0")["rules"] and "check" not in B(M, "writer.0")["rules"][0], B(M, "writer.0")["rules"])
x = G.readable(M); t("the store reads as a text", "## Rules from the notes" in x and "Always say moon." in x and "## Approved: Maps e" in x)

M = project("Opus"); FS.apply(M, None, [{"op": "agent.set", "id": "writer", "set": {"model": "opus"}}]); [video(M, x) for x in ("Cake a", "Boats b", "Doors c")]; t("an Opus agent keeps and learns, but has no shadow and does not go over; the Sonnet beside it does", len(B(M, "writer.0")["works"]) == 3 and not any(x.key.startswith("writer.0~") for x in CALLS) and (B(M, "writer.0")["who"], B(M, "planner.0")["who"]) == ("sonnet", "cheap"), B(M, "writer.0")["why"])
SUB = lambda *L: "| id | text | colour |\n|---|---|---|\n" + "\n".join(f"| {i} | {a} | {b} |" for i, (a, b) in enumerate(L)); yel = {"field": "colour", "op": "equals", "value": "yellow", "where": {"field": "text", "has": "number"}}
t("a check may hold only for some rows: a number in figures or in words is yellow", G.good_check(yel) and len(G.run_check(yel, SUB(("33 tonnes", "white"), ("twenty men", "white"), ("he runs", "white"), ("4 cats", "yellow")))) == 2)
t("one slip in a table is a slip, more is another wish", not G.broken(yel, SUB(*[("4 cats", "yellow")] * 4, ("5 dogs", "white"))) and G.broken(yel, SUB(("4 cats", "yellow"), ("5 dogs", "white"))))
three = [{"out": {"script": "One two three four five six. " * n}} for n in (10, 11, 10)]; H = G.habits(three); t("numbers in which three approved videos are alike are a habit, held by code", H["script"]["words"] == (57, 69) and not G.habits(three[:2]) and G.out_of_habit(H, {"script": "One two. " * 5})[0].startswith("words: 10; in his approved videos it is 57 to 69") and not G.out_of_habit(H, three[0]["out"]), H)
M = project("Habit"); short = lambda x: "=== script ===\nCake is big. It falls." if x.who == "maker" and x.key.startswith("writer") else usual(x); [video(M, x, short) for x in ("Cake a", "Boats b", "Doors c", "Rails d")]; fx = [x for x in CALLS if x.who == "fixer" and x.key.startswith("writer")]; t("  ... told to the workers, and a work outside them is mended", "alike in these numbers" in next(x for x in CALLS if x.key == "writer.0").text and fx and "in his approved videos it is" in fx[0].text, who("writer.0"))
M = project("Checks"); chk = lambda x: '{"checks": [{"rule": 1, "check": {"count": "words", "op": "max", "value": 60}}]}' if x.who == "keeper" and x.why == "checks" else keep("Keep it short.")(x); video(M, "Cake a", chk, lambda r: note(r, "script", "shorter")); t("a rule that came without a check is asked for one, once", B(M, "writer.0")["rules"][0]["check"]["value"] == 60, B(M, "writer.0")["rules"])
M = FS.new("Usual", SKILL()); G.switch(M, {"do": "on"}); [video(M, x) for x in ("Cake a", "Boats b", "Doors c")]; r = video(M, "Rails d"); t("as it stands without any setting: one maker, code, and a Sonnet above that reads only a table", who("writer.0") == ["maker:first 1", "manager:table"] and r.S["writer.0"]["credits"] == 4, who("writer.0"))
M = project("Some"); G.switch(M, {"do": "set", "set": {"shadows": ["planner"]}}); [video(M, x) for x in ("Cake a", "Boats b")]; t("an agent may keep and learn without a shadow", B(M, "writer.0")["works"][-1]["title"] == "Boats b" and not any(x.key.startswith("writer.0~") for x in CALLS) and any(x.key == "planner.0~cheap" for x in CALLS))
import flow_tools_mc as MC
WD = [(f"w{i}", 1 + 10 * i) for i in range(60)]; J_ = types.SimpleNamespace(key="planner.0", mode="", step={"check": "ms_plan"}, used=["seconds"], read=lambda x: {"text": "The video has 600 pictures. " + " ".join(f"{w}@{n}" for w, n in WD)}); shot = lambda n, a, b, w0, w1, ev, place="blue-yard": f"## Shot {n} | {a}-{b} | place: {place}\nWords: {' '.join(w for w, _ in WD[w0:w1])}\nHappens: {ev}\nCamera: near\n\n"
PL = "Received: ok\n\n## Places\n- blue-yard: (grass) a yard\n\n" + "".join(shot(n + 1, 1 + 47 * n, 47 + 47 * n, 5 * n, 5 * n + 5, f'at picture {60 * n + 9}, on "w{5 * n + 3}": he jumps, through his eyes') for n in range(12)); P2 = G.plan_numbers(J_, {"plan": PL})["plan"]; S2 = MC.shots_of(P2)
t("the shot plan: code looks up every number in the voice's seconds, the worker only says which words", [(s["first"], s["last"]) for s in S2[:2]] == [(1, 50), (51, 100)] and S2[-1]["last"] == 600 and 'at picture 81, on "w8"' in P2 and MC.places_of(P2) == ["blue_yard"] and S2[0]["place"] == "blue_yard", P2[:900])
t("  ... nothing is left for a model to correct but what is no number", not [x for x in MC.mc_plan(J_, {"plan": P2}) if "begins at" in x or "place" in x], MC.mc_plan(J_, {"plan": P2}))
t("  ... a step with several checks is no trouble", G.mended(types.SimpleNamespace(key="x.0", step={"check": ["a", "b"]}), {"x": "y"}) == {"x": "y"} and G.of_check({"b": 7}, {"check": ["a", "b"]}) == 7)
SL = "## Places\n- yard: (grass) a yard\n\n" + "".join(shot(n + 1, 1 + 50 * n, 50 + 50 * n, 5 * n, 5 * n + 5, f'at {1 + 50 * n} "w{5 * n}" he looks, through his eyes; at {31 + 50 * n} "w{5 * n + 3}" he runs', "yard") for n in range(12)); C2 = G.cut_on_action(SL, WD, 600); S3 = MC.shots_of(C2)
t("  ... shots that do not get shorter toward the end are cut on the second thing that happens, and nothing is lost", "shorter than the first" in " ".join(MC.mc_plan(J_, {"plan": SL})) and not MC.mc_plan(J_, {"plan": C2}) and [s["n"] for s in S3] == list(range(1, len(S3) + 1)) and C2.count("he runs") == 12 and C2.count("he looks") == 12, MC.mc_plan(J_, {"plan": C2}))
# ---------- pictures, breaks, doors ----------
M = project("Eyes"); G.EYES["planner.0"] = lambda run, k, out: [b"jpg"]; [video(M, x) for x in ("Cake a", "Boats b")]; w0 = [x for x in CALLS if x.who == "watcher"]; G.switch(M, {"do": "set", "set": {"eyes": True}}); video(M, "Doors c"); w = [x for x in CALLS if x.who == "watcher"]; del G.EYES["planner.0"]; t("nobody films for a shadow unless the project says so", not w0, w0); t("where there is something to see, a Haiku watcher looks at the stills of each version", len(w) == 2 and w[0].model == "haiku" and len(w[0].pics) == 1, w)
import flow_tools_short as MS
M = project("Films"); r = video(M, "Cake a"); r.store("script", {"text": "The video has 60 pictures. a@1 b@30", "files": []}); P1 = "Received: ok\n## Places\n- yard: (grass) a yard\n\n## Shot 1 | 1-30 | place: yard\nWords: a\n\n## Shot 2 | 31-60 | place: yard\nWords: b\n"; r.store("plan", {"text": P1, "files": []}); r.S["planner.0"]["used"] = {"script": r.R["script"]["v"], "plan": r.R["plan"]["v"]}; seen = []; was = MC.mc_places, MS.ms_stills
MC.mc_places = lambda j, m: (seen.append(("places", j.run.folder, j.read("places")["text"], j.read("plan")["text"])), {"pics": {"text": "", "files": ["p.png"], "data": {"places": {"yard": "h"}}}})[1]; MS.ms_stills = lambda j, m: (seen.append(("shots", j.run.folder, j.read("shots")["text"], j.read("plan")["text"], j.read("seconds")["text"], dict(j.run.R))), {"stills": {"text": "", "files": ["s.png"]}})[1]
a_ = G.stills_of(r, "planner.0", {"x": "def place_yard(p):\n    pass"}, "one"); b_ = G.stills_of(r, "planner.0", {"x": "def shot_02(f, s):\n    pass"}, "two", places="def place_yard(p):\n    p.x()", only=[2]); MC.mc_places, MS.ms_stills = was; own = os.path.join(r.folder, "flow", "grow")
t("the eyes of a shadow: its places are built and pictured in a folder of its own", a_ == {"places": ["p.png"]} and seen[0][1] == os.path.join(own, "one") and "def place_yard" in seen[0][2], (a_, seen[:1]))
t("  ... its shots stand in the places that are given, only the shots asked for, and nothing of the video is written", b_ == {"places": ["p.png"], "shots": ["s.png"]} and "p.x()" in seen[1][2] and "def shot_02" in seen[2][2] and "Shot 2" in seen[2][3] and "Shot 1" not in seen[2][3] and "## Places" in seen[2][3] and "a@1" in seen[2][4] and seen[2][5] == {} and r.R["plan"]["v"] == 2, seen[1:])
M = project("Broken"); video(M, "Cake a"); r = video(M, "Boats b", lambda x: RuntimeError("no net") if "~" in x.key and x.who == "maker" else usual(x)); b = B(M, "writer.0"); t("a shadow that breaks spoils nothing: the work is kept, it is written down", len(b["works"]) == 2 and "no net" in b["runs"][-1]["broke"] and r.r["state"] == "finished", b["runs"][-1])
M = project("By itself"); F.post("grow", {"name": M, "do": "set", "set": {"need": 1}}); d = os.path.join(T, "state", "projects"); 
import places
PLAY[0] = usual; os.makedirs(os.path.join(places.PROJECTS, "Cake z"), exist_ok=True); json.dump({"title": "Cake z"}, open(os.path.join(places.PROJECTS, "Cake z", "project.json"), "w")); json.dump({"skill": M, "branch": "main", "materials": []}, open(os.path.join(places.PROJECTS, "Cake z", "flow.json"), "w")); r = F.run("projects/Cake z"); r.give("topic", {"text": "Cake"}); r.start()
t("in the app it works by itself after a finished video, and the routes show it", wait(lambda: G.mine(FS.read(M), "planner.0").get("works") and not F.grower.works) and F.get("grow", {"name": M})["settings"]["need"] == 1 and "Approved: Cake z" in F.get("grow/store", {"name": M})["text"], F.grower.wrong)
try: G.switch(M, {"do": "set", "set": {"need": "x"}}); t("a wrong setting is refused", False)
except FS.SkillError: t("a wrong setting is refused", True)
G.switch(M, {"do": "off"}); video(M, "Doors y"); t("switched off: as always again", who() == ["agent:", "agent:"] and not any("TAUGHT" in x.text for x in CALLS), who())
F.end(); print(f"\n{ok} ok, {bad} failed"); shutil.rmtree(T, ignore_errors=True); sys.exit(bool(bad))
