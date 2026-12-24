# Free checks of skills as one workflow (engine/skills.py, engine/workflow.py, the chats' tools in engine/app.py). No model is paid:
# the agents are stand-ins that answer at once; nothing is rendered. Everything is written into a folder of its own under cache\.
#   python tools/test_skills.py
import os, sys, json, time, shutil, tempfile, threading, types
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
T = tempfile.mkdtemp(prefix="test_skills_")
os.environ["SKILLS_HOME"] = os.path.join(T, "skills"); os.environ["SKILL_RUNS"] = os.path.join(T, "runs"); os.environ["APP_NOTE"] = os.path.join(T, "own", "app.json")
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import skills as S, crew, workflow as W
crew.OWN = os.path.join(T, "crew_own.json")
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, str(more)[:300])
def refused(fn, *a, **k):
    try: fn(*a, **k); return False
    except (S.SkillError, ValueError): return True

# ---------- the file ----------
n = S.new("Test Skill"); d = S.read(n)
t("a new skill is one workflow: the owner's steps as boxes, linked in a row", d["kind"] == "workflow" and [a["id"] for a in d["agents"]][:2] == ["analysis", "script_writer"] and len(d["links"]) == len(d["agents"]) - 1)
t("it is signed by this PC", d["trusted"])
t("every agent starts on a flagship model (analysis stays cheap)", all(a["model"] == "opus" for a in d["agents"] if a["id"] != "analysis"))
t("the same name twice is refused", refused(S.new, "Test Skill"))
t("a name with a path in it is refused", refused(S.new, "..\\evil"))
f = S.path(n); raw = json.load(open(f, encoding="utf-8")); raw["agents"][1]["skill"] = "changed by hand"; json.dump(raw, open(f, "w", encoding="utf-8"))
t("a file changed outside the app is not trusted", not S.read(n)["trusted"])
t("an untrusted file is not changed", refused(S.agent_set, n, "main", "script_writer", skill="x"))
raw["agents"][1]["skill"] = ""; json.dump(raw, open(f, "w", encoding="utf-8")); t("put back as it was, it is trusted again", S.read(n)["trusted"])
raw2 = json.loads(json.dumps(raw)); raw2["links"].append(["final_reviewer", "analysis"]); raw2.pop("sig")
t("links that go round in a circle are refused", refused(S.validate, raw2))

# ---------- agents: model, skill text, place ----------
S.agent_set(n, "main", "script_writer", skill="Write the script.", x=333, y=111)
a = S.agent(S.read(n), "main", "script_writer"); t("an agent's skill text and place are kept", a["skill"] == "Write the script." and (a["x"], a["y"]) == (333, 111))
t("an unknown model is refused", refused(S.agent_set, n, "main", "script_writer", model="gpt"))
t("an unknown agent is refused", refused(S.agent_set, n, "main", "nobody", model="opus"))

# ---------- branches ----------
S.branch_new(n, "try haiku"); S.agent_set(n, "try haiku", "effects", model="haiku", skill="cheap effects", x=999)
d = S.read(n); main_fx, br_fx = S.agent(d, "main", "effects"), S.agent(d, "try haiku", "effects")
t("a branch holds only what differs", d["branches"]["try haiku"]["changes"] == {"effects": {"model": "haiku", "skill": "cheap effects"}}, d["branches"])
t("main is not changed by the branch", main_fx["model"] == "opus" and main_fx["skill"] == "")
t("the branch sees its change", br_fx["model"] == "haiku" and br_fx["skill"] == "cheap effects")
t("a place on the grid is kept on main for every branch", main_fx["x"] == 999 and br_fx["x"] == 999)
S.agent_set(n, "try haiku", "allocator", model="opus"); t("the same as main is no change", "allocator" not in S.read(n)["branches"]["try haiku"]["changes"])
t("a second branch of the same name is refused", refused(S.branch_new, n, "try haiku"))
t("a branch cannot be called main", refused(S.branch_new, n, "main"))
S.branch_up(n, "try haiku"); d = S.read(n)
t("up to main: main takes the branch's changes", S.agent(d, "main", "effects")["model"] == "haiku" and S.agent(d, "main", "effects")["skill"] == "cheap effects")
t("up to main: the branch is gone", "try haiku" not in d["branches"])
t("up to main: one history line, with what main was before", d["history"][-1]["did"].startswith("branch try haiku up to main") and d["history"][-1]["before"] == {"effects": {"model": "opus", "skill": ""}}, d["history"][-1])
S.branch_new(n, "left"); S.agent_set(n, "left", "animator", model="sonnet"); S.branch_delete(n, "left")
t("a deleted branch leaves main as it was", "left" not in S.read(n)["branches"] and S.agent(S.read(n), "main", "animator")["model"] == "opus")
n2 = S.rename(n, "Test Skill Two"); t("a skill is renamed with its file", n2 == "Test Skill Two" and os.path.isfile(S.path(n2)) and not os.path.isfile(S.path(n)) and S.read(n2)["trusted"])
t("the list shows it", [x["name"] for x in S.listing()] == ["Test Skill Two"])

