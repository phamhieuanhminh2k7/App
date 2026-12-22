# Free checks of the skills of format 2 and of a video's run (engine/flow*.py) and of the app's routes for them. No model is called, no
# voice service, no sound is made: the agents are stand-ins (FLOW_STAND_IN), the voice service is its own stand-in (it says "daily limit",
# or hands back real takes made earlier). Everything is written into a folder of its own under cache\.
#   python tools/test_flow.py [--fast]        --fast: without the part that needs a test copy of the app
import os, sys, json, time, shutil, tempfile, threading, subprocess, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); os.makedirs(os.path.join(APP, "cache"), exist_ok=True)
T = tempfile.mkdtemp(prefix="test_flow_", dir=os.path.join(APP, "cache")); os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=os.path.join(T, "state", "app.json")); os.environ.pop("FLOW_STAND_IN_WAIT", None)
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
def answers(d): json.dump(d, open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8"))
answers({})
import flow_skill as FS, flow, flow_work, flow_tools, flow_build
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, str(more)[:500])
def refused(fn, *a, **k):
    try: fn(*a, **k); return ""
    except ValueError as e: return str(e) or "refused"
def wait(cond, s=20):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.02)
    return bool(cond())

# ---------- the skill ----------
S = flow_build.build(); v = FS.view(S)
t("Among Us Short is built in format 2: ten agents, the gates on script and assignments", v["format"] == 2 and len(v["agents"]) == 10 and [r["id"] for r in v["resources"] if r["gate"]] == ["script", "assign"])
t("the narrator's character is in the skill and reaches the voice instruction", "brilliant, cold young genius" in FS.on(FS.read(S))["agents"][1]["fixed"][1]["text"])
t("the page gets names and counts of the fixed resources, never their places", all(set(f) == {"name", "count"} for a in v["agents"] for f in a["fixed"]) and "video 05" not in json.dumps([a["fixed"] for a in v["agents"]]))
t("the lines sent back, what waits for another agent, and what asks the owner are in the skill", {"from": "workflow_reviewer", "to": "side_things"} in v["back"] and next(a for a in v["agents"] if a["id"] == "side_things")["waits"] == ["fx", "an"] and {r["id"]: r["asked_by"] for r in v["resources"] if r["type"] == "variable"} == {"footage": None, "side": "side_ask"})
FS.branch(S, "new", "x"); FS.apply(S, "x", [{"op": "agent.set", "id": "workflow_reviewer", "set": {"back": ["effects"], "finds": "send_back"}}]); t("the lines sent back are set on the reviewer", FS.view(S, "x")["back"] == [{"from": "workflow_reviewer", "to": "effects"}]); FS.branch(S, "delete", "x")
N = FS.new("Drawn"); on = lambda b=None: FS.view(N, b); ag = lambda i, b=None: next((a for a in on(b)["agents"] if a["id"] == i), None); rs = lambda i, b=None: next((r for r in on(b)["resources"] if r["id"] == i), None)
FS.apply(N, None, [{"op": "resource.add", "resource": {"id": "idea", "name": "Idea", "type": "variable", "x": 5, "y": 6}}, {"op": "resource.add", "resource": {"name": "The story", "kind": "text"}}, {"op": "agent.add", "agent": {"id": "teller", "name": "Teller", "reads": ["idea"], "steps": [{"works": ["tell"], "gives": ["the_story"], "after": None}]}}])
t("ops: agents and resources are added, an id is made from the name", rs("the_story")["type"] == "made" and ag("teller")["reads"] == ["idea"] and ag("teller")["model"] == "opus")
FS.apply(N, None, [{"op": "agent.set", "id": "teller", "set": {"model": "sonnet", "instructions": "Tell it.", "fixed": [{"name": "Old stories", "files": ["C:/x.txt"]}]}}, {"op": "move", "id": "teller", "x": 300.4, "y": 90}, {"op": "resource.set", "id": "the_story", "set": {"gate": True}}, {"op": "rule.add", "id": "teller", "text": "Short sentences.", "video": "Video 1"}])
t("ops: set, move, gate, a rule learnt", (ag("teller")["model"], ag("teller")["x"], rs("the_story")["gate"], ag("teller")["rules"][0]["text"], ag("teller")["rules"][0]["video"]) == ("sonnet", 300, True, "Short sentences.", "Video 1"))
FS.apply(N, None, [{"op": "agent.set", "id": "teller", "set": {"fixed": [{"name": "Old stories", "count": 1}, {"name": "New"}]}}]); t("a fixed resource sent back by its name keeps its files", FS.read(N)["agents"][0]["fixed"][0]["files"] == ["C:/x.txt"])
v0 = FS.read(N)["version"]
t("ops: all of them or none", refused(FS.apply, N, None, [{"op": "move", "id": "teller", "x": 1, "y": 1}, {"op": "agent.set", "id": "nobody", "set": {}}]) and FS.read(N)["version"] == v0 and ag("teller")["x"] == 300)
t("two makers of one thing are refused", "already made by Teller" in refused(FS.apply, N, None, [{"op": "agent.add", "agent": {"name": "Other", "steps": [{"works": [], "gives": ["the_story"], "after": None}]}}]))
t("work that waits for itself is refused", "circle" in refused(FS.apply, N, None, [{"op": "agent.set", "id": "teller", "set": {"reads": ["the_story"]}}]))
t("another model is refused", refused(FS.apply, N, None, [{"op": "agent.set", "id": "teller", "set": {"model": "haiku"}}]))
FS.branch(N, "new", "short hook"); FS.apply(N, "short hook", [{"op": "agent.set", "id": "teller", "set": {"instructions": "Hook first."}}, {"op": "resource.add", "resource": {"id": "extra", "name": "Extra"}}])
t("a branch holds only what differs, main stays", FS.read(N)["branches"]["short hook"]["changes"]["agents"] == {"teller": {"instructions": "Hook first."}} and ag("teller")["instructions"] == "Tell it." and rs("extra") is None and rs("extra", "short hook"))
FS.branch(N, "new", "longer", "short hook"); t("a branch can be made from another branch", ag("teller", "longer")["instructions"] == "Hook first."); FS.branch(N, "delete", "longer")
FS.apply(N, None, [{"op": "agent.set", "id": "teller", "set": {"model": "opus"}}]); t("a branch sees what main changed since", ag("teller", "short hook")["model"] == "opus")
B = FS.branch(N, "up", "short hook"); t("up to main: main takes it, the branch is gone, the history says what was before", B == ["main"] and ag("teller")["instructions"] == "Hook first." and rs("extra") and "before" in FS.read(N)["history"][-1])
FS.apply(N, None, [{"op": "rule.delete", "id": "teller", "index": 0}, {"op": "resource.delete", "id": "extra"}, {"op": "resource.set", "id": "the_story", "set": {"gate": False}}]); t("rules and resources are taken out", not ag("teller")["rules"] and rs("extra") is None)
t("rename is an op too", FS.apply(N, None, [{"op": "rename", "to": "Drawn Two"}]) == "Drawn Two" and FS.names() == ["Among Us Short", "Drawn Two"]); N = "Drawn Two"
f = FS.path(N); raw = json.load(open(f, encoding="utf-8")); raw["agents"][0]["instructions"] = "by hand"; json.dump(raw, open(f, "w", encoding="utf-8")); t("a file changed outside the app is not trusted and cannot be changed", not FS.read(N)["trusted"] and refused(FS.apply, N, None, [{"op": "move", "id": "teller", "x": 1, "y": 1}]))

