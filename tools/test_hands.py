# Free check of agents that have all their tools (engine/hands.py, hand_tools.py, eyes.py) and of the chat of a project (engine/project_chat.py): files they give, their talk and workshop, a seat that rests,
# the drawing laid out by code, what the chat may change, what it is sent, and the camera measured on made movements. No model, no internet, no sound.      python tools/test_hands.py
import io, json, os, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix="test_hands_")
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), FLOW_STAND_IN=os.path.join(T, "a.json"), APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock")); os.makedirs(os.path.join(T, "state")); os.makedirs(os.environ["WORKSPACE"]); open(os.environ["FLOW_STAND_IN"], "w").write("{}")
sys.path[:0] = [os.path.join(os.path.dirname(HERE), "engine"), HERE]
import check, eyes, flow, flow_app as FA, flow_skill as FS, flow_tools, flow_work, hands, hand_tools as HT, places, project_chat as PC, voice
good = bad = 0
def t(name, cond, more=""):
    global good, bad
    if cond: good += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:900], flush=True)
def refused(f, *a):
    try: f(*a); return ""
    except (ValueError, check.Refused) as e: return str(e) or "refused"
def wait(c, s=20):
    e = time.time() + s
    while not c() and time.time() < e: time.sleep(.03)
    return bool(c())
def ff(*a): subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
# ---------- the chat builds a workflow ----------
class App:
    settings = None; address = key = ""
    def __init__(s): s.said, s.files = [], {}
    def tell(s, o): s.said.append(o)
A = App(); FL = FA.Flows(A); P = FS.new("Little places")
res = lambda i, n, k, **m: {"op": "resource.add", "resource": {"id": i, "name": n, "type": "made", "kind": k, **m}}
OPS = [res("subject", "Subject", "text", type="variable"), res("script", "Script", "text", gate=True), res("assignments", "Assignments", "text"), res("film", "Change", "change"), res("film_log", "Change log", "log"), res("final", "Feedback", "text"),
       {"op": "agent.add", "agent": {"id": "writer", "name": "Writer", "model": "sonnet", "reads": ["subject"], "steps": [{"works": ["writes"], "gives": ["script"]}], "instructions": "Write."}}, {"op": "agent.add", "agent": {"id": "allocator", "name": "Allocator", "model": "sonnet", "reads": ["script"], "steps": [{"works": ["plans"], "gives": ["assignments"]}], "instructions": "Plan."}},
       {"op": "agent.add", "agent": {"id": "maker", "name": "Maker", "model": "sonnet", "reads": ["assignments"], "steps": [{"works": ["films"], "gives": ["film", "film_log"]}]}}]
said = PC.ops(FL, P, None, OPS); o = FS.on(FS.read(P), "main"); g = {a["id"]: a for a in o["agents"]}; q = {r["id"]: r for r in o["resources"]}
t("every agent the chat makes has its tools, whether it says so or not", all(a.get("hands") for a in g.values() if a["kind"] != "tool") and g["maker"]["model"] == "sonnet")
t("code lays the drawing out from left to right", q["subject"]["x"] < g["writer"]["x"] < q["script"]["x"] < g["allocator"]["x"] < q["assignments"]["x"] < g["maker"]["x"] and q["film"]["y"] < g["maker"]["y"], {**{i: (a["x"], a["y"]) for i, a in g.items()}, **{i: (r["x"], r["y"]) for i, r in q.items()}})
t("the chat hears what is still lacking", "Maker: has no instructions yet" in said and "Subject: nobody makes it" in said and "Feedback: nobody makes and nobody reads it" in said, said)
t("no Haiku, no crew, no other name for the project", "opus or sonnet" in refused(PC.ops, FL, P, None, [{"op": "agent.set", "id": "maker", "set": {"model": "haiku"}}]) and refused(PC.ops, FL, P, None, [{"op": "rename", "to": "x"}]) and "one model" in refused(PC.ops, FL, P, None, [{"op": "agent.set", "id": "maker", "set": {"kind": "crew"}}]))
PC.ops(FL, P, None, [{"op": "agent.set", "id": "maker", "set": {"instructions": "Film."}}, {"op": "agent.add", "agent": {"id": "judge", "name": "Final reviewer", "model": "sonnet", "reads": ["video"], "steps": [{"works": ["looks"], "gives": ["final"]}], "instructions": "Look.", "rests": True, "wants": "GPT-6.3 Astra"}}]); v = {a["id"]: a for a in FS.view(P)["agents"]}
t("the page is told which seat rests and for what", v["judge"]["rests"] and v["judge"]["wants"] == "GPT-6.3 Astra" and v["maker"]["hands"] and not v["maker"]["rests"])
# ---------- a run ----------
class Host:
    def show(self, run): return None
    def worker(self, *a): raise RuntimeError("no model here")
