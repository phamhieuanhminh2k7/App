# Free check of the structure of every workflow (engine/structure.py, kinds/structure.md) and of the code that puts the video together (engine/together.py). No model, no internet; the sounds are the app's own.
# HIS WORDS stand here a second time on purpose: a build that rewords the structure makes this check red. Do not "adapt" them. Only he changes them.      python tools/test_structure.py
import copy, glob, json, os, re, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix="test_structure_")
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), FLOW_STAND_IN=os.path.join(T, "a.json"), APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock")); os.makedirs(os.path.join(T, "state")); os.makedirs(os.environ["WORKSPACE"]); open(os.environ["FLOW_STAND_IN"], "w").write("{}")
sys.path[:0] = [os.path.join(os.path.dirname(HERE), "engine"), HERE]
import check, flow, flow_app as FA, flow_skill as FS, flow_tools, flow_work, hands, places, project_chat as PC, structure as Z, together as G
HIS_WORDS = """- Each agent with assigned work gives two things: its change of the video and its change log.
  The change is for the video and for me. The change log is for the other agents.
- Agents work together only through the Assignments and the change logs. An agent that
  depends on another reads its change log, never its change.
- The Allocator starts all the work. Its result is one box, "Assignments". Every agent links
  to it and reads its own part.
- The final reviewer is outside of the workflow."""
good = bad = 0
def t(name, cond, more=""):
    global good, bad
    if cond: good += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1200], flush=True)
def refused(f, *a):
    try: f(*a); return ""
    except (ValueError, check.Refused, flow.Refused) as e: return str(e) or "refused"
def wait(c, s=60):
    e = time.time() + s
    while not c() and time.time() < e: time.sleep(.03)
    return bool(c())
one = lambda x: " ".join(x.split())
t("his words stand in the app exactly as he wrote them", one(Z.law()) == one(HIS_WORDS), Z.law())
class App:
    settings = None; address = key = ""
    def __init__(s): s.said, s.files = [], {}
    def tell(s, o): s.said.append(o)
FL = FA.Flows(App()); c = object.__new__(PC.ProjectChat); c.skill = "x"; c.work = T; c.view = lambda: {"agents": [], "resources": []}
t("the chat gets them word for word", Z.law() in c.about() and "{structure}" in hands.text_of("chat.md"))
others = [f for f in glob.glob(os.path.join(os.path.dirname(HERE), "engine", "kinds", "hands", "*.md")) if re.search(r"gets the video it goes on with|agents change one after the other", open(f, encoding="utf-8").read())]; t("no text of the app hands a video from agent to agent", not others, others)
# ---------- what is refused ----------
def drawing():
    r = lambda i, n, k, **m: {"id": i, "name": n, "type": "made", "kind": k, **m}; a = lambda i, n, reads, gives, **m: {"id": i, "name": n, "reads": reads, "steps": [{"works": ["works"], "gives": gives}], "hands": True, "instructions": "x", "model": "sonnet", **m}
    return {"resources": [{"id": "subject", "name": "Subject", "type": "variable", "kind": "text"}, r("script", "Script", "text"), r("spoken", "Voice", "sound"), r("words", "Words", "text"), r("assignments", "Assignments", "text"), r("anim_change", "Animator: change", "change"), r("anim_log", "Animator: change log", "log"), r("text_change", "Captions: change", "change"), r("text_log", "Captions: change log", "log"), r("review", "Review", "text"), r("video", "The whole video", "video"), r("final", "Feedback", "text")],
            "agents": [a("writer", "Writer", ["subject"], ["script"]), a("speaker", "Speaker", ["script"], ["spoken", "words"]), a("allocator", "Allocator", ["script", "words"], ["assignments"]), a("anim", "Animator", ["assignments"], ["anim_change", "anim_log"]), a("text", "Captions", ["assignments", "anim_log"], ["text_change", "text_log"]),
                       a("fit", "Workflow reviewer", ["anim_log", "text_log"], ["review"], finds="send_back", back=["anim", "text"]), a("final_reviewer", "Final reviewer", ["video"], ["final"], rests=True, wants="GPT-6.3 Astra")]}
