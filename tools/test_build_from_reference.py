# Free check of engine/build_from_reference.py: tables of a made-up reference -> form -> workflow -> a run with stand-in agents. No model, no net, no sound; works in Windows' temp folder.
#   python tools/test_build_from_reference.py [--film]       --film: draws one real film of three seconds in a hidden browser as well
import os, sys, json, time, tempfile, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_build_ref_"); ANS = os.path.join(T, "answers.json")
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), FLOW_STAND_IN=ANS, APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock")); os.environ.pop("FLOW_STAND_IN_WAIT", None)
sys.path[:0] = [os.path.join(APP, "engine")]; sys.stdout.reconfigure(encoding="utf-8")
def answers(d): json.dump(d, open(ANS, "w", encoding="utf-8"))
answers({}); import flow, flow_skill as FS, flow_work, flow_tools, build_from_reference as B
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, str(more)[:600])
def refused(fn, *a, **k):
    try: fn(*a, **k); return ""
    except ValueError as e: return str(e) or "refused"
def wait(c, s=60):
    t0 = time.time()
    while not c() and time.time() - t0 < s: time.sleep(.03)
    return bool(c())
class Host:
    address = key = ""; program = staticmethod(lambda: "claude")
    def show(self, run): return None
    def edit(self, run, calls, who): return True, "done", {}
def video(skill, spec, branch="main", title="v1"):
    answers(spec); f = os.path.join(T, "projects", title); os.makedirs(f, exist_ok=True); json.dump({"title": title}, open(os.path.join(f, "project.json"), "w")); m = flow_work.Maker(Host()); m.spec = spec; return flow.FlowRun(f, m, lambda o: None, "projects/" + title, {"skill": skill, "branch": branch, "materials": []})
def ref(name, words=100, wide=False, under=-60):
    d = os.path.join(T, name); os.makedirs(d, exist_ok=True); W = [["word", i * .4, i * .4 + .3] for i in range(words)]
    json.dump({"info": {"seconds": 40, "width": 1920 if wide else 1080, "height": 1080 if wide else 1920}, "cuts": [2, 4], "colours": [["#112233", .5]], "stretches": [{"from": 0, "to": 2}, {"from": 2, "to": 5}], "sound": {"words": W, "silent": not words, "between_words_db": under}}, open(os.path.join(d, "code.json"), "w")); json.dump({"rows": []}, open(os.path.join(d, "tables.json"), "w")); open(os.path.join(d, "tables.txt"), "w").write("# THE REFERENCE\nx\n## Stretch by stretch\n### 1\npicture: a"); return d
FORM = {"spoken": "unseen narrator", "footage": "none", "drawn": ["charts and numbers", "cards and labels"], "captions": "whole lines", "silent_text": "no", "facts": "yes", "kind": "Data story", "subject": "coal", "matters": "one number", "same": ["a"], "new": ["b"]}
calls = []
def model(*forms):
    L = list(forms)
    def ask(m, p, role): calls.append((m, role)); return json.dumps(L.pop(0) if len(L) > 1 else L[0]) if role.startswith("form") else "\n".join(f"=== {n} ===\n- do it so" for n in ("writer", "chooser", "drawer"))
    return ask
ids = lambda d: [a["id"] for a in d["agents"]]

# ---------- the form ----------
D = ref("ref a", under=-30); r = B.build("Coal Stories", D, model(FORM, {**FORM, "drawn": ["charts and numbers"]}, {**FORM, "facts": "no", "spoken": "a robot"})); d = FS.read("Coal Stories")
t("three readers, and code takes what most of them say; an answer the form does not know counts for nothing", r["form"]["facts"] == "yes" and r["form"]["spoken"] == "unseen narrator" and r["form"]["drawn"] == ["charts and numbers", "cards and labels"], r["form"])
t("the fewest agents: one who writes, one who draws, two boxes of code", ids(d) == ["writer", "clock", "drawer", "filmer"] and [a["model"] for a in d["agents"]] == ["opus", None, "opus", None])
t("one gate, on the words, where a mistake is still cheap", [x["id"] for x in d["resources"] if x["gate"]] == ["script"])
t("each agent is handed its job with the four properties", all(any(x["name"] == "What sort of job this is" and x["text"].count("\n") == 3 for x in a["fixed"]) for a in d["agents"] if a["kind"] != "tool") and set(d["built"]["properties"]) == {"writer", "drawer"})
t("the say-back is plain words by code, with the layers and what it leaves out", "charts and big numbers" in r["say_back"] and "music I leave out" in r["say_back"] and "{" not in r["say_back"], r["say_back"])
t("music that nobody gives is written down from the start", r["unowned"] == [{"layer": "music", "what": "something sounds under it, music I think"}] == d["built"]["unowned_from_the_start"])
t("at most four questions, each with choices and a guess that is one of them", 1 <= len(r["questions"]) <= 4 and all(q["guess"] in q["choices"] and len(q["choices"]) >= 2 for q in r["questions"]))
t("the way of the kind is asked of the strong model once, the form of the cheaper one", [m for m, x in calls if x == "texts"] == ["opus"] and all(m == "sonnet" for m, x in calls if x.startswith("form")))
t("the videos have the reference's shape", FS.read("Coal Stories")["shape"] == "upright")
# ---------- answers change the shape ----------
A = {"words": "I give the finished words"}; d2 = B.shape(r["form"], B.answered(r["form"], A))[0]; t("he gives the words himself: no writer, no gate, the words are his", ids(d2) == ["clock", "drawer", "filmer"] and next(x for x in d2["resources"] if x["id"] == "script")["type"] == "variable" and not any(x["gate"] for x in d2["resources"]))
t("an answer nobody offered is refused", "not one of the choices" in refused(B.answered, r["form"], {"words": "maybe"}) and "nobody asked" in refused(B.answered, r["form"], {"colour": "x"}))
base = {**r["form"]}; f2 = lambda **k: {**base, "drawn": [], **k}
c1 = B.shape(f2(footage="hands or work", spoken="nobody", silent_text="yes", captions="none"), {})[0]; t("footage with written lines: only one agent, who chooses and writes the lines", [a["id"] for a in c1["agents"] if a["kind"] != "tool"] == ["chooser"] and '"text"' in c1["agents"][1]["instructions"])
c2 = B.shape(f2(footage="one person talking", spoken="people in the footage", drawn=["cards and labels"]), {})[0]; t("somebody talks in the footage and things are drawn on it: one who chooses, one who draws", ids(c2) == ["eyes", "chooser", "clock", "drawer", "filmer"])
c3 = B.shape(f2(footage="hands or work"), {})[0]; t("a narrator over footage: the words come first, the pieces fill their time", ids(c3) == ["writer", "eyes", "clock", "chooser", "filmer"] and "exactly that time" in c3["agents"][3]["instructions"], ids(c3))
n = 0
for sp in B.SPOKEN:
    for fo in B.FOOTAGE:
        for dr in ([], ["a map"], list(B.DRAWN)):
            for si in B.YES:
                f = B.most([B.clean({**FORM, "spoken": sp, "footage": fo, "drawn": dr, "silent_text": si})], B.tables(ref("any", words=0 if sp == "nobody" else 90)))
                for w in ("I give a topic, the app writes", "I give the finished words"):
                    A = B.answered(f, {"words": w} if any(q["id"] == "words" for q in B.questions(f)) else {}); s, L = B.shape(f, A); s.pop("shape")
                    try: x = FS.new(f"any {n}", s); FS.read(x); n += 1
                    except ValueError as e: t(f"{sp}, {fo}, {dr}, {si}, {w}", False, e)