d = os.path.join(places.project(P, places.VIDEOS), "one"); os.makedirs(d); json.dump({"skill": P}, open(os.path.join(d, "flow.json"), "w")); m = flow_work.Maker(Host()); r = flow.FlowRun(d, m, name="projects/one"); W = hands.folder(r, "maker")
ff("-f", "lavfi", "-i", "color=c=0x305080:s=360x640:r=25:d=2", "-pix_fmt", "yuv420p", os.path.join(W, "film.mp4")); open(os.path.join(W, "film.txt"), "w").write("not a film")
SPEC = {"writer.0": "=== script ===\nA place.", "allocator.0": "=== assignments ===\nMaker: all.", "maker.0": ["=== film ===\npiece: nowhere.mp4 | from 0 | to 2\n=== film_log ===\n0 to 2: all", "=== film ===\npiece: film.txt | from 0 | to 2\n=== film_log ===\n0 to 2: all", "=== film ===\npiece: `film.mp4` | from 0 | to 2\nThe whole film.\n=== film_log ===\n0 to 2: all"], "real": ["film_together"]}; m.spec.update(SPEC)
r.give("subject", {"text": "Hoi An"}); r.start(); wait(lambda: r.R["script"]["state"] == "approval"); t("the agents before a gate work, then it waits for his yes", r.R["script"]["state"] == "approval" and r.S["maker.0"]["state"] == "todo"); r.approve("script")
wait(lambda: r.r["state"] in ("finished", "stopped") or r.S["maker.0"]["state"] == "failed"); t("a file that is not there or no film is sent back, the right one is taken", r.S["maker.0"]["state"] == "done", (r.S["maker.0"], r.r["state"]))
c = r.load_content("film", 1) or {"files": [], "text": ""}; t("what it gives is kept with the video as a version of its own", len(c["files"]) == 2 and c["files"][0].endswith("/Made/film/v1 with it.mp4") and "/Made/film/v1 files/film.mp4" in c["files"][1] and c["text"].endswith("The whole film."), c)
t("the video is finished, though the final reviewer rests", r.r["state"] == "finished" and r.S["judge.0"]["state"] == "done" and not r.S["judge.0"].get("ran") and not r.R["final"]["v"], (r.r["state"], r.S["judge.0"])); t("  ... and cannot be started by hand", "GPT-6.3 Astra" in refused(r.again, "judge"))
flow_tools.hand_over(r); t("the film lies in Finished", [x.endswith(".mp4") for x in os.listdir(os.path.join(d, places.FINISHED))] == [True])
os.remove(os.path.join(W, "film.mp4")); t("a change in its folder changes no version", os.path.isfile(c["files"][1]))
j = flow.Job(r, r.A["maker"], 0, "", {"assignments": 1}, {}, 1); t("it has the app's tools and is told where it works", m.tools_of(j) == hands.OWN and all(x in hands.frame(j) for x in (W.replace("\\", "/"), "Never draw a picture", "Write no notes for the next video")), m.tools_of(j))
open(os.path.join(hands.workshop(P, "maker"), hands.LEARNED), "w").write("The map is best from above."); os.makedirs(PC.given(P)); open(os.path.join(PC.given(P), "example.mp4"), "w").write("x"); L = "\n".join(hands.told(j)); t("it reads what it learned in the videos before, and knows what he gave to learn from", "best from above" in L and "example.mp4" in L, L)
# a video made again with what another one made
d2 = os.path.join(places.project(P, places.VIDEOS), "two"); os.makedirs(d2); json.dump({"skill": P}, open(os.path.join(d2, "flow.json"), "w")); m2 = flow_work.Maker(Host()); r2 = flow.FlowRun(d2, m2, name="projects/two"); m2.spec.update(SPEC)
t("what was made from something else is only kept together with it, and what the person gives is not kept", "keep that too" in refused(r2.keep, r, ["assignments"]) and "given by the person" in refused(r2.keep, r, ["subject"]) and "say what is to be kept" in refused(r2.keep, r, []) and not any(x["v"] for x in r2.R.values()))
r2.give("subject", {"text": "Hoi An, other pictures"}); k_ = r2.keep(r, ["script"]); ff("-f", "lavfi", "-i", "color=c=0x305080:s=360x640:r=25:d=2", "-pix_fmt", "yuv420p", os.path.join(hands.folder(r2, "maker"), "film.mp4")); r2.start(); wait(lambda: r2.S["maker.0"]["state"] in ("done", "failed") and r2.S["writer.0"]["state"] == "done")
t("a video made again keeps the script of the other one: its writer does not work, everybody after works anew", k_ == ["script"] and r2.load_content("script", 1) == r.load_content("script", 1) and r2.R["script"] and r2.R["script"]["v"] == 1 and not r2.S["writer.0"].get("ran") and r2.S["allocator.0"].get("ran") and r2.S["maker.0"]["state"] == "done", (k_, r2.S["writer.0"], r2.S["maker.0"]))
t("  ... and only before it began", "begun already" in refused(r2.keep, r, ["script"])); r2.stop(); r2.rest()
t("a video that costs much is not stopped for it", not r.r["hold"] and (r.S["maker.0"].update(credits=99999), r.dear("maker.0"), not r.r["hold"])[-1])
# ---------- helpers on another model ----------
real = lambda ops: FS.apply(P, None, ops, "helpers"); many = len(FS.on(FS.read(P), None)["agents"]); real([{"op": "agent.set", "id": "maker", "set": {"model": "opus", "helpers": "sonnet"}}]); o = FS.on(FS.read(P), None); mk = next(a for a in o["agents"] if a["id"] == "maker"); v = next(a for a in FS.view(P)["agents"] if a["id"] == "maker")
t("an agent can have helpers on another model; it is kept and shown, and it stays one agent", mk["helpers"] == v["helpers"] == "sonnet" and mk["model"] == "opus" and hands.other(mk) == "sonnet" and hands.other({**mk, "helpers": "opus"}) is None and len(o["agents"]) == many, mk.get("helpers"))
t("  ... never Haiku, and only an agent with all its tools", "sonnet, opus" in refused(real, [{"op": "agent.set", "id": "maker", "set": {"helpers": "haiku"}}]) and "all its tools" in refused(FS.agent, {"name": "x", "kind": "crew", "model": "sonnet", "helpers": "sonnet"}))
t("its helpers run on that model, without it on its own", hands.env("opus", "sonnet")["CLAUDE_CODE_SUBAGENT_MODEL"] == "sonnet" and hands.env("opus")["CLAUDE_CODE_SUBAGENT_MODEL"] == "opus")
j.agent = {**j.agent, "model": "opus", "helpers": "sonnet"}; f1 = hands.frame(j); g = os.path.join(hands.workshop(P, "maker"), hands.GUIDE); open(g, "w").write("The way."); f2 = hands.frame(j); j.agent = {**j.agent, "helpers": None}; f3 = hands.frame(j); os.remove(g)
t("it is told whom it can give work to, and to write their skill when there is none", "Sonnet 5.6" in f1 and "They have no skill yet" in f1 and "Every helper reads it first" in f2 and "no skill yet" not in f2 and hands._p(g) in f1 and hands._p(g) in f2 and "Your helpers" not in f3, [x in f1 for x in ("Sonnet 5.6", "They have no skill yet", hands._p(g))] + [x in f2 for x in ("Every helper reads it first", "no skill yet", hands._p(g))] + ["Your helpers" in f3])
j.split({"opus": .5, "sonnet": .2}); j.split({"sonnet": .1}); t("what each model cost is kept with the step", r.S["maker.0"]["models"] == {"opus": 500, "sonnet": 300}, r.S["maker.0"].get("models")); r.S["maker.0"].pop("models"); real([{"op": "agent.set", "id": "maker", "set": {"helpers": None}}])
# ---------- what it may do ----------
F = hands.flags(); no = F[F.index("--disallowedTools") + 1]; t("it has every tool, but nobody to ask, no key and no change of the app", "Bash" in F[F.index("--allowedTools") + 1] and "WebSearch" in F[F.index("--allowedTools") + 1] and "AskUserQuestion" in no and "google_voice_key" in no and "Edit(//" in no, F)
t("the key lies in the app's memory and is never shown", voice.DEFAULT_KEY_FILE == os.path.join(places.SHARED, "google_voice_key.txt") and "[key]" in voice._clean("bad AQ." + "x" * 30) and "[key]" in voice._clean("bad AIza" + "y" * 35))
import crew; w = object.__new__(crew.Worker); t("Stop ends an agent with everything it started", (lambda p: (time.sleep(1.5), hands.tied(p)(), time.sleep(.5), p.poll() is not None)[-1])(subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])) if os.name == "nt" else True)
# ---------- what he sends to the chat ----------
import app as AP
class Real(App):
    place_for = AP.App.place_for; give = AP.App.give
    def panel(s): return None