# ---------- a run, with stand-in agents (no model) ----------
CALLS = []
class Stand:
    def __init__(self, who, a, server, program, heard): self.a, self.worth, self.use = a, 0.0, {}
    def ask(self, text, pics=()):
        CALLS.append({"id": self.a["id"], "model": self.a["model"], "prompt": self.a["prompt"], "text": text}); self.worth += 0.01
        if self.a["id"] == "script_writer" and TWO: return LISTS if ("PHASE 2" in text or "Code checked" in text) else SPOKEN.replace("wondering", "wondering, shorter" if "The owner read your script" in text else "wondering")
        if self.a["id"] == "script_writer": return SCRIPT + ("\n(rewritten)" if "The owner read your script" in text else "")
        return f"done by {self.a['id']}"
    def close(self): pass
crew.Worker = Stand
class Info:
    def now(self): return None
class FakeApp:
    show = None; address, key = "http://127.0.0.1:1", "k"; info = Info(); told = []
    def name(self): return None
    def tell(self, o): self.told.append(o)
STATE = """# The game
## Players
| Colour | Name |
## Second by second
| Time | Room | Place | Me | Near | Seen | Heard | What happens |
|---|---|---|---|---|---|---|---|
| 0:01 | Cafeteria | Cafeteria | walks | Lime | - | - | the game starts |
| 0:02 | Cafeteria | Cafeteria | walks | Lime | - | - | Lime walks |
"""
TWO = False                                                                   # True: the script writer answers as the two phases ask (the script alone, then the lists)
SPOKEN = "# I knew it\nTitle on the card at the top: \"I knew it\"\n## 1 Hook (sure)\nYou might be wondering.\n## The hero's deductions\n- Deduction 1 (part 1, kind: clear)\n## What is made up\n- nothing\n"
LISTS = "## Cuts\n- 1-2 (c1): the start\n## Real events told\n- 1 (part 1, c1): the game starts\n## Side footage\n- colour: Rose\n- none\nNever shown: nothing\n"
SCRIPT = "# I knew it\nTitle on the card at the top: \"I knew it\"\n## 1 Hook (sure)\nYou might be wondering.\n## Cuts\n- 1-2 (c1): the start\n## Real events told\n- 1 (part 1, c1): the game starts\n## Side footage\n- colour: Rose\n- none\nNever shown: nothing\n"
folder = os.path.join(T, "video 01"); os.makedirs(folder); rec = os.path.join(T, "rec.mp4"); open(rec, "wb").close(); open(os.path.join(T, "rec - state.md"), "w", encoding="utf-8").write(STATE)
order = S.new("Order Test", {"kind": "workflow", "agents": [{"id": "c_note", "title": "C", "model": "sonnet", "skill": "I am C.", "x": 0, "y": 0}, {"id": "a_note", "title": "A", "model": "haiku", "skill": "I am A.", "x": 500, "y": 0}, {"id": "b_note", "title": "B", "model": "opus", "skill": "I am B.", "x": 100, "y": 0}],
                             "links": [["c_note", "a_note"], ["a_note", "b_note"]], "branches": {}, "history": []})
