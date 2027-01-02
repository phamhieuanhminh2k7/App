# Free check of an agent's own part of its skill (engine/own_skill.py), of the box Update, of the program code runs before an agent, of "every agent runs one time", and of the one skill the chat builds with
# (kinds/hands/building a workflow.md, engine/project_chat.py). No model, no internet, no sound.      python tools/test_own_skill.py
import datetime, json, os, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix="test_own_skill_")
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), FLOW_STAND_IN=os.path.join(T, "a.json"), SKILLS_UPDATE="on", APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock"), CLAUDE_CONFIG_DIR=os.path.join(T, "claude"), OWN_PROGRAMS="1"); os.makedirs(os.path.join(T, "state")); os.makedirs(os.environ["WORKSPACE"]); open(os.environ["FLOW_STAND_IN"], "w").write("{}")
sys.path[:0] = [os.path.join(os.path.dirname(HERE), "engine"), HERE]
import check, flow, flow_app as FA, flow_maker as FM, flow_skill as FS, flow_work, hands, memory, own_skill as OS, places, project_chat as PC, standing, structure
good = bad = 0
def t(name, cond, more=""):
    global good, bad
    if cond: good += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1200], flush=True)
def refused(f, *a):
    try: f(*a); return ""
    except (ValueError, check.Refused) as e: return str(e) or "refused"
def wait(c, s=20):
    e = time.time() + s
    while not c() and time.time() < e: time.sleep(.03)
    return bool(c())
class App:
    work = T; info = None; settings = type("S", (), {"d": {"agent_model": "opus"}})(); address = key = ""
    def __init__(s): s.said, s.files = [], {}
    def tell(s, o): s.said.append(o)
A = App(); FL = FA.Flows(A); P = FS.new("Talks"); res = lambda i, n, k, **m: {"op": "resource.add", "resource": {"id": i, "name": n, "type": "made", "kind": k, **m}}
ag = lambda i, n, reads, gives, **m: {"op": "agent.add", "agent": {"id": i, "name": n, "reads": reads, "steps": [{"works": [f"{n} works"], "gives": gives}], "instructions": f"You are {n}. It must be quick.", **m}}
OPS = [res("subject", "Subject", "text", type="variable"), res("assignments", "Assignments", "text"), res("words_change", "Words: change", "change"), res("words_log", "Words: change log", "log"), res("side_change", "Side: change", "change"), res("side_log", "Side: change log", "log"), res("review", "Review", "text"),
       ag("allocator", "Allocator", ["subject"], ["assignments"]), ag("words", "Words", ["assignments"], ["words_change", "words_log"]), ag("side", "Side", ["assignments"], ["side_change", "side_log"]), ag("judge", "Workflow reviewer", ["words_log", "side_log"], ["review"], finds="tell_me")]
now = lambda: {a["id"]: a for a in FS.on(FS.read(P), "main")["agents"]}
# ---------- the one skill, and what the chat may do ----------
B = PC.building(); t("the skill that builds a workflow is one text, with his structure in it word for word", structure.law() in B and "{structure}" not in B and "{{" not in B and all(x in B for x in ("sonnet", "runs one time", "two parts", "anew")))
c = FL.chat(P, None, None); t("  ... and the chat of a project builds with it", PC.building("(It stands above, word for word.)") in c.about() and structure.law() in c.about()); t("  ... and he can read it in the app", FL.get("building", {})["text"] == B)
PC.ops(FL, P, None, OPS); g = now(); u = g.get("update")
t("every agent is Sonnet when nobody says otherwise", all(g[i]["model"] == "sonnet" and g[i]["two_parts"] for i in ("allocator", "words", "side", "judge")))
t("the box Update is there, at the end, connected to nothing", u and not structure.reads(u) and not structure.gives(u) and u["x"] > max(a["x"] for i, a in g.items() if i != "update" and not a.get("hidden")) and not u.get("hidden"), u)
opus = lambda **m: refused(PC.ops, FL, P, None, [{"op": "agent.set", "id": "words", "set": {"model": "opus"}, **m}])
t("Opus only with the person's own words", "every agent is sonnet" in opus() and "every agent is sonnet" in opus(his_words="make the words opus")); c.say("you", "Please make the Words agent Opus."); t("  ... which must stand in the talk", opus(his_words="make the words agent opus") == "" and now()["words"]["model"] == "opus"); PC.ops(FL, P, None, [{"op": "agent.set", "id": "words", "set": {"model": "sonnet"}}])
t("nobody can be made to send work back", "runs one time" in refused(PC.ops, FL, P, None, [{"op": "agent.set", "id": "judge", "set": {"finds": "send_back", "back": ["words"]}}])); t("the agent's own part is not the chat's", "not yours" in refused(PC.ops, FL, P, None, [{"op": "agent.set", "id": "words", "set": {"two_parts": False}}]))
# ---------- a run, and the box after it ----------
class Host:
    def show(self, run): return None
    def worker(self, *a): raise RuntimeError("no model here")