R = Real(); f = PC.receive(R, P, "a: b?.txt", 5, io.BytesIO(b"hello").read); f2 = PC.receive(R, P, "a: b?.txt", 5, io.BytesIO(b"other").read)
t("several files, also of the same name, lie with the talk in the app's memory, not in the project", f["path"] != f2["path"] and all(places.STATE.replace("\\", "/") in x["path"] and os.path.isfile(x["path"]) for x in (f, f2)) and len(PC.files_given(P)) == 3, (f, f2))
n = FL.ops(P, None, [{"op": "rename", "to": "Big places"}]) if False else None; PC.moved(P, "Big places"); t("a project that gets another name keeps its talk and its files", len(PC.files_given("Big places")) == 3 and not PC.files_given(P)); PC.moved("Big places", P)
t("the chat makes a video, starts it and says how it stands", "nothing of that name" in refused(PC.video, type("F", (), {"videos": lambda s: [{"skill": P, "title": "One", "name": "projects/one", "state": "finished"}], "run": lambda s, n: r})(), P, {"do": "read", "video": "one", "thing": "final"}) and "Maker: done" in PC.video(type("F", (), {"videos": lambda s: [{"skill": P, "title": "One", "name": "projects/one", "state": "finished"}], "run": lambda s, n: r})(), P, {"do": "state"}))
t("its texts can be filled in", "blank" not in hands.text_of("chat.md")[:0] and all(x in hands.text_of("chat.md") + PC.building() for x in ("GPT-6.3 Astra", "No agent draws", "skill_ops")))
# ---------- the camera, on movements that are known ----------
import numpy as np; from PIL import Image
rng = np.random.default_rng(4); im = Image.fromarray(rng.integers(0, 255, (45, 80, 3), np.uint8)).resize((1920, 1080), Image.BICUBIC); im.save(os.path.join(T, "g.png")); g = os.path.join(T, "g.png"); V = {"pan": "crop=960:540:'100+288*t/2':270", "zoom": "zoompan=z='1.2+0.3*on/60':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=60:s=960x540:fps=30", "roll": "rotate='(5*PI/180)*t/2',crop=960:540"}
for k, x in V.items(): ff(*([] if k == "zoom" else ["-loop", "1"]), "-i", g, *([] if k == "zoom" else ["-t", "2", "-r", "30"]), "-vf", x, "-pix_fmt", "yuv420p", "-crf", "16", os.path.join(T, k + ".mp4"))
C = {k: eyes.camera(os.path.join(T, k + ".mp4"), 0, 2) for k in V}; e = {k: c["rows"][-1] for k, c in C.items()}
t("a pan of 30 percent is measured as one", abs(e["pan"]["x"] - 29.5) < 1.2 and abs(e["pan"]["y"]) < .6 and abs(e["pan"]["zoom"] - 1) < .01, e["pan"]); t("a zoom from 1.2 to 1.5 is measured as 1.25", abs(e["zoom"]["zoom"] - 1.245) < .02 and abs(e["zoom"]["x"]) < 1, e["zoom"]); t("a roll of 5 degrees too", abs(abs(e["roll"]["roll"]) - 4.9) < .3, e["roll"])
t("  ... and is said in words", "- sideways: from 0 to" in C["pan"]["told"] and "- zoom: from 1 to 1.2" in C["zoom"]["told"] and "- roll" in C["roll"]["told"]); HT.ME.update(project=P, folder=T)
a = HT.do("watch_video", {"file": "pan.mp4", "from": 0, "to": 2}); b = HT.do("compare_videos", {"theirs": "pan.mp4", "mine": "zoom.mp4"}); t("an agent sees stills and the camera, and its own beside the example", [x["type"] for x in a["content"]] == ["image", "text"] and [x["type"] for x in b["content"]] == ["image", "image", "text"] and "THEIRS" in b["content"][2]["text"], (a["content"][-1], b["content"][-1]))
t("a file that is not there is said plainly", HT.do("watch_video", {"file": "no.mp4"}).get("isError") and "there is no file" in HT.do("watch_video", {"file": "no.mp4"})["content"][0]["text"]); r.rest()
import types, desk; J = types.SimpleNamespace(run=types.SimpleNamespace(d={"skill": P}), agent={"id": "maker"}); w = hands.workshop(P, "maker"); f = os.path.join(w, hands.LEARNED); os.path.exists(f) and os.remove(f); t0 = time.time(); open(f, "w").write("Film slowly."); t("an agent is not asked for notes at the end of its work: it writes its skill after the video", hands.unlearned(J, t0) is None and hands.unlearned(J, t0 + 60) is None)
for q in ("tool.py", "mod/src/A.java", "venv/Lib/big.py", "py/pyvenv.cfg", "py/x.py", "mod/node_modules/y.js"): os.makedirs(os.path.dirname(os.path.join(w, q)), exist_ok=True); open(os.path.join(w, q), "w").write("x")
L = sorted(os.path.relpath(x, w).replace("\\", "/") for x in hands.packed(P) if x.startswith(w)); t("a project's file takes the workshops along, not what programs set up again by themselves", L == ["mod/src/A.java", "tool.py", hands.LEARNED] and desk.Desk.only_code(os.path.dirname(w)), L)
KEEP = hands.ROOM_OF_ALL, hands.ROOM_FOR_FILES; Z_ = hands.workshop(P, "aaa game"); os.makedirs(os.path.join(Z_, "game")); [open(os.path.join(Z_, "game", f"{n}.bin"), "wb").write(b"x" * 9000) for n in range(3)]; hands.ROOM_OF_ALL = 20000; K_, O_ = hands.packing(P)
t("one agent's large game never pushes out what the others wrote; it stays here whole, and is named", all(os.path.join(w, *q.split("/")) in K_ for q in ("tool.py", "mod/src/A.java", hands.LEARNED)) and not any("aaa game" in q for q in K_) and O_ == ["aaa game/game"], (K_, O_))
hands.ROOM_OF_ALL, hands.ROOM_FOR_FILES = KEEP[0], 4; t("  ... and a folder of too many files too", hands.packing(P)[1] == ["aaa game/game"]); hands.ROOM_FOR_FILES = KEEP[1]; import shutil; shutil.rmtree(Z_)
H = types.SimpleNamespace(run=r, agent={"id": "maker", "kind": "one", "hands": True, "model": "opus", "helpers": "sonnet"}); L1 = os.path.join(hands.workshop(r.d["skill"], "maker"), hands.LEARNED); os.makedirs(os.path.dirname(L1), exist_ok=True); open(L1, "a").write(" "); R1 = os.path.join(hands.folder(r, "maker"), hands.RECORD); os.makedirs(os.path.dirname(R1), exist_ok=True); os.path.exists(R1) and os.remove(R1)
no = hands.unlearned(H, t0); H.agent["helpers"] = None; alone = hands.unlearned(H, t0); H.agent["helpers"] = "sonnet"; open(R1, "w").write("shot 1: helper"); t("an agent with helpers on another model is asked once for its record of them", no and hands.RECORD in no and hands.LEARNED not in no and alone is None and hands.unlearned(H, t0) is None, str(no)); os.remove(R1)
t("the helpers Claude Code starts by itself are never on Haiku", "sonnet" in hands.env("claude-opus-5-6")["ANTHROPIC_DEFAULT_HAIKU_MODEL"] and "haiku" not in str(hands.env("claude-sonnet-5-6").values()).lower())
class Two:
    def __init__(s, n): s.said, s.agent, s.run = [], {"id": "maker"}, types.SimpleNamespace(d={"skill": P}, title=lambda: n)
    def check(s): pass
    def tell(s, x): s.said.append(x)
