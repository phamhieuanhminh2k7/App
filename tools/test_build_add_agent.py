# Free check of engine/build_add_agent.py: who owns a note, the first and the second time, the new agent on its branch, the way back. Stand-in agents, no model, no net, no sound; Windows' temp folder.
#   python tools/test_build_add_agent.py
import os, sys, json, time, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_build_add_"); ANS = os.path.join(T, "answers.json")
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), FLOW_STAND_IN=ANS, APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock"), LEARN_WAIT="99999"); os.environ.pop("FLOW_STAND_IN_WAIT", None)
sys.path[:0] = [os.path.join(APP, "engine")]; sys.stdout.reconfigure(encoding="utf-8"); json.dump({}, open(ANS, "w"))
import flow, flow_skill as FS, flow_work, flow_tools, build_from_reference as B, build_add_agent as N
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, str(more)[:700])
def refused(fn, *a, **k):
    try: fn(*a, **k); return ""
    except ValueError as e: return str(e) or "refused"
def wait(c, s=15):
    t0 = time.time()
    while not c() and time.time() - t0 < s: time.sleep(.03)
    return bool(c())
class Host:
    address = key = ""; program = staticmethod(lambda: "claude")
    def show(self, run): return None
    def edit(self, run, calls, who): return True, "done", {}
SPEC = {"writer.0": "=== script ===\nOne two three.", "drawer.0": "=== drawing ===\nPIECES.always.push(function(kit){});", "real": ["ref_clock"]}
def video(skill, title, branch="main", spec=None):
    f = os.path.join(T, "projects", title); os.makedirs(f, exist_ok=True); json.dump({"title": title}, open(os.path.join(f, "project.json"), "w")); m = flow_work.Maker(Host()); m.spec = {**SPEC, **(spec or {})}
    r = flow.FlowRun(f, m, lambda o: None, "projects/" + title, {"skill": skill, "branch": branch, "materials": []}); r.give("wish", {"text": "coal"}); r.start(); wait(lambda: r.R["script"]["state"] == "approval"); r.approve("script"); done(r); return r
def done(r):
    """to the end; what a note changed is approved on the way"""
    def go():
        [r.approve(g) for g, x in list(r.R.items()) if x["state"] == "approval" and not r.at_work()]
        return r.r["state"] == "finished" and not r.at_work()
    return wait(go)
FORM = {"spoken": "unseen narrator", "footage": "none", "drawn": ["charts and numbers"], "captions": "whole lines", "silent_text": "no", "facts": "no", "kind": "data story", "subject": "coal", "matters": "one number", "same": ["a"], "new": ["b"], "shape": "upright", "seconds": 20, "music": False, "colours": ["#112233"], "rhythm": 2}
def project(name):
    A = B.answered(FORM); d, L = B.shape(FORM, A); sh = d.pop("shape"); d["built"] = {"form": FORM, "layers": L}; return FS.new(name, d)
def reads(layer, change, words=None, more=()): return lambda m, p, role: json.dumps({"set": "size", "way": "more"}) if role == "which number" else json.dumps({"wishes": [{"words": words or "x", "layer": layer, "change": change, "thing": "it"}, *more]})
agents = lambda s, b=None: [a["id"] for a in FS.on(FS.read(s), b)["agents"]]; need = lambda s, l: next((x for x in N.needs(FS.read(s)) if x["layer"] == l), None)