S.branch_new(order, "b cheap"); S.agent_set(order, "b cheap", "b_note", model="haiku", skill="I am the cheap B.")
open(os.path.join(folder, "approved script.md"), "w").close()
r = W.SkillRun(FakeApp(), order, None, {"recording": rec, "folder": folder}, lambda: "claude"); r.go()
t("the run goes in the order of the links, not of the grid", [c["id"] for c in CALLS] == ["c_note", "a_note", "b_note"], [c["id"] for c in CALLS])
t("each agent is ONE job for the whole video", len(r.jobs) == 3 and all(j["part"] is None for j in r.jobs))
t("each agent works on its own model, with its own skill text as its instructions", [(c["model"], c["prompt"].split("\n")[0]) for c in CALLS] == [("sonnet", "I am C."), ("haiku", "I am A."), ("opus", "I am B.")], [(c["model"], c["prompt"][:20]) for c in CALLS])
t("the run is done, every box done with its credits and seconds", r.state == "done" and all(b["state"] == "done" and b["credits"] == 10 for b in r.boxes().values()), r.boxes())
t("a box the app has no steps for leaves its note in the folder's records", os.path.isfile(os.path.join(folder, "records", "a_note.md")))
CALLS.clear(); r = W.SkillRun(FakeApp(), order, "b cheap", {"recording": rec, "folder": folder}, lambda: "claude"); r.go()
t("a run on a branch uses the branch's model and skill text", CALLS[-1]["model"] == "haiku" and CALLS[-1]["prompt"].startswith("I am the cheap B."), CALLS[-1]["prompt"][:30])
t("a run names its branch", r.view()["branch"] == "b cheap")
t("the grid finds the last run after the app was closed", (W.last(order) or {}).get("boxes", {}).get("b_note", {}).get("state") == "done")
CALLS.clear(); r = W.SkillRun(FakeApp(), order, None, {"folder": folder}, lambda: "claude", only="a_note"); r.go()
t("one box alone runs only that agent", [c["id"] for c in CALLS] == ["a_note"] and r.state == "done")
t("an unknown box alone is refused", refused(W.SkillRun, FakeApp(), order, None, {"folder": folder}, lambda: "claude", only="nobody"))
f = S.path(order); raw = json.load(open(f, encoding="utf-8")); raw["agents"][0]["skill"] = "tampered"; json.dump(raw, open(f, "w", encoding="utf-8"))
t("a file changed outside the app does not run", refused(W.SkillRun, FakeApp(), order, None, {"folder": folder}, lambda: "claude"))

# ---------- the owner's stops: the script writer waits for his yes; his words go back to the same agent ----------
sw = S.new("Stop Test", {"kind": "workflow", "agents": [{"id": "script_writer", "title": "Script writer", "model": "opus", "skill": "Write it.", "x": 0, "y": 0}], "links": [], "branches": {}, "history": []})
class Chat:
    asked = []
    def ask_stop(self, run, q, options): self.asked.append((q, list(options)))
    def stop_done(self, run): pass
ch = Chat(); CALLS.clear(); f2 = os.path.join(T, "video 02"); os.makedirs(f2)
r = W.SkillRun(FakeApp(), sw, None, {"recording": rec, "folder": f2}, lambda: "claude", chat=lambda: ch); th = threading.Thread(target=r.go); th.start()
def wait(cond, s=20):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.05)
    return cond()