A1, A2, inside_, most = Two("One"), Two("Two"), [0], [0]
def both(j):
    with hands.alone(j): inside_[0] += 1; most[0] = max(most[0], inside_[0]); time.sleep(1.6); inside_[0] -= 1
L = [threading.Thread(target=both, args=(j,)) for j in (A1, A2)]; [x.start() for x in L]; [x.join() for x in L]; t("two videos never work in the same workshop at once; the second one says whom it waits for", most[0] == 1 and any("it works on" in x for x in A1.said + A2.said), (most, A1.said, A2.said))
for x in (A1, A2): x.agent, x.said = {"id": "maker", "side_by_side": True}, []
most[0] = 0; L = [threading.Thread(target=both, args=(j,)) for j in (A1, A2)]; [x.start() for x in L]; [x.join() for x in L]; t("an agent that may work side by side does two videos at once", most[0] == 2 and not A1.said + A2.said, (most, A1.said, A2.said))
A2.learns = True; most[0] = 0; L = [threading.Thread(target=both, args=(j,)) for j in (A1, A2)]; [x.start() for x in L]; [x.join() for x in L]; t("  ... but while it writes its skill it is alone", most[0] == 1, most); del A2.learns
# ---------- an agent begins from the plan and fits its work to what comes later ----------
P2 = FS.new("Begins early"); PC.ops(FL, P2, None, [res("subject", "Subject", "text", type="variable"), res("assignments", "Assignments", "text"), *[res(i, n, k) for i, n, k in (("film_change", "Film", "change"), ("film_log", "Film log", "log"), ("sound_change", "Sounds", "change"), ("sound_log", "Sound log", "log"))],
    *[{"op": "agent.add", "agent": {"id": i, "name": n, "model": "sonnet", "reads": R, "steps": [{"works": ["works"], "gives": G}], "instructions": "Work.", **m}} for i, n, R, G, m in (("allocator", "Allocator", ["subject"], ["assignments"], {}), ("film", "Animator", ["assignments"], ["film_change", "film_log"], {}), ("sound", "Sound", ["assignments", "film_log"], ["sound_change", "sound_log"], {"later": ["film_log", "nothing like it"], "side_by_side": True}))]])