P = FS.new("Right", drawing()); o = FS.on(FS.read(P), "main"); g = {a["id"]: a for a in o["agents"]}
t("a workflow on the structure is taken", not Z.wrong(o), Z.wrong(o)); t("code that puts the video together is added by itself, hidden, and reads every change, log, the voice and the review", g[Z.FILM]["hidden"] and set(g[Z.FILM]["reads"]) == {"assignments", "anim_change", "anim_log", "text_change", "text_log", "spoken", "review"}, g.get(Z.FILM))
def broken(*F):
    d = drawing(); A = {a["id"]: a for a in d["agents"]}; R = {r["id"]: r for r in d["resources"]}
    for f in F: f(d, A, R)
    try: FS.new("Broken", d)
    except FS.SkillError as e: return str(e)
    import shutil; shutil.rmtree(os.path.dirname(FS.path("Broken"))); return ""
def out(d, i): d["agents"] = [a for a in d["agents"] if a["id"] != i]
gone = lambda d, *I: d.update(resources=[r for r in d["resources"] if r["id"] not in I])
L = {"an agent that reads another's change": (lambda d, A, R: A["text"]["reads"].append("anim_change"), "Captions reads"),
     "a maker without a change log": (lambda d, A, R: (A["text"]["steps"][0].update(gives=["text_change"]), A["fit"].update(reads=["anim_log"]), gone(d, "text_log")), "gives two things"),
     "a maker without a change": (lambda d, A, R: (A["text"]["steps"][0].update(gives=["text_log"]), gone(d, "text_change")), "gives two things"),
     "a maker that does not read the Assignments": (lambda d, A, R: A["text"].update(reads=["anim_log"]), "every agent links to it"),
     "a maker that reads the voice": (lambda d, A, R: A["text"]["reads"].append("spoken"), "code lays the voice"),
     "a maker that reads the script beside the Assignments": (lambda d, A, R: A["anim"]["reads"].append("script"), "Animator reads"),
     "an Allocator with a second box": (lambda d, A, R: (d["resources"].append({"id": "cut", "name": "Cut", "type": "made", "kind": "video"}), A["allocator"]["steps"][0]["gives"].append("cut")), "more than the one box"),
     "no Allocator": (lambda d, A, R: (out(d, "allocator"), R["assignments"].update(type="variable")), "the Allocator is missing"),
     "a box with another name": (lambda d, A, R: R["assignments"].update(name="Plan"), 'called "Assignments"'),
     "an agent that puts the video together": (lambda d, A, R: A["text"]["steps"][0].update(gives=["text_change", "text_log", "video"]), "Captions gives"),
     "a final reviewer whose words somebody reads": (lambda d, A, R: A["fit"]["reads"].append("final"), "outside of the workflow"),
     "a final reviewer that reads a log": (lambda d, A, R: A["final_reviewer"]["reads"].append("text_log"), "outside of the workflow"),
     "a final reviewer that sends work back": (lambda d, A, R: A["final_reviewer"].update(finds="send_back", back=["anim"]), "outside of the workflow"),
     "a workflow reviewer that reads the Assignments": (lambda d, A, R: A["fit"]["reads"].append("assignments"), "reads only the change logs"),
     "an agent that only listens to the Assignments": (lambda d, A, R: (d["resources"].append({"id": "x", "name": "X", "type": "made", "kind": "text"}), d["agents"].append({"id": "y", "name": "Y", "reads": ["assignments"], "steps": [{"works": [], "gives": ["x"]}], "hands": True})), "no change of the video and no change log")}
for n, (f, w) in L.items(): said = broken(f); t("refused: " + n, w in said and one(HIS_WORDS) in one(said), said or "taken")
chain = lambda: [{"op": "resource.add", "resource": {"id": "subject", "name": "Subject", "type": "variable", "kind": "text"}}, *({"op": "resource.add", "resource": {"id": i, "name": i, "type": "made", "kind": k}} for i, k in (("film", "video"), ("film_log", "log"), ("video", "video"))), {"op": "agent.add", "agent": {"id": "animator", "name": "Animator", "reads": ["subject"], "steps": [{"works": ["films"], "gives": ["film", "film_log"]}]}}, {"op": "agent.add", "agent": {"id": "sound", "name": "Sound", "reads": ["film", "film_log"], "steps": [{"works": ["sound"], "gives": ["video"]}]}}]
E_ = FS.new("Empty"); said = refused(PC.ops, FL, E_, None, chain()); t("the chat cannot build a chain that hands the video on: refused with the reasons, nothing is kept", "Allocator is missing" in said and "Sound gives a video" in said and not FS.read(E_)["agents"], said)
said = refused(PC.ops, FL, P, None, [{"op": "agent.set", "id": "text", "set": {"reads": ["assignments", "anim_change"]}}]); t("a right workflow cannot be changed into a wrong one", "never its change" in said and "anim_change" not in {a["id"]: a for a in FS.read(P)["agents"]}["text"]["reads"], said)
PC.ops(FL, P, None, [{"op": "agent.set", "id": "text", "set": {"instructions": "New."}}]); t("its skills can be changed", {a["id"]: a for a in FS.read(P)["agents"]}["text"]["instructions"] == "New.")
o = FS.on(FS.read(P), "main"); q = {x["id"]: (x["x"], x["y"]) for x in o["agents"] + o["resources"]}; t("the final reviewer and the finished video stand apart, under the row; a change hangs outside", min(q[i][1] for i in ("final_reviewer", "video")) > max(q[i][1] for i in ("allocator", "anim", "text", "fit", "assignments", "anim_log", "text_log")) + 60 and q["text_change"][1] < q["text"][1], q)
# a workflow that is broken in the file (by a tool, by hand, from before) makes no video
d = FS.read(P); d["name"] = "Old"; next(a for a in d["agents"] if a["id"] == "text")["reads"].append("anim_change"); FS.write("Old", d); os.makedirs(v := os.path.join(places.project("Old", places.VIDEOS), "one")); json.dump({"skill": "Old"}, open(os.path.join(v, "flow.json"), "w"))
class Host:
    def show(self, run): return None
    def worker(self, *a): raise RuntimeError("no model here")