t("the run stops at the script and asks in the workflow's chat", wait(lambda: r.waiting is not None) and ch.asked and ch.asked[-1][0].startswith("Is this script approved?"), ch.asked)
t("the box shows it waits for the owner", r.boxes()["script_writer"]["state"] == "waiting for you", r.boxes())
n0 = len(CALLS); time.sleep(1.5)
t("nothing goes on while it waits (the writer, and once more for what the code check found)", len(CALLS) == n0 and n0 in (1, 2) and not os.path.isfile(os.path.join(f2, "script", "approved.txt")), n0)
r.answer("make the hook shorter"); t("his words go back to the same script writer, then it asks again", wait(lambda: len(CALLS) == n0 + 1 and len(ch.asked) == 2 and r.waiting is not None) and "make the hook shorter" in CALLS[-1]["text"], [c["text"][-120:] for c in CALLS])
r.answer("Approved"); th.join(20)
t("approved: it goes on and ends", r.state == "done", (r.state, r.report))
t("the approved script is marked as approved", open(os.path.join(f2, "script", "approved.txt"), encoding="utf-8").read().strip() == os.path.basename(r.data["script_file"]))
t("a script the writer rewrote is a new file: nothing is written over", sorted(os.listdir(os.path.join(f2, "script"))) == ["1 - script to approve (2).md", "1 - script to approve.md", "1 - script with cuts.md", "approved.txt"], os.listdir(os.path.join(f2, "script")))
CALLS.clear(); ch.asked.clear(); r = W.SkillRun(FakeApp(), sw, None, {"recording": rec, "folder": f2}, lambda: "claude", chat=lambda: ch); r.go()
t("an approved script in the folder is used: not written again, not asked again", r.state == "done" and not CALLS and not ch.asked, (r.state, CALLS, ch.asked))
f3 = os.path.join(T, "video 03"); os.makedirs(f3); CALLS.clear()
r = W.SkillRun(FakeApp(), sw, None, {"recording": rec, "folder": f3}, lambda: "claude", chat=lambda: ch); th = threading.Thread(target=r.go); th.start(); wait(lambda: r.waiting is not None)
r.stop(); th.join(20); t("Stop at a stop ends the run, nothing goes on", r.state == "stopped" and r.boxes()["script_writer"]["state"] in ("stopped", "failed"), (r.state, r.boxes()))

# ---------- two phases: first the script alone for the owner; only after his yes the cuts and lists for the other agents ----------
TWO = True
class Chat2(Chat):
    said = []
    def say(self, kind, text, **more): self.said.append((kind, text)); return {"text": text}
    def again(self, e): pass