# ---------- a run, by the rules of the brief ----------
class Host:
    address = key = ""; program = staticmethod(lambda: "claude")
    def __init__(self): self.edits = []
    def show(self, run): return None
    def edit(self, run, calls, who): self.edits.append((who, calls)); return True, "done", {c["id"]: "added" for c in calls if c.get("do") == "add"}
n_video = [0]; FILES = {n: os.path.join(T, n).replace("\\", "/") for n in ("rec.mp4", "clip.mp4", "clip2.mp4")}; [open(f, "w").close() for f in FILES.values()]
def video(skill, spec=None, branch="main", title=None):
    answers(spec or {}); flow_work.StandIn.used.clear(); n_video[0] += 1; d = os.path.join(T, "projects", title or f"v{n_video[0]}"); os.makedirs(d, exist_ok=True); h = Host(); m = flow_work.Maker(h); events = []
    json.dump({"skill": skill, "branch": branch, "materials": [{"id": "m1", "name": "rec.mp4", "path": FILES["rec.mp4"], "length": 100}, {"id": "m2", "name": "clip.mp4", "path": FILES["clip.mp4"], "length": 5}, {"id": "m3", "name": "clip2.mp4", "path": FILES["clip2.mp4"], "length": 5}]}, open(os.path.join(d, "flow.json"), "w", encoding="utf-8"))
    r = flow.FlowRun(d, m, events.append); r.closed.append(m.shut); r.host, r.events = h, events; return r
R_ = lambda r, i: r.R[i]["state"]; S_ = lambda r, k: r.S[k]["state"]; text = lambda r, i: r.load_content(i, r.R[i]["v"])["text"]
def asked(r, key, last=True):
    d = os.path.join(r.folder, "flow", "asked"); L = sorted(x for x in os.listdir(d) if x.startswith(key + " ")) if os.path.isdir(d) else []; T_ = [open(os.path.join(d, x), encoding="utf-8").read() for x in L]; return (T_[-1] if T_ else "") if last else T_
def idle(r): return wait(lambda: not r.at_work() and not any(r.can(k) for k in r.S))
SIDE = "## Side footage\n- colour: Rose\n- type: \"not lime\" (part 3)"
W1 = "=== voice_ins ===\n## 01 hook\nSay: One.\n=== model_script ===\nmodel one\n=== cutouts ===\n## Cuts\n- 1-2 (c1): x\n=== side_ask ===\n" + SIDE
LIMIT = "the voice service's daily limit was reached at line 31 of 45. The 30 lines before it are kept"
SPEC = {"script_writer.0": "=== script ===\nLine one.\nLine two.\nLine three.", "script_writer.1": W1, "script_writer.0:note": "=== script: change ===\n<<<<\nLine two.\n====\nLine two, shorter.\n>>>>",
        "workflow_reviewer.0": [json.dumps({"issues": [{"agent": "Side things", "at": 72, "problem": "a subtitle lies over a meme", "fix": "move it"}], "feedback": "one thing"}), json.dumps({"issues": [], "feedback": "all fits"})],
        "effects.0": {"edit": [{"do": "add", "id": "meme_1", "to": "over_frame"}], "text": "One meme."}, "animation.0": {"edit": [{"do": "add", "id": "arrow", "to": "over_frame"}], "text": "One arrow."}, "animation.0:note": {"edit": [{"do": "add", "id": "arrow_2", "to": "over_frame"}], "text": "Earlier."}, "side_things.0": {"edit": [{"do": "add", "id": "sub_1", "to": "over_frame"}], "text": "Subtitles."},
        "voice_maker.0": [{"fail": LIMIT}, {"fail": LIMIT}, "=== voice_time ===\nline_01 0-1"]}