a_ = {a["id"]: a for a in FS.view(P2)["agents"]}; t("only what it reads can come later; the page is told", a_["sound"]["later"] == ["film_log"] and a_["sound"]["side_by_side"] and not a_["film"]["later"], a_["sound"])
d2 = os.path.join(places.project(P2, places.VIDEOS), "one"); os.makedirs(d2); json.dump({"skill": P2}, open(os.path.join(d2, "flow.json"), "w")); m2 = flow_work.Maker(Host()); r2 = flow.FlowRun(d2, m2, name="projects/early")
began, told2, go = [], {}, threading.Event(); film2 = os.path.join(hands.folder(r2, "film"), "film.mp4"); ff("-f", "lavfi", "-i", "color=c=0x305080:s=360x640:r=25:d=2", "-pix_fmt", "yuv420p", film2); snd = os.path.join(hands.folder(r2, "sound"), "s.mp4"); shutil.copyfile(film2, snd)
def stands(job, *_):
    i = job.agent["id"]; n = began.count(i); began.append(i); told2[(i, n)] = (job.mode, sorted(job.used), flow_work.message(job, None, ())[0]); job.gives
    if i == "film": go.wait(20)
    c = lambda text, **k: flow.content(text, **k); G = {"assignments": c("Sound: a bell at 1 s"), "film_change": c("piece: film.mp4 | from 0 | to 2", files=[film2]), "film_log": c("0 to 2: all"), "sound_change": c(f"sound: s{n}", files=[snd]), "sound_log": c(f"bell, looked {n + 1} times")}
    return {g: G.get(g) or c("the video", files=[film2]) for g in job.gives}
