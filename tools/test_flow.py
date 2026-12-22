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
t("the lines sent back are listed", {"from": "workflow_reviewer", "to": "side_things"} in v["back"])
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
        "effects.0": {"edit": [{"do": "add", "id": "meme_1", "to": "over_frame"}], "text": "One meme."}, "animation.0": {"edit": [{"do": "add", "id": "arrow", "to": "over_frame"}], "text": "One arrow."}, "side_things.0": {"edit": [{"do": "add", "id": "sub_1", "to": "over_frame"}], "text": "Subtitles."},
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
r.again("effects"); t("Run again from here: the agent works anew, what comes after it adjusts", wait(lambda: len(asked(r, "effects.0", False)) == 2 and r.status() == "finished") and "once more from the start" in asked(r, "effects.0"), r.status())
answers({}); r.maker.spec = {"final_reviewer.0:note": json.dumps({"issues": [{"agent": "effects", "at": 12, "problem": "the zoom is too fast", "fix": "slower"}], "feedback": ""})}; r.note("final", "the zoom at 12 is too fast", 12)
t("a note on what a reviewer gives goes on to the agent it is about: Effects got it as the owner's note, and its new version waits", wait(lambda: R_(r, "fx") == "approval") and "the zoom is too fast" in asked(r, "effects.0"), {k: x["state"] for k, x in r.R.items()})
r.approve("fx"); wait(lambda: r.status() == "finished"); t("the state is kept: a new start of the app finds the same", flow.FlowRun(r.folder, None).view() == r.view())
r2 = flow.FlowRun(r.folder, flow_work.Maker(Host())); t("  ... and goes on from it", r2.status() == "finished"); r2.note("script", "again"); t("  ... with the whole message, since the conversation is gone", wait(lambda: R_(r2, "script") == "approval") and "Narrator's character" in asked(r2, "script_writer.0") and "YOUR EARLIER WORK" in asked(r2, "script_writer.0"))
t("contract: the run has exactly its fields", set(r.view()) == {"state", "credits", "resources", "steps", "notes", "back", "says"} and set(next(iter(r.view()["steps"].values()))) == {"state", "mode", "now", "progress", "credits", "seconds", "error"} and set(r.view()["notes"][0]) >= {"id", "on", "at", "text", "open"} and set(r.view()["resources"]["fx"]["notes"][0]) == {"text", "at", "v"})
t("contract: every change is told as {type: flow, video, run}", r.events and all(set(e) == {"type", "video", "run"} and e["type"] == "flow" for e in r.events) and r.events[-1]["video"].startswith("projects/"))

r = video(S, {"script_writer.1": W1.replace(SIDE, "## Side footage\n- colour: Rose\n- none")}); r.give("footage", "m1"); wait(lambda: R_(r, "script") == "approval"); r.approve("script")
t("no side footage is needed: nobody is asked, the clips' crew has nothing to do and costs nothing", wait(lambda: R_(r, "assign") == "approval") and r.R["side"]["state"] == "ready" and r.S["side_analysis.0"]["credits"] == 0 and not any(x["ask"] and x["ask"]["kind"] == "give" and not x["done"] for x in r.view()["says"]))
r = video(S, {"script_writer.1": W1}); r.give("footage", "m1"); wait(lambda: R_(r, "script") == "approval"); r.approve("script"); wait(lambda: R_(r, "side") == "give"); r.give("side", None); t("go without: the work goes on", wait(lambda: R_(r, "assign") == "approval") and "gone without" in text(r, "side"))
t("another recording for a video that is under way is refused", "new video" in refused(r.give, "footage", "m2")); t("a note on what the owner gave is refused", refused(r.note, "footage", "x")); t("a note on what is not made yet is refused", "not made yet" in refused(r.note, "final", "x"))
r.note("voice_ins", "slower"); wait(lambda: R_(r, "voice_ins") == "approval"); v1 = r.R["assign"]["v"]; r.approve("voice_ins"); t("a plan nobody has approved yet still waits for approval after an adjust", wait(lambda: R_(r, "assign") == "approval" and r.R["assign"]["v"] > v1 and idle(r)), r.R["assign"])

# stop, a slow agent, a change of what was read in the middle
os.environ["FLOW_STAND_IN_WAIT"] = "0.6"; r = video(S, {}); r.give("footage", "m1"); wait(lambda: S_(r, "analysis.0") == "working"); t("a step at work shows it", R_(r, "translation") == "making" and wait(lambda: r.view()["steps"]["analysis.0"]["progress"] > 0) and r.status() == "working")
r.stop(); t("Stop: the step stands where it was, nothing is made", r.status() == "stopped" and S_(r, "analysis.0") == "todo" and R_(r, "translation") == "empty"); time.sleep(0.9); t("  ... and nothing comes in late", R_(r, "translation") == "empty" and S_(r, "analysis.0") == "todo")
r.start(); t("Run goes on from there", wait(lambda: R_(r, "script") == "approval")); r.approve("script"); wait(lambda: S_(r, "script_writer.1") == "working"); r.note("script", "a word"); t("a note while the agent works on its next step waits its turn", S_(r, "script_writer.0") != "working")
t("  ... then it is done, and what was made from the old words adjusts", wait(lambda: R_(r, "script") == "approval" and r.R["script"]["v"] == 2)); r.approve("script"); t("  ... step 2 looks again, and does not ask", wait(lambda: r.S["script_writer.1"]["used"]["script"] == 2 and S_(r, "script_writer.1") == "done")); r.stop()
d = json.load(open(r.file(), encoding="utf-8")); d["run"]["state"] = "running"; d["run"]["steps"]["allocator.0"].update(state="working", prev="todo", t0=time.time() - 9999); d["run"]["resources"]["assign"].update(state="making", by="allocator.0", was="empty"); json.dump(d, open(r.file(), "w", encoding="utf-8")); r3 = flow.FlowRun(r.folder, None)
t("the app was closed in the middle of paid work: it does not start again by itself", r3.status() == "stopped" and S_(r3, "allocator.0") == "todo" and R_(r3, "assign") == "empty" and r3.view()["steps"]["allocator.0"]["seconds"] < 60)
os.environ.pop("FLOW_STAND_IN_WAIT")