t(f"every form there can be gives a workflow the engine takes ({n})", n >= 216)
t("the same form gives the same workflow, to the letter", B.signature(B.shape(base, {})[0]) == B.signature(B.shape(json.loads(json.dumps(base)), {})[0]))
t("no words heard by code: nobody speaks, whatever the stills suggest", B.most([B.clean(FORM)], B.tables(ref("mute", words=0)))["spoken"] == "nobody")
t("a wide reference gives wide videos", B.most([B.clean(FORM)], B.tables(ref("wide", wide=True)))["shape"] == "wide")
t("a reference nobody watched is refused in plain words", "not watched" in refused(B.build, "None", os.path.join(T, "nothing"), model(FORM)))
# ---------- code around the agents ----------
C = [{"name": "a.mp4", "seconds": 10}]; P = lambda *L: json.dumps({"pieces": [{"clip": c, "from": a, "to": b} for c, a, b in L]})
t("a right cut has no faults", B.cut_faults(P(("a.mp4", 0, 4), ("a.mp4", 5, 9)), C, 8) == []); t("a cut is refused: a clip that is not there, seconds outside, too short, twice the same, the wrong length", all(w in " ".join(sum((B.cut_faults(x, C, 8) for x in (P(("b.mp4", 0, 4)), P(("a.mp4", 8, 14)), P(("a.mp4", 0, .2)), P(("a.mp4", 0, 4), ("a.mp4", 1, 5)), P(("a.mp4", 0, 2)))), [])) for w in ("there is no clip", "not inside", "shorter", "earlier piece", "are wanted")))
W = B.clock_words("One two three.\nFour five"); t("words without a voice get seconds in order, a line ends its sentence", len(W) == 5 and all(a["e"] <= b["s"] + .01 for a, b in zip(W, W[1:])) and W[-1].get("last") and len(B.lines_of(W)) == 2)
# ---------- a run ----------
DRAW = "PIECES.always.push(function(kit){ kit.add('g','rect',{x:0,y:0,w:kit.W,h:kit.H,fill:'#224466',z:-1},0,{how:'none'}); kit.add('n','text',{x:540,y:600,text:'42',size:200,color:'#ffffff'},0.1); });"
script = " ".join(["word"] * 104); real = ["ref_clock"] + ["ref_film"] * ("--film" in sys.argv)
if "--film" in sys.argv: FS.apply("Coal Stories", None, [{"op": "agent.set", "id": "filmer", "set": {"fixed": [{"name": "The look", "text": json.dumps({**json.loads(next(x["text"] for x in d["agents"][3]["fixed"])), "seconds": 3})}]}}]); script = "One two three four five six."
r = video("Coal Stories", {"writer.0": f"=== script ===\n{script}", "drawer.0": f"=== drawing ===\n{DRAW}", "real": real, "hooks": "--film" in sys.argv}); r.give("wish", {"text": "coal"}); r.give("facts", {"text": "coal fell by half"}); r.start()
t("the run stops at the words for his yes", wait(lambda: r.R["script"]["state"] == "approval") and r.R["drawing"]["v"] == 0, r.view()); r.approve("script"); t("then it goes to the end without him", wait(lambda: r.r["state"] == "finished", 200), [(k, s["state"], s["error"]) for k, s in r.S.items()])
if "--film" in sys.argv: f = r.load_content("film", r.R["film"]["v"])["files"][0]; t("a real film lies there", os.path.getsize(f) > 5000 and "video" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", f], capture_output=True, text=True).stdout, r.S["filmer.0"])
time.sleep(.5); shutil.rmtree(T, ignore_errors=True); print(f"{ok} ok, {bad} failed"); sys.exit(bool(bad))