r = video(S, SPEC); t("a new video has not started", r.status() == "new" and r.view()["credits"] == 0)
r.start(); t("Run without the recording: it is asked for", R_(r, "footage") == "give" and r.status() == "waits" and r.view()["says"][-1]["ask"] == {"kind": "give", "resource": "footage"})
r.give("footage", "m1"); t("the run stops at the script: nothing after the gate starts", wait(lambda: R_(r, "script") == "approval") and idle(r) and S_(r, "script_writer.1") == "todo" and R_(r, "voice_ins") == "empty" and r.status() == "waits")
t("the question is in what was said, open", any(x["ask"] == {"kind": "approve", "resource": "script"} and not x["done"] for x in r.view()["says"]))
x = asked(r, "script_writer.0"); t("the writer got its own resources, the translation and the form of the answer", "Narrator's character" in x and "FOOTAGE TRANSLATION" not in x and "=== script ===" in x, x[-600:])
r.note("script", "The second line is too long", 4.5); t("a note on the script while it waits: a new version, which waits again", wait(lambda: r.R["script"]["v"] == 2 and R_(r, "script") == "approval") and text(r, "script") == "Line one.\nLine two, shorter.\nLine three.", text(r, "script"))
x = asked(r, "script_writer.0"); t("the writer got its earlier work and the note, with its moment", "too long" in x and "4.5 s of the video" in x and "YOUR EARLIER WORK" in x and "Line three." in x, x)
t("only the owner's word goes on: nothing else ran", idle(r) and S_(r, "script_writer.1") == "todo" and r.S["script_writer.0"]["credits"] == 20 and refused(r.approve, "assign"))
r.approve("script"); t("approved: step 2 gives its four things, the note is closed", wait(lambda: R_(r, "voice_ins") == "ready") and not r.view()["notes"][0]["open"] and R_(r, "model_script") == "ready")
t("the voice breaks: tried once more by itself, then it stops with a plain reason", wait(lambda: S_(r, "voice_maker.0") == "failed") and "daily limit" in r.S["voice_maker.0"]["error"] and flow_work.StandIn.used[(id(r), "voice_maker.0")] == 1 and any(x["ask"] == {"kind": "go_on", "agent": "voice_maker"} for x in r.view()["says"]), r.S["voice_maker.0"])
t("the script asks for side footage: the owner is asked, the rest goes on", R_(r, "side") == "give" and "not lime" in next(x["text"] for x in r.view()["says"] if x["ask"] and x["ask"].get("resource") == "side"))
r.go_on("voice_maker"); t("go on starts it again", wait(lambda: S_(r, "voice_maker.0") == "done") and text(r, "voice_time") == "line_01 0-1")
t("the allocator waits for the side footage", idle(r) and S_(r, "allocator.0") == "todo"); r.give("side", "m2"); t("a clip is given: its crew works, one subagent per clip, then the plan waits", wait(lambda: R_(r, "assign") == "approval") and len(asked(r, "side_analysis.0", False)) == 1)
r.give("side", "m3"); t("a second clip is added: only the new one is looked at, and the plan still waits", wait(lambda: r.R["side_cut"]["v"] == 2 and R_(r, "assign") == "approval" and idle(r)) and len(asked(r, "side_analysis.0", False)) == 2 and len(r.R["side"].get("given")) == 2, (len(asked(r, "side_analysis.0", False)), r.R["assign"], r.S["allocator.0"]))
r.approve("assign")
t("a reviewer sends it back by itself, and looks again", wait(lambda: any("I sent it back to Side things" in x["text"] for x in r.view()["says"])) and wait(lambda: r.status() == "finished"), (r.status(), {k: s["state"] for k, s in r.S.items()}, r.S))
x = asked(r, "side_things.0", False); t("the agent sent back got exactly the problem, and kept its work", len(x) == 2 and "a subtitle lies over a meme" in x[1] and "move it" in x[1] and "YOUR EARLIER WORK" in x[1], x[-1])
t("the reviewer read every log, written by code", "added meme_1" in asked(r, "workflow_reviewer.0", False)[0] and "added arrow" in asked(r, "workflow_reviewer.0", False)[0] and "added sub_1" in asked(r, "workflow_reviewer.0", False)[0])
t("effects and animation were not called again for it", len(asked(r, "effects.0", False)) == 1 and len(asked(r, "animation.0", False)) == 1)
t("finished: every step done, every resource ready, nobody is waited for", all(s["state"] == "done" for s in r.S.values()) and all(x["state"] == "ready" for x in r.R.values()) and r.view()["back"] is None and all(x["done"] for x in r.view()["says"]), [x for x in r.view()["says"] if not x["done"]])
c0 = r.view()["credits"]; n0 = {k: len(asked(r, k, False)) for k in r.S}
r.note("an", "The arrow comes too late", 42); t("a note on an animation in the finished video: only that agent works, its version waits, although there is no gate", wait(lambda: R_(r, "an") == "approval") and idle(r) and r.status() == "waits" and {k for k in r.S if len(asked(r, k, False)) > n0[k]} == {"animation.0"} and S_(r, "side_things.0") == "done", {k: len(asked(r, k, False)) for k in r.S})
r.approve("an"); t("on his yes what comes after it adjusts, without asking him", wait(lambda: r.status() == "finished") and not any(x["state"] == "approval" for x in r.R.values()))
now = {k for k in r.S if len(asked(r, k, False)) > n0[k]}; t("what comes before it, or beside it, was not touched and not paid again", now <= {"animation.0", "side_things.0", "workflow_reviewer.0", "final_reviewer.0"} and "side_things.0" in now, now)
r.note("an", "hm", 1); wait(lambda: R_(r, "an") == "approval"); r.maker.spec["animation.0:note"] = "Nothing to change."; r.note("an", "is it right?", 1); wait(lambda: R_(r, "an") == "approval" and idle(r)); r.approve("an"); wait(lambda: r.status() == "finished"); n2 = len(asked(r, "side_things.0", False)); r.note("an", "sure?", 1); wait(lambda: R_(r, "an") == "approval"); r.approve("an")
t("a note that changed nothing: nobody after it is called or paid", wait(lambda: r.status() == "finished") and len(asked(r, "side_things.0", False)) == n2)
r.again("effects"); t("Run again from here: the agent works anew, what comes after it adjusts", wait(lambda: len(asked(r, "effects.0", False)) == 2 and r.status() == "finished") and "once more from the start" in asked(r, "effects.0"), r.status())
answers({}); r.maker.spec = {"final_reviewer.0:note": json.dumps({"issues": [{"agent": "effects", "at": 12, "problem": "the zoom is too fast", "fix": "slower"}], "feedback": ""})}; r.note("final", "the zoom at 12 is too fast", 12)
t("a note on what a reviewer gives goes on to the agent it is about: Effects got it as the owner's note, and its new version waits", wait(lambda: R_(r, "fx") == "approval") and "the zoom is too fast" in asked(r, "effects.0"), {k: x["state"] for k, x in r.R.items()})
r.approve("fx"); wait(lambda: r.status() == "finished"); t("the state is kept: a new start of the app finds the same", flow.FlowRun(r.folder, None).view() == r.view())
r2 = flow.FlowRun(r.folder, flow_work.Maker(Host())); t("  ... and goes on from it", r2.status() == "finished"); r2.note("script", "again"); t("  ... with the whole message, since the conversation is gone", wait(lambda: R_(r2, "script") == "approval") and "Narrator's character" in asked(r2, "script_writer.0") and "YOUR EARLIER WORK" in asked(r2, "script_writer.0"))
t("contract: the run has exactly its fields", set(r.view()) == {"state", "credits", "resources", "steps", "notes", "back", "says"} and all(set(x) == {"id", "who", "text", "ask", "done", "at"} for x in r.view()["says"]) and set(next(iter(r.view()["steps"].values()))) == {"state", "mode", "now", "progress", "credits", "seconds", "error"} and set(r.view()["notes"][0]) >= {"id", "on", "at", "text", "open"} and set(r.view()["resources"]["fx"]["notes"][0]) == {"text", "at", "v"})
t("contract: every change is told as {type: flow, video, run}", r.events and all(set(e) == {"type", "video", "run"} and e["type"] == "flow" for e in r.events) and r.events[-1]["video"].startswith("projects/"))

r = video(S, {"script_writer.1": W1.replace(SIDE, "## Side footage\n- colour: Rose\n- none")}); r.give("footage", "m1"); r.start(); wait(lambda: R_(r, "script") == "approval"); r.approve("script")
t("no side footage is needed: nobody is asked, the clips' crew has nothing to do and costs nothing", wait(lambda: R_(r, "assign") == "approval") and r.R["side"]["state"] == "ready" and r.S["side_analysis.0"]["credits"] == 0 and not any(x["ask"] and x["ask"]["kind"] == "give" and not x["done"] for x in r.view()["says"]))
r = video(S, {"script_writer.1": W1}); r.give("footage", "m1"); r.start(); wait(lambda: R_(r, "script") == "approval"); r.approve("script"); wait(lambda: R_(r, "side") == "give"); r.give("side", None); t("go without: the work goes on", wait(lambda: R_(r, "assign") == "approval") and "gone without" in text(r, "side"))
t("another recording for a video that is under way is refused", "new video" in refused(r.give, "footage", "m2")); t("a note on what the owner gave is refused", refused(r.note, "footage", "x")); t("a note on what is not made yet is refused", "not made yet" in refused(r.note, "final", "x"))
r.note("voice_ins", "slower"); wait(lambda: R_(r, "voice_ins") == "approval"); v1 = r.R["assign"]["v"]; r.approve("voice_ins"); t("a plan nobody has approved yet still waits for approval after an adjust", wait(lambda: R_(r, "assign") == "approval" and r.R["assign"]["v"] > v1 and idle(r)), r.R["assign"])