r2.maker = type("Stand", (flow_work.Maker,), {"__call__": lambda s, job: stands(job)})(Host())
r2.give("subject", {"text": "A bell"}); r2.start(); wait(lambda: r2.S["sound.0"]["state"] == "done"); t("it works from the plan while the film is being made", began[:3] == ["allocator", *sorted(began[1:3])] and r2.S["sound.0"]["state"] == "done" and r2.S["film.0"]["state"] == "working" and told2[("sound", 0)][1] == ["assignments"] and "NOT THERE YET: Film log" in told2[("sound", 0)][2], (began, r2.S["sound.0"]["state"], told2.get(("sound", 0))))
time.sleep(.4); t("  ... and does not begin again as long as nothing came", began.count("sound") == 1); go.set(); wait(lambda: began.count("sound") == 2 and r2.S["sound.0"]["state"] == "done"); time.sleep(.3)
t("when the film is there it fits its work to it, once", began.count("sound") == 2 and told2[("sound", 1)][0] == "adjust" and "film_log" in told2[("sound", 1)][1] and "0 to 2: all" in told2[("sound", 1)][2] and "NOT THERE YET" not in told2[("sound", 1)][2] and r2.R["sound_log"]["v"] == 2, (began, told2.get(("sound", 1)))); r2.stop()
# ---------- downloads: a stand-in for yt-dlp (no internet): "hang" starts a program that never ends, as its ffmpeg did, "crawl" gets a little for ever, the others give a made film ----------
import finder as F
FAKE = os.path.join(T, "fake_dl.py"); ff("-f", "lavfi", "-i", "testsrc=s=320x240:d=1", "-pix_fmt", "yuv420p", os.path.join(T, "good.mp4"))
open(FAKE, "w").write("""import os, shutil, subprocess, sys, time
A = sys.argv; out = A[A.index("-o") + 1].replace("%(ext)s", "mp4"); u = A[-1]; here = os.path.dirname(os.path.abspath(__file__))
if "hang" in u: p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"]); open(os.path.join(here, "child.txt"), "w").write(str(p.pid)); p.wait()
if "crawl" in u:
    with open(out + ".part", "wb", 0) as f:
        while True: f.write(b"x" * 100); time.sleep(.2)
time.sleep(1); shutil.copy(os.path.join(here, "good.mp4"), out)
""")
F.YTDLP, F.STILL = [sys.executable, FAKE], 5; yt = lambda n: "https://www.youtube.com/watch?v=" + n.ljust(11, "_"); t0 = time.time(); HT.ME.update(project=P, folder=T)
d = HT.do("download", {"url": [yt("hang"), yt("one"), yt("two"), yt("three")], "kind": "clip", "name": ["h", "one", "two", "three"]}); d1, took = d["content"][0]["text"], time.time() - t0
t("a download that hangs is given up, and the others of the call are there all the same", d1.count("Not loaded") == 1 and "h: yt-dlp: nothing came for 5 seconds" in d1 and all(f"/{x}.mp4" in d1 for x in ("one", "two", "three")) and not d.get("isError"), d1)
t("  ... side by side: no longer than the hanging one alone", took < 5 + 9, round(took, 1)); time.sleep(.5)
pid = open(os.path.join(T, "child.txt")).read(); alive = pid in subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout; t("  ... and what it had started is ended with it", not alive)
t0 = time.time(); ok_, why = F._watch([*F.YTDLP, "-o", os.path.join(T, "slow", "yt.%(ext)s"), "--", yt("crawl")], (os.makedirs(os.path.join(T, "slow")), os.path.join(T, "slow"))[1], 1e6, 7); t("a download that only crawls is given up too", not ok_ and "not there after 7 seconds" in why and time.time() - t0 < 12, (why, time.time() - t0))
t("in the app it is given up after a minute at the latest, a whole piece of music after three", F._watch.__defaults__[0] == 60 and F.MOST == {"music": 180} and "STILL, MOST = 40" in open(F.__file__, encoding="utf-8").read())
one = HT.do("download", {"url": yt("one"), "kind": "clip", "name": "one"})["content"][0]["text"]; t("one address alone works as before, and nothing is written over", "/one 2.mp4" in one, one); t("a list of names that does not fit is refused", "one name for each" in HT.do("download", {"url": [yt("one"), yt("two")], "kind": "clip", "name": ["a"]})["content"][0]["text"])
# ---------- Astra: a stand-in for the Codex program (no internet): it answers what it was asked and which files lay before it ----------
import astra
CX = os.path.join(T, "fake_codex.py"); open(CX, "w").write("""import json, os, subprocess, sys
if sys.argv[1:3] == ["login", "status"]: print("Logged in using ChatGPT"); sys.exit()
q = sys.stdin.read()
if "LIMIT" in q: print(json.dumps({"type": "turn.failed", "error": {"message": "You've hit your usage limit. Try again in 2 hours 5 minutes"}})); sys.exit(1)
f = [x for x in os.listdir(".")]; s = [subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", x], capture_output=True, text=True).stdout.strip() for x in f]
print(json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "I see " + ", ".join(f) + " long " + ",".join(s) + " for: " + q.split("THE QUESTION")[1].strip()}})); print(json.dumps({"type": "turn.completed", "usage": {}}))
""")
os.environ["CODEX_PROGRAM"] = json.dumps([sys.executable, CX]); ff("-f", "lavfi", "-i", "testsrc=s=320x240:d=4", "-pix_fmt", "yuv420p", os.path.join(T, "long.mp4"))
said = HT.do("ask_astra", {"question": "Who stands in the picture?", "files": ["long.mp4"], "from": 1, "to": 3}); a1 = said["content"][0]["text"]
t("Astra gets the question and only the stretch asked for", not said.get("isError") and "Who stands in the picture?" in a1 and "1 long.mp4" in a1 and "2.0" in a1, a1); L, n = astra.news(T, 0)
ff("-ss", "0", "-t", "2", "-i", next(os.path.join(d, f) for d, _, F_ in os.walk(os.path.join(os.path.dirname(HERE), "resources")) for f in F_ if f.endswith((".wav", ".mp3", ".ogg"))), os.path.join(T, "say.wav")); s_ = HT.do("ask_astra", {"question": "Who speaks here?", "files": ["say.wav"]})["content"][0]["text"]; t("a sound comes to it as a film, for its tool opens nothing else", "1 say.mp4" in s_, s_); b_ = open(os.path.join(T, astra.BOOK), encoding="utf-8").read().splitlines()[0]; open(os.path.join(T, astra.BOOK), "w", encoding="utf-8").write(b_ + "\n"); s2_ = float(s_.split(" long ")[1].split(" ")[0]); t("  ... as long as it is", abs(s2_ - 2) < .3, s_)
t("  ... and what was asked and answered is written down for the page", n == 1 and "Asked: Who stands" in L[0] and "long.mp4 (0:01 to 0:03)" in L[0] and "Answered: I see" in L[0] and astra.news(T, 1) == ([], 1), L)
said = HT.do("ask_astra", {"question": "LIMIT of the plan?"}); t("without Astra the work goes on: it is told so, and nothing is written down", said.get("isError") and "Decide by yourself" in said["content"][0]["text"] and astra.news(T, 1)[1] == 1, said)
RUN = r; d_ = hands.folder(RUN, "maker"); astra.note(d_, "Is it night?", ["a.mp4"], "Yes, it is night."); hands.asked(RUN, "maker"); hands.asked(RUN, "maker"); W_ = [x for x in RUN.r["says"] if x["who"] == "Astra"]; t("it stands in the video's talk once, with who asked", len(W_) == 1 and "Maker asked me" in W_[0]["text"] and "Yes, it is night." in W_[0]["text"], W_)
A.work, A.info, A.settings = T, None, types.SimpleNamespace(d={"agent_model": "opus"}); CH = FL.chat(P, None, None); astra.note(CH.work, "Which map?", [], "The desert one."); FL.tool("asked", {}, "FlowSkill " + json.dumps([P, "main", ""])); FL.tool("asked", {}, "FlowSkill " + json.dumps([P, "main", ""])); A_ = [x for x in CH.lines() if x["who"] == "Astra"]; t("what the project's chat asks stands in its talk once", len(A_) == 1 and "The desert one." in A_[0]["text"], A_)
t("agents and the chat have the tool", "ask_astra" in hands.OWN and "ask_astra" in PC.TOOLS and "ask_astra" in HT.NAMES)
os.environ["VOICE_STANDIN"] = "limit"; v1, v2 = (HT.do("voice", {"text": "Hello there", "voice": "Puck", **m})["content"][0]["text"] for m in ({}, {"model": "flash lite"})); t("at the daily limit of one voice model it is told to take the other", 'model: "flash lite"' in v1 and 'model: "flash"' in v2, (v1, v2)); t("the two models it may take are Flash and Flash Lite", voice.Google.MODELS[:2] == ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"])
# ---------- one short question to a model, only from an agent's own program ----------
import small
class W_:
    def __init__(self, name, d, *a): self.d, self.worth, self.use = d, .004, {"out": 5}; W_.got = d
    def ask(self, text, P): return "ANSWER to " + text
    def close(self): pass
K_, crew.Worker = crew.Worker, W_; os.environ.pop("HANDS_SPENT", None); no = HT.do("ask_model", {"text": "x"}); f = os.path.join(T, "spent here.txt"); os.environ["HANDS_SPENT"] = f; yes = HT.do("ask_model", {"text": "x", "system": "s", "model": "haiku"}); wrong = HT.do("ask_model", {"text": "x", "model": "gpt"}); os.environ.pop("HANDS_SPENT"); crew.Worker = K_
t("an agent's program may ask a model one short question: no tools, one turn, and what it cost is written down with its model", "ANSWER to x" in yes["content"][0]["text"] and W_.got["tools"] == [] and W_.got["turns"] == 1 and open(f).read().split() == ["0.004", "haiku"], (yes, W_.got))
t("  ... nobody else may, and only models the app uses", bool(no.get("isError")) and bool(wrong.get("isError")) and "ask_model" not in hands.OWN, (no, wrong))
print(f"{good} good, {bad} bad", flush=True); os._exit(1 if bad else 0)