def video(name, spec):
    d = os.path.join(places.project(P, places.VIDEOS), name); os.makedirs(d); json.dump({"skill": P}, open(os.path.join(d, "flow.json"), "w")); json.dump({"title": name}, open(os.path.join(d, "project.json"), "w")); m = flow_work.Maker(Host()); r = flow.FlowRun(d, m, name=f"projects/{name}"); m.spec.update(spec); return r
SKILL = lambda t, more="": f"{more}=== skill ===\n{t}\n=== changed ===\nWrites what it did."
SPEC = {"allocator.0": "=== assignments ===\nWords and side.", "words.0": "=== words_change ===\nnothing\n=== words_log ===\nnothing laid", "side.0": "=== side_change ===\nnothing\n=== side_log ===\nnothing laid", "judge.0": json.dumps({"issues": [{"agent": "words", "at": 3, "problem": "a word is late", "fix": "earlier"}], "feedback": "Words come late."}), "real": [],
        "update/allocator": SKILL("Plan first."), "update/words": [SKILL("x" * 10001), SKILL("Set them with captions.py.")], "update/side": SKILL("Search first."), "update/judge": SKILL("Read both logs.")}
r = video("one", SPEC); t("before the video the box waits", r.S["update.0"]["state"] == "done" and r.S["update.0"].get("unused")); r.give("subject", {"text": "bees"}); r.start(); t("the video ends", wait(lambda: r.r["state"] == "finished"), r.view()["steps"])
t("what the reviewer saw is told, and nobody works a second time", len([x for x in os.listdir(os.path.join(r.folder, "Made", "asked")) if x.startswith("words.0")]) == 1 and any("a word is late" in x["text"] for x in r.r["says"]) and not r.r["sent"], r.r["says"])
t("then every agent brings its own skill up to date, by itself", wait(lambda: not r.at_work() and not r.not_yet()) and all(OS.text(P, i) for i in ("allocator", "words", "side", "judge")), (r.S["update.0"], r.not_yet())); t("  ... the video stays finished and its credits stand in the box", r.r["state"] == "finished" and r.S["update.0"]["credits"] > 0 and r.S["update.0"]["state"] == "done")
t("a text over the limit is not taken; the shorter one is", OS.text(P, "words") == "Set them with captions.py.", OS.text(P, "words")[:80]); v = OS.view(P, "words"); t("the card shows the version, the video and what changed", v["now"] == 0 or v["now"] == 1 and v["versions"][0]["video"] == "one" and v["versions"][0]["changed"].startswith("Writes") and v["limit"] == OS.LIMIT, v)
s = next(a for a in FL.get("skill", {"name": P})["skill"]["agents"] if a["id"] == "words"); t("  ... in the page's own answer", s["own"]["text"] == "Set them with captions.py." and s["instructions"].startswith("You are Words"))
# ---------- the program ----------
W = hands.workshop(P, "words"); PROG = """import json, sys
q = json.load(open(sys.argv[1], encoding="utf-8")); s = open(q["reads"]["assignments"]["text"], encoding="utf-8").read()
if "odd" in s: print("I do not know the word odd"); sys.exit(1)
open(q["answer"], "w", encoding="utf-8").write("=== words_change ===\\nnothing\\n=== words_log ===\\nfrom the program: " + s)
"""; open(os.path.join(W, OS.PROGRAM), "w").write(PROG); r2 = video("two", {**SPEC, "words.0": {"fail": "it was called"}, "update/words": SKILL("The program does it.")}); r2.give("subject", {"text": "bees"}); r2.start(); wait(lambda: r2.r["state"] == "finished" or r2.S["words.0"]["state"] == "failed")
t("does all fit, its program does the work and no model is called", r2.S["words.0"]["state"] == "done" and r2.S["words.0"]["credits"] == 0 and "from the program" in r2.load_content("words_log", 1)["text"], r2.S["words.0"]); wait(lambda: not r2.at_work() and not r2.not_yet()); t("  ... and then there is nothing to learn", OS.text(P, "words") == "Set them with captions.py." and OS.kept(P, "side")["now"] == OS.kept(P, "words")["now"] + 1)
r3 = video("three", {**SPEC, "allocator.0": "=== assignments ===\nan odd word", "words.0": "=== words_change ===\nnothing\n=== words_log ===\nby the agent", "update/words": SKILL("The program does it, but for odd words.")}); r3.give("subject", {"text": "bees"}); r3.start(); wait(lambda: r3.r["state"] == "finished"); q = open(os.path.join(r3.folder, "Made", "asked", "words.0 001.txt"), encoding="utf-8").read()
t("does something not fit, the agent is called with the program's words", r3.load_content("words_log", 1)["text"] == "by the agent" and "I do not know the word odd" in q and "THE SECOND PART OF YOUR SKILL" in q and "Set them with captions.py." in q, q[:900]); wait(lambda: not r3.at_work() and not r3.not_yet()); t("  ... and learns from it", "odd words" in OS.text(P, "words"))
os.makedirs(hands.folder(r3, "words"), exist_ok=True); open(os.path.join(hands.folder(r3, "words"), hands.SPENT), "w").write("0.03\n0.01\n"); t("what a voice cost that its program asked for is paid once by the step", abs(hands.paid(hands.folder(r3, "words")).get("google_voice", 0) - .04) < 1e-9 and hands.paid(hands.folder(r3, "words")) == {})
open(os.path.join(hands.folder(r3, "words"), hands.SPENT), "w").write("0.03\n0.002 haiku\n0.004 haiku\n"); x = hands.paid(hands.folder(r3, "words")); t("  ... and what it asked a model is paid under the model's name", x.get("google_voice") == .03 and abs(x.get("haiku", 0) - .006) < 1e-9, x)
# ---------- a note, and going back ----------
r3.maker.spec["words.0:note"] = "=== words_log ===\nlater"; r3.note("words_log", "Later, please."); wait(lambda: r3.R["words_log"]["state"] == "approval"); t("a note of his still reaches the agent", r3.R["words_log"]["state"] == "approval" and "later" in r3.load_content("words_log", r3.R["words_log"]["v"])["text"], r3.S["words.0"])
n = OS.kept(P, "words")["now"]; r3.approve("words_log"); wait(lambda: r3.r["state"] == "finished" and not r3.at_work() and not r3.not_yet()); t("  ... and it learns from the note too", OS.kept(P, "words")["now"] == n + 1, (r3.r["state"], r3.not_yet(), r3.S["update.0"]))
k = OS.kept(P, "words"); first = k["versions"][0]["v"]; FL.post("skill/own", {"name": P, "agent": "words", "v": first}); t("he can go back to an earlier version, its program too, and the later ones stay", OS.text(P, "words") == "Set them with captions.py." and not os.path.isfile(OS.program(P, "words")) and len(OS.kept(P, "words")["versions"]) == len(k["versions"])); t("  ... only to one that is there", "no such version" in refused(FL.post, "skill/own", {"name": P, "agent": "words", "v": 99}))
# ---------- a skill that is still in one piece ----------
OLD = "You are Side. It must be quick.\nMeasured: music lies 15 dB under the voice.\nFirst try five libraries, then ten."; FS.apply(P, None, [{"op": "agent.set", "id": "side", "set": {"instructions": OLD, "two_parts": False}}]); os.remove(OS.file(P, "side")); open(os.path.join(hands.workshop(P, "side"), hands.LEARNED), "w").write("One library is enough.")
r4 = video("four", {**SPEC, "words.0": "=== words_change ===\nnothing\n=== words_log ===\nx", "update/side": [SKILL("One library is enough.", "=== person ===\nYou are Side. It must be very quick.\n"), SKILL("One library is enough.", "=== person ===\nYou are Side. It must be quick.\nMeasured: music lies 15 dB under the voice.\n")]}); r4.give("subject", {"text": "bees"}); r4.start(); wait(lambda: r4.r["state"] == "finished" and not r4.at_work() and not r4.not_yet())
a = now()["side"]; t("a skill in one piece is parted once: his sentences stay word for word", a["two_parts"] and a["instructions"] == "You are Side. It must be quick.\nMeasured: music lies 15 dB under the voice.", (a["instructions"], r4.S["update.0"])); t("  ... the rest is the agent's, and no note stands beside it", OS.text(P, "side") == "One library is enough." and not OS.notes(P, "side") and any("notes of Talks" in x for x in os.listdir(places.TRASH)))
q = open(os.path.join(r4.folder, "Made", "asked", "side.0 001.txt"), encoding="utf-8").read(); t("until then it is given its notes as before", "One library is enough." in q); OS.back(P, "side", 0); a = now()["side"]; t("  ... and he can go back to the skill as it was", a["instructions"] == OLD and not a.get("two_parts") and "One library" in OS.text(P, "side"))
# ---------- its steps, counted by code ----------
f = os.path.join(T, "talk.jsonl"); L = [{"type": "assistant", "timestamp": "2026-12-30T10:00:00Z", "message": {"content": [{"type": "text", "text": "I listen."}, {"type": "tool_use", "id": "a", "name": "Bash", "input": {"command": "python finish.py x"}}]}}, {"type": "user", "timestamp": "2026-12-30T10:00:07Z", "message": {"content": [{"type": "tool_result", "tool_use_id": "a", "content": "gap 0.3", "is_error": True}]}}, {"type": "assistant", "timestamp": "2026-12-30T10:00:08Z", "message": {"content": [{"type": "tool_use", "id": "b", "name": "Read", "input": {"file_path": "C:/x.png"}}]}}]
open(f, "w").write("\n".join(map(json.dumps, L))); d = OS.did(f); t("code reads its steps out of its talk", (d["steps"], d["looked"], d["failed"], d["seconds"]) == (2, 1, 1, 7) and "1. Bash (7 s) FAILED: python finish.py x -> gap 0.3" in d["lines"] and "you: I listen." in d["lines"], d)
stamp = lambda s: datetime.datetime.fromtimestamp(s, datetime.timezone.utc).isoformat(); now_ = time.time()
def ran_at(out, cmd="python C:/x/work.py job.json"): open(f, "w").write("\n".join(map(json.dumps, [{"type": "assistant", "timestamp": stamp(now_), "message": {"content": [{"type": "tool_use", "id": "a", "name": "Bash", "input": {"command": cmd}}]}}, {"type": "user", "timestamp": stamp(now_ + 5), "message": {"content": [{"type": "tool_result", "tool_use_id": "a", "content": out, "is_error": True}]}}]))); return f
t("a program that sorts and then hands over to its agent counts as tried", OS.tried(ran_at("the script is missing"), now_ + 3) and not OS.tried(f, now_ + 60)); t("  ... one that breaks does not, nor one that never ran", not OS.tried(ran_at("Traceback (most recent call last): x"), now_) and not OS.tried(ran_at("ok", "ls"), now_))
# ---------- stopped, closed ----------
os.environ["FLOW_STAND_IN_WAIT"] = "0.6"; r5 = video("five", {**SPEC, "words.0": "=== words_change ===\nnothing\n=== words_log ===\nx", "update/side": SKILL("One is enough.", "=== person ===\nYou are Side.\n")}); r5.give("subject", {"text": "bees"}); r5.start(); wait(lambda: r5.S["update.0"]["state"] == "working"); w = standing.can_stop(r5.r); r5.stop(); t("Stop ends the updating; the video stays finished", w and wait(lambda: not r5.at_work()) and r5.r["state"] == "finished" and len(r5.not_yet()) > 0, (w, r5.S["update.0"])); os.environ["FLOW_STAND_IN_WAIT"] = "0"
r5.again("update"); t("  ... and it can be begun again from the box", wait(lambda: not r5.at_work() and not r5.not_yet()), r5.S["update.0"])
r5.maker.spec["update/words"] = {"fail": "no way"}; r5.S["words.0"]["worked"] = time.time() + 5; r5.up_to_date(); wait(lambda: not r5.at_work()); t("an agent that could not is named, and nothing is lost", r5.S["update.0"]["state"] == "failed" and "Words: no way" in r5.S["update.0"]["error"] and r5.status() == "finished" and OS.text(P, "words"), r5.S["update.0"])
had = os.path.isfile(OS.program(P, "words")) and open(OS.program(P, "words")).read(); real = r5.maker.talk
def half(job, w, text, pics=()):
    if getattr(job, "learns", False) and job.agent["id"] == "words": open(OS.program(P, "words"), "w").write("half"); os.remove(os.path.join(W, "set.txt"))
    return real(job, w, text, pics)