# stop, a slow agent, a change of what was read in the middle
os.environ["FLOW_STAND_IN_WAIT"] = "0.6"; r = video(S, {}); r.give("footage", "m1"); r.start(); wait(lambda: S_(r, "analysis.0") == "working"); t("a step at work shows it", R_(r, "translation") == "making" and wait(lambda: r.view()["steps"]["analysis.0"]["progress"] > 0) and r.status() == "working")
r.stop(); t("Stop: the step stands where it was, nothing is made", r.status() == "stopped" and S_(r, "analysis.0") == "todo" and R_(r, "translation") == "empty"); time.sleep(0.9); t("  ... and nothing comes in late", R_(r, "translation") == "empty" and S_(r, "analysis.0") == "todo")
r.start(); t("Run goes on from there", wait(lambda: R_(r, "script") == "approval")); r.approve("script"); wait(lambda: S_(r, "script_writer.1") == "working"); r.note("script", "a word"); t("a note while the agent works on its next step waits its turn", S_(r, "script_writer.0") != "working")
t("  ... then it is done, and what was made from the old words adjusts", wait(lambda: R_(r, "script") == "approval" and r.R["script"]["v"] == 2)); r.approve("script"); t("  ... step 2 looks again, and does not ask", wait(lambda: r.S["script_writer.1"]["used"]["script"] == 2 and S_(r, "script_writer.1") == "done")); r.stop()
d = json.load(open(r.file(), encoding="utf-8")); d["run"]["state"] = "running"; d["run"]["steps"]["allocator.0"].update(state="working", prev="todo", t0=time.time() - 9999); d["run"]["resources"]["assign"].update(state="making", by="allocator.0", was="empty"); json.dump(d, open(r.file(), "w", encoding="utf-8")); r3 = flow.FlowRun(r.folder, None)
t("the app was closed in the middle of paid work: it does not start again by itself", r3.status() == "stopped" and S_(r3, "allocator.0") == "todo" and R_(r3, "assign") == "empty" and r3.view()["steps"]["allocator.0"]["seconds"] < 60)
os.environ.pop("FLOW_STAND_IN_WAIT")

# the way to a real model, with a small program of our own in the place of Claude Code: what it is started with, what it is told, a conversation that goes on
STUB = os.path.join(T, "stub.py"); open(STUB, "w", encoding="utf-8").write("""import sys, json
for l in sys.stdin:
    t = json.loads(l)["message"]["content"][0]["text"]; note = "THE OWNER'S NOTE" in t
    a = "=== script: change ===\\n<<<<\\nLine two.\\n====\\nLine 2.\\n>>>>" if note else "=== voice_ins ===\\n## 01 hook\\nSay: One.\\nHow: calm\\n=== model_script ===\\nm\\n=== cutouts ===\\nc\\n=== side_ask ===\\n- none" if "voice instruction" in t.split("YOUR JOB NOW")[-1] else "=== script ===\\n# T\\n## 1 Hook (sure)\\nOne.\\nLine two."
    print(json.dumps({"type": "result", "result": a, "total_cost_usd": 0.5, "modelUsage": {}}), flush=True)
""")
import crew, project_standin as PS; CMD, Real = [], subprocess.Popen
class Fake(Real):
    def __init__(self, cmd, *a, **k):
        if cmd[0] == "claude": CMD.append(cmd); cmd = [sys.executable, STUB]
        super().__init__(cmd, *a, **k)
r = video(S, {}); r.maker.spec = None; r.host.worker = lambda who, a, heard: crew.Worker(who, a, ("http://127.0.0.1:1", "k"), "claude", heard); B_ = PS.box(os.path.join(T, "box")) if shutil.which("ffmpeg") else None
if B_:
    r.d["materials"].append({"id": "real", "name": "g.mp4", "path": B_["recording"], "length": 30}); shutil.copyfile(B_["state"], B_["state"] + ".x"); subprocess.Popen = Fake
    try:
        r.give("footage", "real"); r.start(); t("a real conversation: the script comes back, its credits are counted", wait(lambda: R_(r, "script") == "approval" or S_(r, "script_writer.0") == "failed") and R_(r, "script") == "approval" and r.S["script_writer.0"]["credits"] == 500, r.S["script_writer.0"])
        c = CMD[0]; val = lambda k: c[c.index(k) + 1]; t("  ... on the agent's model, with its instructions, no tools, and a command line Windows takes", val("--model") == "opus" and val("--effort") == "high" and "Script writer" in val("--system-prompt") and val("--tools") == "" and "--allowedTools" not in c and len(subprocess.list2cmdline(c)) < 32000, len(subprocess.list2cmdline(c)))
        x = asked(r, "script_writer.0"); t("  ... it got the game second by second, the rules, the map, the narrator's character", all(w in x for w in ("THE GAME, SECOND BY SECOND", "Lime walks", "THE RULES OF THE GAME", "THE MAP", "brilliant, cold young genius")), x[:300])
        r.note("script", "say 2"); wait(lambda: r.R["script"]["v"] == 2 and R_(r, "script") == "approval"); x = asked(r, "script_writer.0"); t("  ... a note goes on in the same conversation: the game is not told and paid again", "Line 2." in text(r, "script") and len(CMD) == 1 and "THE GAME, SECOND BY SECOND" not in x and "say 2" in x, (len(CMD), x[:200]))
        r.approve("script"); t("  ... step 2 too, with the approved words; the voice instruction carries the character line", wait(lambda: R_(r, "voice_ins") == "ready") and len(CMD) == 1 and "THE OWNER APPROVED THIS" in asked(r, "script_writer.1", False)[0] and "Line 2." in asked(r, "script_writer.1", False)[0] and text(r, "voice_ins").startswith("Character: A brilliant, cold young genius"), (len(CMD), r.S["script_writer.1"], asked(r, "script_writer.1")[-300:])); wait(lambda: S_(r, "voice_maker.0") == "failed", 40)
        t("  ... the conversation ends with the agent's last step", not r.maker.open)
    finally: r.stop(); subprocess.Popen = Real

# the files an agent is given in the builder (the window that chooses them is only opened by hand)
import flow_app; FA = flow_app.Flows(type("A", (), {"tell": lambda self, o: None})()); a_ = lambda: next(a for a in FS.on(FS.read(S))["agents"] if a["id"] == "effects"); FA.take_files(S, None, a_(), "examples", [FILES["clip.mp4"]]); K_ = FA.take_files(S, None, a_(), "fixed", [FILES["clip.mp4"], FILES["clip2.mp4"]])
t("chosen files become an example, or one resource of the agent with its count", next(a for a in K_["agents"] if a["id"] == "effects")["examples"] == ["clip.mp4"] and next(a for a in K_["agents"] if a["id"] == "effects")["fixed"][-1]["count"] == 2)