c2 = Chat2(); c2.asked = []; CALLS.clear(); f4 = os.path.join(T, "video 04"); os.makedirs(f4); sd = os.path.join(f4, "script")
r = W.SkillRun(FakeApp(), sw, None, {"recording": rec, "folder": f4}, lambda: "claude", chat=lambda: c2); th = threading.Thread(target=r.go); th.start()
t("phase 1: the writer is asked for the script alone, then the run waits for the owner", wait(lambda: r.waiting is not None) and len(CALLS) == 1 and "PHASE 1" in CALLS[0]["text"] and "PHASE 2" not in CALLS[0]["text"], [c["text"][-200:] for c in CALLS])
shown = [x for k, x in c2.said if k == "claude"]
t("the owner is shown the script only: no deductions, no cuts, no lists", len(shown) == 1 and "## 1 Hook" in shown[0] and "You might be wondering." in shown[0] and not any(w in shown[0] for w in ("Cuts", "deductions", "made up", "Real events", "Side footage")), shown)
t("the question names no file path", c2.asked[-1][0] == "Is this script approved?", c2.asked)
t("before his yes there are no cuts anywhere", os.listdir(sd) == ["1 - script to approve.md"] and "## Cuts" not in open(os.path.join(sd, "1 - script to approve.md"), encoding="utf-8").read(), os.listdir(sd))
r.answer("make the hook shorter")
t("his words bring a new script, again without cuts, and the question again", wait(lambda: len(CALLS) == 2 and len(c2.asked) == 2 and r.waiting is not None) and "make the hook shorter" in CALLS[1]["text"] and "PHASE 2" not in CALLS[1]["text"] and "wondering, shorter" in [x for k, x in c2.said if k == "claude"][-1] and not any("## Cuts" in open(os.path.join(sd, x), encoding="utf-8").read() for x in os.listdir(sd)), (len(CALLS), os.listdir(sd)))
r.answer("Approved"); th.join(20)
t("phase 2, after his yes: the same writer is asked for the cuts, with the approved script", r.state == "done" and len(CALLS) in (3, 4) and "PHASE 2" in CALLS[2]["text"] and "THE SCRIPT THE OWNER APPROVED" in CALLS[2]["text"] and "wondering, shorter" in CALLS[2]["text"], (r.state, r.report, len(CALLS)))
full = open(os.path.join(sd, "1 - script with cuts.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(sd, "1 - script with cuts.md")) else ""
t("the approved words and the cuts are one file, which is the approved script", "wondering, shorter" in full and "## Cuts" in full and "## The hero's deductions" in full and open(os.path.join(sd, "approved.txt"), encoding="utf-8").read().strip() == "1 - script with cuts.md" and r.data.get("script") == r.data.get("draft") and "## Cuts" in r.data["script"], os.listdir(sd))
CALLS.clear(); c2.asked.clear(); r = W.SkillRun(FakeApp(), sw, None, {"recording": rec, "folder": f4}, lambda: "claude", chat=lambda: c2); r.go()
t("run again on that folder: nothing is written or asked again", r.state == "done" and not CALLS and not c2.asked, (r.state, len(CALLS), c2.asked))
# the app was closed between the script and his words: a new run, the writer gets the game again with its script and his words
f5 = os.path.join(T, "video 05"); os.makedirs(f5); CALLS.clear(); c2.asked.clear()
r = W.SkillRun(FakeApp(), sw, None, {"recording": rec, "folder": f5}, lambda: "claude", chat=lambda: c2); th = threading.Thread(target=r.go); th.start(); wait(lambda: r.waiting is not None); r.stop(); th.join(20)
CALLS.clear(); c2.asked.clear(); r = W.SkillRun(FakeApp(), sw, None, {"recording": rec, "folder": f5}, lambda: "claude", chat=lambda: c2); th = threading.Thread(target=r.go); th.start()
t("a later run finds the script that waits and asks again, without writing", wait(lambda: r.waiting is not None) and not CALLS and len(c2.asked) == 1, (len(CALLS), c2.asked))
r.answer("more tension"); wait(lambda: len(CALLS) == 1 and len(c2.asked) == 2 and r.waiting is not None)
t("his words after a restart: the writer gets the game, its script and his words (phase 1)", len(CALLS) == 1 and "more tension" in CALLS[0]["text"] and "YOUR SCRIPT AS IT IS" in CALLS[0]["text"] and "PHASE 1" in CALLS[0]["text"] and "THE GAME" in CALLS[0]["text"].upper(), CALLS[0]["text"][:300] if CALLS else "")
r.answer("Approved"); th.join(20); t("then approved: the cuts are written and it ends", r.state == "done" and any("PHASE 2" in c["text"] for c in CALLS) and os.path.isfile(os.path.join(f5, "script", "1 - script with cuts.md")), (r.state, r.report))
TWO = False

# ---------- the chats' tools: an agent changes only its own skill text ----------
import app as APPM
class Holder:
    crew = None; told = []
    def tell(self, o): self.told.append(o)
    skill_run = APPM.App.skill_run; skill_view = APPM.App.skill_view
h = Holder(); n2d = S.read(n2); who = lambda agent, b="main": "Skill " + json.dumps([n2, b, agent])
before = {a["id"]: a["skill"] for a in n2d["agents"]}
APPM.App.skill_tool(h, "my_skill", {"do": "write", "text": "My own new skill."}, who("finisher"))
after = {a["id"]: a["skill"] for a in S.read(n2)["agents"]}
t("an agent's chat changes its own skill text", after["finisher"] == "My own new skill.")
t("and nothing else", all(after[k] == before[k] for k in before if k != "finisher"))
APPM.App.skill_tool(h, "my_skill", {"do": "replace", "old": "own new", "new": "better"}, who("finisher")); t("a piece of it can be replaced", S.agent(S.read(n2), "main", "finisher")["skill"] == "My better skill.")
S.branch_new(n2, "work"); APPM.App.skill_tool(h, "my_skill", {"do": "write", "text": "On the branch."}, who("finisher", "work"))
t("on a branch it changes the branch, not main", S.agent(S.read(n2), "work", "finisher")["skill"] == "On the branch." and S.agent(S.read(n2), "main", "finisher")["skill"] == "My better skill.")
def tool_refused(name, a, w):
    try: APPM.App.skill_tool(h, name, a, w); return False
    except Exception as e: return "Refused" in type(e).__name__ or isinstance(e, APPM.check.Refused)
t("an agent's chat cannot run the workflow", tool_refused("workflow", {"do": "run"}, who("finisher")))
t("the workflow's chat cannot change a skill text", tool_refused("my_skill", {"do": "write", "text": "x"}, who("")))
t("a piece that is not there exactly once is refused", tool_refused("my_skill", {"do": "replace", "old": "nothing like this", "new": "x"}, who("finisher")))
t("an empty skill text is refused", tool_refused("my_skill", {"do": "write", "text": "  "}, who("finisher")))
t("without a chat's name the tools are refused", tool_refused("my_skill", {"do": "read"}, "Claude"))
r0 = APPM.App.tool(types.SimpleNamespace(show=None, skill_tool=lambda *a: (_ for _ in ()).throw(APPM.check.Refused("x")), crew=None), "edit", {"calls": [{"do": "show"}]}, who("finisher"))
t("an agent's chat cannot change the video by hand", r0.get("isError"), r0)

# ---------- a run in a project (a test copy of the app, stand-in agents): the editing page's panel, and what the video holds after each step ----------
import project_standin as PS, subprocess, urllib.request, urllib.error, safe
why = PS.ready(); made = []
if why: print("skip ", "a run in a project:", why)
else:
    import skill_build; skill_build.build("among us short (first draft)"); SK = "Among Us Short"
    note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note)); M = PS.box(os.path.join(T, "work", "material"))      # inside the folder Claude works in: the app reads it
    json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8"))
    PORT = (lambda s: (s.bind(("127.0.0.1", 0)), s.getsockname()[1], s.close())[1])(__import__("socket").socket()); env = {**os.environ, "APP_NOTE": note, "SKILL_STAND_IN": M["answers"], "SKILL_STAND_IN_WAIT": "1.5", "VOICE_STANDIN": "limit", "VOICE_CACHE": os.path.join(T, "voices"), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8", "HEAVY_LOCK": safe.HEAVY}
    srv = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env=env, cwd=APP, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    def call(path, body=None):
        k = json.load(open(note, encoding="utf-8"))
        q = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], **({"Content-Type": "application/json"} if body is not None else {})})
        try:
            with urllib.request.urlopen(q, timeout=60) as a: b = a.read(); return json.loads(b) if b else None
        except urllib.error.HTTPError as e: return {"refused": e.read().decode("utf-8", "replace")}
    def flow(): return call("/project/workflow")
    def there(title):
        wait(lambda: any(v["title"] == title for v in call("/videos") or []), 30); return os.path.dirname(next(v["path"] for v in call("/videos") if v["title"] == title))
    def box_of(v, i): return next((a for a in (v or {}).get("agents", []) if a["id"] == i), {})
    def reached(i, s=600):
        """the box is done (False at once when a box failed)"""
        return wait(lambda: box_of(flow(), i).get("state") == "done" or any(a["state"] == "failed" for a in (flow() or {}).get("agents", [])), s) and box_of(flow(), i).get("state") == "done"
    try:
        with safe.heavy("test_skills: a run in a project (speech-to-text of three takes)"):
            wait(lambda: (json.load(open(note, encoding="utf-8")) or {}).get("key") and call("/videos") is not None, 60)
            call("/new", {"title": "Panel test"}); p = there("Panel test"); made.append(p)
            t("a new video is made in its project", wait(lambda: os.path.isfile(os.path.join(p, "project.json")), 30), p)
            t("without skill.json the project has no workflow", flow() is None)
            PS.work(os.path.join(p, "work"))
            r0 = call("/skill/run", {"name": SK, "branch": "main", "recording": M["recording"], "project": True}); t("the run starts in the project", r0 and r0.get("ok"), r0)
            v = flow(); t("the panel: one box per agent, in the order of the links", [a["id"] for a in (v or {}).get("agents", [])] == S.order(S.read(SK)) and v["skill"] == SK and v["branch"] == "main", v)
            t("the run stops at the script: the script writer waits for the owner", wait(lambda: box_of(flow(), "script_writer").get("state") == "waiting for you", 60), flow())
            v = flow(); t("live: the run's view comes with the boxes", (v.get("run") or {}).get("state") == "waiting for you" and box_of(v, "analysis").get("state") in ("done", "skipped"), v.get("run"))
            st = call("/tool", {"name": "workflow", "args": {"do": "status"}, "who": ""}); t("the video's chat reads the workflow (tool workflow, status)", "waiting for the owner" in json.dumps(st), st)
            an = call("/tool", {"name": "workflow", "args": {"do": "answer", "answer": "Approved"}, "who": ""}); t("the video's chat answers the stop (tool workflow, answer)", "Passed on" in json.dumps(an), an)
            t("after the voice box: the voice lines are in the video, no footage yet", reached("voice_writer"), [(a["id"], a["state"], a["report"][:300]) for a in flow()["agents"] if a["state"] == "failed"])
            pl = call("/plan"); T_ = {x.get("id"): x["items"] for x in pl["tracks"]}
            t("  ... the voice: three lines", [l["id"] for l in pl["say"]] == ["line_01", "line_02", "line_03"], [l["id"] for l in pl["say"]])
            t("  ... the picture: no footage, only the blank place for what comes", T_.get("picture") and all(i["id"].startswith("todo_") or i.get("kind") != "clip" for i in T_.get("picture", [])), [(i["id"], i.get("kind")) for i in T_.get("picture", [])])
            vb = box_of(flow(), "voice_writer"); t("a done box has its seconds and its report", vb.get("seconds") is not None and "lines" in vb.get("report", ""), vb)
            t("after the allocator: the cut footage is in the video", reached("allocator", 300), [(a["id"], a["state"], a["report"][:300]) for a in flow()["agents"] if a["state"] == "failed"])
            pl = call("/plan"); clips = [i for x in pl["tracks"] if x.get("id") == "picture" for i in x["items"] if i.get("kind") == "clip"]
            t("  ... three clips of the recording", len(clips) == 3, [(i["id"], i.get("kind")) for x in pl["tracks"] for i in x["items"]][:12])
            t("the run ends", wait(lambda: flow() and flow()["run"] is None and (all(a["state"] in ("done", "skipped", "failed") for a in flow()["agents"]) or any(a["state"] == "failed" for a in flow()["agents"])), 900), [(a["id"], a["state"]) for a in flow()["agents"]])
            v = flow(); fails = [(a["id"], a["report"][:200]) for a in v["agents"] if a["state"] == "failed"]; t("every box is done", not fails, fails)
            f = os.path.join(p, "work", "records", W.BOXES); t("after the run the panel reads the boxes from the file the run kept", os.path.isfile(f) and json.load(open(f, encoding="utf-8"))["boxes"]["allocator"]["state"] == box_of(v, "allocator")["state"] == "done")
            t("a box's report is kept (at most 1,500 letters)", 0 < len(box_of(v, "allocator")["report"]) <= 1500 and "slots laid" in box_of(v, "allocator")["report"], box_of(v, "allocator"))
            # a run of the Skills page (a folder, not this project) does not show in this project's panel
            f4 = os.path.join(T, "work", "skills page run"); PS.work(f4)
            r1 = call("/skill/run", {"name": SK, "branch": "main", "recording": M["recording"], "folder": f4}); wait(lambda: (call(f"/skill?name={urllib.request.quote(SK)}").get("run") or {}).get("state") == "waiting for you", 60)
            v2 = flow(); t("a run of another place does not show in this project's panel", r1.get("ok") and v2["run"] is None and box_of(v2, "script_writer")["state"] == "done", (r1, v2["run"], box_of(v2, "script_writer").get("state")))
            call("/skill/stop", {"name": SK}); wait(lambda: (call(f"/skill?name={urllib.request.quote(SK)}").get("run") or {}).get("state") not in ("working", "waiting for you"), 30)
            nb = call("/tool", {"name": "workflow", "args": {"do": "status"}, "who": "Skill " + json.dumps([SK, "main", "finisher"])}); t("an agent's chat still cannot run the workflow", "Refused" in json.dumps(nb), nb)
            call("/new", {"title": "Panel test two"}); p2 = there("Panel test two"); made.append(p2)
            t("another project without a skill: no workflow, and the tool says so", flow() is None and "Refused" in json.dumps(call("/tool", {"name": "workflow", "args": {"do": "run"}, "who": ""})))
    finally:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(srv.pid)], capture_output=True); time.sleep(1.5)
        for p in made: shutil.rmtree(p, ignore_errors=True)

shutil.rmtree(T, ignore_errors=True)
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