open(os.path.join(W, "set.txt"), "w").write("kept"); r5.maker.talk = half; r5.up_to_date(); wait(lambda: not r5.at_work()); r5.maker.talk = real; t("an update that breaks off leaves no half program behind", r5.S["update.0"]["state"] == "failed" and (os.path.isfile(OS.program(P, "words")) and open(OS.program(P, "words")).read()) == had and open(os.path.join(W, "set.txt")).read() == "kept", r5.S["update.0"]); r5.take(r5.skill) if hasattr(r5, "take") else None; r5b = flow.FlowRun(r5.folder, flow_work.Maker(Host()), name=r5.name); t("  ... and why it was not taken still stands there when the video is opened again", r5b.S["update.0"]["state"] == "failed" and "no way" in r5b.S["update.0"]["error"], r5b.S["update.0"])
f1 = os.path.join(places.at("projects/one"), "flow.json"); os.utime(f1); r5.maker.spec["update/words"] = SKILL("From the newest."); L = [v["name"] for v in sorted(FL.videos(), key=lambda v: -OS.made(places.at(v["name"])))]; t("the newest video is the one made last, not the one written to last", L[0] == "projects/five" and L[-1] == "projects/one", L)
# ---------- again from scratch, and a workflow from before ----------
OS.back(P, "words", OS.kept(P, "words")["versions"][-1]["v"]); mine = OS.text(P, "words"); t("a new drawing that breaks the structure changes nothing", refused(PC.ops, FL, P, None, [{"op": "anew"}, res("x", "X", "text"), ag("lone", "Lone", [], ["x"])]) and "words" in now() and OS.text(P, "words") == mine and not os.listdir(places.project(P, places.EARLIER)))
PC.ops(FL, P, None, [{"op": "anew"}, *OPS]); E = sorted(os.listdir(places.project(P, places.EARLIER))); t("built again from scratch: the old one lies whole among the earlier ones, its workshops too", len(E) == 2 and {os.path.splitext(x)[1] for x in E} > {".flow"} and any(x.endswith(" workshops") for x in E) and not OS.text(P, "words") and "words" in now(), E)
FM.bring_back(P, next(x for x in E if x.endswith(".flow"))); t("  ... and comes back with them", OS.text(P, "words") == mine, os.listdir(places.project(P, places.EARLIER)))
def older(d): d["agents"] = [a for a in d["agents"] if a["id"] != "update"]; j = next(a for a in d["agents"] if a["id"] == "judge"); j.update(finds="send_back", back=["words"], steps=[{"works": ["what does not fit together", "sends it back"], "gives": ["review"], "after": None}])
FS.change(P, older, "as before"); FM.updated(P); g = now(); t("a workflow from before gets the box, and nobody sends back any more", "update" in g and g["judge"]["finds"] == "tell_me" and not g["judge"]["back"] and g["judge"]["steps"][0]["works"] == ["what does not fit together"] and not FM.updated(P), g["judge"])
print(f"\n{good} ok, {bad} failed"); sys.stdout.flush(); os._exit(1 if bad else 0)