# ---------- any other drawing: a crew by parts, two reviewers' settings, breaks "stop", a skill changed while the video runs ----------
G = FS.new("Any Drawing", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "tale", "name": "Tale", "gate": True}, {"id": "lines", "name": "Lines", "kind": "list"}, {"id": "judged", "name": "Judged", "kind": "list"}],
    "agents": [{"id": "a", "name": "A", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["tale"]}]}, {"id": "c", "name": "C", "kind": "crew", "model": "sonnet", "reads": ["tale"], "crew": {"rule": "one subagent per part", "jobs": [{"name": "nouns", "text": "list the nouns"}, {"name": "verbs", "text": "list the verbs"}]}, "steps": [{"works": ["list"], "gives": ["lines"]}], "breaks": "stop"},
               {"id": "j", "name": "J", "finds": "tell_me", "reads": ["lines"], "steps": [{"works": ["judge"], "gives": ["judged"]}]}]})
r = video(G, {"a.0": "=== tale ===\n## One\nA cat runs.\n\n## Two\nA dog sleeps.", "a.0:note": "=== tale: change ===\n<<<<\nA dog sleeps.\n====\nA dog snores.\n>>>>", "j.0": json.dumps({"issues": [{"problem": "too short", "fix": "longer"}], "feedback": "Fine."})}); r.d["materials"].append({"id": "m9", "name": "idea.txt", "path": "", "length": None}); r.d["materials"][-1]["path"] = os.path.join(T, "idea.txt"); open(os.path.join(T, "idea.txt"), "w").write("cats and dogs")
r.give("idea", "m9"); t("giving the first thing does not start the run by itself: Run does", r.status() == "new"); r.start(); t("a given text is read as words", wait(lambda: R_(r, "tale") == "approval") and "cats and dogs" in asked(r, "a.0")); r.approve("tale")
t("a crew: each job for each part, put together by code", wait(lambda: r.status() == "finished") and len(asked(r, "c.0", False)) == 4 and "## part 1: nouns" in text(r, "lines") and "## part 2: verbs" in text(r, "lines"), text(r, "lines"))
t("a reviewer that tells: the owner reads it, nothing goes back", any("too short" in x["text"] and x["who"] == "J" for x in r.view()["says"]) and r.view()["back"] is None and "too short" in text(r, "judged"))
r.note("tale", "it snores"); wait(lambda: R_(r, "tale") == "approval"); r.approve("tale"); t("a crew adjusts: only the part that changed is done again", wait(lambda: r.status() == "finished") and len(asked(r, "c.0", False)) == 6, len(asked(r, "c.0", False)))
r = video(G, {"c": {"fail": "it broke"}}); r.give("idea", {"text": "a cat, typed by hand"}); r.start(); t("words can be given for a text", text(r, "idea") == "a cat, typed by hand"); wait(lambda: R_(r, "tale") == "approval"); r.approve("tale"); t("breaks: stop does not try again by itself", wait(lambda: S_(r, "c.0") == "failed") and r.status() == "failed" and r.S["c.0"]["tries"] == 1 and len(asked(r, "c.0", False)) == 2, (r.S["c.0"], len(asked(r, "c.0", False))))
r.maker.spec = {}; FS.apply(G, None, [{"op": "resource.add", "resource": {"id": "title", "name": "Title"}}, {"op": "agent.add", "agent": {"id": "namer", "name": "Namer", "reads": ["tale"], "steps": [{"works": ["name it"], "gives": ["title"]}]}}, {"op": "agent.set", "id": "a", "set": {"instructions": "New words."}}]); r.go_on("c")
t("the skill was changed while the video runs: the new box joins in, the rest stays", wait(lambda: r.status() == "finished") and r.R["title"]["v"] == 1 and r.R["tale"]["v"] == 1, (r.status(), r.view()))
f = FS.path(G); raw = json.load(open(f, encoding="utf-8")); raw["agents"][0]["instructions"] = "x"; json.dump(raw, open(f, "w", encoding="utf-8")); t("a skill file changed outside the app does not run", "outside the app" in refused(r.note, "tale", "x"))
r = video("Among Us Short", {"script_writer.0": ["no marker but words", "=== script ===\nok"], "script_writer.0:note": ["=== script: change ===\n<<<<\nnot there\n====\nx\n>>>>", "=== nothing ==="]}); r.give("footage", "m1"); r.start(); t("one thing asked for is read without its marker too", wait(lambda: R_(r, "script") == "approval") and text(r, "script") == "no marker but words")
r.note("script", "x"); t("a change that does not fit is asked for once more; 'nothing' leaves it as it is and still waits for him", wait(lambda: R_(r, "script") == "approval" and len(asked(r, "script_writer.0", False)) == 3) and r.R["script"]["v"] == 1, asked(r, "script_writer.0", False)[-1][-300:])