r = flow.FlowRun(v, flow_work.Maker(Host()), name="projects/one"); r.give("subject", {"text": "x"}); said = refused(r.start); t("whoever built it: a workflow that breaks the structure starts no video", "Captions reads" in said and r.S["writer.0"]["state"] == "todo", said); r.rest()
# ---------- code puts the video together ----------
def ff(*a): subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], check=True)
FS.change(P, lambda d: FS.set_shape(d, "upright")); v = os.path.join(places.project(P, places.VIDEOS), "two"); os.makedirs(v); json.dump({"skill": P}, open(os.path.join(v, "flow.json"), "w")); m = flow_work.Maker(Host()); m.spec["real"] = ["film_together"]; r = flow.FlowRun(v, m, name="projects/two"); W = lambda a, f: os.path.join(hands.folder(r, a), f)
snd = max(glob.glob(os.path.join(os.path.dirname(HERE), "resources", "**", "*.*"), recursive=True), key=lambda f: (f.lower().endswith((".mp3", ".ogg", ".wav", ".flac", ".m4a")), G.probe(f)["seconds"] if f.lower().endswith((".mp3", ".ogg", ".wav", ".flac", ".m4a")) else 0))
ff("-i", snd, "-t", 12, "-ac", 1, W("speaker", "voice.wav")); ff("-i", snd, "-t", 3, W("text", "ding.wav"))
clip = lambda f, c, s, d, *m: ff("-f", "lavfi", "-i", f"color=c={c}:s={s}:r=30:d={d}", *m, f)
clip(W("anim", "red.mp4"), "0xC02020", "1080x1920", 9, "-pix_fmt", "yuv420p"); clip(W("anim", "green.mp4"), "0x20A020", "1080x1920", 3.5, "-pix_fmt", "yuv420p"); clip(W("anim", "small.mp4"), "0x20A020", "640x360", 3, "-pix_fmt", "yuv420p")
from PIL import Image; Image.new("RGBA", (200, 200), (32, 32, 208, 255)).save(W("text", "blue.png")); im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); im.paste((240, 240, 32, 255), (0, 1700, 1080, 1920)); im.save(W("text", "band.png"))
m.spec.update({"writer.0": "=== script ===\nWords.", "speaker.0": "=== spoken ===\nfile: voice.wav\n=== words ===\n0.0 Words", "allocator.0": "=== assignments ===\nThe length is 12 s.\nAnimator: all.\nCaptions: a band.", "fit.0": json.dumps({"issues": [], "feedback": "It fits."}),
    "anim.0": ["=== anim_change ===\nI filmed.\n=== anim_log ===\n0 to 12", "=== anim_change ===\npiece: small.mp4 | from 0 | to 3\n=== anim_log ===\n0 to 3", "=== anim_change ===\npiece: red.mp4 | from 0 | to 8.5\npiece: `green.mp4` | from 8.5 | to 12\nTwo pictures.\n=== anim_log ===\n0 to 8.5 red, 8.5 to 12 green"],
    "text.0": "=== text_change ===\npiece: band.png | from 2 | to 11\npiece: blue.png | from 4 | to 5 | x 440 | y 300 | w 200\nsound: ding.wav | from 4 | db -6\n=== text_log ===\n2 to 11 band below"})