# ---------- any other drawing: a crew by parts, two reviewers' settings, breaks "stop", a skill changed while the video runs ----------
G = FS.new("Any Drawing", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "tale", "name": "Tale", "gate": True}, {"id": "lines", "name": "Lines", "kind": "list"}, {"id": "judged", "name": "Judged", "kind": "list"}],
    "agents": [{"id": "a", "name": "A", "reads": ["idea"], "steps": [{"works": ["write"], "gives": ["tale"]}]}, {"id": "c", "name": "C", "kind": "crew", "model": "sonnet", "reads": ["tale"], "crew": {"rule": "one subagent per part", "jobs": [{"name": "nouns", "text": "list the nouns"}, {"name": "verbs", "text": "list the verbs"}]}, "steps": [{"works": ["list"], "gives": ["lines"]}], "breaks": "stop"},
               {"id": "j", "name": "J", "finds": "tell_me", "reads": ["lines"], "steps": [{"works": ["judge"], "gives": ["judged"]}]}]})
r = video(G, {"a.0": "=== tale ===\n## One\nA cat runs.\n\n## Two\nA dog sleeps.", "a.0:note": "=== tale: change ===\n<<<<\nA dog sleeps.\n====\nA dog snores.\n>>>>", "j.0": json.dumps({"issues": [{"problem": "too short", "fix": "longer"}], "feedback": "Fine."})}); r.d["materials"].append({"id": "m9", "name": "idea.txt", "path": "", "length": None}); r.d["materials"][-1]["path"] = os.path.join(T, "idea.txt"); open(os.path.join(T, "idea.txt"), "w").write("cats and dogs")
r.give("idea", "m9"); t("a given text is read as words", wait(lambda: R_(r, "tale") == "approval") and "cats and dogs" in asked(r, "a.0")); r.approve("tale")
t("a crew: each job for each part, put together by code", wait(lambda: r.status() == "finished") and len(asked(r, "c.0", False)) == 4 and "## part 1: nouns" in text(r, "lines") and "## part 2: verbs" in text(r, "lines"), text(r, "lines"))
t("a reviewer that tells: the owner reads it, nothing goes back", any("too short" in x["text"] and x["who"] == "J" for x in r.view()["says"]) and r.view()["back"] is None and "too short" in text(r, "judged"))
r.note("tale", "it snores"); wait(lambda: R_(r, "tale") == "approval"); r.approve("tale"); t("a crew adjusts: only the part that changed is done again", wait(lambda: r.status() == "finished") and len(asked(r, "c.0", False)) == 6, len(asked(r, "c.0", False)))
r = video(G, {"c": {"fail": "it broke"}}); r.give("idea", "m1"); wait(lambda: R_(r, "tale") == "approval"); r.approve("tale"); t("breaks: stop does not try again by itself", wait(lambda: S_(r, "c.0") == "failed") and r.status() == "failed" and r.S["c.0"]["tries"] == 1 and len(asked(r, "c.0", False)) == 1, (r.S["c.0"], len(asked(r, "c.0", False))))
r.maker.spec = {}; FS.apply(G, None, [{"op": "resource.add", "resource": {"id": "title", "name": "Title"}}, {"op": "agent.add", "agent": {"id": "namer", "name": "Namer", "reads": ["tale"], "steps": [{"works": ["name it"], "gives": ["title"]}]}}, {"op": "agent.set", "id": "a", "set": {"instructions": "New words."}}]); r.go_on("c")
t("the skill was changed while the video runs: the new box joins in, the rest stays", wait(lambda: r.status() == "finished") and r.R["title"]["v"] == 1 and r.R["tale"]["v"] == 1, (r.status(), r.view()))
f = FS.path(G); raw = json.load(open(f, encoding="utf-8")); raw["agents"][0]["instructions"] = "x"; json.dump(raw, open(f, "w", encoding="utf-8")); t("a skill file changed outside the app does not run", "outside the app" in refused(r.note, "tale", "x"))
r = video("Among Us Short", {"script_writer.0": ["no marker but words", "=== script ===\nok"], "script_writer.0:note": ["=== script: change ===\n<<<<\nnot there\n====\nx\n>>>>", "=== nothing ==="]}); r.give("footage", "m1"); t("one thing asked for is read without its marker too", wait(lambda: R_(r, "script") == "approval") and text(r, "script") == "no marker but words")
r.note("script", "x"); t("a change that does not fit is asked for once more; 'nothing' leaves it as it is and still waits for him", wait(lambda: R_(r, "script") == "approval" and len(asked(r, "script_writer.0", False)) == 3) and r.R["script"]["v"] == 1, asked(r, "script_writer.0", False)[-1][-300:])
#APP
shutil.rmtree(T, ignore_errors=True)
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