# ---------- who owns it ----------
S = project("Coal"); o = FS.on(FS.read(S)); L = N.layers_of(S); w = lambda l, c: {"layer": l, "change": c}
t("a note on a drawing has an owner, a note on the story too", N.decide(o, L, w("drawn", "new"))["agent"] == "drawer" and N.decide(o, L, w("words", "again"))["agent"] == "writer")
t("captions are made by code: larger is a number, bouncing is nobody's", N.decide(o, L, w("captions", "value"))["how"] == "code" and N.decide(o, L, w("captions", "new"))["how"] == "unowned" and N.decide(o, L, w("captions", "new"))["agent"] == "drawer")
t("music is nobody's; the closest agent is the one with the words", N.decide(o, L, w("music", "new")) == {"how": "unowned", "agent": "writer", "resource": "script"})
t("a layer or a change the form does not know is not taken", "could not be read" in refused(N.read_note, "x", L, o, reads("glitter", "new")) and "could not be read" in refused(N.read_note, "x", L, o, lambda *a: "no"))
t("asking for an agent outright is heard, wishes are not", all(map(N.outright, ("Add an agent for music", "I want a new agent that does the captions", "make me an agent for logos"))) and not any(map(N.outright, ("add music", "the agent forgot the logo", "I want bigger captions"))))
# ---------- the first time ----------
r = video(S, "v1"); v = r.R["drawing"]["v"]; t("the first video is finished", r.r["state"] == "finished", r.view())
a = N.take_note(r, "the captions should bounce", reads("captions", "new", "the captions should bounce")); t("the first time: the nearest agent tries it, it is written down, no agent is added", a[0]["how"] == "nearest" and a[0]["agent"] == "drawer" and len(need(S, "captions")["times"]) == 1 and agents(S) == ["writer", "clock", "drawer", "filmer"] and "I add an agent" in a[0]["say"], a)
t("the nearest agent got his words, and leave to say no", wait(lambda: r.R["drawing"]["v"] > v) and "the captions should bounce" in r.r["notes"][-1]["text"] and "Nobody here has this as his job" in r.r["notes"][-1]["text"]); done(r)
N.remember(S, "captions", "the captions should bounce", "note", "projects/v1"); t("the same note twice in one video counts once", len(need(S, "captions")["times"]) == 1)
a = N.take_note(r, "larger captions", reads("captions", "value", "larger captions")); t("larger captions: a number for this video, nobody is called, nothing is written down as missing", a[0]["how"] == "code" and a[0]["set"] == {"caption_size": .065} and len(need(S, "captions")["times"]) == 1, a); done(r)
# ---------- the second time ----------
r2 = video(S, "v2"); old = r2.R["script"]["v"], r2.R["drawing"]["v"], r2.R["film"]["v"]; steps = r2.S["writer.0"]["credits"]
a = N.take_note(r2, "let the captions jump", reads("captions", "new", "let the captions jump")); b = a[0].get("branch"); x = need(S, "captions")
t("the second time: a new agent, on a branch of its own", a[0]["how"] == "added" and b == "with Caption animator" and x["state"] == "added" and "caption_animator" in agents(S, b) and agents(S) == ["writer", "clock", "drawer", "filmer"], a)
A = next(z for z in FS.on(FS.read(S), b)["agents"] if z["id"] == "caption_animator"); lib = next(f for f in A["fixed"] if f["name"] == "Its library")
t("it is one Sonnet with an empty library, his words, what is not his, and the four properties", A["kind"] == "one" and A["model"] == "sonnet" and "empty" in lib["text"] and "the captions should bounce" in A["instructions"] and "let the captions jump" in A["instructions"] and "WHAT IS NOT YOURS" in A["instructions"] and any(f["name"] == "What sort of job this is" for f in A["fixed"]))
t("the film reads its work, on the branch only", "layer_captions" in next(z for z in FS.on(FS.read(S), b)["agents"] if z["id"] == "filmer")["reads"] and "layer_captions" not in next(z for z in FS.on(FS.read(S))["agents"] if z["id"] == "filmer")["reads"])
t("in the video that asked it works, and the film after it; the words and the drawing are not made again", done(r2) and r2.R["layer_captions"]["v"] == 1 and r2.R["film"]["v"] > old[2] and (r2.R["script"]["v"], r2.R["drawing"]["v"]) == old[:2] and r2.S["writer.0"]["credits"] == steps, r2.view())
r.refresh(); t("the first video is as it was", r.d["branch"] == "main" and "layer_captions" not in r.R and r.r["state"] == "finished")
a = N.take_note(r2, "less bounce", reads("captions", "again", "less bounce")); t("from now on such a note has an owner", a[0]["how"] == "owned" and a[0]["agent"] == "caption_animator", a); done(r2)
a = N.take_note(r, "bounce here too", reads("captions", "new", "bounce here too")); t("another video that wants it goes over to the same branch: no second agent", a[0]["how"] == "added" and a[0]["branch"] == b and len(FS.read(S)["branches"]) == 1 and done(r) and r.R["layer_captions"]["v"] == 1, a)
# ---------- it stays ----------
t("one finished video is not enough, two are: it goes into main", N.finished(r2) == [] and N.finished(r2) == [] and N.finished(r) == [("captions", "stays")] and "caption_animator" in agents(S) and FS.read(S)["branches"] == {})
for z in (r, r2): z.d["branch"] = "main"; z.stamp = None; z.refresh()
q = [video(S, f"quiet {k}", spec={"caption_animator.0": "=== layer_captions ===\nnothing"}) for k in range(3)]; got = [N.finished(z) for z in q]
t("three videos in a row without work: it is laid aside, not thrown away", got == [[], [], [("captions", "laid aside")]] and "caption_animator" not in agents(S) and need(S, "captions")["kept"]["agent"]["id"] == "caption_animator", got)
FS.change(S, lambda d: next(y for y in N._needs(d) if y["layer"] == "captions")["kept"]["agent"]["rules"].append({"text": "never red", "date": "", "video": ""}))
r3 = video(S, "v3"); one = N.take_note(r3, "bounce", reads("captions", "new", "bounce again please")); done(r3); r4 = video(S, "v4"); two = N.take_note(r4, "bounce", reads("captions", "new", "bounce once more")); done(r4)
t("wanted again twice: the same agent comes back, with what it had learnt", one[0]["how"] == "nearest" and two[0]["how"] == "added" and next(z for z in FS.on(FS.read(S), two[0]["branch"])["agents"] if z["id"] == "caption_animator")["rules"][0]["text"] == "never red", (one, two))
# ---------- outright, and undone ----------
S = project("Second"); r = video(S, "w1"); a = N.take_note(r, "Add an agent for music", reads("music", "new", "music")); t("he asks for an agent: at once", a[0]["how"] == "added" and a[0]["branch"] == "with Music chooser" and a[0]["say"].startswith("You asked"), a); done(r)
A = next(z for z in FS.on(FS.read(S), a[0]["branch"])["agents"] if z["id"] == "music_chooser"); t("the music agent chooses from the shelf, it makes nothing", "never make sound" in A["instructions"] and any(f["name"] == "The shelf" and f["text"].count("music-") >= 20 for f in A["fixed"]) and A["tools"] == [])
v = r.R["film"]["v"]; back = N.undo(S, "music", [r]); t("undone: the branch is gone, the video is back in main, its film is made again without it", back == "main" and done(r) and FS.read(S)["branches"] == {} and r.d["branch"] == "main" and "layer_music" not in r.R and r.R["film"]["v"] > v, (r.R, r.d["branch"]))
r2 = video(S, "w2"); r3 = video(S, "w3"); a = [N.take_note(z, "music please", reads("music", "new", "music please"))[0]["how"] for z in (r2, r3)]; t("taken back once, it does not come again by itself", a == ["nearest", "nearest"], a)
done(r3); t("  ... only when he asks for it", N.take_note(r3, "add an agent for music", reads("music", "new", "music"))[0]["how"] == "added"); done(r3)
# ---------- the hard cases ----------
S = project("Third"); r = video(S, "x1"); a = N.take_note(r, "whoosh on every number", reads("sounds", "new", "whoosh")); t("what no agent alone could give is said so, and written down", a[0]["how"] == "cannot" and "lacks the tool" in a[0]["say"] and len(need(S, "sounds")["times"]) == 1)
N.take_note(r, "whoosh", reads("sounds", "new", "whoosh again")); t("  ... also the second time: no agent that can do nothing", agents(S) == ["writer", "clock", "drawer", "filmer"] and FS.read(S)["branches"] == {})
a = N.take_note(r, "nice", lambda *a: '{"wishes": []}'); t("praise is no need", a == [])
a = N.take_note(r, "bigger chart and a logo", reads("drawn", "value", "bigger chart", [{"words": "a logo at the end", "layer": "brand", "change": "new", "thing": "logo"}])); t("two wishes in one note go two ways", [z["how"] for z in a] == ["owned", "nearest"], a); done(r)
t("a reviewer's fault nobody makes, an agent asked for what it cannot make: the same memory, the same rule", N.take_fault(r, "effects", "the drop has no weight", "Reviewer")["branch"] is None and N.take_request(r, "effects", "a flash on the hit", "Drawer")["branch"] == "with Effects")
f = {**FORM, "music": True, "captions": "none"}; t("a new reference with a layer nobody gives is one time; what the project gives is not written down", [(z["layer"], z["times"]) for z in N.take_reference(S, f)] == [("music", 1)])
for v in ("x1", "x2"): N.judged(S, "drawer", "drawn", v); N.judged(S, "drawer", "colour", v)
N.judged(S, "writer", "words", "x1"); t("one agent whose notes are two judgements in two videos each is named, nothing is split by itself", N.two_judgements(S) == [("drawer", {"drawn": 2, "colour": 2})])
P = FS.new("By hand", {"resources": [{"id": "idea", "name": "Idea", "type": "variable"}, {"id": "story", "name": "Story", "type": "made", "kind": "text"}], "agents": [{"id": "teller", "name": "Teller", "reads": ["idea"], "steps": [{"works": ["tell"], "gives": ["story"]}]}]}); n = [0]
def once(m, p, role): n[0] += 1; return '{"words": "story", "music": "nowhere"}'
t("a project nobody built here is read once, and remembered", N.layers_of(P, once) == {"words": "story"} == N.layers_of(P, once) and n[0] == 1); t("  ... without a film box a drawn layer is refused in plain words", "no box that lays" in refused(N.new_agent, FS.read(P), FS.on(FS.read(P)), {"words": "story"}, "captions", []))
S = project("Branchy"); FS.branch(S, "new", "winter"); FS.apply(S, "winter", [{"op": "agent.set", "id": "writer", "set": {"model": "sonnet"}}]); r = video(S, "y1", "winter"); a = N.take_note(r, "add an agent for effects", reads("effects", "new", "sparks")); d = FS.on(FS.read(S), a[0]["branch"])
t("a video on a branch: the new branch grows from it, not from main", next(z for z in d["agents"] if z["id"] == "writer")["model"] == "sonnet" and "effects" in [z["id"] for z in d["agents"]]); done(r); t("  ... and undone it goes back to that branch", N.undo(S, "effects", [r]) == "winter" and r.d["branch"] == "winter"); done(r)
time.sleep(.5); shutil.rmtree(T, ignore_errors=True); print(f"{ok} ok, {bad} failed"); sys.exit(bool(bad))