r.give("subject", {"text": "x"}); r.start(); wait(lambda: r.r["state"] in ("finished", "stopped") or any(s["state"] == "failed" for s in r.S.values()), 170); t("the whole workflow runs to the finished video", r.r["state"] == "finished", (r.r["state"], {k: (s["state"], s["error"]) for k, s in r.S.items()}))
t("a change without pieces, and a picture of the wrong shape, are sent back to the agent", len([1 for x in m.spec["anim.0"]]) == 3 and r.R["anim_change"]["v"] == 1)
c = r.load_content("video", r.R["video"]["v"]); f = c["files"][0]; q = G.probe(f); t("the video is as long as the voice, in full size, with sound", abs(q["seconds"] - 12) < .1 and (q["w"], q["h"]) == (1080, 1920) and q["sound"], q)
def at(f, s, x, y): p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s), "-i", f, "-frames:v", "1", "-vf", "scale=out_color_matrix=bt709:in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout; w = G.probe(f)["w"]; i = (y * w + x) * 3; return tuple(p[i:i + 3])
near = lambda a, b: len(a) == 3 and all(abs(x - y) < 26 for x, y in zip(a, b)); RED, GREEN, BLUE, YEL = (192, 32, 32), (32, 160, 32), (32, 32, 208), (240, 240, 32)
S = {"first picture": (0, 540, 900, RED), "before the cut": (8.43, 540, 900, RED), "after the cut": (8.5, 540, 900, GREEN), "last picture": (11.95, 540, 900, GREEN), "no band yet": (1.93, 540, 1800, RED), "the band": (2.0, 540, 1800, YEL), "the band over the other piece, across the parts": (10.9, 540, 1800, YEL), "the band is gone": (11.03, 540, 1800, GREEN), "the small one": (4.5, 540, 400, BLUE), "beside it": (4.5, 700, 400, RED), "it is gone": (5.0, 540, 400, RED)}; no = {n: at(f, *x[:3]) for n, x in S.items() if not near(at(f, *x[:3]), x[3])}
t("every piece lies in its place, on its second, over what is under it", not no, no); l = G.loudness(f); t("the sound has the loudness of the platforms", l and abs(l["input_i"] + 14) < 1.2 and l["input_tp"] < -.4, l)
c = r.load_content("anim_change", 1); t("he sees the video as it stands with each change; the lines name the files, the pieces are kept", c["files"][0].endswith("v1 with it.mp4") and near(at(c["files"][0], 3, 270, 450), RED) and near(at(c["files"][0], 3, 270, 900), RED) and len(c["files"]) == 3 and "piece: green.mp4 | from 8.5 | to 12" in c["text"], c); c2 = r.load_content("text_change", 1); t("  ... who lies on top is seen with what lies under it", near(at(c2["files"][0], 3, 270, 900), YEL) and near(at(c2["files"][0], 3, 270, 450), RED))
flow_tools.hand_over(r); F = os.listdir(os.path.join(v, places.FINISHED)); t("the finished video lies in Finished, not a video on its way", len(F) == 1 and abs(os.path.getsize(os.path.join(v, places.FINISHED, F[0])) - os.path.getsize(f)) == 0, F)
parts = {x: os.path.getmtime(x) for x in glob.glob(os.path.join(v, "Made", "together", "whole", "*.mp4"))}; os.remove(W("text", "band.png")); m.spec["text.0:note"] = "=== text_change: change ===\n<<<<\npiece: blue.png | from 4 | to 5 |\n====\npiece: blue.png | from 6 | to 7 |\n>>>>"; r.note("text_change", "The blue one later."); wait(lambda: r.R["video"]["v"] == 2 or r.R["text_change"]["state"] == "approval", 60)
if r.R["text_change"]["state"] == "approval": r.approve("text_change")
wait(lambda: r.R["video"]["v"] == 2 and r.r["state"] == "finished", 90); c = r.load_content("video", 2) or {"files": [f]}; now = {x: os.path.getmtime(x) for x in glob.glob(os.path.join(v, "Made", "together", "whole", "*.mp4"))}
t("a note on one agent changes the video, and only the touched part is made again", r.R["video"]["v"] == 2 and near(at(c["files"][0], 6.5, 540, 400), BLUE) and near(at(c["files"][0], 4.5, 540, 400), RED) and len(set(parts.items()) & set(now.items())) == 1, (r.R["video"]["v"], len(parts), len(now)))
j = flow.Job(r, r.A["anim"], 0, "", {"assignments": 1}, {}, 1); a = flow.Job(r, r.A["allocator"], 0, "", {}, {}, 1); t("who gives a change is told the form, who gives the Assignments is told who works for it", "piece: walk.mp4" in hands.frame(j) and "1080 x 1920" in hands.frame(j) and "Animator, Captions" in hands.frame(a) and "piece: walk" not in hands.frame(a))
no = hands.lacking(a, {"assignments": f"Animator: all.\nfile: {W('anim', 'red.mp4')}"}); yes = hands.lacking(a, {"assignments": f"Animator: all.\npiece: {W('anim', 'red.mp4')} | from 0 | to 8.5\nfile: {W('anim', 'red.mp4')}"}); ch = hands.lacking(j, {"anim_change": f"piece: red.mp4 | from 0 | to 8.5\nfile: green.mp4"})
t("a film that is only named as a file, and would be missing in the video, goes back to who gave it", "lays nothing into the video" in no and not yes and "green.mp4" in ch, (no, yes, ch))
words = {"assignments": "The original lies under everything with its own sound."}; before = hands.lacking(a, words); r.Q["given"] = {"id": "given", "type": "variable", "kind": "video"}; voiced = hands.lacking(a, words); spoken = r.Q["spoken"]["kind"]; r.Q["spoken"]["kind"] = "text"
none = hands.lacking(a, words); laid = hands.lacking(a, {"assignments": f"All.\npiece: {W('anim', 'red.mp4')} | from 0 | to 8.5"}); said = hands.lacking(a, {"assignments": "Nothing lies under the changes."}); r.Q["spoken"]["kind"] = spoken; r.Q.pop("given")
t("a given film that is laid under everything only in words goes back to who planned it; with a voice, a line, or said plainly, it does not", "Words do not lay it" in none and not before and not voiced and not laid and not said, (none, before, voiced, laid, said))
q = lambda n, a, b, **k: {"kind": "piece", "named": n, "file": W("anim", n), "from": a, "to": b, "yuv": True, "clear": False, **k}; import shutil; shutil.copy2(W("anim", "red.mp4"), W("anim", "cut.mp4")); flash = {"yuv": False, "clear": False}
t("what the Assignments lay under everything is known again under any name, another film or another second is not", G.again(q("cut.mp4", 0, 9), q("red.mp4", 0, 9)) and not G.again(q("green.mp4", 0, 9), q("red.mp4", 0, 9)) and not G.again(q("cut.mp4", 2, 9), q("red.mp4", 0, 9)))
names = lambda C: [p["named"] for p in G.side_by_side(C)]
t("side by side: a flash lies over the whole pictures of the others, inside one agent's pieces its own order holds", names([[q("a", 0, 5), q("flash", 4, 6, **flash)], [q("b", 5, 7)]]) == ["a", "b", "flash"] and names([[q("sign", 0, 3, **flash), q("over it", 2, 4)], [q("b", 5, 7)]]) == ["sign", "over it", "b"] and names([[q("x", 0, 1, **flash), q("y", 1, 2)]]) == ["x", "y"])
keep = G.of; box = [q("red.mp4", 0, 9)]; G.of = lambda run, g: box if g == "assignments" else [q("cut.mp4", 0, 9), q("green.mp4", 1, 2)] if g == "anim_change" else []; got = [(p["by"], p["named"]) for p in G.layers(r)[0]]; G.of = keep; t("an agent that names the whole cut once more hides nobody with it", got == [("assignments", "red.mp4"), ("anim", "green.mp4")], got)
pc = lambda fps, by="assignments", **m: {"kind": "piece", "by": by, "fps": fps, "yuv": True, "clear": False, "still": False, **m}
t("the video has as many pictures a second as the film recording under everything, else 30, or 60", [G.rate(x) for x in ([pc(23.976), pc(30, "a", w=200)], [pc(25)], [pc(30)], [pc(24, "a")], [pc(23.976), pc(60, "a")], [pc(24), pc(25)])] == [24, 25, 30, 30, 60, 30])
snd = {"kind": "sound", "by": "assignments"}; t("a recording's own sound alone keeps its loudness; with a voice, or with anything else, it is evened", G.as_it_is([snd], None) and not G.as_it_is([snd], "v.wav") and not G.as_it_is([snd, snd], None) and not G.as_it_is([{**snd, "db": -3.0}], None) and not G.as_it_is([{**snd, "by": "sound"}], None))
r.rest(); print(f"{good} good, {bad} bad", flush=True); os._exit(1 if bad else 0)