# ---------- in the app: the routes of the contract, and the code that really works (voice, pace, cut, captions, fit) on a real project ----------
import project_standin as PS, voice as V, hashlib
from pathlib import Path
why = "--fast" if "--fast" in sys.argv else PS.ready(); made = []
if why: print("skip ", "the app and the real tools:", why)
else:
    box = PS.box(os.path.join(T, "work", "material")); os.makedirs(os.path.join(T, "state")); json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(os.environ["APP_NOTE"], "w", encoding="utf-8"))
    WHO = "A calm narrator, for the test."; sk = FS.new("Real Tools", {"resources": flow_build.RESOURCES, "agents": flow_build.agents()})
    FS.apply(sk, None, [{"op": "agent.set", "id": "script_writer", "set": {"fixed": [{"name": "Narrator's character", "text": WHO}], "examples": [], "gets": []}}])
    HOW = ["Bright.", "Low.", "Sure."]; os.makedirs(V.CACHE, exist_ok=True)      # three real takes stand in the voice's cache as if the service had made them, under the character line AND the line's own How
    for (h, s), how, f in zip(PS.LINES, HOW, PS.takes()): k = V._hash(V.StandIn(), s, "Orus", WHO + " " + how); shutil.copyfile(f, os.path.join(V.CACHE, k + ".wav")); json.dump({"text": s, "made": "earlier"}, open(os.path.join(V.CACHE, k + ".json"), "w"))
    VF = "# T: the voice file\n\n" + "\n\n".join(f"## {n:02d} {h.lower()}\nSay: {s}\nHow: {how}\nPace: 0\nLoud: 0\nGap: 0.2" for n, ((h, s), how) in enumerate(zip(PS.LINES, HOW), 1))
    SCR = "# I knew it\nTitle on the card at the top: \"I knew it\"\n" + "\n".join(f"## {n} {h} (sure)\n{s}" for n, (h, s) in enumerate(PS.LINES, 1)) + "\n## The hero's deductions\n- secret\n## What is made up\n- nothing"
    SLOTS = [{"t": 0, "kind": "footage", "from": 2, "to": 5, "id": "start", "note": "the start"}, {"t": 2.5, "kind": "footage", "from": 6, "to": 9, "id": "lime", "note": "lime"}, {"t": 5, "kind": "animation", "id": "alibi", "note": "Lime alone"}]; J = lambda L: "\n".join(json.dumps(x) for x in L)
    MEME = {"do": "add", "to": "over_frame", "kind": "text", "id": "meme", "style": "heading", "text": "Oh", "start": "line_01.start + 0.2", "end": "line_01.start + 1", "place": {"x": 540, "y": 300}, "size": 60}
    answers({"hooks": True, "real": ["among_us_analysis", "voice_maker", "cut_video"], "script_writer.0": "=== script ===\n" + SCR, "script_writer.1": "=== voice_ins ===\n" + VF + "\n=== model_script ===\nmodel\n=== cutouts ===\n## Cuts\n- 2-12 (c1): the start\n## Real events told\n- 3 (part 1, c1): the game starts\nNever shown: nothing\n=== side_ask ===\n## Side footage\n- colour: Rose\n- none",
             "allocator.0": "=== assign ===\n" + J(SLOTS), "allocator.0:adjust": "=== nothing ===", "allocator.0:note": "=== assign ===\n" + J([SLOTS[0], {**SLOTS[1], "from": 14, "to": 17}, SLOTS[2]]), "voice_maker.0:note": "<<<<\nHow: Low.\nPace: 0\n====\nHow: Low.\nPace: 150\n>>>>",
             "effects.0": {"edit": [{"do": "set", "items": "start", "view": [[0, 960, 540, 1.25], [1, 900, 540, 1.45]]}, MEME], "text": "The camera moves."}, "effects.0:again": {"edit": [{**MEME, "id": "meme_again"}], "text": "One more."}, "effects.0:adjust": "Nothing had to change.",
             "animation.0": {"edit": [{"do": "remove", "items": "todo_alibi", "then": "stop"}, {"do": "add", "to": "picture", "kind": "scene", "id": "alibi", "style": "made_up", "made_up": True, "start": "line_03.start", "background": {"glow": [30, 34, 44], "strength": 0.3}, "parts": [{"id": "alibi_text", "kind": "text", "style": "heading", "text": "Lime", "size": 80, "place": {"x": 540, "y": 560}}]}], "text": "Built."}, "animation.0:adjust": "Nothing had to change.", "side_things.0": "nothing to change"})
    keep = json.load(open(os.environ["FLOW_STAND_IN"], encoding="utf-8")); two = "\n\n".join(f"## {n:02d} {h}\nSay: {x}\nHow: {how}\nPace: 200" for n, (h, x, how) in enumerate([(*PS.LINES[0], HOW[0]), (*PS.LINES[1], HOW[1]), ("new", "Nobody has said this yet.", "Flat.")], 1))
    r = video("Real Tools", {"real": ["voice_maker"], "script_writer.1": "=== voice_ins ===\nCharacter: " + WHO + "\n" + two + "\n=== model_script ===\nm\n=== cutouts ===\nc\n=== side_ask ===\n- none"}); r.give("footage", "m1"); r.start(); wait(lambda: R_(r, "script") == "approval"); r.approve("script"); wait(lambda: S_(r, "voice_maker.0") == "failed", 60)
    t("the voice service's daily limit: it stops at once with a plain reason, the lines before it are kept", "daily limit was reached at line 3 of 3. The 2 lines before it are kept" in r.S["voice_maker.0"]["error"] and r.S["voice_maker.0"]["tries"] == 1 and len(list(Path(r.folder, "flow", "takes").glob("*.pace.json"))) == 2, r.S["voice_maker.0"]); r.stop(); answers(keep)
    note = os.environ["APP_NOTE"]; PORT = 8797; env = {**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8", "FLOW_STAND_IN_WAIT": "0.2"}; log = open(os.path.join(T, "app.log"), "w")
    srv = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env=env, cwd=APP, stdout=log, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); EV = []
    def call(path, body=None, raw=None, more={}):
        k = KEY or json.load(open(note, encoding="utf-8")); q = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", raw if raw is not None else None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/octet-stream" if raw is not None else "application/json", **more})
        try:
            with urllib.request.urlopen(q, timeout=120) as a: b = a.read(); return json.loads(b) if b else None
        except urllib.error.HTTPError as e: return {"refused": e.read().decode("utf-8", "replace"), "code": e.code}
    KEY = None
    def planned(d):
        """what lies in the project: {track: {item: {a, b}}}"""
        import check as CK
        pr = CK.Project(CK.read(os.path.join(d, "project.json")), CK.read(os.path.join(d, "measured.json"))); return {x["id"]: {i["id"]: dict(zip("ab", pr.span(i["id"]))) for i in x["items"]} for x in pr.p["tracks"]}
    def hear():
        k = json.load(open(note, encoding="utf-8"))
        try:
            with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{PORT}/events", headers={"X-Key": k["key"]})) as a:
                for l in a:
                    if l.startswith(b"data: "): EV.append(json.loads(l[6:]))
        except (OSError, ValueError): pass
    Q = urllib.request.quote; vid = lambda: call(f"/flow/video?name={Q(VN)}"); run = lambda: vid()["run"]; st = lambda i: run()["resources"][i]["state"]; step = lambda k: run()["steps"][k]; res = lambda i, v="": call(f"/flow/video/resource?name={Q(VN)}&id={i}&v={v}"); do = lambda what, **a: call("/flow/video/" + what, {"video": VN, **a})
    fin = lambda s=240: wait(lambda: run()["state"] == "finished" or any(x["state"] == "failed" for x in run()["steps"].values()), s) and run()["state"] == "finished"; fails = lambda: {k: (x["state"], x["error"]) for k, x in run()["steps"].items() if x["state"] != "done"}; plan = lambda: planned(os.path.join(APP, VN))
    skill = lambda: next(x for x in call("/flow/skills")["skills"] if x["name"] == "Real Tools"); tool = lambda name, a, *who: call("/tool", {"name": name, "args": a, "who": f"{who[0]} {json.dumps(who[1:])}" if who else ""})
    try:
        def up():
            try: return bool(json.load(open(note, encoding="utf-8")).get("key")) and call("/videos") is not None
            except (OSError, ValueError): return False
        t("a test copy of the app starts", wait(up, 60)); KEY = json.load(open(note, encoding="utf-8")); threading.Thread(target=hear, daemon=True).start()
        L = call("/flow/skills"); t("GET /flow/skills", all(set(x) >= {"name", "branches", "videos"} for x in L["skills"]) and "Real Tools" in [x["name"] for x in L["skills"]], L)
        K = call(f"/flow/skill?name={Q('Real Tools')}&branch=main")["skill"]
        t("GET /flow/skill: the fields of the contract", set(K) >= {"name", "branch", "format", "resources", "agents", "back"} and set(K["agents"][0]) >= {"id", "name", "kind", "model", "reads", "fixed", "always", "steps", "crew", "tool", "breaks", "finds", "instructions", "examples", "checks", "rules", "x", "y", "waits"} and set(K["resources"][0]) >= {"id", "name", "type", "kind", "gate", "about", "x", "y", "asked_by"} and set(K["agents"][0]["steps"][0]) == {"works", "gives", "after"} and set(K["agents"][0]["crew"]) >= {"rule", "size"})
        o = call("/flow/skill", {"name": "Real Tools", "branch": "main", "ops": [{"op": "agent.set", "id": "script_writer", "set": {"steps": K["agents"][1]["steps"]}}, {"op": "move", "id": "effects", "x": 2291, "y": 81}]})
        t("POST /flow/skill: {ok, skill}; steps sent back by the page keep what only code knows", o["ok"] and o["skill"]["agents"][5]["x"] == 2291 and FS.read("Real Tools")["agents"][1]["steps"][1]["check"] == ["script_lists", "voice_words"], o if not o.get("ok") else "")
        o = call("/flow/skill", {"name": "Real Tools", "branch": "main", "ops": [{"op": "agent.set", "id": "nobody", "set": {}}]}); t("POST /flow/skill that does not fit: {ok: false, why}", o.get("ok") is False and "nobody" in o["why"], o)
        t("POST /flow/skill/new; the same name twice is refused", call("/flow/skill/new", {"name": "Fresh"}) == {"ok": True, "name": "Fresh"} and "refused" in call("/flow/skill/new", {"name": "Fresh"}))
        t("POST /flow/branch: new (from), up, delete", call("/flow/branch", {"name": "Fresh", "do": "new", "branch": "b1", "from": "main"})["branches"] == ["main", "b1"] and call("/flow/branch", {"name": "Fresh", "do": "new", "branch": "b2", "from": "b1"})["branches"] == ["main", "b1", "b2"] and call("/flow/branch", {"name": "Fresh", "do": "up", "branch": "b2"})["branches"] == ["main", "b1"] and call("/flow/branch", {"name": "Fresh", "do": "delete", "branch": "b1"})["branches"] == ["main"])
        talk = lambda: [e for e in EV if e["type"] == "flow_chat"]; o = call("/flow/skill/chat", {"name": "Real Tools", "branch": "main", "agent": "effects", "text": "Less zoom."})
        t("POST /flow/skill/chat: the lines come as events", o == {"ok": True} and wait(lambda: [e["who"] for e in talk()] == ["you", "Effects"]) and all(set(e) >= {"type", "name", "agent", "who", "text"} for e in talk()), talk()); o = call(f"/flow/skill/chat?name={Q('Real Tools')}&branch=main&agent=effects"); t("GET /flow/skill/chat: they are there after a reload; an empty agent is the whole workflow", [x["who"] for x in o["lines"]] == ["you", "Effects"] and call(f"/flow/skill/chat?name={Q('Real Tools')}&branch=main&agent=") == {"lines": []}, o)
        call("/flow/skill", {"name": "Fresh", "ops": [{"op": "agent.add", "agent": {"id": "x", "name": "X"}}]}); o = tool("my_skill", {"do": "write", "text": "My new instructions."}, "FlowSkill", "Fresh", "main", "x"); o2 = tool("my_skill", {"do": "rule", "text": "Short."}, "FlowSkill", "Fresh", "main", "x")
        t("an agent's chat changes its own instructions and learns a rule, and the page hears it", not o.get("isError") and not o2.get("isError") and (FS.read("Fresh")["agents"][0]["instructions"], FS.read("Fresh")["agents"][0]["rules"][0]["text"]) == ("My new instructions.", "Short.") and wait(lambda: any(e["type"] == "flow_skill" and e["name"] == "Fresh" for e in EV)), (o, o2)); o = tool("skill_ops", {"do": "change", "ops": [{"op": "resource.add", "resource": {"name": "Idea"}}]}, "FlowSkill", "Fresh", "main", ""); t("the chat of the whole skill changes the drawing", not o.get("isError") and FS.read("Fresh")["resources"][0]["id"] == "idea", o)
        o = call("/flow/video/new", {"skill": "Real Tools", "branch": "main", "title": "Flow test"}); VN = o.get("video"); t("POST /flow/video/new", o.get("ok") and VN.startswith("projects/"), o); made.append(os.path.join(APP, VN)); V_ = vid()
        t("GET /flow/video: video, skill, run, materials", set(V_) >= {"video", "skill", "run", "materials"} and V_["video"] == {"name": VN, "title": "Flow test", "skill": "Real Tools", "branch": "main"} and set(V_["materials"]) == {"variable", "fixed"} and V_["run"]["state"] == "new" and [x["state"] for x in skill()["videos"]] == ["new"], V_.get("materials")); t("the name in the list is the one /videos and POST /open use", VN in [x["name"] for x in call("/videos")] and call("/open", {"name": VN}) == {"ok": True})
        f = call("/upload", raw=open(box["recording"], "rb").read(), more={"X-Name": "test game.mp4"}); o = do("add", files=[f["id"]]); M = o["materials"]["variable"]; t("a dropped recording is in the materials", len(M) == 1 and M[0]["name"] == "test game.mp4" and 29 < M[0]["length"] < 31, o)
        d = os.path.join(APP, VN, "flow", "analysis"); os.makedirs(d); shutil.copyfile(box["state"], os.path.join(d, "test game - state.md"))      # as if it had been analysed before: the analysis is not run
        t("POST /flow/video/give, then run", do("give", resource="footage", material=[M[0]["id"]]) == {"ok": True} and st("footage") == "ready" and run()["state"] == "new" and do("run") == {"ok": True} and wait(lambda: st("script") == "approval"), run())
        x = res("script"); t("GET /flow/video/resource: the owner reads the spoken parts, not the notes of the writer", x["kind"] == "text" and x["v"] == 1 and "CONTAGIOUS" in x["text"] and "secret" not in x["text"], x); t("the analysis that was there is used, free", step("analysis.0")["credits"] == 0 and "Lime walks" in res("translation")["text"])
        do("approve", resource="script"); t("the voice: takes made earlier are used, the service is not asked (it would have refused)", wait(lambda: step("voice_maker.0")["state"] in ("done", "failed"), 240) and step("voice_maker.0")["state"] == "done" and step("voice_maker.0")["credits"] == 0, step("voice_maker.0"))
        t("the character line is in the voice instruction, and went with every line", "Character: " + WHO in res("voice_ins")["text"]); P0 = plan(); t("the voice lies in the video, line by line", list(P0["voice"]) == ["line_01", "line_02", "line_03"] and "CONTAGIOUS" in res("voice_time")["text"] and len(res("voice_time")["text"].splitlines()) == 4, res("voice_time"))
        w = sorted(Path(APP, VN, "flow", "takes").glob("*.pace.json")); t("the pace step ran on every line, the words are timed on its result", len(w) == 3 and all(json.load(open(x))["pitch"] == 1.06 for x in w) and len(list(Path(APP, VN, "flow", "takes").glob("*.words.json"))) == 3)
        t("no side footage was asked for: its crew had nothing to do", wait(lambda: st("assign") == "approval", 60) and step("side_analysis.0")["credits"] == 0, run()["steps"]); t("the plan is readable: when, what, from where, who", "| footage | recording 2-5 s | Effects |" in res("assign")["text"] and "| Animation |" in res("assign")["text"], res("assign")["text"])
        do("approve", resource="assign"); t("the run goes through: cut, effects, animation, side things, reviews", fin(), fails())
        P1 = plan(); t("the picture is cut as the plan says, the animation is built", list(P1["picture"]) == ["start", "lime", "alibi"], list(P1["picture"])); t("captions and music are laid by rule", sum(i.startswith("cap_") for i in P1["over_frame"]) > 5 and "music_main" in P1["music"], (list(P1["over_frame"])[:5], list(P1["music"])))
        logs = {i: res(i)["text"] for i in ("fx_log", "an_log", "sd_log")}; t("the logs, by code: each agent only its own things, with seconds", "added meme" in logs["fx_log"] and "changed start" in logs["fx_log"] and "alibi" not in logs["fx_log"] and "added alibi" in logs["an_log"] and "cap_" in logs["sd_log"] and " s: " in logs["fx_log"], logs)
        t("the reviewer was told what the fit check found", "THE FIT CHECK" in "".join(p.read_text(encoding="utf-8") for p in Path(APP, VN, "flow", "asked").glob("workflow_reviewer.0*"))); t("the video is finished in the list", [y["state"] for y in skill()["videos"]] == ["finished"])
        do("note", on="assign", at=3, text="show the later moment"); t("a note on the plan of the finished video waits for him", wait(lambda: st("assign") == "approval", 60)); do("approve", resource="assign"); t("  ... then it is cut again", fin(), fails()); P2 = plan(); pic = {i["id"]: i for i in json.load(open(os.path.join(APP, VN, "project.json"), encoding="utf-8"))["tracks"][0]["items"]}
        t("  ... only the changed slot: the others keep the work of Effects and Animation", list(P2["picture"]) == ["start", "lime", "alibi"] and pic["lime"]["source"] == {"from": 14, "to": 17} and pic["start"]["view"][1][3] == 1.45 and "Kept as they were: 2" in res("cut")["text"] and "meme" in P2["over_frame"], (pic.get("lime"), res("cut")["text"][:300]))
        long = lambda P: {i: round(x["b"] - x["a"], 2) for i, x in P["voice"].items()}; b0 = long(P2); do("note", on="voice", at=3, text="the second line slower"); t("a note on the voice becomes that line's pace, and the new voice waits", wait(lambda: st("voice") == "approval" or step("voice_maker.0")["state"] == "failed", 120) and st("voice") == "approval", step("voice_maker.0"))
        P3 = plan(); b1 = long(P3); t("  ... only line 2 is another take, everything else hangs on as before", b1["line_02"] != b0["line_02"] and b1["line_01"] == b0["line_01"] and b1["line_03"] == b0["line_03"] and list(P3["picture"]) == ["start", "lime", "alibi"] and "meme" in P3["over_frame"], (b0, b1)); do("approve", resource="voice"); t("  ... on his yes the rest adjusts", fin(), fails())
        t("an agent that is not at work cannot touch the video", tool("edit", {"calls": [{"do": "show"}]}, "Flow", VN, "effects").get("isError")); o = tool("workflow", {"do": "status"}); t("the video's chat reads the workflow", "Real Tools" in json.dumps(o) and "finished" in json.dumps(o), o)
        # an agent tested alone on the finished video: that video is not touched
        print_of = lambda: {str(p.relative_to(os.path.join(APP, VN))): hashlib.sha1(p.read_bytes()).hexdigest() for p in Path(APP, VN).rglob("*") if p.is_file() and "cache" not in p.parts}
        h0, n0, r0 = print_of(), len(talk()), run(); o = call("/flow/skill/test", {"name": "Real Tools", "branch": "main", "agent": "effects", "video": VN}); t("POST /flow/skill/test: what the agent made comes in its chat", o == {"ok": True} and wait(lambda: any("credits" in e["text"] or "stopped" in e["text"] for e in talk()[n0:]), 90) and any("meme_again" in e["text"] and e["who"] == "Effects" for e in talk()[n0:]), [e["text"][:300] for e in talk()[n0:]]); t("  ... and the finished video is exactly as it was", print_of() == h0 and run() == r0 and "meme_again" not in plan()["over_frame"], [k for k in set(h0) | set(print_of()) if h0.get(k) != print_of().get(k)])
        o = call("/flow/video/new", {"skill": "Real Tools", "branch": "main", "title": ""}); V2 = o["video"]; made.append(os.path.join(APP, V2)); t("a test needs a finished video", "refused" in call("/flow/skill/test", {"name": "Real Tools", "agent": "effects", "video": V2})); do("again", agent="effects"); t("a run goes on while another video is open", fin(120) and call("/flow/video?name=" + Q(V2))["video"]["title"] == "Video 2" and "meme_again" in json.dumps(res("fx_log")), fails())
        call("/new", {"title": "No skill"}); made.append(os.path.join(APP, next(x["name"] for x in call("/videos") if x["title"] == "No skill"))); t("a video without a skill: /flow/video says so", "refused" in call("/flow/video?name=" + Q("projects/" + os.path.basename(made[-1]))))
        call("/flow/skill", {"name": "Real Tools", "branch": "main", "ops": [{"op": "rename", "to": "Real Tools Two"}]}); t("a renamed skill keeps its videos", len(next(x for x in call("/flow/skills")["skills"] if x["name"] == "Real Tools Two")["videos"]) == 2 and vid()["video"]["skill"] == "Real Tools Two" and json.load(open(os.path.join(APP, VN, "flow.json"), encoding="utf-8"))["skill"] == "Real Tools Two")
        t("events: {type: flow, video, run}, {type: flow_skill, name}", any(e["type"] == "flow" and e["video"] == VN and set(e) == {"type", "video", "run"} for e in EV) and any(e["type"] == "flow_skill" for e in EV)); t("what cannot be done says why", do("approve", resource="script").get("code") == 400 and call("/flow/video/run", {"video": "projects/none_such"}).get("code") == 400); t("go_on and stop answer", all(do(x, agent="effects") == {"ok": True} for x in ("go_on", "stop")))
    finally:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(srv.pid)], capture_output=True); time.sleep(1.5); log.close()
        if bad: print("--- the app's log\n" + open(os.path.join(T, "app.log"), encoding="utf-8", errors="replace").read()[-3500:])
        for p in made: shutil.rmtree(p, ignore_errors=True)

shutil.rmtree(T, ignore_errors=True)
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
